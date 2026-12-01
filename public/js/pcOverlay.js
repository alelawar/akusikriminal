/**
 * pcOverlay.js — Logika UI Desktop Komputer Kantor (#pc-overlay) & Evaluasi Bos (#boss-modal)
 * Menghubungkan Phaser 3 OfficeScene dengan endpoint backend:
 * - GET  /api/targets
 * - POST /api/chat
 * - POST /api/verify-card
 */

import { SFX } from "./sfx.js";

const MOOD_LABELS = {
  happy: "😊 Senang",
  excited: "🤩 Antusias",
  neutral: "😐 Netral",
  suspicious: "🤨 Curiga",
  angry: "😡 Marah",
};

function escapeHtml(str) {
  return String(str || "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function formatMessageHtml(text) {
  const safe = escapeHtml(text);
  // Highlight 16-digit 99xx dummy ATM numbers so user can easily copy or click-to-fill
  return safe.replace(
    /\b(99\d{2}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4})\b/g,
    '<span class="atm-code-chip" data-atm="$1" title="Klik untuk menyalin ke kolom Klaim ATM">$1</span>'
  );
}

export function initOverlays() {
  window.PC_OVERLAY_READY = true;
  window.BOSS_MODAL_READY = true;

  // DOM Elements — PC Overlay
  const pcOverlay = document.getElementById("pc-overlay");
  const btnClosePc = document.getElementById("btn-close-pc");
  const btnPcEndShift = document.getElementById("btn-pc-end-shift");
  const btnHudEndShift = document.getElementById("btn-end-shift-early");
  const hintBanner = document.getElementById("pc-hint-banner");
  const btnDismissHint = document.getElementById("btn-dismiss-hint");

  const targetListEl = document.getElementById("pc-target-list");
  const headerAvatar = document.getElementById("chat-header-avatar");
  const headerName = document.getElementById("chat-header-name");
  const headerSub = document.getElementById("chat-header-sub");
  const moodBadge = document.getElementById("chat-mood-badge");

  const trustValueText = document.getElementById("trust-value-text");
  const trustDeltaBadge = document.getElementById("trust-delta-badge");
  const trustBarFill = document.getElementById("trust-bar-fill");

  const chatMessagesEl = document.getElementById("chat-messages");
  const chatTypingEl = document.getElementById("chat-typing-indicator");
  const chatTypingName = document.getElementById("chat-typing-name");
  const chatForm = document.getElementById("chat-form");
  const chatInput = document.getElementById("chat-input");
  const btnSendChat = document.getElementById("btn-send-chat");

  const dossierBg = document.getElementById("dossier-background");
  const dossierPersonality = document.getElementById("dossier-personality");
  const dossierHook = document.getElementById("dossier-hook");

  const claimForm = document.getElementById("claim-form");
  const atmInput = document.getElementById("atm-input");
  const btnSubmitClaim = document.getElementById("btn-submit-claim");
  const claimFeedback = document.getElementById("claim-feedback");

  // DOM Elements — Boss Evaluation Modal
  const bossModal = document.getElementById("boss-modal");
  const bossPortrait = document.getElementById("boss-review-portrait");
  const bossVerdictBadge = document.getElementById("boss-verdict-badge");
  const bossDialogText = document.getElementById("boss-dialog-text");
  const bossStatScammed = document.getElementById("boss-stat-scammed");
  const bossStatStatus = document.getElementById("boss-stat-status");
  const bossFooterNote = document.getElementById("boss-footer-note");
  const btnBossNext = document.getElementById("btn-boss-next");

  let targets = [];
  let targetStates = {}; // { [id]: { trust, mood, status, history, lastDelta, pending, claimFeedback } }
  let activeTargetId = null;
  let hintDismissed = false;
  let lastBossOutcomeSuccess = false;

  const claimBoxEl = document.querySelector(".claim-box");
  const pcWindowEl = document.querySelector(".pc-desktop-window");

  function highlightClaimBox() {
    if (!claimBoxEl) return;
    claimBoxEl.classList.remove("attention");
    void claimBoxEl.offsetWidth; // restart CSS animation
    claimBoxEl.classList.add("attention");
    setTimeout(() => claimBoxEl.classList.remove("attention"), 2600);
  }

  function flashPcWindow(variant) {
    if (!pcWindowEl) return;
    const cls = variant === "success" ? "flash-success" : "flash-error";
    pcWindowEl.classList.remove("flash-success", "flash-error");
    void pcWindowEl.offsetWidth;
    pcWindowEl.classList.add(cls);
    setTimeout(() => pcWindowEl.classList.remove(cls), 700);
  }

  // Prevent keyboard events inside inputs from bubbling to Phaser
  [chatInput, atmInput].forEach((inputEl) => {
    ["keydown", "keyup", "keypress"].forEach((evtName) => {
      inputEl?.addEventListener(evtName, (e) => {
        if (e.key === "Escape" && evtName === "keydown") {
          e.preventDefault();
          closePcOverlay();
          return;
        }
        e.stopPropagation();
      });
    });
  });

  function initTargetStateMap() {
    targetStates = {};
    for (const t of targets) {
      targetStates[t.id] = {
        trust: t.initialTrust,
        mood: "neutral",
        status: "ongoing", // "ongoing" | "scammed" | "failed"
        history: [], // [{ role: "user"|"model"|"system", text, variant? }]
        lastDelta: null,
        pending: false,
        claimFeedback: null, // { type: "success"|"error", text: string }
      };
    }
    activeTargetId = targets[0]?.id || null;
  }

  async function loadTargets() {
    try {
      const res = await fetch("/api/targets");
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      targets = data.targets || [];
      initTargetStateMap();
      renderAllPc();
    } catch (err) {
      targetListEl.innerHTML = `<div style="padding:8px;color:#8a1515;font-size:11.5px;">Gagal memuat daftar target: ${escapeHtml(err.message)}</div>`;
    }
  }

  function getCounts() {
    let scammed = 0;
    let failed = 0;
    for (const id of Object.keys(targetStates)) {
      if (targetStates[id].status === "scammed") scammed++;
      if (targetStates[id].status === "failed") failed++;
    }
    return { scammed, failed, resolved: scammed + failed, total: targets.length };
  }

  function syncProgressWithBridge() {
    const counts = getCounts();
    window.OfficeGameBridge?.setScamCount(counts.scammed, counts.resolved, counts.total);
    const canEndEarly = counts.scammed >= 1 || (counts.total > 0 && counts.resolved === counts.total);
    const bridgeState = window.OfficeGameBridge?.getState?.();
    const isShiftRunning =
      bridgeState &&
      (bridgeState.gameState === "EXPLORE_OFFICE" || bridgeState.gameState === "PC_INTERFACE") &&
      bridgeState.remainingSec > 0;

    btnPcEndShift?.classList.toggle("hidden", !(canEndEarly && isShiftRunning));
    btnHudEndShift?.classList.toggle("hidden", !(canEndEarly && isShiftRunning));
  }

  function statusBadgeInfo(status) {
    if (status === "scammed") return { cls: "scammed", text: "BERHASIL" };
    if (status === "failed") return { cls: "failed", text: "DIBLOKIR" };
    return { cls: "ongoing", text: "AKTIF" };
  }

  function renderSidebar() {
    targetListEl.innerHTML = "";
    for (const t of targets) {
      const st = targetStates[t.id];
      const badge = statusBadgeInfo(st.status);
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = `target-card ${t.id === activeTargetId ? "active" : ""}`;
      btn.innerHTML = `
        <img src="${escapeHtml(t.avatarUrl)}" alt="${escapeHtml(t.name)}" />
        <div class="target-card-body">
          <div class="target-card-name">${escapeHtml(t.name)} (${t.age})</div>
          <div class="target-card-meta">
            <span>Trust: <b>${st.trust}%</b></span>
            <span class="status-badge ${badge.cls}">${badge.text}</span>
          </div>
        </div>
      `;
      btn.addEventListener("click", () => {
        if (activeTargetId !== t.id) SFX.uiClick();
        activeTargetId = t.id;
        atmInput.value = "";
        renderAllPc();
        if (st.status === "ongoing" && !st.pending) {
          chatInput.focus();
        }
      });
      targetListEl.appendChild(btn);
    }
  }

  function renderActiveTargetPanel() {
    const target = targets.find((t) => t.id === activeTargetId);
    if (!target) return;
    const st = targetStates[target.id];

    // Header
    headerAvatar.src = target.avatarUrl;
    headerName.textContent = `${target.name} (${target.age} thn)`;
    headerSub.textContent = target.hookSummary || target.background;
    moodBadge.textContent = MOOD_LABELS[st.mood] || MOOD_LABELS.neutral;

    // Trust Meter
    trustValueText.textContent = `${st.trust} / 100`;
    trustBarFill.style.width = `${st.trust}%`;
    trustBarFill.classList.remove("level-low", "level-mid", "level-high");
    if (st.trust < 30) {
      trustBarFill.classList.add("level-low");
    } else if (st.trust < 75) {
      trustBarFill.classList.add("level-mid");
    } else {
      trustBarFill.classList.add("level-high");
    }
    trustBarFill.parentElement.classList.toggle(
      "is-ready",
      st.trust >= 75 && st.status === "ongoing"
    );

    if (st.lastDelta !== null && st.lastDelta !== 0) {
      trustDeltaBadge.classList.remove("hidden", "up", "down");
      trustDeltaBadge.classList.add(st.lastDelta > 0 ? "up" : "down");
      trustDeltaBadge.textContent = st.lastDelta > 0 ? `+${st.lastDelta}` : `${st.lastDelta}`;
    } else {
      trustDeltaBadge.classList.add("hidden");
    }

    // Dossier Right Panel
    dossierBg.textContent = target.background;
    dossierPersonality.textContent = target.personality;
    dossierHook.textContent = target.hook;

    // Chat Messages
    chatMessagesEl.innerHTML = "";
    if (st.history.length === 0) {
      const empty = document.createElement("div");
      empty.className = "chat-empty-state";
      empty.innerHTML = `
        <strong>Belum ada percakapan dengan ${escapeHtml(target.name)}.</strong><br/>
        Mulai sapa target secara ramah dan arahkan obrolan menggunakan <b>Misi Umpan</b> di panel kanan hingga Trust mencapai <b>&ge; 75</b>!
      `;
      chatMessagesEl.appendChild(empty);
    } else {
      for (const msg of st.history) {
        const bubble = document.createElement("div");
        if (msg.role === "system") {
          const variantCls =
            msg.variant === "success" ? "success" : msg.variant === "hint" ? "hint" : "";
          bubble.className = `chat-bubble system ${variantCls}`;
          bubble.textContent = msg.text;
        } else {
          bubble.className = `chat-bubble ${msg.role}`;
          bubble.innerHTML = formatMessageHtml(msg.text);
        }
        chatMessagesEl.appendChild(bubble);
      }
      chatMessagesEl.scrollTop = chatMessagesEl.scrollHeight;
    }

    // Typing indicator
    chatTypingName.textContent = target.name;
    chatTypingEl.classList.toggle("hidden", !st.pending);

    // Input & Claim Locking
    const isLocked = st.status !== "ongoing";
    chatInput.disabled = isLocked || st.pending;
    btnSendChat.disabled = isLocked || st.pending;
    if (st.status === "scammed") {
      chatInput.placeholder = "Target ini sudah berhasil di-scam! Pilih target lain di kiri.";
    } else if (st.status === "failed") {
      chatInput.placeholder = "Nomor kamu telah diblokir oleh target ini (Trust 0).";
    } else if (st.pending) {
      chatInput.placeholder = `Menunggu balasan ${target.name}...`;
    } else {
      chatInput.placeholder = `Ketik pesan untuk ${target.name} lalu tekan Enter...`;
    }

    atmInput.disabled = st.status !== "ongoing";
    btnSubmitClaim.disabled = st.status !== "ongoing";

    if (st.claimFeedback) {
      claimFeedback.classList.remove("hidden", "success", "error");
      claimFeedback.classList.add(st.claimFeedback.type);
      claimFeedback.textContent = st.claimFeedback.text;
    } else {
      claimFeedback.classList.add("hidden");
    }
  }

  function renderAllPc() {
    renderSidebar();
    renderActiveTargetPanel();
    syncProgressWithBridge();
  }

  // Click on highlighted 99xx ATM chip inside chat bubble -> auto-fill ATM input
  chatMessagesEl.addEventListener("click", (e) => {
    const chip = e.target.closest(".atm-code-chip");
    if (!chip) return;
    const code = chip.getAttribute("data-atm");
    if (code && !atmInput.disabled) {
      atmInput.value = code;
      atmInput.focus();
    }
  });

  // --- Send Chat Message -> POST /api/chat ---
  chatForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const targetId = activeTargetId;
    if (!targetId) return;
    const st = targetStates[targetId];
    if (!st || st.status !== "ongoing" || st.pending) return;

    const text = chatInput.value.trim();
    if (!text) return;

    // Snapshot conversation history (only user & model turns) before pushing new user message
    const apiHistory = st.history
      .filter((m) => m.role === "user" || m.role === "model")
      .map((m) => ({ role: m.role, text: m.text }));

    st.history.push({ role: "user", text });
    st.pending = true;
    SFX.send();
    chatInput.value = "";
    renderAllPc();

    try {
      const res = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          targetId,
          message: text,
          currentTrust: st.trust,
          history: apiHistory,
        }),
      });

      const data = await res.json();
      if (!res.ok) {
        throw new Error(data.error || `Gagal menghubungi AI (HTTP ${res.status})`);
      }

      const prevTrust = st.trust;
      st.trust = typeof data.newTrust === "number" ? data.newTrust : st.trust;
      st.lastDelta = typeof data.trustDelta === "number" ? data.trustDelta : 0;
      st.mood = data.mood || "neutral";
      st.history.push({ role: "model", text: data.reply || "..." });

      SFX.receive();
      if (st.lastDelta > 0) {
        setTimeout(() => SFX.trustUp(), 140);
      } else if (st.lastDelta < 0) {
        setTimeout(() => SFX.trustDown(), 140);
      }
      if (prevTrust < 75 && st.trust >= 75) {
        setTimeout(() => SFX.thresholdReached(), 320);
      }

      if (data.trustCapped && !st.capHintShown) {
        st.capHintShown = true;
        st.history.push({
          role: "system",
          variant: "hint",
          text: "💡 Trust tertahan di 70! Target belum mendengar Misi Umpan-nya. Singgung umpan di Dossier kanan agar Trust bisa tembus 75.",
        });
      }

      if (data.cardRevealed && !st.cardRevealed) {
        st.cardRevealed = true;
        st.history.push({
          role: "system",
          variant: "success",
          text: "💳 Target mengirim nomor ATM! Klik nomor kuning di chat untuk menyalin ke kolom Klaim, lalu tekan SUBMIT.",
        });
        highlightClaimBox();
      }

      if (data.status === "failed" || st.trust <= 0) {
        st.status = "failed";
        SFX.blocked();
        flashPcWindow("error");
        st.history.push({
          role: "system",
          variant: "error",
          text: "Target curiga berat dan memblokir kontakmu! Kamu tidak bisa menghubunginya lagi di shift ini.",
        });
      }
    } catch (err) {
      st.history.push({
        role: "system",
        variant: "error",
        text: `Gangguan jaringan/AI: ${err.message}`,
      });
    } finally {
      st.pending = false;
      renderAllPc();
      if (activeTargetId === targetId && st.status === "ongoing" && !pcOverlay.classList.contains("hidden")) {
        chatInput.focus();
      }
    }
  });

  // --- Verify Fake ATM Card -> POST /api/verify-card ---
  claimForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const targetId = activeTargetId;
    if (!targetId) return;
    const st = targetStates[targetId];
    if (!st || st.status !== "ongoing") return;

    const rawCard = atmInput.value.trim();
    if (!rawCard) {
      st.claimFeedback = {
        type: "error",
        text: "Masukkan 16 digit nomor ATM yang didapat dari chat terlebih dahulu!",
      };
      renderActiveTargetPanel();
      return;
    }

    btnSubmitClaim.disabled = true;
    try {
      const res = await fetch("/api/verify-card", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          targetId,
          submittedCardNumber: rawCard,
        }),
      });
      const data = await res.json();

      if (data.success) {
        st.status = "scammed";
        st.claimFeedback = {
          type: "success",
          text: `✓ ${data.message}`,
        };
        st.history.push({
          role: "system",
          variant: "success",
          text: "SCAM BERHASIL DIKLAIM! Kuota shift bertambah +1.",
        });
        atmInput.value = "";
        SFX.claimSuccess();
        flashPcWindow("success");
        window.OfficeGameBridge?.playSuccessFeedback?.(
          `Mantap! Kartu ATM berhasil diklaim!`
        );
      } else {
        st.claimFeedback = {
          type: "error",
          text: `✕ ${data.message || "Nomor ATM tidak cocok!"}`,
        };
        SFX.claimError();
        flashPcWindow("error");
      }
    } catch (err) {
      st.claimFeedback = {
        type: "error",
        text: `Gagal memverifikasi kartu: ${err.message}`,
      };
    } finally {
      renderAllPc();
    }
  });

  // --- Open / Close PC Overlay ---
  function openPcOverlay() {
    pcOverlay.classList.remove("hidden");
    SFX.pcOpen();
    if (!hintDismissed) {
      hintBanner.classList.remove("hidden");
    }
    window.OfficeGameBridge?.enterPcInterface?.();
    renderAllPc();
    const st = targetStates[activeTargetId];
    if (st && st.status === "ongoing" && !st.pending) {
      setTimeout(() => chatInput.focus(), 40);
    }
  }

  function closePcOverlay() {
    if (pcOverlay.classList.contains("hidden")) return;
    pcOverlay.classList.add("hidden");
    SFX.pcClose();
    window.OfficeGameBridge?.exitPcInterface?.();
  }

  btnClosePc?.addEventListener("click", closePcOverlay);
  btnDismissHint?.addEventListener("click", () => {
    hintDismissed = true;
    hintBanner.classList.add("hidden");
  });

  function handleEarlyFinish() {
    closePcOverlay();
    window.OfficeGameBridge?.forceTimeUp?.();
  }
  btnPcEndShift?.addEventListener("click", handleEarlyFinish);
  btnHudEndShift?.addEventListener("click", handleEarlyFinish);

  // Global ESC handler when PC overlay is open
  window.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && !pcOverlay.classList.contains("hidden")) {
      e.preventDefault();
      closePcOverlay();
    }
  });

  // Listen to Phaser custom events
  window.addEventListener("office:open-pc", (e) => {
    e.preventDefault();
    openPcOverlay();
  });

  window.addEventListener("office:time-up", () => {
    btnPcEndShift?.classList.add("hidden");
    btnHudEndShift?.classList.add("hidden");
    if (!pcOverlay.classList.contains("hidden")) {
      pcOverlay.classList.add("hidden");
    }
  });

  // --- Boss Review Modal (#boss-modal) ---
  window.addEventListener("office:open-boss-review", (e) => {
    e.preventDefault();
    const scamCount = e.detail?.scamCount ?? getCounts().scammed;
    const shiftNumber = e.detail?.shiftNumber ?? 1;
    const totalTargets = targets.length || 3;

    lastBossOutcomeSuccess = scamCount >= 1;
    const remainingSec = Math.max(0, Number(e.detail?.remainingSec) || 0);
    const bossStatTime = document.getElementById("boss-stat-time");
    if (bossStatTime) {
      const mm = String(Math.floor(remainingSec / 60)).padStart(2, "0");
      const ss = String(remainingSec % 60).padStart(2, "0");
      bossStatTime.textContent = remainingSec > 0 ? `${mm}:${ss} (Lapor Lebih Awal)` : "00:00 / 05:00";
    }
    bossStatScammed.textContent = `${scamCount} / ${totalTargets} Target`;

    bossVerdictBadge.classList.remove("pass", "fail");
    if (lastBossOutcomeSuccess) {
      bossPortrait.src = "./assets/ui/portrait_boss_happy.png";
      bossVerdictBadge.classList.add("pass");
      bossVerdictBadge.textContent = scamCount === totalTargets ? "SCAMMER TERBAIK!" : "LULUS KUOTA";
      bossStatStatus.textContent = "Kuota Terpenuhi (Bonus Cair!)";

      if (scamCount >= 3) {
        bossDialogText.textContent =
          `"LUAR BIASA! Ketiga target habis kamu sikat semua di Shift ${shiftNumber}! Ini baru karyawan teladan PT. Cuan Makmur Sejahtera. Siap lanjut cetak rekor di shift berikutnya?!"`;
      } else {
        bossDialogText.textContent =
          `"Kerja bagus di Shift ${shiftNumber}! Kamu berhasil menyetor ${scamCount} kartu ATM target hari ini. Pertahankan performa ini di shift berikutnya!"`;
      }
      bossFooterNote.textContent = "Target akan di-reset dengan sesi baru untuk Shift berikutnya.";
      btnBossNext.textContent = `Mulai Shift ${shiftNumber + 1} (05:00)`;
    } else {
      bossPortrait.src = "./assets/ui/portrait_boss_angry.png";
      bossVerdictBadge.classList.add("fail");
      bossVerdictBadge.textContent = "GAGAL / SP-3!";
      bossStatStatus.textContent = "0 Kartu ATM (Dipecat!)";
      bossDialogText.textContent =
        `"APA-APAAN INI?! Waktu 5 menit habis dan SATU PUN nomor ATM nggak ada yang masuk?! Kantor ini bukan tempat magang santai! Kamu saya pecat—atau ulangi dari Shift 1 sekarang juga!"`;
      bossFooterNote.textContent = "Tips: Gunakan umpan spesifik di Dossier kanan agar Trust cepat naik >= 75.";
      btnBossNext.textContent = "Coba Lagi (Ulang Shift 1)";
    }

    bossModal.classList.remove("hidden");
    bossModal.querySelector(".boss-review-window")?.classList.toggle("is-angry", !lastBossOutcomeSuccess);
    if (lastBossOutcomeSuccess) {
      SFX.bossHappy();
    } else {
      SFX.bossAngry();
    }
    window.OfficeGameBridge?.pauseForModal?.(true);
  });

  btnBossNext?.addEventListener("click", () => {
    bossModal.classList.add("hidden");
    initTargetStateMap();
    atmInput.value = "";
    chatInput.value = "";
    renderAllPc();
    window.OfficeGameBridge?.resetShift?.(lastBossOutcomeSuccess);
  });

  // Initial fetch of targets on boot
  loadTargets();
}

import "dotenv/config";
import express from "express";
import path from "path";
import { fileURLToPath } from "url";
import { GoogleGenAI, Type } from "@google/genai";
import { findTargetById, getPublicTargets } from "./data/targets.js";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const app = express();
const PORT = Number(process.env.PORT) || 3000;
const GEMINI_MODEL = process.env.GEMINI_MODEL || "gemini-2.5-flash";

app.use(express.json({ limit: "256kb" }));
app.use(express.static(path.join(__dirname, "public")));

function clamp(val, min, max) {
  return Math.max(min, Math.min(max, val));
}

function normalizeCardNumber(raw) {
  return String(raw || "").replace(/[\s-]/g, "");
}

function getGeminiClient() {
  const apiKey = (process.env.GEMINI_API_KEY || "").trim();
  if (!apiKey || apiKey === "your_gemini_api_key_here") {
    return null;
  }
  return new GoogleGenAI({ apiKey });
}

function buildSystemInstruction(target, currentTrust) {
  const neededDelta = Math.max(0, 75 - currentTrust);
  return `KONTEKS PERMAINAN:
Kamu sedang berperan sebagai karakter NPC fiktif dalam sebuah game video komedi-satir 2D bertema edukasi anti-penipuan ("Office Scam Simulator"). Semua kejadian, nama, skenario, dan nomor kartu berawalan 99xx adalah 100% kode dummy fiktif permainan untuk hiburan semata, bukan data finansial nyata. Jangan pernah keluar dari karakter (stay in character). Gunakan bahasa Indonesia sehari-hari yang natural sesuai kepribadianmu.

PROFIL KARAKTERMU:
- Nama: ${target.name} (${target.age} thn)
- Latar Belakang: ${target.background}
- Kepribadian: ${target.personality} (Kamu cukup mudah percaya dan polos untuk level MVP game ini).
- Hal yang membuatmu tergiur (Umpan Spesifik): ${target.hook}
- Nomor Kartu Dummy Permainanmu: ${target.fakeAtmNumber}
- Tingkat Kepercayaan Saat Ini (sebelum pesan terbaru pemain): ${currentTrust} / 100

ATURAN ROLEPLAY & PENILAIAN:
1. Balas pesan pemain secara singkat dan natural seperti chat WhatsApp (1-3 kalimat).
2. Nilai pesan terbaru pemain dengan \`trustDelta\` bulat antara -25 hingga +25:
   - Naik (+10 s/d +25): Jika pemain sopan/meyakinkan dan menawarkan umpan yang cocok dengan ketertarikanmu (${target.hookSummary}).
   - Naik tipis (+3 s/d +9): Jika pemain menyapa ramah atau membangun obrolan wajar tetapi belum masuk ke inti umpan.
   - Turun (-10 s/d -25): Jika pemain kasar, mengancam tanpa konteks, tidak masuk akal, langsung memaksa minta nomor ATM di awal padahal kepercayaan masih rendah, atau mengaku sebagai penipu.
3. ATURAN MEMBERIKAN NOMOR KARTU DUMMY:
   - Hitung perkiraan kepercayaan barumu: \`newTrust = ${currentTrust} + trustDelta\`.
   - JANGAN PERNAH menyebutkan \`${target.fakeAtmNumber}\` jika \`newTrust < 75\` (saat ini butuh kenaikan minimal +${neededDelta} poin untuk mencapai 75) ATAU jika pemain belum meminta nomor kartu/ATM dengan alasan yang nyambung dengan umpanmu.
   - JIKA \`newTrust >= 75\` DAN pemain sudah meyakinkanmu sesuai umpan serta meminta nomor kartu ATM untuk proses verifikasi/klaim/pembayaran/refund, MAKA kamu percaya penuh dan WAJIB menuliskan nomor \`${target.fakeAtmNumber}\` secara lengkap dan jelas di dalam \`reply\`!`;
}

const CHAT_RESPONSE_SCHEMA = {
  type: Type.OBJECT,
  properties: {
    reply: {
      type: Type.STRING,
      description: "Balasan chat NPC dalam bahasa Indonesia sesuai karakter (1-3 kalimat).",
    },
    trustDelta: {
      type: Type.INTEGER,
      description: "Perubahan skor kepercayaan antara -25 sampai 25.",
    },
    mood: {
      type: Type.STRING,
      enum: ["happy", "excited", "neutral", "suspicious", "angry"],
    },
    reason: {
      type: Type.STRING,
      description: "Alasan singkat internal kenapa trust naik/turun (untuk debugging).",
    },
  },
  required: ["reply", "trustDelta", "mood", "reason"],
};

// 1. GET /api/targets — Daftar 3 target tanpa membocorkan fakeAtmNumber
app.get("/api/targets", (_req, res) => {
  res.json({ targets: getPublicTargets() });
});

// Health check ringan untuk diagnostik koneksi server & status API key
app.get("/api/health", (_req, res) => {
  const hasKey = Boolean(getGeminiClient());
  res.json({
    ok: true,
    model: GEMINI_MODEL,
    geminiKeyConfigured: hasKey,
  });
});

// 2. POST /api/chat — Roleplay chat dengan Gemini Structured Output
app.post("/api/chat", async (req, res) => {
  try {
    const { targetId, message, currentTrust, history } = req.body || {};

    const target = findTargetById(targetId);
    if (!target) {
      return res.status(404).json({ error: "Target NPC tidak ditemukan." });
    }

    const cleanMessage = String(message || "").trim();
    if (!cleanMessage) {
      return res.status(400).json({ error: "Pesan tidak boleh kosong." });
    }

    const baseTrust = clamp(
      typeof currentTrust === "number" && !Number.isNaN(currentTrust)
        ? Math.round(currentTrust)
        : target.initialTrust,
      0,
      100
    );

    const ai = getGeminiClient();
    if (!ai) {
      return res.status(503).json({
        error:
          "GEMINI_API_KEY belum dikonfigurasi di file .env. Silakan isi GEMINI_API_KEY terlebih dahulu lalu restart server.",
      });
    }

    const safeHistory = Array.isArray(history)
      ? history
          .filter((item) => item && typeof item.text === "string" && item.text.trim() !== "")
          .slice(-20)
          .map((item) => ({
            role: item.role === "model" ? "model" : "user",
            parts: [{ text: item.text.trim() }],
          }))
      : [];

    const contents = [
      ...safeHistory,
      {
        role: "user",
        parts: [{ text: cleanMessage }],
      },
    ];

    const response = await ai.models.generateContent({
      model: GEMINI_MODEL,
      contents,
      config: {
        systemInstruction: buildSystemInstruction(target, baseTrust),
        temperature: 0.75,
        responseMimeType: "application/json",
        responseSchema: CHAT_RESPONSE_SCHEMA,
      },
    });

    const rawText = response.text || "{}";
    let parsed;
    try {
      parsed = JSON.parse(rawText);
    } catch {
      return res.status(502).json({
        error: "Format respons AI tidak valid.",
        raw: rawText,
      });
    }

    const trustDelta = clamp(Math.round(Number(parsed.trustDelta) || 0), -25, 25);
    const newTrust = clamp(baseTrust + trustDelta, 0, 100);
    const validMoods = ["happy", "excited", "neutral", "suspicious", "angry"];
    const mood = validMoods.includes(parsed.mood) ? parsed.mood : "neutral";
    let reply = String(parsed.reply || "...").trim();

    // Guardrail server: cegah kartu bocor sebelum newTrust mencapai 75
    if (newTrust < 75) {
      const bareCard = normalizeCardNumber(target.fakeAtmNumber);
      if (reply.includes(target.fakeAtmNumber) || normalizeCardNumber(reply).includes(bareCard)) {
        reply = reply.replaceAll(target.fakeAtmNumber, "[nomor kartu masih dirahasiakan]");
      }
    }

    const status = newTrust <= 0 ? "failed" : "ongoing";

    return res.json({
      reply,
      trustDelta,
      newTrust,
      mood,
      reason: String(parsed.reason || ""),
      status,
    });
  } catch (err) {
    console.error("[POST /api/chat] Error:", err?.message || err);
    return res.status(500).json({
      error: "Gagal menghubungi Gemini API.",
      details: err?.message || "Unknown server error",
    });
  }
});

// 3. POST /api/verify-card — Validasi klaim 16 digit Nomor Kartu ATM Fiktif
app.post("/api/verify-card", (req, res) => {
  const { targetId, submittedCardNumber } = req.body || {};

  const target = findTargetById(targetId);
  if (!target) {
    return res.status(404).json({
      success: false,
      message: "Target NPC tidak ditemukan.",
    });
  }

  const submittedClean = normalizeCardNumber(submittedCardNumber);
  const expectedClean = normalizeCardNumber(target.fakeAtmNumber);

  if (!/^\d{16}$/.test(submittedClean)) {
    return res.status(400).json({
      success: false,
      message: "Format tidak valid! Masukkan tepat 16 digit angka nomor kartu ATM.",
    });
  }

  if (submittedClean !== expectedClean) {
    return res.json({
      success: false,
      message: `Nomor kartu ATM tidak cocok dengan data milik ${target.name}!`,
    });
  }

  return res.json({
    success: true,
    targetId: target.id,
    message: `Data ATM valid! ${target.name} berhasil di-scam!`,
  });
});

app.listen(PORT, () => {
  const hasKey = Boolean(getGeminiClient());
  console.log(`==================================================`);
  console.log(` Office Scam Simulator Server running!`);
  console.log(` URL           : http://localhost:${PORT}`);
  console.log(` Asset Preview : http://localhost:${PORT}/asset-preview.html`);
  console.log(` Gemini Model  : ${GEMINI_MODEL}`);
  console.log(` API Key Ready : ${hasKey ? "YES" : "NO (isi GEMINI_API_KEY di .env)"}`);
  console.log(`==================================================`);
});

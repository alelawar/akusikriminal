/**
 * sfx.js — Engine efek suara chiptune retro 8-bit berbasis WebAudio API.
 * Tidak butuh file audio sama sekali: semua bunyi disintesis langsung di browser.
 * Status mute disimpan di localStorage ("oss_muted").
 */

let ctx = null;
let master = null;
let muted = localStorage.getItem("oss_muted") === "1";

function ensureCtx() {
  if (!ctx) {
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return null;
    ctx = new AC();
    master = ctx.createGain();
    master.gain.value = 0.16;
    master.connect(ctx.destination);
  }
  if (ctx.state === "suspended") ctx.resume();
  return ctx;
}

function tone({ freq, to = null, dur = 0.1, type = "square", vol = 0.8, delay = 0 }) {
  if (muted) return;
  const c = ensureCtx();
  if (!c) return;
  const t0 = c.currentTime + delay;
  const osc = c.createOscillator();
  const gain = c.createGain();
  osc.type = type;
  osc.frequency.setValueAtTime(freq, t0);
  if (to) osc.frequency.exponentialRampToValueAtTime(Math.max(20, to), t0 + dur);
  gain.gain.setValueAtTime(0.0001, t0);
  gain.gain.exponentialRampToValueAtTime(vol, t0 + 0.008);
  gain.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
  osc.connect(gain).connect(master);
  osc.start(t0);
  osc.stop(t0 + dur + 0.03);
}

function noise({ dur = 0.05, vol = 0.25, delay = 0, highpass = 1200 }) {
  if (muted) return;
  const c = ensureCtx();
  if (!c) return;
  const t0 = c.currentTime + delay;
  const len = Math.max(1, Math.floor(c.sampleRate * dur));
  const buffer = c.createBuffer(1, len, c.sampleRate);
  const data = buffer.getChannelData(0);
  for (let i = 0; i < len; i++) data[i] = (Math.random() * 2 - 1) * (1 - i / len);
  const src = c.createBufferSource();
  src.buffer = buffer;
  const filter = c.createBiquadFilter();
  filter.type = "highpass";
  filter.frequency.value = highpass;
  const gain = c.createGain();
  gain.gain.value = vol;
  src.connect(filter).connect(gain).connect(master);
  src.start(t0);
}

function melody(notes, stepSec = 0.09, type = "square", vol = 0.7) {
  notes.forEach((freq, i) => {
    if (freq) tone({ freq, dur: stepSec * 0.95, type, vol, delay: i * stepSec });
  });
}

// Note frequencies (Hz)
const N = {
  C4: 261.6, E4: 329.6, G4: 392.0, A4: 440.0, B4: 493.9,
  C5: 523.3, D5: 587.3, E5: 659.3, F5: 698.5, G5: 784.0, A5: 880.0, C6: 1046.5,
  Eb4: 311.1, Gb4: 370.0, Bb3: 233.1, F3: 174.6,
};

let stepToggle = false;

export const SFX = {
  unlock() {
    ensureCtx();
  },
  isMuted() {
    return muted;
  },
  toggleMute() {
    muted = !muted;
    localStorage.setItem("oss_muted", muted ? "1" : "0");
    if (!muted) this.uiClick();
    return muted;
  },

  // --- Dunia Phaser ---
  step() {
    stepToggle = !stepToggle;
    noise({ dur: 0.035, vol: 0.12, highpass: stepToggle ? 1800 : 1400 });
  },
  interact() {
    tone({ freq: N.A5, dur: 0.05, vol: 0.5 });
    tone({ freq: N.E5, dur: 0.07, vol: 0.5, delay: 0.05 });
  },
  denied() {
    tone({ freq: 180, to: 120, dur: 0.16, type: "sawtooth", vol: 0.45 });
  },
  shiftStart() {
    melody([N.C5, N.E5, N.G5, N.C6], 0.08);
  },
  tick() {
    tone({ freq: 1320, dur: 0.035, type: "square", vol: 0.35 });
  },
  warning() {
    melody([N.A5, 0, N.A5, 0, N.A5], 0.07, "square", 0.55);
  },
  timeUp() {
    tone({ freq: 880, to: 440, dur: 0.22, type: "sawtooth", vol: 0.55 });
    tone({ freq: 880, to: 440, dur: 0.22, type: "sawtooth", vol: 0.55, delay: 0.26 });
    tone({ freq: 660, to: 220, dur: 0.45, type: "sawtooth", vol: 0.55, delay: 0.52 });
  },

  // --- UI Komputer & Chat ---
  uiClick() {
    tone({ freq: 1200, dur: 0.025, vol: 0.3 });
  },
  pcOpen() {
    melody([N.C5, N.G5, N.E5, N.C6], 0.06, "triangle", 0.8);
  },
  pcClose() {
    melody([N.C6, N.G5, N.C5], 0.05, "triangle", 0.7);
  },
  send() {
    tone({ freq: 700, to: 1400, dur: 0.08, type: "square", vol: 0.35 });
  },
  receive() {
    tone({ freq: N.E5, dur: 0.06, type: "triangle", vol: 0.8 });
    tone({ freq: N.A5, dur: 0.09, type: "triangle", vol: 0.8, delay: 0.07 });
  },
  trustUp() {
    melody([N.E5, N.G5, N.C6], 0.05, "square", 0.4);
  },
  trustDown() {
    melody([N.E4, N.Eb4, N.C4], 0.07, "square", 0.4);
  },
  thresholdReached() {
    melody([N.G5, N.A5, N.B4 * 2, N.C6, 0, N.C6], 0.07, "square", 0.55);
  },
  blocked() {
    tone({ freq: 300, to: 60, dur: 0.6, type: "sawtooth", vol: 0.6 });
    noise({ dur: 0.25, vol: 0.2, highpass: 400, delay: 0.05 });
  },
  claimSuccess() {
    melody([N.C5, N.E5, N.G5, N.C6, N.G5, N.C6], 0.07, "square", 0.6);
    noise({ dur: 0.08, vol: 0.18, highpass: 5000, delay: 0.35 }); // "ka-ching"
    tone({ freq: 2093, dur: 0.18, type: "triangle", vol: 0.5, delay: 0.38 });
  },
  claimError() {
    tone({ freq: 220, dur: 0.1, type: "square", vol: 0.45 });
    tone({ freq: 165, dur: 0.18, type: "square", vol: 0.45, delay: 0.11 });
  },

  // --- Evaluasi Bos ---
  bossHappy() {
    melody([N.C5, N.C5, N.G5, N.G5, N.A5, N.A5, N.G5, 0, N.C6], 0.1, "square", 0.55);
  },
  bossAngry() {
    melody([N.Bb3, N.F3, N.Bb3, N.F3], 0.14, "sawtooth", 0.6);
    noise({ dur: 0.4, vol: 0.18, highpass: 300, delay: 0.1 });
  },
};

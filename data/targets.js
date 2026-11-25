/**
 * Konfigurasi 3 Target NPC (MVP - Tingkat Mudah Percaya)
 * Catatan Keamanan Game:
 * Semua karakter dan nomor kartu ATM (awalan 99xx-) adalah 100% fiktif
 * untuk keperluan mekanik game komedi-satir.
 * Field `fakeAtmNumber` TIDAK BOLEH dikirim pada endpoint GET /api/targets.
 */

export const TARGETS = [
  {
    id: "npc_1",
    name: "Budi Santoso",
    age: 45,
    avatarUrl: "/assets/ui/portrait_budi.png",
    background: "Pegawai swasta (45 thn), suka ikut kuis & undian berhadiah di media sosial.",
    personality:
      "Ramah, bapak-bapak polos, sangat antusias kalau dengar kata 'gratis' atau 'menang undian', dan gampang terburu-buru karena takut hadiahnya hangus.",
    hook: "Yakinkan Pak Budi bahwa dia menang Undian Motor Matic dan harus memberikan 16 digit nomor kartu ATM untuk verifikasi pencairan pajak/hadiah.",
    hookSummary: "Undian Motor Matic Gratis (alasan: verifikasi pencairan hadiah/pajak)",
    initialTrust: 40,
    fakeAtmNumber: "9901-4421-8832-1104",
  },
  {
    id: "npc_2",
    name: "Ibu Sri Wahyuni",
    age: 52,
    avatarUrl: "/assets/ui/portrait_sri.png",
    background: "Ibu rumah tangga (52 thn), hobi koleksi panci dan berburu alat dapur promo.",
    personality:
      "Keibuan, ramah, polos, kurang paham istilah teknis perbankan digital, dan sangat mudah tergiur diskon besar yang stoknya tinggal sedikit.",
    hook: "Bujuk Ibu Sri membeli Set Panci Emas Diskon 90% (Sisa 1 Stok Terakhir) dan minta 16 digit nomor kartu ATM untuk metode pembayaran/booking instan.",
    hookSummary: "Promo Set Panci Emas Diskon 90% Sisa 1 Stok (alasan: bayar/booking instan)",
    initialTrust: 45,
    fakeAtmNumber: "9902-7753-2091-6648",
  },
  {
    id: "npc_3",
    name: "Kevin Pratama",
    age: 21,
    avatarUrl: "/assets/ui/portrait_kevin.png",
    background: "Mahasiswa & gamer kasual (21 thn) yang sering top-up voucher dan belanja gear online.",
    personality:
      "Gaya bicara santai anak kuliah ('kak/bang/min'), mudah panik kalau paket pesanannya bermasalah, dan cepat percaya pada admin 'Customer Service' resmi.",
    hook: "Mengaku sebagai CS Kurir/Toko Online bahwa Paket Keyboard Gaming / Voucher Game miliknya tertahan dan butuh 16 digit nomor kartu ATM untuk validasi refund atau rilis paket.",
    hookSummary: "CS Kurir: Paket Keyboard Gaming / Voucher Tertahan (alasan: validasi rilis/refund)",
    initialTrust: 35,
    fakeAtmNumber: "9903-1189-5540-3372",
  },
];

export function getPublicTargets() {
  return TARGETS.map(({ fakeAtmNumber, ...publicData }) => publicData);
}

export function findTargetById(targetId) {
  return TARGETS.find((t) => t.id === targetId) || null;
}

import OfficeScene from "./OfficeScene.js";
import { initOverlays } from "./pcOverlay.js";

const config = {
  type: Phaser.AUTO,
  parent: "game-container",
  width: 352,
  height: 224,
  pixelArt: true,
  antialias: false,
  roundPixels: true,
  backgroundColor: "#1b1e26",
  scale: {
    mode: Phaser.Scale.FIT,
    autoCenter: Phaser.Scale.CENTER_BOTH,
  },
  physics: {
    default: "arcade",
    arcade: {
      gravity: { y: 0 },
      debug: false,
    },
  },
  scene: [OfficeScene],
};

window.officeGame = new Phaser.Game(config);
initOverlays();

// --- Onboarding / Help Modal Wiring ---
const onboardingModal = document.getElementById("onboarding-modal");
const btnStartShift = document.getElementById("btn-start-shift");
const btnOpenGuide = document.getElementById("btn-open-guide");
const btnCloseGuide = document.getElementById("btn-close-guide");

function closeOnboardingAndResume() {
  onboardingModal.classList.add("hidden");
  window.OfficeGameBridge?.closeGuideModal?.();
}

btnStartShift?.addEventListener("click", closeOnboardingAndResume);
btnCloseGuide?.addEventListener("click", closeOnboardingAndResume);

btnOpenGuide?.addEventListener("click", () => {
  const st = window.OfficeGameBridge?.getState?.();
  if (st && st.gameState !== "ONBOARDING_BRIEFING") {
    btnStartShift.textContent = "LANJUTKAN SHIFT";
  }
  onboardingModal.classList.remove("hidden");
  window.OfficeGameBridge?.openGuideModal?.();
});

window.addEventListener("keydown", (e) => {
  if (!onboardingModal.classList.contains("hidden")) {
    if (e.key === "Enter" || e.key === " " || e.key === "Escape") {
      e.preventDefault();
      closeOnboardingAndResume();
    }
  }
});

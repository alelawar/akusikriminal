import OfficeScene from "./OfficeScene.js";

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

// --- Onboarding / Help Modal Wiring ---
const onboardingModal = document.getElementById("onboarding-modal");
const btnStartShift = document.getElementById("btn-start-shift");
const btnOpenGuide = document.getElementById("btn-open-guide");
const btnCloseGuide = document.getElementById("btn-close-guide");

function startOrResumeFromModal() {
  onboardingModal.classList.add("hidden");
  window.OfficeGameBridge?.startShift();
}

btnStartShift?.addEventListener("click", startOrResumeFromModal);
btnCloseGuide?.addEventListener("click", startOrResumeFromModal);

btnOpenGuide?.addEventListener("click", () => {
  onboardingModal.classList.remove("hidden");
  window.OfficeGameBridge?.pauseForModal(true);
});

window.addEventListener("keydown", (e) => {
  if (!onboardingModal.classList.contains("hidden")) {
    if (e.key === "Enter" || e.key === " " || e.key === "Escape") {
      e.preventDefault();
      startOrResumeFromModal();
    }
  }
});

/**
 * OfficeScene.js — Dunia 2D Top-Down Pixel Art (22x14 tile @ 16x16 px)
 * Terintegrasi penuh dengan Onboarding Modal, PC Overlay Chat AI, & Boss Evaluation Modal.
 */

export default class OfficeScene extends Phaser.Scene {
  constructor() {
    super({ key: "OfficeScene" });
  }

  preload() {
    // 1. Tileset
    this.load.image("office_tileset", "/assets/tilesets/office_tileset.png");

    // 2. Character Spritesheets (16x32 px per frame, 4x4 grid)
    const charOpts = { frameWidth: 16, frameHeight: 32 };
    this.load.spritesheet("char_player", "/assets/sprites/char_player.png", charOpts);
    this.load.spritesheet("char_boss", "/assets/sprites/char_boss.png", charOpts);
    this.load.spritesheet("char_coworker_f", "/assets/sprites/char_coworker_f.png", charOpts);
    this.load.spritesheet("char_coworker_m", "/assets/sprites/char_coworker_m.png", charOpts);

    // 3. Office Props
    this.load.image("desk_player_active", "/assets/props/office/desk_player_active.png");
    this.load.image("desk_player_locked", "/assets/props/office/desk_player_locked.png");
    this.load.image("desk_cubicle_cluster", "/assets/props/office/desk_cubicle_cluster.png");
    this.load.spritesheet("chair_office", "/assets/props/office/chair_office.png", {
      frameWidth: 16,
      frameHeight: 32,
    });
    this.load.image("wall_whiteboard", "/assets/props/office/wall_whiteboard.png");
    this.load.image("wall_clock", "/assets/props/office/wall_clock.png");
    this.load.image("wall_corkboard", "/assets/props/office/wall_corkboard.png");
    this.load.image("prop_printer", "/assets/props/office/prop_printer.png");
    this.load.image("prop_plant", "/assets/props/office/prop_plant.png");
    this.load.image("prop_bookshelf", "/assets/props/office/prop_bookshelf.png");
    this.load.image("prop_filing_cabinet", "/assets/props/office/prop_filing_cabinet.png");
    this.load.image("prop_water_cooler", "/assets/props/office/prop_water_cooler.png");
    this.load.image("prop_trash_bin", "/assets/props/office/prop_trash_bin.png");
    this.load.image("prop_shredder", "/assets/props/office/prop_shredder.png");

    // 4. Boss Room Props
    this.load.image("boss_desk", "/assets/props/boss/boss_desk.png");
    this.load.image("boss_chair", "/assets/props/boss/boss_chair.png");
    this.load.image("boss_rug", "/assets/props/boss/boss_rug.png");
    this.load.image("boss_safe", "/assets/props/boss/boss_safe.png");
    this.load.image("boss_wall_frame", "/assets/props/boss/boss_wall_frame.png");

    // 5. Floating UI Icons
    this.load.image("icon_interact_e", "/assets/ui/icon_interact_e.png");
    this.load.image("icon_alert_boss", "/assets/ui/icon_alert_boss.png");
    this.load.image("icon_arrow_right", "/assets/ui/icon_arrow_right.png");
  }

  create() {
    const onboardingAlreadyClosed = document
      .getElementById("onboarding-modal")
      ?.classList.contains("hidden");

    this.gameState = onboardingAlreadyClosed ? "EXPLORE_OFFICE" : "ONBOARDING_BRIEFING";
    this.shiftNumber = 1;
    this.shiftDurationSec = 300; // 05:00
    this.remainingSec = this.shiftDurationSec;
    this.timerAccum = 0;
    this.scamCount = 0;
    this.hasOpenedPcThisShift = false;
    this.isOverlayOpen = !onboardingAlreadyClosed;
    this.isGuidePaused = false;
    this.activeZone = null;

    this.buildTilemap();
    this.createWallDecorAndFloor();
    this.createAnimations();

    this.colliders = this.physics.add.staticGroup();
    this.buildWallColliders();
    this.ySortedEntities = [];
    this.buildPropsAndNpcs();
    this.createPlayer();
    this.createFloatingCues();
    this.setupInputs();

    this.physics.add.collider(this.player, this.colliders);
    this.cameras.main.setBounds(0, 0, 352, 224);
    this.cameras.main.roundPixels = true;

    this.setOverlayOpen(this.isOverlayOpen);
    this.syncHud();

    // Register bridge for HTML UI & pcOverlay.js
    window.OfficeGameBridge = {
      startShift: () => this.startShift(),
      openGuideModal: () => {
        this.isGuidePaused = true;
        this.setOverlayOpen(true);
        this.syncHud();
      },
      closeGuideModal: () => {
        this.isGuidePaused = false;
        if (this.gameState === "ONBOARDING_BRIEFING") {
          this.gameState = "EXPLORE_OFFICE";
        }
        const pcOpen = !document.getElementById("pc-overlay")?.classList.contains("hidden");
        const bossOpen = !document.getElementById("boss-modal")?.classList.contains("hidden");
        this.setOverlayOpen(pcOpen || bossOpen);
        this.syncHud();
      },
      enterPcInterface: () => {
        if (this.gameState === "EXPLORE_OFFICE") {
          this.gameState = "PC_INTERFACE";
        }
        this.setOverlayOpen(true);
        this.syncHud();
      },
      exitPcInterface: () => {
        if (this.gameState === "PC_INTERFACE") {
          this.gameState = "EXPLORE_OFFICE";
        }
        this.setOverlayOpen(false);
        this.syncHud();
      },
      pauseForModal: (paused) => this.setOverlayOpen(paused),
      setScamCount: (count) => {
        this.scamCount = count;
        this.syncHud();
      },
      playSuccessFeedback: (msg) => {
        if (msg) this.showToast(msg, 2800);
      },
      forceTimeUp: () => this.triggerTimeUp(),
      resetShift: (advanceShift = false) => this.resetShift(advanceShift),
      getState: () => ({
        gameState: this.gameState,
        shiftNumber: this.shiftNumber,
        remainingSec: this.remainingSec,
        scamCount: this.scamCount,
      }),
    };
  }

  getTileAt(col, row) {
    if (row === 0) {
      if (col === 0) return 30;
      if (col === 21) return 31;
      if (col === 14) return 34;
      return 25;
    }
    if (row === 13) {
      if (col === 0) return 32;
      if (col === 21) return 33;
      if (col === 14) return 35;
      if (col === 5) return 38;
      if (col === 6) return 42;
      if (col === 7) return 43;
      if (col === 8) return 39;
      return 26;
    }
    if (col === 0) return 27;
    if (col === 21) return 28;
    if (col === 14) {
      if (row === 7) return 36;
      if (row === 8) return 40;
      if (row === 9) return 41;
      if (row === 10) return 37;
      return 29;
    }
    if (row === 1) {
      if (col < 14) return col === 1 ? 9 : 8;
      return col === 15 ? 11 : 10;
    }
    if (row === 2) {
      if (col < 14) {
        if (col === 1) return 18;
        if (col === 8 || col === 12) return 17;
        return 16;
      }
      return col === 15 ? 20 : 19;
    }
    if (col < 14) {
      if (row === 3) return 2;
      return (col + row) % 2 === 0 ? 0 : 1;
    }
    if (row === 3) return 5;
    return (col + row) % 2 === 0 ? 3 : 4;
  }

  buildTilemap() {
    const mapData = [];
    for (let r = 0; r < 14; r++) {
      const rowArr = [];
      for (let c = 0; c < 22; c++) {
        rowArr.push(this.getTileAt(c, r));
      }
      mapData.push(rowArr);
    }

    const map = this.make.tilemap({ data: mapData, tileWidth: 16, tileHeight: 16 });
    const tileset = map.addTilesetImage("office_tileset", "office_tileset", 16, 16, 0, 0);
    const layer = map.createLayer(0, tileset, 0, 0);
    layer.setDepth(0);
  }

  createWallDecorAndFloor() {
    this.add.image(36, 14, "wall_whiteboard").setOrigin(0, 0).setDepth(2);
    this.add.image(96, 14, "wall_clock").setOrigin(0, 0).setDepth(2);
    this.add.image(120, 18, "wall_corkboard").setOrigin(0, 0).setDepth(2);
    this.add.image(264, 18, "boss_wall_frame").setOrigin(0, 0).setDepth(2);
    this.add.image(256, 112, "boss_rug").setOrigin(0, 0).setDepth(1);
  }

  createAnimations() {
    const dirs = ["down", "left", "right", "up"];
    dirs.forEach((dir, rowIdx) => {
      const start = rowIdx * 4;
      this.anims.create({
        key: `player-walk-${dir}`,
        frames: this.anims.generateFrameNumbers("char_player", { start, end: start + 3 }),
        frameRate: 8,
        repeat: -1,
      });
      this.anims.create({
        key: `player-idle-${dir}`,
        frames: [{ key: "char_player", frame: start }],
        frameRate: 1,
      });
    });
  }

  addWallRect(x0, y0, x1, y1) {
    const w = x1 - x0;
    const h = y1 - y0;
    const zone = this.add.zone(x0 + w / 2, y0 + h / 2, w, h);
    this.physics.add.existing(zone, true);
    this.colliders.add(zone);
  }

  buildWallColliders() {
    this.addWallRect(0, 0, 352, 48);
    this.addWallRect(0, 0, 16, 224);
    this.addWallRect(336, 0, 352, 224);
    this.addWallRect(0, 208, 96, 224);
    this.addWallRect(128, 208, 352, 224);
    this.addWallRect(96, 222, 128, 228);
    this.addWallRect(224, 0, 240, 128);
    this.addWallRect(224, 160, 240, 224);
  }

  addSortedProp(key, x, y, sortOff, hitW, hitH, frame = undefined) {
    const sprite = this.add.sprite(x, y, key, frame).setOrigin(0.5, 1);
    const sortY = y - sortOff;
    sprite.setDepth(sortY);
    this.ySortedEntities.push({ sprite, sortOff });

    if (hitW > 0 && hitH > 0) {
      const colZone = this.add.zone(x, sortY - hitH / 2, hitW, hitH);
      this.physics.add.existing(colZone, true);
      this.colliders.add(colZone);
    }
    return sprite;
  }

  buildPropsAndNpcs() {
    this.addSortedProp("prop_plant", 25, 66, 2, 12, 16);
    this.addSortedProp("prop_printer", 96, 74, 2, 26, 24);
    this.addSortedProp("prop_bookshelf", 192, 63, 2, 46, 15);

    this.addSortedProp("desk_cubicle_cluster", 80, 144, 3, 60, 52);
    this.addSortedProp("chair_office", 41, 106, 3, 12, 12, 1);
    this.addSortedProp("chair_office", 41, 138, 3, 12, 12, 1);
    this.addSortedProp("chair_office", 119, 106, 3, 12, 12, 0);
    this.addSortedProp("chair_office", 119, 138, 3, 12, 12, 0);

    this.addSortedProp("char_coworker_f", 135, 107, 2, 12, 8, 4);
    this.addSortedProp("char_coworker_m", 68, 174, 2, 12, 8, 8);

    this.playerDeskSprite = this.addSortedProp("desk_player_active", 176, 110, 2, 30, 20);
    this.addSortedProp("chair_office", 176, 121, 3, 12, 11, 2);

    this.addSortedProp("prop_filing_cabinet", 29, 204, 2, 20, 18);
    this.addSortedProp("prop_shredder", 50, 204, 2, 12, 14);
    this.addSortedProp("prop_trash_bin", 80, 202, 2, 12, 11);
    this.addSortedProp("prop_water_cooler", 212, 204, 2, 12, 16);

    this.addSortedProp("boss_safe", 322, 77, 2, 20, 27);
    this.addSortedProp("boss_chair", 288, 83, 3, 18, 14);
    this.addSortedProp("char_boss", 288, 88, 2, 12, 8, 0);
    this.addSortedProp("boss_desk", 288, 109, 2, 62, 21);
    this.addSortedProp("prop_plant", 324, 204, 2, 12, 12);
  }

  createPlayer() {
    this.playerDir = "down";
    this.player = this.physics.add.sprite(160, 142, "char_player", 0).setOrigin(0.5, 1);
    this.player.setCollideWorldBounds(true);
    this.player.body.setSize(11, 5);
    this.player.body.setOffset(2.5, 25);
    this.player.setDepth(this.player.y - 2);
  }

  createFloatingCues() {
    this.interactPrompt = this.add.image(176, 68, "icon_interact_e").setDepth(1000).setVisible(false);
    this.bossAlertIcon = this.add.image(288, 50, "icon_alert_boss").setDepth(1000).setVisible(false);
    this.bossArrowIcon = this.add.image(212, 136, "icon_arrow_right").setDepth(1000).setVisible(false);
    this.initialDeskCue = this.add
      .image(176, 72, "icon_interact_e")
      .setDepth(999)
      .setAlpha(0.95)
      .setVisible(true);
  }

  setupInputs() {
    // Disable Phaser global preventDefault capture so HTML <input> boxes receive Space/WASD/E freely!
    this.input.keyboard.disableGlobalCapture();
    this.cursors = this.input.keyboard.createCursorKeys();
    this.wasd = this.input.keyboard.addKeys(
      {
        up: Phaser.Input.Keyboard.KeyCodes.W,
        down: Phaser.Input.Keyboard.KeyCodes.S,
        left: Phaser.Input.Keyboard.KeyCodes.A,
        right: Phaser.Input.Keyboard.KeyCodes.D,
        interact: Phaser.Input.Keyboard.KeyCodes.E,
      },
      false
    );
    this.spaceKey = this.input.keyboard.addKey(Phaser.Input.Keyboard.KeyCodes.SPACE, false);
  }

  setOverlayOpen(isOpen) {
    this.isOverlayOpen = isOpen;
    if (this.player?.body) {
      this.player.body.setVelocity(0, 0);
      this.player.anims.play(`player-idle-${this.playerDir}`, true);
    }
    if (this.input?.keyboard) {
      this.input.keyboard.resetKeys();
      this.input.keyboard.enabled = !isOpen;
    }
    if (this.game?.input?.keyboard) {
      this.game.input.keyboard.enabled = !isOpen;
    }
  }

  startShift() {
    this.isGuidePaused = false;
    if (this.gameState === "ONBOARDING_BRIEFING") {
      this.gameState = "EXPLORE_OFFICE";
    }
    const pcOpen = !document.getElementById("pc-overlay")?.classList.contains("hidden");
    const bossOpen = !document.getElementById("boss-modal")?.classList.contains("hidden");
    this.setOverlayOpen(pcOpen || bossOpen);
    this.syncHud();
  }

  resetShift(advanceShift = false) {
    this.shiftNumber = advanceShift ? this.shiftNumber + 1 : 1;
    this.remainingSec = this.shiftDurationSec;
    this.timerAccum = 0;
    this.scamCount = 0;
    this.hasOpenedPcThisShift = false;
    this.isGuidePaused = false;
    this.gameState = "EXPLORE_OFFICE";
    this.playerDeskSprite.setTexture("desk_player_active");
    this.bossAlertIcon.setVisible(false);
    this.bossArrowIcon.setVisible(false);
    this.initialDeskCue.setVisible(true);
    this.playerDir = "down";
    this.player.setPosition(160, 142);
    this.setOverlayOpen(false);
    this.syncHud();
    this.showToast(`Shift ${this.shiftNumber} dimulai! Pergi ke mejamu & akses PC.`);
  }

  triggerTimeUp() {
    if (this.gameState === "TIME_UP_LOCKED" || this.gameState === "BOSS_REVIEW") return;
    this.remainingSec = 0;
    this.gameState = "TIME_UP_LOCKED";
    this.playerDeskSprite.setTexture("desk_player_locked");
    this.initialDeskCue.setVisible(false);
    this.bossAlertIcon.setVisible(true);
    this.bossArrowIcon.setVisible(true);

    window.dispatchEvent(new CustomEvent("office:time-up"));
    this.setOverlayOpen(false);
    this.showToast("Waktu kerja habis! PC dikunci — segera temui Bos di ruang kanan.", 4200);
    this.syncHud();
  }

  showToast(message, durationMs = 3200) {
    const toast = document.getElementById("game-toast");
    if (!toast) return;
    toast.textContent = message;
    toast.classList.add("visible");
    clearTimeout(this._toastTimer);
    this._toastTimer = setTimeout(() => {
      toast.classList.remove("visible");
    }, durationMs);
  }

  syncHud() {
    const timerBox = document.getElementById("hud-timer-box");
    const timerStatus = document.getElementById("hud-timer-status");
    const timerVal = document.getElementById("hud-timer-value");
    const quotaVal = document.getElementById("hud-quota-value");
    const objBanner = document.getElementById("hud-objective");
    const pcMiniTimer = document.getElementById("pc-mini-timer");
    const pcMiniQuota = document.getElementById("pc-mini-quota");

    if (!timerBox) return;

    const mins = String(Math.floor(this.remainingSec / 60)).padStart(2, "0");
    const secs = String(this.remainingSec % 60).padStart(2, "0");
    const formattedClock = `${mins}:${secs}`;
    timerVal.textContent = formattedClock;

    const isPaused = this.gameState === "ONBOARDING_BRIEFING" || this.isGuidePaused;
    const isUrgent = !isPaused && this.remainingSec > 0 && this.remainingSec <= 60;
    timerBox.classList.toggle("is-paused", isPaused);
    timerBox.classList.toggle("is-urgent", isUrgent);

    if (isPaused) {
      timerStatus.textContent = `SHIFT ${this.shiftNumber} • PAUSED`;
    } else if (this.remainingSec <= 0) {
      timerStatus.textContent = `SHIFT ${this.shiftNumber} • SELESAI`;
    } else {
      timerStatus.textContent = `SHIFT ${this.shiftNumber} • AKTIF`;
    }

    quotaVal.textContent = `Target Berhasil: ${this.scamCount} / 1`;
    quotaVal.style.color = this.scamCount >= 1 ? "#8ce99a" : "#ffd479";

    if (pcMiniTimer) {
      pcMiniTimer.textContent = `Sisa Waktu: ${formattedClock}`;
      pcMiniTimer.classList.toggle("urgent", isUrgent);
    }
    if (pcMiniQuota) {
      pcMiniQuota.textContent = `Kuota: ${this.scamCount}/1`;
    }

    objBanner.classList.toggle("is-alert", this.gameState === "TIME_UP_LOCKED");
    if (this.gameState === "TIME_UP_LOCKED" || this.gameState === "BOSS_REVIEW") {
      objBanner.textContent = "WAKTU HABIS! Jalan ke Ruangan Bos (kanan) & tekan [E]";
    } else if (this.scamCount >= 1) {
      objBanner.textContent = "Kuota terpenuhi! Lanjut scam target lain atau klik 'Akhiri Shift'";
    } else if (this.hasOpenedPcThisShift) {
      objBanner.textContent = "Objektif: Dapatkan min. 1 Nomor ATM target lewat PC";
    } else {
      objBanner.textContent = "Objektif: Pergi ke mejamu (WASD) & tekan [E] untuk akses PC";
    }
  }

  handleInteraction() {
    if (this.activeZone === "PLAYER_DESK") {
      if (this.gameState === "TIME_UP_LOCKED") {
        this.showToast("PC terkunci! Waktu habis, segera temui Bos di ruang kanan.");
        return;
      }
      this.hasOpenedPcThisShift = true;
      this.initialDeskCue.setVisible(false);
      this.syncHud();
      window.dispatchEvent(new CustomEvent("office:open-pc", { cancelable: true }));
    } else if (this.activeZone === "BOSS_DESK") {
      if (this.gameState !== "TIME_UP_LOCKED") {
        this.showToast(
          this.scamCount >= 1
            ? "Bos: 'Klik tombol Akhiri Shift di kanan atas dulu kalau mau setor laporan sekarang!'"
            : "Bos: 'Kerja dulu di PC-mu! Laporan baru saya terima setelah waktu shift habis.'"
        );
        return;
      }
      this.gameState = "BOSS_REVIEW";
      this.bossAlertIcon.setVisible(false);
      this.bossArrowIcon.setVisible(false);
      if (this.scamCount === 0) {
        this.cameras.main.shake(450, 0.012);
      }
      window.dispatchEvent(
        new CustomEvent("office:open-boss-review", {
          cancelable: true,
          detail: {
            scamCount: this.scamCount,
            shiftNumber: this.shiftNumber,
          },
        })
      );
    }
  }

  update(_time, delta) {
    const dt = delta / 1000;

    // 1. Shift Countdown Timer (runs in EXPLORE_OFFICE & PC_INTERFACE unless paused by Guide)
    if (
      !this.isGuidePaused &&
      (this.gameState === "EXPLORE_OFFICE" || this.gameState === "PC_INTERFACE") &&
      this.remainingSec > 0
    ) {
      this.timerAccum += dt;
      if (this.timerAccum >= 1) {
        this.timerAccum -= 1;
        this.remainingSec = Math.max(0, this.remainingSec - 1);
        this.syncHud();
        if (this.remainingSec === 0) {
          this.triggerTimeUp();
        }
      }
    }

    // 2. Animate floating cues
    const bob = Math.round(Math.sin(_time * 0.006) * 2);
    if (this.initialDeskCue.visible) {
      this.initialDeskCue.y = 70 + bob;
    }
    if (this.bossAlertIcon.visible) {
      this.bossAlertIcon.y = 50 + bob;
      this.bossArrowIcon.setVisible(Math.floor(_time / 350) % 2 === 0);
    }

    if (this.isOverlayOpen) return;

    // 3. 4-Directional Player Movement
    const speed = 68;
    let vx = 0;
    let vy = 0;

    if (this.cursors.left.isDown || this.wasd.left.isDown) vx -= 1;
    if (this.cursors.right.isDown || this.wasd.right.isDown) vx += 1;
    if (this.cursors.up.isDown || this.wasd.up.isDown) vy -= 1;
    if (this.cursors.down.isDown || this.wasd.down.isDown) vy += 1;

    if (vx !== 0 || vy !== 0) {
      const len = Math.hypot(vx, vy);
      this.player.body.setVelocity((vx / len) * speed, (vy / len) * speed);

      if (Math.abs(vx) > Math.abs(vy)) {
        this.playerDir = vx < 0 ? "left" : "right";
      } else {
        this.playerDir = vy < 0 ? "up" : "down";
      }
      this.player.anims.play(`player-walk-${this.playerDir}`, true);
    } else {
      this.player.body.setVelocity(0, 0);
      this.player.anims.play(`player-idle-${this.playerDir}`, true);
    }

    // 4. Dynamic Y-Sorting for Player
    this.player.setDepth(Math.round(this.player.y - 2));

    // 5. Interaction Zone Detection
    const footY = this.player.y - 2;
    const distDesk = Phaser.Math.Distance.Between(this.player.x, footY, 176, 114);
    const distBoss = Phaser.Math.Distance.Between(this.player.x, footY, 288, 116);

    if (distDesk < 34) {
      this.activeZone = "PLAYER_DESK";
      this.interactPrompt.setPosition(176, 68 + bob).setVisible(this.gameState !== "TIME_UP_LOCKED");
    } else if (distBoss < 38) {
      this.activeZone = "BOSS_DESK";
      this.interactPrompt.setPosition(288, 68 + bob).setVisible(true);
    } else {
      this.activeZone = null;
      this.interactPrompt.setVisible(false);
    }

    // 6. Interact Key [E] or [Space]
    if (
      Phaser.Input.Keyboard.JustDown(this.wasd.interact) ||
      Phaser.Input.Keyboard.JustDown(this.spaceKey)
    ) {
      if (this.activeZone) {
        this.handleInteraction();
      }
    }
  }
}

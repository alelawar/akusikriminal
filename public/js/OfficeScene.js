/**
 * OfficeScene.js — Dunia 2D Top-Down Pixel Art (22x14 tile @ 16x16 px)
 * Terintegrasi penuh dengan Onboarding Modal, PC Overlay Chat AI, & Boss Evaluation Modal.
 */

import { SFX } from "./sfx.js";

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
    this.shiftDurationSec = 120; // 05:00
    this.remainingSec = this.shiftDurationSec;
    this.timerAccum = 0;
    this.scamCount = 0;
    this.hasOpenedPcThisShift = false;
    this.isOverlayOpen = !onboardingAlreadyClosed;
    this.isGuidePaused = false;
    this.activeZone = null;
    this.stepTimer = 0;
    this.pendingCelebrations = 0;
    this.remainingAtEnd = 0;
    this.sintaLineIdx = 0;
    this.rakaLineIdx = 0;
    this.isDialogVisible = false;
    this.dialogOpenedZone = null;

    this.buildTilemap();
    this.createWallDecorAndFloor();
    this.createAnimations();

    this.colliders = this.physics.add.staticGroup();
    this.buildWallColliders();
    this.ySortedEntities = [];
    this.buildPropsAndNpcs();
    this.createDeskGlow();
    this.createAmbientPropEffects();
    this.createPlayer();
    this.setupNpcColliders();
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
        this.hideToast();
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
        this.flushCelebrations();
      },
      pauseForModal: (paused) => this.setOverlayOpen(paused),
      setScamCount: (count) => {
        this.scamCount = count;
        this.syncHud();
      },
      playSuccessFeedback: (msg) => {
        if (msg) {
          this.showToast(msg, 3200, {
            speaker: "Pak Bos Wijaya",
            avatar: "boss",
            variant: "success",
          });
        }
        this.pendingCelebrations += 1;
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
    const sheets = [
      { prefix: "player", tex: "char_player", fps: 8 },
      { prefix: "sinta", tex: "char_coworker_f", fps: 6.5 },
      { prefix: "raka", tex: "char_coworker_m", fps: 6.5 },
      { prefix: "boss", tex: "char_boss", fps: 6 },
    ];
    const dirs = ["down", "left", "right", "up"];

    for (const { prefix, tex, fps } of sheets) {
      dirs.forEach((dir, rowIdx) => {
        const start = rowIdx * 4;
        this.anims.create({
          key: `${prefix}-walk-${dir}`,
          frames: this.anims.generateFrameNumbers(tex, { start, end: start + 3 }),
          frameRate: fps,
          repeat: -1,
        });
        this.anims.create({
          key: `${prefix}-idle-${dir}`,
          frames: [{ key: tex, frame: start }],
          frameRate: 1,
        });
      });
    }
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

    this.playerDeskSprite = this.addSortedProp("desk_player_active", 176, 110, 2, 30, 20);
    this.addSortedProp("chair_office", 176, 121, 3, 12, 11, 2);

    this.addSortedProp("prop_filing_cabinet", 29, 204, 2, 20, 18);
    this.addSortedProp("prop_shredder", 50, 204, 2, 12, 14);
    this.addSortedProp("prop_trash_bin", 80, 202, 2, 12, 11);
    this.addSortedProp("prop_water_cooler", 212, 204, 2, 12, 16);

    this.addSortedProp("boss_safe", 322, 77, 2, 20, 27);
    this.addSortedProp("boss_chair", 288, 83, 3, 18, 14);
    this.addSortedProp("boss_desk", 288, 109, 2, 62, 21);
    this.addSortedProp("prop_plant", 324, 204, 2, 12, 12);

    this.createLivingNpcs();
  }

  createLivingNpcs() {
    this.npcAgents = [];

    const makeAgent = ({ id, prefix, tex, x, y, dir, speed, waypoints }) => {
      const sprite = this.physics.add.sprite(x, y, tex, 0).setOrigin(0.5, 1);
      sprite.body.setImmovable(true);
      sprite.body.moves = false;
      sprite.body.setSize(11, 6);
      sprite.body.setOffset(2.5, 24);
      sprite.setDepth(Math.round(y - 2));
      sprite.anims.play(`${prefix}-idle-${dir}`, true);

      // Balon aktivitas pixel mungil di atas kepala NPC
      const bubble = this.add
        .text(x, y - 33, "", {
          fontFamily: "Segoe UI Emoji, Tahoma, sans-serif",
          fontSize: "8px",
          backgroundColor: "rgba(24, 31, 66, 0.88)",
          padding: { x: 2, y: 1 },
        })
        .setOrigin(0.5, 1)
        .setDepth(1500)
        .setResolution(4)
        .setVisible(false);

      const agent = {
        id,
        prefix,
        sprite,
        bubble,
        dir,
        speed,
        waypoints,
        wpIndex: 0,
        waitTimer: waypoints[0]?.wait || 3,
        workBobTimer: 0,
        emoteHideTimer: 0,
        activeEmote: waypoints[0]?.emote || null,
        pausedForPlayer: false,
      };

      if (agent.activeEmote) {
        this.triggerNpcEmote(agent, agent.activeEmote, 2.2);
      }

      this.npcAgents.push(agent);
      return agent;
    };

    // 1. Sinta (Senior Scammer) — kerja di kubikel, cek fotokopi, cek grafik & map rak
    this.sintaNpc = makeAgent({
      id: "NPC_SINTA",
      prefix: "sinta",
      tex: "char_coworker_f",
      x: 135,
      y: 107,
      dir: "left",
      speed: 30,
      waypoints: [
        { x: 135, y: 107, face: "left", wait: 6.0, emote: "💻", workBob: true },
        { x: 135, y: 82, face: "up", wait: 0.1 },
        { x: 96, y: 82, face: "up", wait: 3.6, emote: "📄", workBob: true },
        { x: 140, y: 72, face: "up", wait: 3.2, emote: "📈" },
        { x: 190, y: 72, face: "up", wait: 3.0, emote: "📁", workBob: true },
        { x: 135, y: 82, face: "down", wait: 0.1 },
      ],
    });

    // 2. Raka (IT / Dev) — keliling cek server kubikel, minum dispenser, hancurkan dokumen di shredder
    this.rakaNpc = makeAgent({
      id: "NPC_RAKA",
      prefix: "raka",
      tex: "char_coworker_m",
      x: 88,
      y: 170,
      dir: "down",
      speed: 32,
      waypoints: [
        { x: 88, y: 170, face: "down", wait: 3.8, emote: "🎧", workBob: true },
        { x: 135, y: 168, face: "up", wait: 0.1 },
        { x: 135, y: 139, face: "left", wait: 5.2, emote: "💻", workBob: true },
        { x: 135, y: 174, face: "right", wait: 0.1 },
        { x: 204, y: 180, face: "right", wait: 4.0, emote: "☕" },
        { x: 50, y: 180, face: "down", wait: 3.6, emote: "✂️", workBob: true },
      ],
    });

    // 3. Pak Bos Wijaya — duduk/berdiri di meja eksekutif, sesekali cek brankas uang & piagam dinding
    this.bossNpc = makeAgent({
      id: "BOSS_DESK",
      prefix: "boss",
      tex: "char_boss",
      x: 288,
      y: 88,
      dir: "down",
      speed: 24,
      waypoints: [
        { x: 288, y: 88, face: "down", wait: 6.5, emote: "📊" },
        { x: 288, y: 88, face: "left", wait: 2.2 },
        { x: 306, y: 85, face: "right", wait: 0.1 },
        { x: 306, y: 76, face: "right", wait: 3.4, emote: "💰", workBob: true },
        { x: 306, y: 85, face: "left", wait: 0.1 },
        { x: 288, y: 88, face: "down", wait: 5.0 },
        { x: 270, y: 85, face: "left", wait: 0.1 },
        { x: 270, y: 74, face: "up", wait: 3.0, emote: "🏆" },
        { x: 270, y: 85, face: "right", wait: 0.1 },
      ],
    });
  }

  setupNpcColliders() {
    for (const agent of this.npcAgents) {
      this.physics.add.collider(this.player, agent.sprite);
    }
  }

  triggerNpcEmote(agent, symbol, durationSec = 2.2) {
    agent.bubble.setText(symbol);
    agent.bubble.setVisible(true);
    agent.emoteHideTimer = durationSec;
  }

  createAmbientPropEffects() {
    // Lampu indikator printer & kubikel berkedip halus agar ruangan tampak aktif
    this.printerLed = this.add.rectangle(102, 59, 2, 2, 0x58ff9a).setDepth(75);
    this.tweens.add({
      targets: this.printerLed,
      alpha: { from: 0.2, to: 1.0 },
      duration: 600,
      yoyo: true,
      repeat: -1,
    });

    // Gelembung air kecil naik berkala di galon dispenser
    this.coolerBubble = this.add.rectangle(211, 184, 2, 2, 0xffffff).setDepth(205).setAlpha(0.75);
    this.tweens.add({
      targets: this.coolerBubble,
      y: { from: 185, to: 177 },
      alpha: { from: 0.85, to: 0 },
      duration: 1300,
      repeat: -1,
      repeatDelay: 1800,
    });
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
    this.enterKey = this.input.keyboard.addKey(Phaser.Input.Keyboard.KeyCodes.ENTER, false);

    // Klik pada kotak dialog RPG menutup dialog
    const toastEl = document.getElementById("game-toast");
    if (toastEl && !toastEl._boundClick) {
      toastEl._boundClick = true;
      toastEl.addEventListener("click", () => {
        if (this.isDialogVisible) {
          SFX.uiClick();
          this.hideToast();
        }
      });
    }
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
    this.deskScreenGlow?.setFillStyle(0xaef0fa);
    this.remainingAtEnd = 0;
    this.pendingCelebrations = 0;
    this.bossAlertIcon.setVisible(false);
    this.bossArrowIcon.setVisible(false);
    this.initialDeskCue.setVisible(true);
    this.playerDir = "down";
    this.player.setPosition(160, 142);
    if (this.bossNpc) {
      this.bossNpc.wpIndex = 0;
      this.bossNpc.waitTimer = 5.0;
      this.bossNpc.dir = "down";
      this.bossNpc.sprite.body.reset(288, 88);
    }
    this.setOverlayOpen(false);
    this.syncHud();
    this.showToast(`Shift ${this.shiftNumber} dimulai! Cepat jalan ke mejamu dan buka komputer.`, 3600, {
      speaker: "Pak Bos Wijaya",
      avatar: "boss",
    });
  }

  triggerTimeUp() {
    if (this.gameState === "TIME_UP_LOCKED" || this.gameState === "BOSS_REVIEW") return;
    this.remainingAtEnd = this.remainingSec;
    this.remainingSec = 0;
    this.gameState = "TIME_UP_LOCKED";
    this.playerDeskSprite.setTexture("desk_player_locked");
    this.deskScreenGlow?.setFillStyle(0xff6b6b);
    this.cameras.main.flash(350, 196, 62, 62);
    SFX.timeUp();
    this.initialDeskCue.setVisible(false);
    this.bossAlertIcon.setVisible(true);
    this.bossArrowIcon.setVisible(true);
    if (this.bossNpc) {
      this.bossNpc.sprite.body.reset(288, 88);
      this.bossNpc.dir = "down";
      this.bossNpc.sprite.anims.play("boss-idle-down", true);
      this.bossNpc.bubble.setVisible(false);
    }

    window.dispatchEvent(new CustomEvent("office:time-up"));
    this.setOverlayOpen(false);
    this.showToast(
      "Waktu kerja habis! PC sudah saya kunci — segera menghadap ke ruangan saya di kanan!",
      4800,
      { speaker: "Pak Bos Wijaya", avatar: "boss", variant: "alert" }
    );
    this.syncHud();
  }

  createDeskGlow() {
    // Layar monitor meja pemain berdenyut lembut (biru = bisa diakses, merah = terkunci)
    const deskDepth = this.playerDeskSprite.depth;
    this.deskScreenGlow = this.add
      .rectangle(175, 84.5, 12, 7, 0xaef0fa)
      .setDepth(deskDepth + 0.5)
      .setAlpha(0.05);
    this.tweens.add({
      targets: this.deskScreenGlow,
      alpha: { from: 0.05, to: 0.45 },
      duration: 750,
      yoyo: true,
      repeat: -1,
      ease: "Sine.easeInOut",
    });
  }

  spawnFloatingText(x, y, text, color = "#8ce99a") {
    const label = this.add
      .text(x, y, text, {
        fontFamily: "Consolas, monospace",
        fontSize: "9px",
        fontStyle: "bold",
        color,
        stroke: "#28242c",
        strokeThickness: 3,
      })
      .setOrigin(0.5, 1)
      .setDepth(2000)
      .setResolution(4);
    this.tweens.add({
      targets: label,
      y: y - 18,
      alpha: { from: 1, to: 0 },
      duration: 1400,
      ease: "Cubic.easeOut",
      onComplete: () => label.destroy(),
    });
  }

  flushCelebrations() {
    if (this.pendingCelebrations <= 0) return;
    const count = this.pendingCelebrations;
    this.pendingCelebrations = 0;
    this.cameras.main.flash(250, 140, 233, 154);
    for (let i = 0; i < count; i++) {
      this.time.delayedCall(i * 350, () => {
        this.spawnFloatingText(this.player.x, this.player.y - 30, "+1 SCAM! 💳");
      });
    }
  }

  showToast(message, durationMs = 4500, opts = {}) {
    const toast = document.getElementById("game-toast");
    const speakerEl = document.getElementById("game-toast-speaker");
    const textEl = document.getElementById("game-toast-text");
    const avatarEl = document.getElementById("game-toast-avatar");
    if (!toast || !textEl) return;

    const avatarKey = opts.avatar || "boss"; // "boss" | "sinta" | "raka" | "player"
    const speakerName =
      opts.speaker ||
      (avatarKey === "sinta"
        ? "Sinta"
        : avatarKey === "raka"
        ? "Raka"
        : avatarKey === "player"
        ? "Karyawan Baru"
        : "Pak Bos Wijaya");

    speakerEl.textContent = speakerName;
    speakerEl.className = `toast-speaker color-${avatarKey}`;
    avatarEl.className = `toast-avatar-sprite speaker-${avatarKey}`;
    textEl.textContent = message;

    toast.classList.remove("variant-alert", "variant-success");
    if (opts.variant === "alert") toast.classList.add("variant-alert");
    if (opts.variant === "success") toast.classList.add("variant-success");

    toast.classList.add("visible");
    this.isDialogVisible = true;
    this.dialogOpenedZone = opts.zone || null;

    clearTimeout(this._toastTimer);
    if (durationMs > 0) {
      this._toastTimer = setTimeout(() => {
        this.hideToast();
      }, durationMs);
    }
  }

  hideToast() {
    const toast = document.getElementById("game-toast");
    if (toast) toast.classList.remove("visible");
    this.isDialogVisible = false;
    this.dialogOpenedZone = null;
    clearTimeout(this._toastTimer);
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
        SFX.denied();
        this.showToast(
          "Komputermu sudah terkunci otomatis! Cepat jalan ke ruangan saya di sebelah kanan!",
          4200,
          { speaker: "Pak Bos Wijaya", avatar: "boss", variant: "alert", zone: "PLAYER_DESK" }
        );
        return;
      }
      SFX.interact();
      this.hasOpenedPcThisShift = true;
      this.initialDeskCue.setVisible(false);
      this.syncHud();
      window.dispatchEvent(new CustomEvent("office:open-pc", { cancelable: true }));
    } else if (this.activeZone === "BOSS_DESK") {
      if (this.gameState !== "TIME_UP_LOCKED") {
        SFX.interact();
        this.showToast(
          this.scamCount >= 1
            ? "Klik tombol 'Akhiri Shift' di kanan atas dulu kalau kamu mau setor laporan lebih cepat!"
            : "Kerja dulu di PC-mu! Laporan baru saya terima setelah waktu shift habis.",
          5000,
          { speaker: "Pak Bos Wijaya", avatar: "boss", zone: "BOSS_DESK" }
        );
        return;
      }
      SFX.interact();
      this.hideToast();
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
            remainingSec: this.remainingAtEnd,
          },
        })
      );
    } else if (this.activeZone === "NPC_SINTA") {
      SFX.interact();
      const lines = [
        "Psst, anak baru! Baca kotak Misi Umpan warna kuning di kanan PC biar Trust target cepat tembus 75!",
        "Pak Budi paling lemah sama kata 'undian motor gratis', kalau Bu Sri langsung luluh dengar 'panci diskon 90%'!",
        "Kalau nomor ATM 99xx sudah keluar di chat, tinggal klik angkanya biar langsung ter-copy ke kolom Klaim!",
      ];
      const msg = lines[this.sintaLineIdx % lines.length];
      this.sintaLineIdx += 1;
      this.showToast(msg, 5500, { speaker: "Sinta", avatar: "sinta", zone: "NPC_SINTA" });
    } else if (this.activeZone === "NPC_RAKA") {
      SFX.interact();
      const lines = [
        "Server ScamOS 98 hari ini udah gue pasangin auto-fallback AI, jadi sikat aja chat-nya!",
        "Tips buat Kevin: ngaku jadi CS Ekspedisi soal paket keyboard gaming-nya yang ketahan, dijamin panik!",
        "Awas jangan kasar atau maksa minta ATM pas Trust masih rendah, nanti nomor kita langsung diblokir!",
      ];
      const msg = lines[this.rakaLineIdx % lines.length];
      this.rakaLineIdx += 1;
      this.showToast(msg, 5500, { speaker: "Raka", avatar: "raka", zone: "NPC_RAKA" });
    }
  }

  updateLivingNpcs(dt, timeMs) {
    if (!this.npcAgents) return;

    for (const agent of this.npcAgents) {
      const spr = agent.sprite;

      // Countdown balon emote
      if (agent.emoteHideTimer > 0) {
        agent.emoteHideTimer -= dt;
        if (agent.emoteHideTimer <= 0) {
          agent.bubble.setVisible(false);
        }
      }

      // Saat waktu habis, Pak Bos tetap siaga menunggu laporan di belakang mejanya
      if (
        agent.id === "BOSS_DESK" &&
        (this.gameState === "TIME_UP_LOCKED" || this.gameState === "BOSS_REVIEW")
      ) {
        spr.body.reset(288, 88);
        // Sesekali menoleh tidak sabar menunggu pemain
        const impatientDir = Math.floor(timeMs / 1400) % 4 === 0 ? "left" : "down";
        spr.anims.play(`boss-idle-${impatientDir}`, true);
        spr.setDepth(Math.round(spr.y - 2));
        agent.bubble.setVisible(false);
        continue;
      }

      // Jika pemain berdiri dekat Sinta / Raka, mereka berhenti sopan & menoleh ke arah pemain
      const isCoworker = agent.id === "NPC_SINTA" || agent.id === "NPC_RAKA";
      const distToPlayer = Phaser.Math.Distance.Between(spr.x, spr.y, this.player.x, this.player.y);
      const talkingToThisNpc = this.isDialogVisible && this.dialogOpenedZone === agent.id;

      if (isCoworker && (distToPlayer < 25 || talkingToThisNpc)) {
        const dxP = this.player.x - spr.x;
        const dyP = this.player.y - spr.y;
        if (Math.abs(dxP) > Math.abs(dyP)) {
          agent.dir = dxP < 0 ? "left" : "right";
        } else {
          agent.dir = dyP < 0 ? "up" : "down";
        }
        spr.anims.play(`${agent.prefix}-idle-${agent.dir}`, true);
        agent.bubble.setVisible(false);
        continue;
      }

      const wp = agent.waypoints[agent.wpIndex];
      const dx = wp.x - spr.x;
      const dy = wp.y - spr.y;
      const dist = Math.hypot(dx, dy);

      if (dist > 1.2) {
        // Sedang berjalan menuju waypoint berikutnya
        const step = Math.min(dist, agent.speed * dt);
        const nx = spr.x + (dx / dist) * step;
        const ny = spr.y + (dy / dist) * step;

        // Jangan menabrak badan pemain di tengah jalan
        const nextDistPlayer = Phaser.Math.Distance.Between(nx, ny, this.player.x, this.player.y);
        if (nextDistPlayer < 15) {
          spr.anims.play(`${agent.prefix}-idle-${agent.dir}`, true);
          continue;
        }

        spr.body.reset(nx, ny);
        spr.setDepth(Math.round(spr.y - 2));

        if (Math.abs(dx) > Math.abs(dy)) {
          agent.dir = dx < 0 ? "left" : "right";
        } else {
          agent.dir = dy < 0 ? "up" : "down";
        }
        spr.anims.play(`${agent.prefix}-walk-${agent.dir}`, true);
      } else {
        // Sudah sampai di titik aktivitas
        if (agent.waitTimer === null) {
          spr.body.reset(wp.x, wp.y);
          agent.dir = wp.face || agent.dir;
          agent.waitTimer = wp.wait ?? 2.5;
          agent.workBobTimer = 0;
          if (wp.emote) {
            this.triggerNpcEmote(agent, wp.emote, Math.min(2.6, agent.waitTimer));
          }
        }

        agent.waitTimer -= dt;

        // Animasi mikro mengetik / sibuk bekerja (1px bob halus tanpa merusak pixel)
        if (wp.workBob && agent.waitTimer > 0.2) {
          agent.workBobTimer += dt;
          const microBob = Math.floor(agent.workBobTimer * 4.5) % 2 === 0 ? 0 : -1;
          spr.y = wp.y + microBob;
        } else {
          spr.y = wp.y;
        }
        spr.setDepth(Math.round(wp.y - 2));
        spr.anims.play(`${agent.prefix}-idle-${agent.dir}`, true);

        if (agent.waitTimer <= 0) {
          spr.y = wp.y;
          agent.wpIndex = (agent.wpIndex + 1) % agent.waypoints.length;
          agent.waitTimer = null;
        }
      }

      const bubbleBob = Math.round(Math.sin(timeMs * 0.007) * 1);
      agent.bubble.setPosition(Math.round(spr.x), Math.round(spr.y - 33 + bubbleBob));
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
        if (this.remainingSec === 60) {
          SFX.warning();
          this.showToast(
            "Sisa waktu tinggal 1 menit lagi! Segera klaim 16 digit nomor ATM target di PC!",
            3400,
            { speaker: "Pak Bos Wijaya", avatar: "boss", variant: "alert" }
          );
        } else if (this.remainingSec > 0 && this.remainingSec <= 10) {
          SFX.tick();
        }
        if (this.remainingSec === 0) {
          this.triggerTimeUp();
        }
      }
    }

    // 2. Animate floating cues & living office NPCs
    const bob = Math.round(Math.sin(_time * 0.006) * 2);
    if (!this.isGuidePaused && this.gameState !== "ONBOARDING_BRIEFING") {
      this.updateLivingNpcs(dt, _time);
    }
    if (this.initialDeskCue.visible) {
      this.initialDeskCue.y = 70 + bob;
    }
    if (this.bossAlertIcon.visible) {
      const bx = this.bossNpc ? Math.round(this.bossNpc.sprite.x) : 288;
      this.bossAlertIcon.setPosition(bx, 50 + bob);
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

      // Footstep SFX (hanya saat benar-benar bergerak, tidak saat mentok tembok)
      const actualSpeed = Math.hypot(this.player.body.velocity.x, this.player.body.velocity.y);
      this.stepTimer += dt;
      if (this.stepTimer >= 0.28 && actualSpeed > 10) {
        this.stepTimer = 0;
        SFX.step();
      }
    } else {
      this.stepTimer = 0.2;
      this.player.body.setVelocity(0, 0);
      this.player.anims.play(`player-idle-${this.playerDir}`, true);
    }

    // 4. Dynamic Y-Sorting for Player
    this.player.setDepth(Math.round(this.player.y - 2));

    // 5. Interaction Zone Detection (Meja PC, Meja Bos, & Rekan Kerja NPC Dinamis)
    const footY = this.player.y - 2;
    const sintaX = this.sintaNpc ? this.sintaNpc.sprite.x : 135;
    const sintaY = this.sintaNpc ? this.sintaNpc.sprite.y : 107;
    const rakaX = this.rakaNpc ? this.rakaNpc.sprite.x : 88;
    const rakaY = this.rakaNpc ? this.rakaNpc.sprite.y : 170;

    const distDesk = Phaser.Math.Distance.Between(this.player.x, footY, 176, 114);
    const distBoss = Phaser.Math.Distance.Between(this.player.x, footY, 288, 116);
    const distSinta = Phaser.Math.Distance.Between(this.player.x, footY, sintaX, sintaY - 2);
    const distRaka = Phaser.Math.Distance.Between(this.player.x, footY, rakaX, rakaY - 2);

    if (distDesk < 32) {
      this.activeZone = "PLAYER_DESK";
      this.interactPrompt.setPosition(176, 68 + bob).setVisible(this.gameState !== "TIME_UP_LOCKED");
    } else if (distBoss < 38) {
      this.activeZone = "BOSS_DESK";
      this.interactPrompt.setPosition(288, 68 + bob).setVisible(true);
    } else if (distSinta < 25) {
      this.activeZone = "NPC_SINTA";
      this.interactPrompt.setPosition(Math.round(sintaX), Math.round(sintaY - 36 + bob)).setVisible(true);
    } else if (distRaka < 25) {
      this.activeZone = "NPC_RAKA";
      this.interactPrompt.setPosition(Math.round(rakaX), Math.round(rakaY - 36 + bob)).setVisible(true);
    } else {
      this.activeZone = null;
      this.interactPrompt.setVisible(false);
    }

    // 6. Interact / Dismiss Key [E], [Space], atau [Enter]
    const interactPressed =
      Phaser.Input.Keyboard.JustDown(this.wasd.interact) ||
      Phaser.Input.Keyboard.JustDown(this.spaceKey);
    const enterPressed = Phaser.Input.Keyboard.JustDown(this.enterKey);

    if (enterPressed && this.isDialogVisible) {
      SFX.uiClick();
      this.hideToast();
      return;
    }

    if (interactPressed) {
      // Jika dialog sedang terbuka dari zona yang sama (atau tidak ada zona), tekan E menutup dialog
      if (this.isDialogVisible && (!this.activeZone || this.dialogOpenedZone === this.activeZone)) {
        SFX.uiClick();
        this.hideToast();
      } else if (this.activeZone) {
        this.handleInteraction();
      }
    }
  }
}

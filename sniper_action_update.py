import re, subprocess, tempfile, os

s = open("index.html", encoding="utf-8").read()

# 1. Убираем чрезмерную яркость: делаем мягкую, глубокую кинематографическую картинку (exposure 0.92)
s = s.replace("renderer.toneMappingExposure = 1.28;", "renderer.toneMappingExposure = 0.92;")
s = s.replace("renderer.toneMappingExposure = 1.15;", "renderer.toneMappingExposure = 0.92;")
s = s.replace("const ambientLight = new THREE.HemisphereLight(0xbae6fd, 0x334155, 0.85);",
              "const ambientLight = new THREE.HemisphereLight(0x7dd3fc, 0x1e293b, 0.55);")
s = s.replace("scene.background.setHex(0x38bdf8);", "scene.background.setHex(0x1e3a5f);")
s = s.replace("scene.background.setHex(0xf59e0b);", "scene.background.setHex(0x9a3412);")

# 2. Полностью убираем стройку и у игрока, и у всех ботов (Zero Build)
s = s.replace('id="fortQuickBuild" style="', 'id="fortQuickBuild" style="display:none !important;')
s = s.replace("window.mkWall = function()", "window.mkWall = function(){}; window._oldMkWall = function()")
s = s.replace("window.mkFloor = function()", "window.mkFloor = function(){}; window._oldMkFloor = function()")
s = s.replace("window.mkBox = function()", "window.mkBox = function(){}; window._oldMkBox = function()")
s = s.replace("window.mkFloorUp = function()", "window.mkFloorUp = function(){}; window._oldMkFloorUp = function()")
s = s.replace("botBuildWall(en);", "/* no build */")

# 3. Добавляем кнопку Снайпера, кнопку Рывка (Нитро) и счётчик Серии убийств (Killstreak)
action_ui = """
<div id="killstreakBanner" style="display:none;position:fixed;top:135px;left:50%;transform:translateX(-50%);z-index:950;background:linear-gradient(90deg,rgba(153,27,27,0.95),rgba(220,38,38,0.95));border:2px solid #facc15;color:#fff;padding:8px 24px;border-radius:14px;font-weight:900;font-size:16px;letter-spacing:1px;box-shadow:0 0 25px rgba(239,68,68,0.8);pointer-events:none;"></div>
<button id="dashNitroBtn" onclick="window.triggerDash&&window.triggerDash()" style="position:fixed;bottom:112px;right:22px;z-index:260;padding:10px 14px;border-radius:50px;background:rgba(15,23,42,0.92);color:#facc15;font-weight:900;font-size:12px;border:2px solid #facc15;box-shadow:0 0 14px rgba(250,204,21,0.4);cursor:pointer;">⚡ РЫВОК [SHIFT]</button>
"""
if "killstreakBanner" not in s:
    s = s.replace("<body>", "<body>\n" + action_ui, 1)

# 4. Логика настоящего Снайпера со старта (лазерный луч, оптика x4 на ПКМ / V, ваншот 110 урона), Серий убийств, Рывка и Аирдропов с неба!
sniper_action_js = """
<script>
(function(){
  let killStreak = 0;
  let dashCd = 0;
  let laserLine = null;
  let airdropObj = null;

  // Выдаём снайперскую винтовку сразу на старте матча
  window._myWeapon = 'СНАЙПЕРСКАЯ ВИНТОВКА (110 УРОНА)';
  window.BULLET_DMG = 55;

  // Правая кнопка мыши (ПКМ) включает и выключает снайперский прицел!
  window.addEventListener('contextmenu', e => {
    if (window.gameMode === 'br' || window.gameMode === 'story') {
      e.preventDefault();
      if (typeof window.toggleSniper === 'function') window.toggleSniper();
    }
  });

  // Реактивный рывок [Shift] для уклонения от выстрелов
  window.triggerDash = function() {
    if (dashCd > 0 || typeof state === 'undefined' || typeof myId === 'undefined' || !state.players[myId]) return;
    const p = state.players[myId];
    p.x -= Math.sin(p.rotY) * 18;
    p.z -= Math.cos(p.rotY) * 18;
    dashCd = 90; // 3 секунды перезарядка
    if (window.showToast) window.showToast('⚡ РЕАКТИВНЫЙ РЫВОК!');
  };
  window.addEventListener('keydown', e => {
    if (e.code === 'ShiftLeft' || e.code === 'ShiftRight') window.triggerDash();
  });

  function showStreak(txt) {
    const el = document.getElementById('killstreakBanner');
    if (!el) return;
    el.textContent = txt;
    el.style.display = 'block';
    clearTimeout(window._ksTimer);
    window._ksTimer = setTimeout(() => { el.style.display = 'none'; }, 2600);
  }

  // Аирдроп с неба (секретный груз с супероружием и +100 щита)
  function spawnSkyAirdrop() {
    if (typeof scene === 'undefined' || window.gameMode !== 'br') return;
    if (airdropObj && airdropObj.mesh) scene.remove(airdropObj.mesh);
    const ax = (Math.random() - 0.5) * 500;
    const az = (Math.random() - 0.5) * 500;
    const g = new THREE.Group();
    const crate = new THREE.Mesh(new THREE.BoxGeometry(4.5, 4.5, 4.5), new THREE.MeshStandardMaterial({ color: 0x0284c7, metalness: 0.7 }));
    crate.position.y = 2.25; g.add(crate);
    const chute = new THREE.Mesh(new THREE.SphereGeometry(6, 14, 10, 0, Math.PI * 2, 0, Math.PI / 2), new THREE.MeshStandardMaterial({ color: 0xfacc15 }));
    chute.position.y = 11; g.add(chute);
    const beam = new THREE.Mesh(new THREE.CylinderGeometry(0.4, 1.4, 80, 10, 1, true), new THREE.MeshBasicMaterial({ color: 0x38bdf8, transparent: true, opacity: 0.3, side: THREE.DoubleSide }));
    beam.position.y = 40; g.add(beam);
    g.position.set(ax, 140, az);
    scene.add(g);
    airdropObj = { x: ax, y: 140, z: az, mesh: g, chute };
    if (window.showToast) window.showToast('🪂 СБРОШЕН СЕКРЕТНЫЙ АИРДРОП (ИЩИ ГОЛУБОЙ ЛУЧ)!');
  }
  setInterval(spawnSkyAirdrop, 35000);

  // Тик лазера снайпера, серий убийств и падения аирдропа
  let prevEnemies = 0;
  setInterval(() => {
    if (dashCd > 0) dashCd--;
    if (typeof state === 'undefined' || typeof myId === 'undefined' || !state.players[myId]) return;
    const me = state.players[myId];

    // 1. Красный лазерный луч снайпера при прицеливании
    if (typeof scene !== 'undefined') {
      if (window._sniper && (!window._skyAlt || window._skyAlt <= 0)) {
        const ang = me.rotY + (window._snipYaw || 0);
        const start = new THREE.Vector3(me.x, (window._myTankY || 0) + 3.2, me.z);
        const end = new THREE.Vector3(me.x - Math.sin(ang) * 280, (window._myTankY || 0) + 2.5, me.z - Math.cos(ang) * 280);
        if (!laserLine) {
          const geo = new THREE.BufferGeometry().setFromPoints([start, end]);
          laserLine = new THREE.Line(geo, new THREE.LineBasicMaterial({ color: 0xff0033 }));
          scene.add(laserLine);
        } else {
          laserLine.visible = true;
          laserLine.geometry.setFromPoints([start, end]);
        }
      } else if (laserLine) {
        laserLine.visible = false;
      }
    }

    // 2. Серии убийств + награда за каждый фраг (восстановление щита и ускорение)
    if (state.enemies) {
      if (prevEnemies > 0 && state.enemies.length < prevEnemies) {
        killStreak++;
        window._myShield = Math.min(100, (window._myShield || 0) + 35);
        me.hp = Math.min(me.maxHp || 100, me.hp + 25);
        const titles = {
          2: '🔥 ДВОЙНОЕ УБИЙСТВО! (+35 ЩИТА)',
          3: '⚡ ТРОЙНОЕ УБИЙСТВО! (+35 ЩИТА)',
          4: '💀 УЛЬТРА-УБИЙСТВО! (+35 ЩИТА)',
          5: '👑 НЕУДЕРЖИМЫЙ СНАЙПЕР!'
        };
        if (titles[killStreak]) showStreak(titles[killStreak]);
      }
      prevEnemies = state.enemies.length;
    }

    // 3. Падение и подбор Аирдропа
    if (airdropObj && airdropObj.mesh) {
      if (airdropObj.y > 0) {
        airdropObj.y = Math.max(0, airdropObj.y - 0.8);
        airdropObj.mesh.position.y = airdropObj.y;
        if (airdropObj.y === 0 && airdropObj.chute) airdropObj.chute.visible = false;
      } else if (Math.hypot(me.x - airdropObj.x, me.z - airdropObj.z) < 7.5) {
        scene.remove(airdropObj.mesh);
        airdropObj = null;
        window._myShield = 100;
        me.hp = me.maxHp || 100;
        window.BULLET_DMG = 95;
        if (window.grantMatchXp) window.grantMatchXp(5000, 'Аирдроп');
        showStreak('🎁 АИРДРОП: ПОЛНЫЙ ЩИТ + РЕЛЬСОТРОН (УРОН 95)!');
      }
    }
  }, 33);
})();
</script>
"""

if "killstreakBanner" not in s:
    s = s.replace("</body>", sniper_action_js + "\n</body>", 1)

sc = '\n'.join(re.findall(r'<script[^>]*>([\s\S]*?)</script>', s))
tf = tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8'); tf.write(sc); tf.close()
r = subprocess.run(['node', '--check', tf.name], capture_output=True, text=True); os.remove(tf.name)
if r.returncode != 0:
    print("SYNTAX ERROR:", r.stderr)
    exit(1)

open("index.html", "w", encoding="utf-8").write(s)
print("SOFT CINEMATIC LIGHTING, ZERO-BUILD, LASER SNIPER, KILLSTREAKS & AIRDROPS READY!")

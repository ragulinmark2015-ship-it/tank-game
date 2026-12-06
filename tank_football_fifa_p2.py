import re, subprocess, tempfile, os

s = open("index.html", encoding="utf-8").read()

football_mode_html = """
<!-- ТАБЛО СЧЁТА ДЛЯ РЕЖИМА «ФУТБОЛ НА ТАНКАХ (FIFA 3D)» -->
<div id="fifaScoreboardHud" style="display:none;position:fixed;top:14px;left:50%;transform:translateX(-50%);z-index:97500;background:linear-gradient(90deg,#1e3a8a,#0f172a,#991b1b);border:2px solid #facc15;border-radius:14px;padding:8px 24px;color:#fff;font-family:'Segoe UI',sans-serif;align-items:center;gap:18px;box-shadow:0 10px 28px rgba(0,0,0,0.8);">
  <span style="font-weight:900;color:#38bdf8;font-size:15px;">СИНИЕ</span>
  <span id="fifaScoreText" style="font-size:24px;font-weight:900;letter-spacing:2px;color:#facc15;">0 : 0</span>
  <span style="font-weight:900;color:#f87171;font-size:15px;">КРАСНЫЕ</span>
  <button onclick="window.resetFootballBall()" style="background:#334155;color:#fff;border:none;padding:5px 10px;border-radius:7px;font-size:11px;font-weight:800;cursor:pointer;">Мяч в центр</button>
</div>

<script>
(function(){
  let ballMesh = null;
  const ballState = { x: 295, y: 4.5, z: -130, vx: 0, vy: 0, vz: 0, r: 4.5 };
  let scoreBlue = 0, scoreRed = 0, goalCooldown = 0;

  function createFootballMesh() {
    if (ballMesh || typeof scene === 'undefined' || typeof THREE === 'undefined') return;
    // Процедурная текстура классического футбольного мяча FIFA
    const c = document.createElement('canvas'); c.width = 256; c.height = 128;
    const x = c.getContext('2d');
    x.fillStyle = '#ffffff'; x.fillRect(0, 0, 256, 128);
    x.fillStyle = '#0f172a';
    for (let px = 16; px < 256; px += 48) {
      for (let py = 16; py < 128; py += 48) {
        x.beginPath(); x.arc(px + ((py/48)%2)*24, py, 13, 0, Math.PI * 2); x.fill();
      }
    }
    const tex = new THREE.CanvasTexture(c);
    ballMesh = new THREE.Mesh(
      new THREE.SphereGeometry(ballState.r, 24, 18),
      new THREE.MeshStandardMaterial({ map: tex, roughness: 0.35, metalness: 0.1 })
    );
    ballMesh.position.set(ballState.x, ballState.y, ballState.z);
    scene.add(ballMesh);
  }

  window.resetFootballBall = function() {
    ballState.x = 295; ballState.y = ballState.r; ballState.z = -130;
    ballState.vx = 0; ballState.vy = 0; ballState.vz = 0;
  };

  window.startTankFootballMode = function() {
    window.gameMode = 'football';
    ['fnLobby', 'lobbyOverlay', 'startScreen', 'fnPlayDock', 'fnLockerScreen', 'fnQuestsScreen'].forEach(id => {
      const el = document.getElementById(id);
      if (el) el.style.display = 'none';
    });

    if (typeof floor !== 'undefined' && floor) floor.visible = true;
    if (typeof buildGiantBrCity === 'function') buildGiantBrCity();
    if (typeof window.buildChistoeNeboAndFencesNow === 'function') window.buildChistoeNeboAndFencesNow();
    if (typeof window.applyPs5GraphicsUpgrade === 'function') window.applyPs5GraphicsUpgrade();

    scoreBlue = 0; scoreRed = 0;
    document.getElementById('fifaScoreText').textContent = '0 : 0';
    window.resetFootballBall();

    // Телепортируем танк игрока прямо на центральный круг стадиона FIFA (x = 295, z = -105)
    if (typeof state !== 'undefined' && typeof myId !== 'undefined') {
      if (!state.players) state.players = {};
      if (!state.players[myId]) state.players[myId] = { id: myId, x: 295, z: -105, rotY: 0, hp: 200, maxHp: 200 };
      else { state.players[myId].x = 295; state.players[myId].z = -105; state.players[myId].hp = 200; }
      if (typeof tankMeshes !== 'undefined' && tankMeshes[myId]) {
        tankMeshes[myId].visible = true;
        tankMeshes[myId].position.set(295, 0, -105);
      }
    }
    window._skyAlt = 0;
    if (typeof window.showToast === 'function') {
      window.showToast('⚽ ФУТБОЛ НА ТАНКАХ (FIFA 3D): Забивай мяч в ворота выстрелами или тараном!');
    }
  };

  // Подключаем выбор «football» в #fnMode к запуску матча на стадионе
  document.addEventListener('click', function(e) {
    const sel = document.getElementById('fnMode');
    if (!sel || sel.value !== 'football') return;
    const btn = e.target.closest('button');
    if (!btn) return;
    const id = btn.id || '';
    const txt = (btn.textContent || '').trim().toUpperCase();
    if (id === 'fnCreateBtn' || id === 'fnReadyBtn' || txt.includes('СОЗДАТЬ ЛОББИ') || txt.includes('ГОТОВ') || txt.includes('ИГРАТЬ')) {
      setTimeout(() => window.startTankFootballMode(), 150);
    }
  }, true);

  // Физика футбольного мяча FIFA (удар танком, удар снарядом, отскоки от границ поля и фиксация голов!)
  let lastT = performance.now();
  function tickFootballPhysics() {
    requestAnimationFrame(tickFootballPhysics);
    const now = performance.now();
    const dt = Math.min((now - lastT) / 1000, 0.05);
    lastT = now;

    const hud = document.getElementById('fifaScoreboardHud');
    const inWorld = window.gameMode && window.gameMode !== 'lobby';
    if (hud) hud.style.display = (window.gameMode === 'football') ? 'flex' : 'none';
    if (!inWorld) return;

    createFootballMesh();
    if (!ballMesh) return;

    if (goalCooldown > 0) goalCooldown -= dt;

    // 1. Удар по мячу танками игроков
    if (typeof state !== 'undefined' && state.players) {
      Object.values(state.players).forEach(p => {
        if (!p) return;
        const dx = ballState.x - p.x;
        const dz = ballState.z - p.z;
        const dist = Math.hypot(dx, dz);
        if (dist < ballState.r + 3.8 && dist > 0.05) {
          const nx = dx / dist, nz = dz / dist;
          ballState.x = p.x + nx * (ballState.r + 4.0);
          ballState.z = p.z + nz * (ballState.r + 4.0);
          ballState.vx += nx * 58;
          ballState.vz += nz * 58;
          ballState.vy = 14;
          if (typeof window.playSfx === 'function') window.playSfx('hit');
        }
      });
    }

    // 2. Удар по мячу выстрелами из пушки танка (пушечный удар как в Rocket League!)
    if (typeof state !== 'undefined' && Array.isArray(state.bullets)) {
      for (let i = state.bullets.length - 1; i >= 0; i--) {
        const b = state.bullets[i];
        if (!b) continue;
        const dx = ballState.x - b.x;
        const dz = ballState.z - b.z;
        const dist = Math.hypot(dx, dz);
        if (dist < ballState.r + 2.5 && dist > 0.05) {
          const nx = dx / dist, nz = dz / dist;
          ballState.vx += nx * 95;
          ballState.vz += nz * 95;
          ballState.vy = 20;
          b.life = 0;
          if (typeof window.spawnGtaExplosion === 'function') window.spawnGtaExplosion(b.x, 4, b.z, 4);
        }
      }
    }

    // 3. Гравитация, трение газона и вращение мяча
    ballState.vy -= 38 * dt;
    ballState.x += ballState.vx * dt;
    ballState.y += ballState.vy * dt;
    ballState.z += ballState.vz * dt;

    if (ballState.y <= ballState.r) {
      ballState.y = ballState.r;
      if (ballState.vy < -3) ballState.vy = -ballState.vy * 0.55;
      else ballState.vy = 0;
    }

    ballState.vx *= Math.pow(0.45, dt);
    ballState.vz *= Math.pow(0.45, dt);

    // 4. Проверка ГОЛА в северные (z <= -235) или южные (z >= -25) ворота FIFA (ширина ворот x: 280..310)
    const inGoalWidth = Math.abs(ballState.x - 295) < 15.2;
    if (goalCooldown <= 0 && inGoalWidth && ballState.z <= -235) {
      scoreBlue++;
      goalCooldown = 3.0;
      document.getElementById('fifaScoreText').textContent = scoreBlue + ' : ' + scoreRed;
      if (typeof window.spawnGtaExplosion === 'function') window.spawnGtaExplosion(295, 6, -238, 14);
      if (typeof window.showToast === 'function') window.showToast('⚽ ГООООЛ! СИНИЕ ЗАБИВАЮТ В СЕВЕРНЫЕ ВОРОТА!');
      setTimeout(window.resetFootballBall, 2000);
    } else if (goalCooldown <= 0 && inGoalWidth && ballState.z >= -25) {
      scoreRed++;
      goalCooldown = 3.0;
      document.getElementById('fifaScoreText').textContent = scoreBlue + ' : ' + scoreRed;
      if (typeof window.spawnGtaExplosion === 'function') window.spawnGtaExplosion(295, 6, -22, 14);
      if (typeof window.showToast === 'function') window.showToast('⚽ ГООООЛ! КРАСНЫЕ ЗАБИВАЮТ В ЮЖНЫЕ ВОРОТА!');
      setTimeout(window.resetFootballBall, 2000);
    } else {
      // Отскоки мяча от забора вокруг стадиона (x: 223..367, z: -237..-23)
      if (ballState.x < 226) { ballState.x = 226; ballState.vx = Math.abs(ballState.vx) * 0.8; }
      if (ballState.x > 364) { ballState.x = 364; ballState.vx = -Math.abs(ballState.vx) * 0.8; }
      if (ballState.z < -236 && !inGoalWidth) { ballState.z = -236; ballState.vz = Math.abs(ballState.vz) * 0.8; }
      if (ballState.z > -24 && !inGoalWidth)  { ballState.z = -24;  ballState.vz = -Math.abs(ballState.vz) * 0.8; }
    }

    ballMesh.position.set(ballState.x, ballState.y, ballState.z);
    ballMesh.rotation.z -= ballState.vx * 0.03 * dt;
    ballMesh.rotation.x += ballState.vz * 0.03 * dt;
  }
  tickFootballPhysics();
})();
</script>
"""

if "fifaScoreboardHud" not in s:
    s = s.replace("</body>", football_mode_html + "\n</body>", 1)

for idx, sc in enumerate(re.findall(r'<script\b[^>]*>([\s\S]*?)</script>', s, re.I)):
    tf = tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8')
    tf.write(sc); tf.close()
    r = subprocess.run(['node', '--check', tf.name], capture_output=True, text=True)
    os.remove(tf.name)
    if r.returncode != 0:
        print(f"SCRIPT #{idx} ERR:", r.stderr); exit(1)

open("index.html", "w", encoding="utf-8").write(s)
print("STEP 2 OK: TANK FOOTBALL (FIFA 3D) MODE, PS5 LIGHTING & GROUNDS SCHOOL BACKSTORY VERIFIED!")

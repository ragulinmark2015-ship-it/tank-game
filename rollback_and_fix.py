import subprocess, re, tempfile, os

# 1. Ищем последний чистый коммит с зимним городом
log = subprocess.check_output(['git', 'log', '--oneline', '-n', '30'], text=True)
target = 'HEAD~1'
for line in log.splitlines():
    if 'build 3D 5-floor' in line or 'winter city with snow' in line or 'add 3D football goals' in line:
        target = line.split()[0]
        break

subprocess.run(['git', 'checkout', target, '--', 'index.html'], check=True)
print("Rolled back to:", target)

s = open("index.html", encoding="utf-8").read()

# 2. Обновляем список режимов
old_sel = re.search(r'<select id="fnMode"[\s\S]*?</select>', s)
if old_sel:
    clean_sel = """<select id="fnMode" style="width:100%;padding:10px;border-radius:8px;background:#1e293b;color:#fff;border:2px solid #38bdf8;font-weight:bold;margin-bottom:10px;">
          <option value="pvp">⚔️ КОРОЛЕВСКАЯ БИТВА (PvP)</option>
          <option value="story">📖 СЮЖЕТ: УЧИТЕЛЬНИЦА ИСТОРИИ</option>
          <option value="br">👑 КОРОЛЕВСКАЯ БИТВА (Буря + Возрождение)</option>
          <option value="open_world">🏙️ ОТКРЫТЫЙ МИР (Свободный город)</option>
          <option value="football">⚽ ФУТБОЛ 5×5 С ИИ (Стадион)</option>
        </select>"""
    s = s[:old_sel.start()] + clean_sel + s[old_sel.end():]

# 3. Встраиваем чистый модуль без синтаксических ошибок
clean_module = """
<div id="cleanTopBar" style="position:fixed;top:12px;left:14px;z-index:99000;display:flex;gap:8px;font-family:'Segoe UI',sans-serif;">
  <button onclick="window.goCleanLobby()" style="background:#0f172a;color:#fff;border:1.5px solid #475569;padding:7px 13px;border-radius:8px;font-weight:800;font-size:12px;cursor:pointer;">🏠 В МЕНЮ</button>
  <button onclick="window.saveGameClean()" style="background:#0284c7;color:#fff;border:1.5px solid #7dd3fc;padding:7px 13px;border-radius:8px;font-weight:800;font-size:12px;cursor:pointer;">💾 СОХРАНИТЬ</button>
</div>

<div id="cleanFifaHud" style="display:none;position:fixed;top:14px;left:50%;transform:translateX(-50%);z-index:99500;background:#0f172a;border:2px solid #facc15;border-radius:12px;padding:8px 20px;color:#fff;font-family:'Segoe UI',sans-serif;align-items:center;gap:14px;box-shadow:0 8px 24px rgba(0,0,0,0.8);">
  <span style="color:#38bdf8;font-weight:900;">СИНИЕ (ТЫ + 4 ИИ)</span>
  <span id="cleanFifaScore" style="font-size:22px;font-weight:900;color:#facc15;">0 : 0</span>
  <span style="color:#f87171;font-weight:900;">КРАСНЫЕ (5 ИИ)</span>
  <button onclick="window.resetCleanBall()" style="background:#334155;color:#fff;border:none;padding:5px 10px;border-radius:6px;font-size:11px;font-weight:800;cursor:pointer;">Центр</button>
</div>

<script>
(function(){
  let worldBuilt = false, ballObj = null, aiTanks = [];
  let sBlue = 0, sRed = 0, goalPause = 0;
  const ball = { x: 295, y: 4.5, z: -130, vx: 0, vy: 0, vz: 0, r: 4.5 };
  const destructibles = [];

  function buildDetailedSupermarket() {
    if (worldBuilt || typeof scene === 'undefined' || typeof THREE === 'undefined') return;
    worldBuilt = true;

    const wallM = new THREE.MeshLambertMaterial({ color: 0xf8fafc });
    const greenM = new THREE.MeshLambertMaterial({ color: 0x16a34a });
    const darkM = new THREE.MeshLambertMaterial({ color: 0x1e293b });
    const glassM = new THREE.MeshBasicMaterial({ color: 0x38bdf8, transparent: true, opacity: 0.45 });

    const back = new THREE.Mesh(new THREE.BoxGeometry(68, 18, 2), wallM); back.position.set(-235, 9, -68); scene.add(back);
    const left = new THREE.Mesh(new THREE.BoxGeometry(2, 18, 34), wallM); left.position.set(-268, 9, -51); scene.add(left);
    const right = new THREE.Mesh(new THREE.BoxGeometry(2, 18, 34), wallM); right.position.set(-202, 9, -51); scene.add(right);
    const roof = new THREE.Mesh(new THREE.BoxGeometry(70, 2, 36), darkM); roof.position.set(-235, 19, -51); scene.add(roof);

    const cvs = document.createElement('canvas'); cvs.width = 512; cvs.height = 96;
    const ctx = cvs.getContext('2d');
    ctx.fillStyle = '#15803d'; ctx.fillRect(0, 0, 512, 96);
    ctx.fillStyle = '#facc15'; ctx.font = 'bold 44px sans-serif'; ctx.textAlign = 'center';
    ctx.fillText('СУПЕРМАРКЕТ 24/7', 256, 64);
    const sign = new THREE.Mesh(new THREE.PlaneGeometry(54, 4.5), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(cvs) }));
    sign.position.set(-235, 17, -32.8); scene.add(sign);

    [-264, -245, -225, -206].forEach(cx => {
      const col = new THREE.Mesh(new THREE.BoxGeometry(2.2, 16, 2.2), greenM);
      col.position.set(cx, 8, -33.5); scene.add(col);
    });

    [-254, -235, -216].forEach(vx => {
      const win = new THREE.Mesh(new THREE.BoxGeometry(16, 13, 0.6), glassM);
      win.position.set(vx, 6.5, -33.5); scene.add(win);
      destructibles.push({ mesh: win, x: vx, z: -33.5, hw: 8, hd: 1.5, hp: 20, alive: true, timer: 0 });
    });

    const colors = [0xef4444, 0xfacc15, 0x3b82f6, 0xa855f7];
    [-255, -242, -228, -215].forEach((sx, i) => {
      const shelf = new THREE.Mesh(new THREE.BoxGeometry(4, 7.5, 16), new THREE.MeshLambertMaterial({ color: colors[i] }));
      shelf.position.set(sx, 3.75, -52); scene.add(shelf);
      destructibles.push({ mesh: shelf, x: sx, z: -52, hw: 2.5, hd: 8.5, hp: 30, alive: true, timer: 0 });
    });
  }

  function buildBotTank(colorHex) {
    const g = new THREE.Group();
    const mat = new THREE.MeshLambertMaterial({ color: colorHex });
    const dark = new THREE.MeshLambertMaterial({ color: 0x0f172a });
    const hull = new THREE.Mesh(new THREE.BoxGeometry(4.4, 1.8, 6.4), mat); hull.position.y = 1.2;
    const turret = new THREE.Mesh(new THREE.BoxGeometry(2.8, 1.3, 3.2), mat); turret.position.y = 2.6;
    const gun = new THREE.Mesh(new THREE.CylinderGeometry(0.25, 0.25, 4.5, 8), dark);
    gun.rotation.x = Math.PI / 2; gun.position.set(0, 2.6, 3.0);
    g.add(hull, turret, gun);
    return g;
  }

  function spawnFootballBots() {
    aiTanks.forEach(b => { if (b.mesh && b.mesh.parent) scene.remove(b.mesh); });
    aiTanks = [];

    [[260, -85], [330, -85], [275, -55], [315, -55]].forEach(([x, z], i) => {
      const m = buildBotTank(0x0284c7); m.position.set(x, 0, z); scene.add(m);
      aiTanks.push({ team: 'blue', role: i >= 2 ? 'def' : 'atk', x, z, hx: x, hz: z, ry: Math.PI, mesh: m });
    });

    [[295, -165], [260, -175], [330, -175], [275, -205], [315, -205]].forEach(([x, z], i) => {
      const m = buildBotTank(0xdc2626); m.position.set(x, 0, z); scene.add(m);
      aiTanks.push({ team: 'red', role: i >= 3 ? 'def' : 'atk', x, z, hx: x, hz: z, ry: 0, mesh: m });
    });
  }

  function getBall() {
    if (typeof scene === 'undefined' || typeof THREE === 'undefined') return null;
    if (!ballObj || !ballObj.parent) {
      ballObj = new THREE.Mesh(new THREE.SphereGeometry(ball.r, 20, 16), new THREE.MeshLambertMaterial({ color: 0xffffff }));
      scene.add(ballObj);
    }
    ballObj.visible = true;
    return ballObj;
  }

  window.resetCleanBall = function() {
    ball.x = 295; ball.y = ball.r; ball.z = -130;
    ball.vx = ball.vy = ball.vz = 0;
  };

  window.goCleanLobby = function() {
    window._activeCustomMode = null;
    window.gameMode = 'lobby';
    aiTanks.forEach(b => { if (b.mesh) b.mesh.visible = false; });
    if (ballObj) ballObj.visible = false;
    document.getElementById('cleanFifaHud').style.display = 'none';
    const l = document.getElementById('fnLobby') || document.getElementById('lobbyOverlay');
    if (l) l.style.display = 'flex';
  };

  window.saveGameClean = function() {
    const me = (typeof state !== 'undefined' && typeof myId !== 'undefined' && state.players) ? state.players[myId] : null;
    localStorage.setItem('tank_clean_save', JSON.stringify({ x: me ? Math.round(me.x) : 0, z: me ? Math.round(me.z) : 0 }));
    if (window.showToast) window.showToast('💾 Прогресс сохранён!');
  };

  function launchCustomMode(mode) {
    window._activeCustomMode = mode;
    window.gameMode = mode;
    window._skyAlt = 0;

    ['fnLobby', 'lobbyOverlay', 'startScreen', 'fnPlayDock'].forEach(id => {
      const el = document.getElementById(id);
      if (el) el.style.display = 'none';
    });

    if (typeof floor !== 'undefined' && floor) floor.visible = true;
    if (typeof buildGiantBrCity === 'function') buildGiantBrCity();
    buildDetailedSupermarket();

    const id = (typeof myId !== 'undefined' && myId) ? myId : 'local_player';
    window.myId = id;
    if (typeof state !== 'undefined') {
      if (!state.players) state.players = {};
      if (mode === 'football') {
        sBlue = sRed = goalPause = 0;
        document.getElementById('cleanFifaScore').textContent = '0 : 0';
        window.resetCleanBall();
        getBall();
        spawnFootballBots();
        state.players[id] = Object.assign(state.players[id] || {}, { id, x: 295, z: -95, rotY: 0, hp: 500, maxHp: 500, alive: true });
      } else {
        state.players[id] = Object.assign(state.players[id] || {}, { id, x: -45, z: 10, rotY: 0, hp: 200, maxHp: 200, alive: true });
      }
    }
  }

  document.addEventListener('click', function(e) {
    const sel = document.getElementById('fnMode');
    if (!sel) return;
    if (sel.value !== 'football' && sel.value !== 'open_world') return;

    const btn = e.target.closest('button');
    if (!btn) return;
    const t = (btn.textContent || '').trim().toUpperCase();
    if (btn.id === 'fnCreateBtn' || t.includes('СОЗДАТЬ') || t.includes('ИГРАТЬ')) {
      e.preventDefault();
      e.stopImmediatePropagation();
      launchCustomMode(sel.value);
    }
  }, true);

  let prevT = performance.now();
  function mainTick() {
    requestAnimationFrame(mainTick);
    const now = performance.now();
    const dt = Math.min((now - prevT) / 1000, 0.05);
    prevT = now;

    if (window._activeCustomMode) {
      window.gameMode = window._activeCustomMode;
      window._skyAlt = 0;
    }


const fifaHud = document.getElementById('cleanFifaHud');
if (fifaHud) fifaHud.style.display = window.gameMode === 'football' ? 'flex' : 'none';
if (window.gameMode && window.gameMode !== 'lobby') {
buildDetailedSupermarket();
}
if (typeof state !== 'undefined' && Array.isArray(state.bullets)) {
destructibles.forEach(d => {
if (!d.alive) {
d.timer -= dt;
if (d.timer <= 0) { d.alive = true; d.hp = 25; d.mesh.visible = true; }
return;
}
for (let i = state.bullets.length - 1; i >= 0; i--) {
const b = state.bullets[i];
if (b && Math.abs(b.x - d.x) < d.hw + 2 && Math.abs(b.z - d.z) < d.hd + 2) {
d.hp -= 25; b.life = 0;
if (d.hp <= 0) { d.alive = false; d.mesh.visible = false; d.timer = 15; }
}
}
});
}
if (window.gameMode !== 'football') return;
const m = getBall();
if (!m) return;
if (goalPause > 0) goalPause -= dt;
const me = (typeof state !== 'undefined' && typeof myId !== 'undefined' && state.players) ? state.players[myId] : null;
if (me) {
me.x = Math.max(226, Math.min(364, me.x));
me.z = Math.max(-234, Math.min(-26, me.z));
if (typeof tankMeshes !== 'undefined' && tankMeshes[myId]) {
tankMeshes[myId].visible = true;
tankMeshes[myId].position.set(me.x, 0, me.z);
tankMeshes[myId].rotation.y = me.rotY || 0;
}
if (typeof camera !== 'undefined') {
const yaw = me.rotY || 0;
camera.position.set(me.x + Math.sin(yaw) * 26, 16, me.z + Math.cos(yaw) * 26);
camera.lookAt(me.x - Math.sin(yaw) * 15, 3, me.z - Math.cos(yaw) * 15);
}
const dx = ball.x - me.x, dz = ball.z - me.z, dist = Math.hypot(dx, dz);
if (dist < ball.r + 4.4 && dist > 0.01) {
const nx = dx / dist, nz = dz / dist;
ball.x = me.x + nx * (ball.r + 4.6); ball.z = me.z + nz * (ball.r + 4.6);
ball.vx += nx * 75; ball.vz += nz * 75; ball.vy = 16;
}
}
aiTanks.forEach(bot => {
const tx = bot.role === 'atk' ? ball.x : (bot.hx + (ball.x - 295) * 0.45);
const tz = bot.role === 'atk' ? ball.z : bot.hz;
const dx = tx - bot.x, dz = tz - bot.z, d = Math.hypot(dx, dz);
if (d > 2) {
const spd = bot.role === 'atk' ? 30 : 22;
bot.x += (dx / d) * spd * dt;
bot.z += (dz / d) * spd * dt;
bot.ry = Math.atan2(dx, dz);
}
bot.x = Math.max(227, Math.min(363, bot.x));
bot.z = Math.max(-233, Math.min(-27, bot.z));
bot.mesh.position.set(bot.x, 0, bot.z);
bot.mesh.rotation.y = bot.ry;
const bdx = ball.x - bot.x, bdz = ball.z - bot.z, bd = Math.hypot(bdx, bdz);
if (bd < ball.r + 4.2 && bd > 0.01) {
const goalZ = bot.team === 'blue' ? -235 : -25;
const gx = 295 - ball.x, gz = goalZ - ball.z, gd = Math.hypot(gx, gz) || 1;
ball.x = bot.x + (bdx / bd) * (ball.r + 4.4);
ball.z = bot.z + (bdz / bd) * (ball.r + 4.4);
ball.vx += (gx / gd) * 58; ball.vz += (gz / gd) * 58; ball.vy = 14;
}
});
ball.vy -= 38 * dt;
ball.x += ball.vx * dt; ball.y += ball.vy * dt; ball.z += ball.vz * dt;
if (ball.y <= ball.r) { ball.y = ball.r; ball.vy = ball.vy < -3 ? -ball.vy * 0.55 : 0; }
ball.vx *= Math.pow(0.48, dt); ball.vz *= Math.pow(0.48, dt);
const inGoalX = Math.abs(ball.x - 295) < 15.5;
if (goalPause <= 0 && inGoalX && ball.z <= -235) {
sBlue++; goalPause = 3;
document.getElementById('cleanFifaScore').textContent = sBlue + ' : ' + sRed;
if (window.showToast) window.showToast('⚽ ГООООЛ! СИНИЕ ЗАБИЛИ!');
setTimeout(window.resetCleanBall, 2000);
} else if (goalPause <= 0 && inGoalX && ball.z >= -25) {
sRed++; goalPause = 3;
document.getElementById('cleanFifaScore').textContent = sBlue + ' : ' + sRed;
if (window.showToast) window.showToast('⚽ ГОЛ! КРАСНЫЕ ЗАБИЛИ!');
setTimeout(window.resetCleanBall, 2000);
} else {
if (ball.x < 226) { ball.x = 226; ball.vx = Math.abs(ball.vx) * 0.85; }
if (ball.x > 364) { ball.x = 364; ball.vx = -Math.abs(ball.vx) * 0.85; }
if (ball.z < -236 && !inGoalX) { ball.z = -236; ball.vz = Math.abs(ball.vz) * 0.85; }
if (ball.z > -24 && !inGoalX)  { ball.z = -24;  ball.vz = -Math.abs(ball.vz) * 0.85; }
}
m.position.set(ball.x, ball.y, ball.z);
}
mainTick();
})();

"""
s = s.replace("", clean_module + "\n", 1)

4. Проверяем каждый  через node --check

for idx, sc in enumerate(re.findall(r'<script\b[^>]>([\s\S]?)', s, re.I)):
tf = tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8')
tf.write(sc); tf.close()
r = subprocess.run(['node', '--check', tf.name], capture_output=True, text=True)
os.remove(tf.name)
if r.returncode != 0:
print(f"SCRIPT #{idx} ERR:", r.stderr)
exit(1)
open("index.html", "w", encoding="utf-8").write(s)
print("ROLLBACK & CLEAN FIX VERIFIED!")

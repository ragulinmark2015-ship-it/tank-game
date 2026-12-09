import re, subprocess, tempfile, os

s = open("index.html", encoding="utf-8").read()

fb = """
<div id="soloFbHud" style="display:none;position:fixed;top:14px;left:50%;transform:translateX(-50%);z-index:99700;background:#0f172a;border:2px solid #facc15;border-radius:12px;padding:8px 16px;color:#fff;align-items:center;gap:12px;">
  <b style="color:#38bdf8">С</b><b id="soloFbScore" style="font-size:20px;color:#facc15">0 : 0</b><b style="color:#f87171">Ю</b>
  <button type="button" onclick="window.fbReset()">Центр</button>
  <button type="button" onclick="window.fbExit()">Выйти</button>
</div>
<script>
(function(){
  if (window.__FB_SOLO__) return;
  window.__FB_SOLO__ = true;
  const F = { x0:226, x1:364, zn:-235, zs:-25, cx:295, cz:-130, gw:15.5 };
  const b = { x:F.cx, y:4.5, z:F.cz, vx:0, vy:0, vz:0, r:4.5 };
  const c = { x:F.cx, y:0, z:-90, yaw:Math.PI, vy:0, j:2, flip:0 };
  const k = {};
  let sN = 0, sS = 0, lock = 0, bm = null, tm = null, wrapped = false;

  function pitchTex() {
    const cv = document.createElement('canvas'); cv.width = 512; cv.height = 1024;
    const g = cv.getContext('2d');
    for (let i = 0; i < 12; i++) { g.fillStyle = i % 2 ? '#16a34a' : '#15803d'; g.fillRect(0, i * (1024 / 12), 512, 1024 / 12 + 1); }
    g.strokeStyle = '#fff'; g.lineWidth = 8; g.strokeRect(16, 20, 480, 984);
    g.beginPath(); g.moveTo(16, 512); g.lineTo(496, 512); g.stroke();
    g.beginPath(); g.arc(256, 512, 74, 0, Math.PI * 2); g.stroke();
    g.strokeRect(116, 20, 280, 145); g.strokeRect(116, 859, 280, 145);
    g.beginPath(); g.arc(256, 128, 62, 0.21 * Math.PI, 0.79 * Math.PI); g.stroke();
    g.beginPath(); g.arc(256, 896, 62, 1.21 * Math.PI, 1.79 * Math.PI); g.stroke();
    return new THREE.CanvasTexture(cv);
  }

  function initArena() {
    if (typeof scene === 'undefined' || typeof THREE === 'undefined') return false;
    if (!scene.getObjectByName('fbPitchRoot')) {
      const root = new THREE.Group(); root.name = 'fbPitchRoot';
      const pitch = new THREE.Mesh(new THREE.PlaneGeometry(148, 224), new THREE.MeshLambertMaterial({ map: pitchTex() }));
      pitch.rotation.x = -Math.PI / 2; pitch.position.set(F.cx, 0.16, F.cz); root.add(pitch);
      const postM = new THREE.MeshBasicMaterial({ color: 0xffffff });
      const netM = new THREE.MeshBasicMaterial({ color: 0xe2e8f0, wireframe: true, transparent: true, opacity: 0.85 });
      [[F.zn, -1], [F.zs, 1]].forEach(([gz, bd]) => {
        const g = new THREE.Group(), h = 15, d = 9;
        [-F.gw, F.gw].forEach(px => {
          const p = new THREE.Mesh(new THREE.CylinderGeometry(0.95, 0.95, h, 12), postM); p.position.set(px, h / 2, 0);
          const bp = new THREE.Mesh(new THREE.CylinderGeometry(0.6, 0.6, h, 8), postM); bp.position.set(px, h / 2, bd * d);
          g.add(p, bp);
        });
        const bar = new THREE.Mesh(new THREE.CylinderGeometry(0.95, 0.95, F.gw * 2 + 1.9, 12), postM);
        bar.rotation.z = Math.PI / 2; bar.position.set(0, h, 0);
        const net = new THREE.Mesh(new THREE.BoxGeometry(F.gw * 2, h, d, 14, 6, 4), netM);
        net.position.set(0, h / 2, bd * (d / 2));
        g.add(bar, net); g.position.set(F.cx, 0, gz); root.add(g);
      });
      scene.add(root);
    }
    if (!bm || !bm.parent) {
      bm = new THREE.Mesh(new THREE.SphereGeometry(b.r, 18, 14), new THREE.MeshLambertMaterial({ color: 0xffffff }));
      scene.add(bm);
    }
    if (!tm || !tm.parent) {
      tm = new THREE.Group();
      const blue = new THREE.MeshLambertMaterial({ color: 0x1d4ed8 });
      const dark = new THREE.MeshLambertMaterial({ color: 0x0f172a });
      const hull = new THREE.Mesh(new THREE.BoxGeometry(4.4, 1.7, 6.6), blue); hull.position.y = 1.25;
      const tur = new THREE.Mesh(new THREE.BoxGeometry(2.9, 1.3, 3.4), blue); tur.position.y = 2.65;
      const gun = new THREE.Mesh(new THREE.CylinderGeometry(0.25, 0.28, 4.8, 10), dark);
      gun.rotation.x = Math.PI / 2; gun.position.set(0, 2.65, 3.4);
      tm.add(hull, tur, gun); scene.add(tm);
    }
    bm.visible = tm.visible = true;
    return true;
  }

  window.fbReset = () => {
    b.x = F.cx; b.y = b.r; b.z = F.cz; b.vx = b.vy = b.vz = 0;
    c.x = F.cx; c.y = 0; c.z = -90; c.yaw = Math.PI; c.vy = 0; c.j = 2; c.flip = 0;
  };
  window.fbExit = () => {
    window._fbOn = false; window.gameMode = 'lobby';
    if (bm) bm.visible = false; if (tm) tm.visible = false;
    document.getElementById('soloFbHud').style.display = 'none';
    const l = document.getElementById('fnLobby') || document.getElementById('lobbyOverlay');
    if (l) l.style.display = 'flex';
  };
  window.fbStart = () => {
    window._fbOn = true; window.gameMode = 'football'; window._skyAlt = 0;
    ['fnLobby', 'lobbyOverlay', 'startScreen', 'fnPlayDock'].forEach(id => {
      const el = document.getElementById(id); if (el) el.style.display = 'none';
    });
    if (typeof floor !== 'undefined' && floor) floor.visible = true;
    if (typeof buildGiantBrCity === 'function') buildGiantBrCity();
    sN = sS = lock = 0;
    document.getElementById('soloFbScore').textContent = '0 : 0';
    initArena(); window.fbReset();
  };

  document.addEventListener('click', e => {
    const sel = document.getElementById('fnMode');
    if (!sel || sel.value !== 'football') return;
    const btn = e.target.closest('button'); if (!btn) return;
    const t = (btn.textContent || '').toUpperCase();
    if (btn.id === 'fnCreateBtn' || btn.id === 'fnReadyBtn' || t.includes('СОЗДАТЬ') || t.includes('ИГРАТЬ')) {
      e.preventDefault(); e.stopImmediatePropagation(); window.fbStart();
    }
  }, true);

  window.addEventListener('keydown', e => {
    if (window._fbOn && e.code === 'Space' && !k[e.code]) {
      e.preventDefault(); e.stopImmediatePropagation();
      if (c.j === 2 && c.y <= 0.15) { c.vy = 27; c.j = 1; }
      else if (c.j === 1) { c.vy = 15; c.j = 0; c.flip = 0.32; c.x += Math.sin(c.yaw) * 8; c.z += Math.cos(c.yaw) * 8; }
    }
    k[e.code] = true;
  }, true);
  window.addEventListener('keyup', e => { k[e.code] = false; });

  function step(dt) {
    if (!initArena()) return;
    if (lock > 0) lock -= dt;
    if (k.KeyA || k.ArrowLeft)  c.yaw += 2.7 * dt;
    if (k.KeyD || k.ArrowRight) c.yaw -= 2.7 * dt;
    const boost = (k.ShiftLeft || k.ShiftRight) ? 1.55 : 1;
    const fx = Math.sin(c.yaw), fz = Math.cos(c.yaw);
    const mv = ((k.KeyW || k.ArrowUp) ? 48 * boost : 0) - ((k.KeyS || k.ArrowDown) ? 34 : 0);
    c.x = Math.max(F.x0, Math.min(F.x1, c.x + fx * mv * dt));
    c.z = Math.max(F.zn + 2, Math.min(F.zs - 2, c.z + fz * mv * dt));
    if (c.y > 0 || c.vy > 0) { c.vy -= 58 * dt; c.y += c.vy * dt; if (c.y <= 0) { c.y = 0; c.vy = 0; c.j = 2; } }
    if (c.flip > 0) c.flip = Math.max(0, c.flip - dt);

    if (typeof tankMeshes !== 'undefined') Object.values(tankMeshes).forEach(m => { if (m) m.visible = false; });
    tm.position.set(c.x, c.y, c.z);
    tm.rotation.set(c.flip > 0 ? c.flip * 19 : 0, c.yaw, 0);

    const dx = b.x - c.x, dz = b.z - c.z, d = Math.hypot(dx, dz), sep = b.r + 4.8;
    if (d < sep && Math.abs(b.y - (c.y + 2)) < b.r + 3.2) {
      const nx = d > 0.01 ? dx / d : fx, nz = d > 0.01 ? dz / d : fz;
      b.x = c.x + nx * (sep + 0.35); b.z = c.z + nz * (sep + 0.35);
      c.x -= nx * 0.45; c.z -= nz * 0.45;
      const p = c.flip > 0 ? 112 : (boost > 1 ? 92 : (mv ? 68 : 34));
      b.vx = nx * p; b.vz = nz * p; b.vy = Math.max(b.vy, c.flip > 0 ? 22 : (c.y > 0.4 ? 16 : 7));
    }

    b.vy -= 38 * dt; b.x += b.vx * dt; b.y += b.vy * dt; b.z += b.vz * dt;
    if (b.y <= b.r) { b.y = b.r; b.vy = b.vy < -3 ? -b.vy * 0.58 : 0; }
    const dr = Math.pow(0.54, dt); b.vx *= dr; b.vz *= dr;

    const g = Math.abs(b.x - F.cx) < F.gw;
    if (lock <= 0 && g && b.z <= F.zn) { sN++; lock = 1.5; document.getElementById('soloFbScore').textContent = sN + ' : ' + sS; window.fbReset(); }
    else if (lock <= 0 && g && b.z >= F.zs) { sS++; lock = 1.5; document.getElementById('soloFbScore').textContent = sN + ' : ' + sS; window.fbReset(); }
    else {
      if (b.x < F.x0) { b.x = F.x0; b.vx = Math.abs(b.vx) * 0.82; }
      if (b.x > F.x1) { b.x = F.x1; b.vx = -Math.abs(b.vx) * 0.82; }
      if (b.z < F.zn && !g) { b.z = F.zn; b.vz = Math.abs(b.vz) * 0.82; }
      if (b.z > F.zs && !g) { b.z = F.zs; b.vz = -Math.abs(b.vz) * 0.82; }
    }
    bm.position.set(b.x, b.y, b.z);
  }

  let ts = performance.now();
  setInterval(() => {
    if (wrapped || typeof renderer === 'undefined' || !renderer || !renderer.render) return;
    wrapped = true;
    const orig = renderer.render.bind(renderer);
    renderer.render = (sc, cam) => {
      const now = performance.now(), dt = Math.min((now - ts) / 1000, 0.05); ts = now;
      document.getElementById('soloFbHud').style.display = window._fbOn ? 'flex' : 'none';
      if (window._fbOn) {
        window.gameMode = 'football'; window._skyAlt = 0; step(dt);
        if (cam) {
          const fx = Math.sin(c.yaw), fz = Math.cos(c.yaw);
          cam.position.set(c.x - fx * 30, 18 + c.y * 0.35, c.z - fz * 30);
          cam.lookAt(c.x + fx * 18, 3.5, c.z + fz * 18);
        }
      }
      return orig(sc, cam);
    };
  }, 150);
})();
</script>
"""

s = s.replace("</body>", fb + "\n</body>", 1)

for i, sc in enumerate(re.findall(r"<script\b[^>]*>([\s\S]*?)</script>", s, re.I)):
    f = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    f.write(sc); f.close()
    r = subprocess.run(["node", "--check", f.name], capture_output=True, text=True)
    os.remove(f.name)
    if r.returncode:
        print(f"JS #{i}:", r.stderr); exit(1)

open("index.html", "w", encoding="utf-8").write(s)
print("STEP 2 OK")

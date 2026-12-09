(function () {
  if (window.__REVENGE_V1__) return;
  window.__REVENGE_V1__ = true;

  const hud = document.createElement('div');
  hud.style.cssText = 'display:none;position:fixed;top:14px;left:50%;transform:translateX(-50%);z-index:99600;background:#0f172a;border:2px solid #ef4444;border-radius:10px;padding:7px 16px;color:#fff;font-family:sans-serif;font-weight:900;font-size:13px;';
  document.body.appendChild(hud);

  // Коллизии пряничных домов из b4db45b (w=68, d=28 + запас под радиус танка)
  const HOUSE_BOXES = [
    [-190, -140, 34, 14],
    [ 190, -140, 34, 14],
    [-210,  120, 14, 34],
    [ 210,  120, 14, 34],
    [-130,  240, 34, 14],
    [ 130,  240, 34, 14],
    [   0, -250, 34, 14],
  ];

  let scrubbed = false, started = false, enemies = [], shots = [], boss = null;

  function gridTwoTex() {
    const c = document.createElement('canvas'); c.width = 160; c.height = 200;
    const g = c.getContext('2d');
    g.fillStyle = '#fffdf7'; g.fillRect(0, 0, 160, 200);
    g.strokeStyle = '#93c5fd'; g.lineWidth = 2;
    for (let x = 16; x < 160; x += 16) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, 200); g.stroke(); }
    for (let y = 16; y < 200; y += 16) { g.beginPath(); g.moveTo(0, y); g.lineTo(160, y); g.stroke(); }
    g.strokeStyle = '#ef4444'; g.lineWidth = 3;
    g.beginPath(); g.moveTo(26, 0); g.lineTo(26, 200); g.stroke();
    g.fillStyle = '#dc2626'; g.font = 'bold 118px sans-serif'; g.textAlign = 'center';
    g.fillText('2', 88, 142);
    return new THREE.CanvasTexture(c);
  }

  function shotTwoTex() {
    const c = document.createElement('canvas'); c.width = 64; c.height = 64;
    const g = c.getContext('2d');
    g.fillStyle = '#dc2626'; g.font = 'bold 54px sans-serif'; g.textAlign = 'center';
    g.fillText('2', 32, 50);
    return new THREE.CanvasTexture(c);
  }

  let cachedTwo = null, cachedShot = null;

  function scrubOldProps() {
    if (scrubbed || typeof scene === 'undefined') return;
    scrubbed = true;
    if (typeof SOLID_BOXES !== 'undefined' && Array.isArray(SOLID_BOXES)) SOLID_BOXES.length = 0;
    scene.traverse(o => {
      if (!o.isMesh || !o.material || !o.material.color) return;
      const hex = o.material.color.getHex();
      // Убираем старые джунгли, храм и пальмы, не трогая пряничные дома
      if (hex === 0x22c55e || hex === 0x16a34a || hex === 0x15803d || hex === 0x4ade80 || hex === 0xd6d3d1 || hex === 0xc2b280) {
        o.visible = false;
      }
    });
  }

  function pushOutOfHouses(p, rad) {
    for (let i = 0; i < HOUSE_BOXES.length; i++) {
      const [hx, hz, hw, hd] = HOUSE_BOXES[i];
      const dx = p.x - hx, dz = p.z - hz;
      const ox = (hw + rad) - Math.abs(dx);
      const oz = (hd + rad) - Math.abs(dz);
      if (ox > 0 && oz > 0) {
        if (ox < oz) p.x += dx >= 0 ? ox : -ox;
        else p.z += dz >= 0 ? oz : -oz;
      }
    }
    p.x = Math.max(-325, Math.min(325, p.x));
    p.z = Math.max(-325, Math.min(325, p.z));
  }

  function clearAll() {
    enemies.forEach(e => e.mesh.parent && e.mesh.parent.remove(e.mesh));
    shots.forEach(s => s.mesh.parent && s.mesh.parent.remove(s.mesh));
    if (boss && boss.mesh.parent) boss.mesh.parent.remove(boss.mesh);
    enemies = []; shots = []; boss = null;
  }

  function spawn5Notebooks() {
    clearAll();
    cachedTwo = cachedTwo || gridTwoTex();
    cachedShot = cachedShot || shotTwoTex();
    const spots = [[-72, -54], [72, -54], [-96, 48], [96, 48], [0, -118]];
    spots.forEach(([x, z], i) => {
      const g = new THREE.Group();
      const book = new THREE.Mesh(new THREE.BoxGeometry(5.6, 7.2, 0.9), new THREE.MeshBasicMaterial({ map: cachedTwo }));
      book.position.set(0, 4.1, 0);
      const bg = new THREE.Mesh(new THREE.PlaneGeometry(5.6, 0.65), new THREE.MeshBasicMaterial({ color: 0x0f172a, side: THREE.DoubleSide }));
      bg.position.set(0, 8.6, 0);
      const fill = new THREE.Mesh(new THREE.PlaneGeometry(5.4, 0.45), new THREE.MeshBasicMaterial({ color: 0xef4444, side: THREE.DoubleSide }));
      fill.position.set(0, 8.6, 0.04); fill.name = 'hpFill';
      g.add(book, bg, fill);
      g.position.set(x, 0, z);
      scene.add(g);
      enemies.push({ x, z, hp: 100, maxHp: 100, cd: 1.5 + i * 0.45, mesh: g });
    });
  }

  function spawnHistorichka() {
    const g = new THREE.Group();
    const body = new THREE.MeshLambertMaterial({ color: 0x9333ea });
    const dark = new THREE.MeshLambertMaterial({ color: 0x0f172a });
    const hull = new THREE.Mesh(new THREE.BoxGeometry(5.6, 2.0, 8.4), body); hull.position.set(0, 1.5, 0);
    const tur = new THREE.Mesh(new THREE.BoxGeometry(3.6, 1.5, 4.0), body); tur.position.set(0, 3.2, 0);
    const gun = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.35, 5.6, 10), dark);
    gun.rotation.x = Math.PI / 2; gun.position.set(0, 3.2, 4.1);
    const bg = new THREE.Mesh(new THREE.PlaneGeometry(7.2, 0.8), new THREE.MeshBasicMaterial({ color: 0x0f172a, side: THREE.DoubleSide }));
    bg.position.set(0, 6.2, 0);
    const fill = new THREE.Mesh(new THREE.PlaneGeometry(7.0, 0.56), new THREE.MeshBasicMaterial({ color: 0xd946ef, side: THREE.DoubleSide }));
    fill.position.set(0, 6.2, 0.04); fill.name = 'hpFill';
    g.add(hull, tur, gun, bg, fill);
    g.position.set(0, 0, -92);
    scene.add(g);
    boss = { x: 0, z: -92, hp: 260, maxHp: 260, cd: 1.4, mesh: g };
  }

  function fireTwo(ox, oz, tx, tz, speed) {
    const dx = tx - ox, dz = tz - oz, d = Math.hypot(dx, dz) || 1;
    const mesh = new THREE.Mesh(
      new THREE.PlaneGeometry(3.6, 3.6),
      new THREE.MeshBasicMaterial({ map: cachedShot, transparent: true, side: THREE.DoubleSide })
    );
    mesh.position.set(ox, 3.2, oz);
    scene.add(mesh);
    shots.push({ x: ox, z: oz, vx: (dx / d) * speed, vz: (dz / d) * speed, life: 3.4, mesh });
  }

  window.addEventListener('keydown', e => {
    if (window.gameMode !== 'story' || e.code !== 'Space') return;
    const me = (typeof state !== 'undefined' && typeof myId !== 'undefined' && state.players) ? state.players[myId] : null;
    if (!me) return;
    enemies.forEach(en => { if (en.hp > 0 && Math.hypot(en.x - me.x, en.z - me.z) < 85) en.hp -= 34; });
    if (boss && boss.hp > 0 && Math.hypot(boss.x - me.x, boss.z - me.z) < 85) boss.hp = Math.max(0, boss.hp - 34);
  });

  let prev = performance.now();
  function tick() {
    requestAnimationFrame(tick);
    const now = performance.now(), dt = Math.min((now - prev) / 1000, 0.05);
    prev = now;

    const mode = window.gameMode;
    if (!mode || mode === 'lobby') { hud.style.display = 'none'; return; }

    scrubOldProps();
    const me = (typeof state !== 'undefined' && typeof myId !== 'undefined' && state.players) ? state.players[myId] : null;
    if (me) pushOutOfHouses(me, 4.2);

    if (mode !== 'story') {
      hud.style.display = 'none';
      if (started) { started = false; clearAll(); }
      return;
    }

    if (!started) {
      started = true;
      if (me) { me.x = 0; me.y = 0; me.z = 22; me.hp = me.maxHp || 200; }
      spawn5Notebooks();
    }

    if (typeof state !== 'undefined' && Array.isArray(state.bullets)) {
      state.bullets.forEach(b => {
        if (!b || b.life <= 0) return;
        enemies.forEach(e => { if (e.hp > 0 && Math.hypot(b.x - e.x, b.z - e.z) < 6) { b.life = 0; e.hp -= 50; } });
        if (boss && boss.hp > 0 && Math.hypot(b.x - boss.x, b.z - boss.z) < 7) { b.life = 0; boss.hp = Math.max(0, boss.hp - 35); }
      });
    }

    let alive = 0;
    enemies.forEach(e => {
      if (e.hp <= 0) { e.mesh.visible = false; return; }
      alive++;
      if (me) {
        const dx = me.x - e.x, dz = me.z - e.z, d = Math.hypot(dx, dz) || 1;
        e.x += (dx / d) * 8.5 * dt;
        e.z += (dz / d) * 8.5 * dt;
        pushOutOfHouses(e, 3.6);
        e.mesh.rotation.y = Math.atan2(dx, dz);
        e.cd -= dt;
        if (e.cd <= 0 && d < 185) {
          e.cd = 2.6 + Math.random() * 0.8;
          fireTwo(e.x, e.z, me.x, me.z, 54);
        }
      }
      e.mesh.position.set(e.x, 0, e.z);
      const bar = e.mesh.getObjectByName('hpFill');
      if (bar) bar.scale.x = Math.max(0.01, e.hp / e.maxHp);
    });

    if (alive === 0 && !boss) spawnHistorichka();

    if (boss && boss.hp > 0 && me) {
      const dx = me.x - boss.x, dz = me.z - boss.z, d = Math.hypot(dx, dz) || 1;
      boss.x += (dx / d) * 12 * dt;
      boss.z += (dz / d) * 12 * dt;
      pushOutOfHouses(boss, 4.8);
      boss.mesh.position.set(boss.x, 0, boss.z);
      boss.mesh.rotation.y = Math.atan2(dx, dz);
      const bar = boss.mesh.getObjectByName('hpFill');
      if (bar) bar.scale.x = Math.max(0.01, boss.hp / boss.maxHp);
      boss.cd -= dt;
      if (boss.cd <= 0) {
        boss.cd = 1.65;
        fireTwo(boss.x, boss.z, me.x, me.z, 68);
      }
      if (boss.hp <= 0) boss.mesh.visible = false;
    }

    for (let i = shots.length - 1; i >= 0; i--) {
      const s = shots[i];
      s.life -= dt;
      s.x += s.vx * dt;
      s.z += s.vz * dt;
      s.mesh.position.set(s.x, 3.2, s.z);
      s.mesh.rotation.y += 5 * dt;
      const hitHouse = HOUSE_BOXES.some(([hx, hz, hw, hd]) => Math.abs(s.x - hx) < hw && Math.abs(s.z - hz) < hd);
      const hitMe = me && Math.hypot(s.x - me.x, s.z - me.z) < 4.4;
      if (hitMe && typeof me.hp === 'number') me.hp = Math.max(0, me.hp - 12);
      if (s.life <= 0 || hitHouse || hitMe) {
        if (s.mesh.parent) s.mesh.parent.remove(s.mesh);
        shots.splice(i, 1);
      }
    }

    hud.style.display = 'block';
    hud.textContent = alive > 0
      ? ('Месть историчке • Тетрадки: ' + alive + ' / 5')
      : (boss && boss.hp > 0 ? 'Историчка: ' + boss.hp + ' HP' : 'Историчка повержена');
  }
  tick();
})();

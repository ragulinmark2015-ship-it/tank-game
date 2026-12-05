import re, subprocess, tempfile, os

s = open("index.html", encoding="utf-8").read()

target_end = "function buildPerfectCity(theme)"
pos = s.find(target_end)
if pos == -1:
    print("ERROR: buildPerfectCity not found"); exit(1)

real_school_p2 = """
  // 5. ДЕТАЛИЗИРОВАННЫЙ БАСКЕТБОЛ (СИНИЙ ПОЛ, РАЗМЕТКА И 2 ПОЛНОЦЕННЫЕ 3D-СТОЙКИ С КОЛЬЦАМИ И СЕТКАМИ)
  const blueCourt = new THREE.MeshLambertMaterial({ color: 0x0284c7 });
  const darkBlueZone = new THREE.MeshLambertMaterial({ color: 0x1d4ed8 });
  const rimMat = new THREE.MeshBasicMaterial({ color: 0xf97316 });
  const netMat = new THREE.MeshBasicMaterial({ color: 0xffffff, wireframe: true });

  addMesh(new THREE.Mesh(new THREE.PlaneGeometry(84, 122), blueCourt), 145, 0.07, -140, -Math.PI/2);
  mkLine(80, 1.3, 145, -198); mkLine(80, 1.3, 145, -82);
  mkLine(1.3, 116, 105, -140); mkLine(1.3, 116, 185, -140);
  mkLine(80, 1.3, 145, -140);
  addMesh(new THREE.Mesh(new THREE.RingGeometry(9, 10.4, 28), whiteMat), 145, 0.11, -140, -Math.PI/2);

  [-196, -84].forEach(bz => {
    const dir = bz < -140 ? 1 : -1;
    addMesh(new THREE.Mesh(new THREE.PlaneGeometry(24, 22), darkBlueZone), 145, 0.09, bz + dir * 11, -Math.PI/2);
    const arc = new THREE.Mesh(new THREE.RingGeometry(24, 25.3, 28, 1, 0, Math.PI), whiteMat);
    arc.position.set(145, 0.11, bz + dir * 6); arc.rotation.set(-Math.PI/2, 0, dir > 0 ? 0 : Math.PI);
    scene.add(arc); mapMeshes.push(arc);

    // 3D-модель баскетбольной стойки: опора, защитный мат, выносная консоль, стеклянный щит с рамкой, кольцо и сетка
    const hoop = new THREE.Group();
    hoop.add(Object.assign(new THREE.Mesh(new THREE.BoxGeometry(1.8, 16, 1.8), roofMat), { position: new THREE.Vector3(0, 8, 0) }));
    hoop.add(Object.assign(new THREE.Mesh(new THREE.BoxGeometry(2.4, 6.5, 2.4), darkBlueZone), { position: new THREE.Vector3(0, 3.25, 0) }));
    hoop.add(Object.assign(new THREE.Mesh(new THREE.BoxGeometry(1.4, 1.4, 4.6), roofMat), { position: new THREE.Vector3(0, 14.5, dir * 2.2) }));
    hoop.add(Object.assign(new THREE.Mesh(new THREE.BoxGeometry(12.4, 7.6, 0.4), rimMat), { position: new THREE.Vector3(0, 14.5, dir * 4.4) }));
    hoop.add(Object.assign(new THREE.Mesh(new THREE.BoxGeometry(11.6, 6.8, 0.6), glassMat), { position: new THREE.Vector3(0, 14.5, dir * 4.55) }));
    const rim = new THREE.Mesh(new THREE.TorusGeometry(2.1, 0.28, 10, 24), rimMat);
    rim.rotation.x = Math.PI/2; rim.position.set(0, 12.6, dir * 6.8); hoop.add(rim);
    const net = new THREE.Mesh(new THREE.CylinderGeometry(2.0, 1.3, 2.8, 12, 2, true), netMat);
    net.position.set(0, 11.1, dir * 6.8); hoop.add(net);
    hoop.position.set(145, 0, bz); scene.add(hoop); mapMeshes.push(hoop);
  });

  // 6. ПОЛНОЦЕННЫЙ ФУТБОЛЬНЫЙ СТАДИОН (БЕГОВАЯ ДОРОЖКА, РАЗМЕТКА ШТРАФНЫХ, 3D-ВОРОТА С СЕТКОЙ, ПРОЖЕКТОРЫ И ВОРКАУТ)
  const trackMat = new THREE.MeshLambertMaterial({ color: 0xb45309 });
  const grass1 = new THREE.MeshLambertMaterial({ color: 0x16a34a });
  const grass2 = new THREE.MeshLambertMaterial({ color: 0x15803d });
  addMesh(new THREE.Mesh(new THREE.PlaneGeometry(166, 238), trackMat), 295, 0.055, -130, -Math.PI/2);
  addMesh(new THREE.Mesh(new THREE.PlaneGeometry(142, 214), grass1), 295, 0.065, -130, -Math.PI/2);
  for (let sI = -4; sI <= 4; sI += 2) addMesh(new THREE.Mesh(new THREE.PlaneGeometry(138, 20), grass2), 295, 0.075, -130 + sI * 21, -Math.PI/2);

  mkLine(138, 1.4, 295, -235); mkLine(138, 1.4, 295, -25);
  mkLine(1.4, 210, 226, -130); mkLine(1.4, 210, 364, -130);
  mkLine(138, 1.4, 295, -130);
  addMesh(new THREE.Mesh(new THREE.RingGeometry(17.5, 19.2, 32), whiteMat), 295, 0.11, -130, -Math.PI/2);
  addMesh(new THREE.Mesh(new THREE.CircleGeometry(1.5, 14), whiteMat), 295, 0.12, -130, -Math.PI/2);

  [-235, -25].forEach(gz => {
    const dir = gz < -130 ? 1 : -1;
    mkLine(66, 1.3, 295, gz + dir * 33); mkLine(1.3, 33, 262, gz + dir * 16.5); mkLine(1.3, 33, 328, gz + dir * 16.5);
    mkLine(32, 1.2, 295, gz + dir * 12); mkLine(1.2, 12, 279, gz + dir * 6); mkLine(1.2, 12, 311, gz + dir * 6);
    addMesh(new THREE.Mesh(new THREE.CircleGeometry(1.1, 12), whiteMat), 295, 0.12, gz + dir * 22, -Math.PI/2);

    const g3d = new THREE.Group();
    const pG = new THREE.CylinderGeometry(0.55, 0.55, 10, 10);
    g3d.add(Object.assign(new THREE.Mesh(pG, whiteMat), { position: new THREE.Vector3(-14.5, 5, 0) }));
    g3d.add(Object.assign(new THREE.Mesh(pG, whiteMat), { position: new THREE.Vector3(14.5, 5, 0) }));
    const bar = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.55, 29.8, 10), whiteMat); bar.rotation.z = Math.PI/2; bar.position.set(0, 10, 0); g3d.add(bar);
    const netBox = new THREE.Mesh(new THREE.BoxGeometry(29, 10, 6.2, 10, 4, 3), netMat); netBox.position.set(0, 5, -dir * 3.1); g3d.add(netBox);
    g3d.position.set(295, 0, gz); scene.add(g3d); mapMeshes.push(g3d);
  });

  // 4 мачты прожекторов стадиона и трибуны
  addMesh(new THREE.Mesh(new THREE.BoxGeometry(24, 18, 196), roofMat), 392, 9, -130);
  obstacles.push({ x: 392, z: -130, hw: 13, hd: 99, roofY: 18 });
  [[212, -245], [378, -245], [212, -15], [378, -15]].forEach(([lx, lz]) => {
    addMesh(new THREE.Mesh(new THREE.CylinderGeometry(0.8, 1.2, 42, 8), metalMat), lx, 21, lz);
    addMesh(new THREE.Mesh(new THREE.BoxGeometry(9, 4.5, 2.5), whiteMat), lx, 42, lz);
  });

  // Воркаут-площадка (турники и брусья рядом со стадионом)
  addMesh(new THREE.Mesh(new THREE.PlaneGeometry(42, 34), blueCourt), 145, 0.07, -55, -Math.PI/2);
  [132, 145, 158].forEach(wx => {
    addMesh(new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.35, 9, 8), metalMat), wx, 4.5, -55);
    addMesh(new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.35, 9, 8), metalMat), wx + 8, 4.5, -55);
    addMesh(new THREE.Mesh(new THREE.CylinderGeometry(0.25, 0.25, 8.2, 8), rimMat), wx + 4, 8.8, -55, 0, 0, Math.PI/2);
  });

  // 7. СОВРЕМЕННЫЙ ЖК «ЧИСТОЕ НЕБО» И ДЕТСКИЕ ПЛОЩАДКИ ВО ДВОРАХ
  const jkCols = [0x0284c7, 0xea580c, 0x0d9488, 0x2563eb];
  let jkI = 0;
  [-680, -320, 320, 680].forEach(hx => [-680, 310, 680].forEach(hz => {
    const h = 68 + (jkI % 3) * 24;
    const accM = new THREE.MeshLambertMaterial({ color: jkCols[jkI % 4] });
    addMesh(new THREE.Mesh(new THREE.BoxGeometry(56, h, 38), whiteMat), hx, h/2, hz);
    addMesh(new THREE.Mesh(new THREE.BoxGeometry(58, h - 6, 14), accM), hx, h/2, hz);
    addMesh(new THREE.Mesh(new THREE.BoxGeometry(60, 3, 42), roofMat), hx, h + 1.5, hz);
    for (let fy = 12; fy < h - 6; fy += 14) addMesh(new THREE.Mesh(new THREE.BoxGeometry(56.6, 5.5, 38.6), glassMat), hx, fy, hz);
    obstacles.push({ x: hx, z: hz, hw: 30, hd: 21, roofY: h });

    // Детская площадка (горка, качели, песочница) рядом с домом
    addMesh(new THREE.Mesh(new THREE.PlaneGeometry(34, 26), blueCourt), hx, 0.07, hz + 44, -Math.PI/2);
    addMesh(new THREE.Mesh(new THREE.BoxGeometry(10, 1.2, 10), busMat), hx - 8, 0.6, hz + 44);
    addMesh(new THREE.Mesh(new THREE.BoxGeometry(6, 7, 6), rimMat), hx + 7, 3.5, hz + 44);
    jkI++;
  }));

  const tM = new THREE.MeshLambertMaterial({ color: 0x78350f }), lM = new THREE.MeshLambertMaterial({ color: 0x15803d });
  for (let t = 0; t < 65; t++) {
    const tx = ((t * 277) % 1950) - 975, tz = ((t * 359) % 1950) - 975;
    if (Math.abs(tx) < 260 && Math.abs(tz) < 280) continue;
    addMesh(new THREE.Mesh(new THREE.CylinderGeometry(1.1, 1.5, 10, 6), tM), tx, 5, tz);
    addMesh(new THREE.Mesh(new THREE.DodecahedronGeometry(7.5, 0), lM), tx, 13, tz);
  }

  addBox(0, 1200, 2420, 8, 20, 0x1e293b); addBox(0, -1200, 2420, 8, 20, 0x1e293b);
  addBox(-1200, 0, 8, 2420, 20, 0x1e293b); addBox(1200, 0, 8, 2420, 20, 0x1e293b);
  if (typeof window.triggerSchoolBellAndKids === 'function') setTimeout(() => window.triggerSchoolBellAndKids(), 1200);
}
"""

s = s[:pos] + real_school_p2 + "\n" + s[pos:]

scripts = re.findall(r'<script\b[^>]*>([\s\S]*?)</script>', s, re.I)
for idx, sc in enumerate(scripts):
    tf = tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8')
    tf.write(sc); tf.close()
    r = subprocess.run(['node', '--check', tf.name], capture_output=True, text=True)
    os.remove(tf.name)
    if r.returncode != 0:
        print(f"SCRIPT #{idx} ERR:", r.stderr); exit(1)

open("index.html", "w", encoding="utf-8").write(s)
print("STEP 2 OK: FULL REAL-LIFE SCHOOL CAMPUS, 2 BASKETBALL HOOPS, 3D GOALS, WORKOUT & JK CHISTOE NEBO VERIFIED!")

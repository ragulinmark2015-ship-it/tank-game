s = open("index.html", encoding="utf-8").read()

a = s.find("function buildGiantBrCity() {")
b = s.find("function buildPerfectCity(theme)", a)
if a == -1 or b == -1:
    print("ERROR: buildGiantBrCity not found"); exit(1)

real_school_p1 = """function buildGiantBrCity() {
  clearMap();
  if (typeof cityCars !== 'undefined') cityCars.length = 0;
  if (typeof grid !== 'undefined' && grid) { scene.remove(grid); grid = null; }
  if (typeof floor !== 'undefined' && floor) floor.scale.set(9.5, 9.5, 1);

  scene.background = new THREE.Color(0x38bdf8);
  scene.fog = new THREE.Fog(0xbae6fd, 600, 2200);
  if (typeof floorMat !== 'undefined') { floorMat.color.setHex(0x4d7c0f); floorMat.roughness = 0.85; }

  const roadMat = new THREE.MeshLambertMaterial({ color: 0x1e293b });
  const sidewalkMat = new THREE.MeshLambertMaterial({ color: 0x94a3b8 });
  const brickMat = new THREE.MeshLambertMaterial({ color: 0x9a3412 });
  const whiteMat = new THREE.MeshBasicMaterial({ color: 0xffffff });
  const roofMat = new THREE.MeshLambertMaterial({ color: 0x0f172a });
  const glassMat = new THREE.MeshBasicMaterial({ color: 0x7dd3fc });
  const metalMat = new THREE.MeshLambertMaterial({ color: 0x475569 });
  const woodMat = new THREE.MeshLambertMaterial({ color: 0x78350f });
  const busMat = new THREE.MeshLambertMaterial({ color: 0xfacc15 });

  const addMesh = (m, x, y, z, rx=0, ry=0, rz=0) => {
    m.position.set(x, y, z); m.rotation.set(rx, ry, rz);
    scene.add(m); mapMeshes.push(m); return m;
  };
  const mkLine = (w, d, x, z, y=0.11) => addMesh(new THREE.Mesh(new THREE.PlaneGeometry(w, d), whiteMat), x, y, z, -Math.PI/2);

  // 1. ГОРОДСКИЕ ДОРОГИ, ТРОТУАРЫ И ПЕШЕХОДНЫЕ ПЕРЕХОДЫ («ЗЕБРА»)
  [-480, 0, 480].forEach(p => {
    addMesh(new THREE.Mesh(new THREE.PlaneGeometry(48, 2300), roadMat), p, 0.04, 0, -Math.PI/2);
    addMesh(new THREE.Mesh(new THREE.PlaneGeometry(2300, 48), roadMat), 0, 0.05, p, -Math.PI/2);
  });
  // Пешеходный переход «зебра» перед школой (z=0) и светофоры
  for (let zStripe = -18; zStripe <= 18; zStripe += 6) {
    mkLine(4.2, 22, zStripe, 0, 0.08);
  }
  [[-26, -26], [26, 26]].forEach(([sx, sz]) => {
    addMesh(new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.35, 11, 8), metalMat), sx, 5.5, sz);
    addMesh(new THREE.Mesh(new THREE.BoxGeometry(1.4, 3.6, 1.4), roofMat), sx, 9.5, sz);
    addMesh(new THREE.Mesh(new THREE.CircleGeometry(0.45, 10), new THREE.MeshBasicMaterial({ color: 0xef4444 })), sx, 10.5, sz + 0.75);
    addMesh(new THREE.Mesh(new THREE.CircleGeometry(0.45, 10), new THREE.MeshBasicMaterial({ color: 0x22c55e })), sx, 8.5, sz + 0.75);
  });

  // 2. ДЕТАЛИЗИРОВАННАЯ ШКОЛА №1 (П-ОБРАЗНОЕ ЗДАНИЕ, КРЫЛЬЦО, ОКНА, ЧАСЫ, ЗАБОР)
  addMesh(new THREE.Mesh(new THREE.BoxGeometry(144, 38, 56), brickMat), 0, 19, -180);
  obstacles.push({ x: 0, z: -180, hw: 73, hd: 29, roofY: 38 });
  [-54, 54].forEach(wx => {
    addMesh(new THREE.Mesh(new THREE.BoxGeometry(36, 34, 48), brickMat), wx, 17, -140);
    obstacles.push({ x: wx, z: -140, hw: 19, hd: 25, roofY: 34 });
  });
  addMesh(new THREE.Mesh(new THREE.BoxGeometry(150, 3, 62), roofMat), 0, 39.5, -180);
  // Ступени крыльца, козырёк, двери, колонны и часы
  addMesh(new THREE.Mesh(new THREE.BoxGeometry(38, 1.5, 18), sidewalkMat), 0, 0.75, -145);
  addMesh(new THREE.Mesh(new THREE.BoxGeometry(30, 3, 12), whiteMat), 0, 1.5, -148);
  addMesh(new THREE.Mesh(new THREE.BoxGeometry(36, 2.2, 14), roofMat), 0, 14, -147);
  addMesh(new THREE.Mesh(new THREE.BoxGeometry(14, 10, 1.5), woodMat), 0, 6.5, -151.5);
  [-14, -6, 6, 14].forEach(cx => addMesh(new THREE.Mesh(new THREE.CylinderGeometry(1.2, 1.4, 13, 10), whiteMat), cx, 7.5, -141));
  addMesh(new THREE.Mesh(new THREE.CylinderGeometry(7.5, 7.5, 1.2, 24), new THREE.MeshBasicMaterial({ color: 0xfef08a })), 0, 30, -151.5, Math.PI/2);
  [-58, -44, -30, 30, 44, 58].forEach(wx => [9, 19, 29].forEach(wy => addMesh(new THREE.Mesh(new THREE.BoxGeometry(7.2, 5.6, 0.8), glassMat), wx, wy, -151.7)));

  // 3. ШКОЛЬНЫЙ ДВОР, ПЛОЩАДКА ДЛЯ ЛИНЕЙКИ, СКАМЕЙКИ, ФОНАРИ И ЗАБОР
  addMesh(new THREE.Mesh(new THREE.PlaneGeometry(180, 115), sidewalkMat), 0, 0.06, -82);
  addMesh(new THREE.Mesh(new THREE.CylinderGeometry(0.4, 0.5, 24, 8), whiteMat), -26, 12, -90);
  addMesh(new THREE.Mesh(new THREE.BoxGeometry(8, 4.5, 0.4), busMat), -22, 21, -90);
  // Скамейки и уличные фонари во дворе
  [-45, 45].forEach(bx => [-105, -70, -40].forEach(bz => {
    addMesh(new THREE.Mesh(new THREE.BoxGeometry(8, 1.2, 2.5), woodMat), bx, 1.4, bz);
    addMesh(new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.45, 14, 8), metalMat), bx + (bx < 0 ? -6 : 6), 7, bz);
    addMesh(new THREE.Mesh(new THREE.SphereGeometry(1.1, 8, 8), new THREE.MeshBasicMaterial({ color: 0xfef08a })), bx + (bx < 0 ? -6 : 6), 14.2, bz);
  }));
  // Ограждение территории школы (забор с воротами)
  addMesh(new THREE.Mesh(new THREE.BoxGeometry(190, 4.5, 1.2), metalMat), -125, 2.25, -26);
  addMesh(new THREE.Mesh(new THREE.BoxGeometry(190, 4.5, 1.2), metalMat), 125, 2.25, -26);

  // 4. ПАРКОВКА, ШКОЛЬНЫЕ АВТОБУСЫ И ОСТАНОВКА С ПАВИЛЬОНОМ (СЛЕВА)
  addMesh(new THREE.Mesh(new THREE.PlaneGeometry(116, 156), roadMat), -165, 0.06, -130);
  const cCols = [0xef4444, 0x3b82f6, 0xe2e8f0, 0x10b981];
  for (let sl = 0; sl < 6; sl++) {
    const pz = -190 + sl * 24;
    mkLine(34, 1.2, -180, pz - 11, 0.09);
    if (sl < 3) {
      addMesh(new THREE.Mesh(new THREE.BoxGeometry(24, 8.5, 9.5), busMat), -180, 4.6, pz);
      addMesh(new THREE.Mesh(new THREE.BoxGeometry(20, 2.8, 9.8), glassMat), -180, 6.2, pz);
      obstacles.push({ x: -180, z: pz, hw: 12.5, hd: 5.5, roofY: 9 });
    } else {
      addMesh(new THREE.Mesh(new THREE.BoxGeometry(13, 4.5, 6.5), new THREE.MeshLambertMaterial({ color: cCols[sl % 4] })), -182, 2.4, pz);
      obstacles.push({ x: -182, z: pz, hw: 7, hd: 4, roofY: 5 });
    }
  }
  // Автобусная остановка с крышей и скамейкой у дороги
  addMesh(new THREE.Mesh(new THREE.BoxGeometry(16, 7, 1), glassMat), -65, 3.5, -28);
  addMesh(new THREE.Mesh(new THREE.BoxGeometry(17, 0.8, 6), roofMat), -65, 7.2, -26);
  addMesh(new THREE.Mesh(new THREE.BoxGeometry(12, 1.1, 2), woodMat), -65, 1.3, -26.5);
"""

s = s[:a] + real_school_p1 + s[b:]
open("index.html", "w", encoding="utf-8").write(s)
print("STEP 1 OK: REALISTIC SCHOOL, COURTYARD, ZEBRA, TRAFFIC LIGHTS, BUS STOP & PARKING!")

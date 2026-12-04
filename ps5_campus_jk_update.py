import re, subprocess, tempfile, os

s = open("index.html", encoding="utf-8").read()

a = s.find("function buildGiantBrCity() {")
b = s.find("function buildPerfectCity(theme)", a)
if a == -1 or b == -1:
    print("ERROR: buildGiantBrCity not found"); exit(1)

ps5_school_code = """function buildGiantBrCity() {
  clearMap();
  if (typeof cityCars !== 'undefined') cityCars.length = 0;
  if (typeof grid !== 'undefined' && grid) { scene.remove(grid); grid = null; }
  if (typeof floor !== 'undefined' && floor) floor.scale.set(9.0, 9.0, 1);

  // Атмосфера PS5: кристально чистое голубое небо и мягкая воздушная перспектива
  scene.background = new THREE.Color(0x0ea5e9);
  scene.fog = new THREE.Fog(0xbae6fd, 550, 2100);
  if (typeof floorMat !== 'undefined') { floorMat.color.setHex(0x3f6212); floorMat.roughness = 0.85; }

  const roadMat = new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.75 });
  const blueCourtMat = new THREE.MeshStandardMaterial({ color: 0x0284c7, roughness: 0.45 });
  const darkBlueFloorMat = new THREE.MeshStandardMaterial({ color: 0x1d4ed8, roughness: 0.5 });
  const brickMat = new THREE.MeshStandardMaterial({ color: 0x9a3412, roughness: 0.7 });
  const whiteMat = new THREE.MeshStandardMaterial({ color: 0xf8fafc, roughness: 0.4 });
  const roofMat = new THREE.MeshStandardMaterial({ color: 0x0f172a, roughness: 0.6 });
  const glassMat = new THREE.MeshStandardMaterial({ color: 0x7dd3fc, emissive: 0x38bdf8, emissiveIntensity: 0.25, roughness: 0.15 });
  const grassFieldMat = new THREE.MeshStandardMaterial({ color: 0x16a34a, roughness: 0.8 });
  const stripeGrassMat = new THREE.MeshStandardMaterial({ color: 0x15803d, roughness: 0.8 });
  const busMat = new THREE.MeshStandardMaterial({ color: 0xfacc15, roughness: 0.35 });
  const orangeRimMat = new THREE.MeshBasicMaterial({ color: 0xf97316 });

  // Сетка широких дорог с разделительной разметкой
  [-480, 0, 480].forEach(pos => {
    const r1 = new THREE.Mesh(new THREE.PlaneGeometry(46, 2300), roadMat); r1.rotation.x = -Math.PI / 2; r1.position.set(pos, 0.04, 0); scene.add(r1); mapMeshes.push(r1);
    const r2 = new THREE.Mesh(new THREE.PlaneGeometry(2300, 46), roadMat); r2.rotation.x = -Math.PI / 2; r2.position.set(0, 0.05, pos); scene.add(r2); mapMeshes.push(r2);
  });

  // =========================================================================
  // 1. ДЕТАЛИЗИРОВАННАЯ П-ОБРАЗНАЯ ШКОЛА (ЦЕНТР)
  // =========================================================================
  const sg = new THREE.Group();
  const cw = new THREE.Mesh(new THREE.BoxGeometry(140, 38, 56), brickMat); cw.position.set(0, 19, -175); sg.add(cw);
  obstacles.push({ x: 0, z: -175, hw: 71, hd: 29, roofY: 38 });
  [-52, 52].forEach(wx => {
    const sw = new THREE.Mesh(new THREE.BoxGeometry(36, 34, 48), brickMat); sw.position.set(wx, 17, -135); sg.add(sw);
    obstacles.push({ x: wx, z: -135, hw: 19, hd: 25, roofY: 34 });
  });
  const mr = new THREE.Mesh(new THREE.BoxGeometry(146, 3, 62), roofMat); mr.position.set(0, 39.5, -175); sg.add(mr);
  const porch = new THREE.Mesh(new THREE.BoxGeometry(34, 3, 14), whiteMat); porch.position.set(0, 1.5, -142); sg.add(porch);
  const canopy = new THREE.Mesh(new THREE.BoxGeometry(36, 2.2, 14), roofMat); canopy.position.set(0, 14, -142); sg.add(canopy);
  const doors = new THREE.Mesh(new THREE.BoxGeometry(14, 10, 1.5), new THREE.MeshStandardMaterial({ color: 0x451a03 })); doors.position.set(0, 6.5, -146.5); sg.add(doors);
  [-14, -6, 6, 14].forEach(cx => { const col = new THREE.Mesh(new THREE.CylinderGeometry(1.3, 1.5, 13, 12), whiteMat); col.position.set(cx, 7.5, -136); sg.add(col); });
  const clk = new THREE.Mesh(new THREE.CylinderGeometry(7.5, 7.5, 1.2, 24), new THREE.MeshBasicMaterial({ color: 0xfef08a })); clk.rotation.x = Math.PI / 2; clk.position.set(0, 30, -146.5); sg.add(clk);
  [-56, -42, -28, 28, 42, 56].forEach(wx => [9, 19, 29].forEach(wy => { const w = new THREE.Mesh(new THREE.BoxGeometry(7, 5.5, 0.8), glassMat); w.position.set(wx, wy, -146.7); sg.add(w); }));
  scene.add(sg); mapMeshes.push(sg);

  // =========================================================================
  // 2. СИНИЙ ПОЛ ШКОЛЬНОГО ДВОРА И ДЕТАЛИЗИРОВАННОЕ БАСКЕТБОЛЬНОЕ ПОЛЕ (PS5)
  // =========================================================================
  // Синий резиновый спортивный пол во дворе школы
  const blueYard = new THREE.Mesh(new THREE.PlaneGeometry(174, 114), darkBlueFloorMat);
  blueYard.rotation.x = -Math.PI / 2; blueYard.position.set(0, 0.06, -65);
  scene.add(blueYard); mapMeshes.push(blueYard);

  // Флагшток с флагом школы
  const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.4, 0.5, 24, 10), whiteMat); pole.position.set(-24, 12, -75); scene.add(pole); mapMeshes.push(pole);
  const flag = new THREE.Mesh(new THREE.BoxGeometry(8, 4.5, 0.4), busMat); flag.position.set(-20, 21, -75); scene.add(flag); mapMeshes.push(flag);

  // Детализированное баскетбольное поле с синим покрытием, разметкой, дугами и щитами
  const bCourt = new THREE.Mesh(new THREE.PlaneGeometry(82, 120), blueCourtMat);
  bCourt.rotation.x = -Math.PI / 2; bCourt.position.set(145, 0.07, -140);
  scene.add(bCourt); mapMeshes.push(bCourt);

  // Белый контур и центральный круг баскетбольной площадки
  const bCenterRing = new THREE.Mesh(new THREE.RingGeometry(9, 10.5, 32), whiteMat);
  bCenterRing.rotation.x = -Math.PI / 2; bCenterRing.position.set(145, 0.09, -140);
  scene.add(bCenterRing); mapMeshes.push(bCenterRing);

  const bMidLine = new THREE.Mesh(new THREE.PlaneGeometry(80, 1.2), whiteMat);
  bMidLine.rotation.x = -Math.PI / 2; bMidLine.position.set(145, 0.09, -140);
  scene.add(bMidLine); mapMeshes.push(bMidLine);

  // Баскетбольные стойки, прозрачные щиты, оранжевые кольца и штрафные зоны
  [-194, -86].forEach(bz => {
    const dir = bz < -140 ? 1 : -1;
    const keyZone = new THREE.Mesh(new THREE.PlaneGeometry(24, 22), darkBlueFloorMat);
    keyZone.rotation.x = -Math.PI / 2; keyZone.position.set(145, 0.08, bz + dir * 11);
    scene.add(keyZone); mapMeshes.push(keyZone);

    const arc = new THREE.Mesh(new THREE.RingGeometry(24, 25.2, 32, 1, 0, Math.PI), whiteMat);
    arc.rotation.x = -Math.PI / 2; arc.rotation.z = dir > 0 ? 0 : Math.PI;
    arc.position.set(145, 0.09, bz + dir * 6);
    scene.add(arc); mapMeshes.push(arc);

    const post = new THREE.Mesh(new THREE.BoxGeometry(1.6, 15, 1.6), roofMat);
    post.position.set(145, 7.5, bz); scene.add(post); mapMeshes.push(post);

    const arm = new THREE.Mesh(new THREE.BoxGeometry(1.2, 1.2, 4), roofMat);
    arm.position.set(145, 13.5, bz + dir * 2); scene.add(arm); mapMeshes.push(arm);

    const board = new THREE.Mesh(new THREE.BoxGeometry(11, 6.5, 0.6), glassMat);
    board.position.set(145, 13.5, bz + dir * 4); scene.add(board); mapMeshes.push(board);

    const rim = new THREE.Mesh(new THREE.TorusGeometry(1.8, 0.25, 10, 24), orangeRimMat);
    rim.rotation.x = Math.PI / 2; rim.position.set(145, 11.8, bz + dir * 5.8);
    scene.add(rim); mapMeshes.push(rim);
  });

  // =========================================================================
  // 3. ФУТБОЛЬНЫЙ СТАДИОН С ПОЛОСАТЫМ ГАЗОНОМ И ПРОЖЕКТОРАМИ
  // =========================================================================
  const fld = new THREE.Mesh(new THREE.PlaneGeometry(144, 216), grassFieldMat);
  fld.rotation.x = -Math.PI / 2; fld.position.set(285, 0.06, -130);
  scene.add(fld); mapMeshes.push(fld);

  for (let sIdx = -4; sIdx <= 4; sIdx += 2) {
    const stripe = new THREE.Mesh(new THREE.PlaneGeometry(140, 20), stripeGrassMat);
    stripe.rotation.x = -Math.PI / 2; stripe.position.set(285, 0.07, -130 + sIdx * 21);
    scene.add(stripe); mapMeshes.push(stripe);
  }

  const cr = new THREE.Mesh(new THREE.RingGeometry(18, 20.5, 32), whiteMat);
  cr.rotation.x = -Math.PI / 2; cr.position.set(285, 0.09, -130);
  scene.add(cr); mapMeshes.push(cr);

  [-234, -26].forEach(gz => {
    const g = new THREE.Mesh(new THREE.BoxGeometry(28, 9.5, 5), whiteMat);
    g.position.set(285, 4.75, gz); scene.add(g); mapMeshes.push(g);
  });

  const st = new THREE.Mesh(new THREE.BoxGeometry(24, 18, 196), roofMat);
  st.position.set(372, 9, -130); scene.add(st); mapMeshes.push(st);
  obstacles.push({ x: 372, z: -130, hw: 13, hd: 99, roofY: 18 });

  // =========================================================================
  // 4. ПАРКОВКА С РАЗМЕТКОЙ, АВТОБУСАМИ И АВТОМОБИЛЯМИ
  // =========================================================================
  const pk = new THREE.Mesh(new THREE.PlaneGeometry(114, 154), roadMat);
  pk.rotation.x = -Math.PI / 2; pk.position.set(-165, 0.06, -130);
  scene.add(pk); mapMeshes.push(pk);

  const cCols = [0xef4444, 0x3b82f6, 0xe2e8f0, 0x10b981];
  for (let sl = 0; sl < 6; sl++) {
    const pz = -190 + sl * 24;
    const ln = new THREE.Mesh(new THREE.PlaneGeometry(34, 1.2), whiteMat);
    ln.rotation.x = -Math.PI / 2; ln.position.set(-180, 0.08, pz - 11);
    scene.add(ln); mapMeshes.push(ln);
    if (sl < 3) {
      const b = new THREE.Group();
      const bb = new THREE.Mesh(new THREE.BoxGeometry(24, 8.5, 9.5), busMat); bb.position.y = 4.6; b.add(bb);
      const bw = new THREE.Mesh(new THREE.BoxGeometry(20, 2.8, 9.8), glassMat); bw.position.y = 6.2; b.add(bw);
      b.position.set(-180, 0, pz); scene.add(b); mapMeshes.push(b);
      obstacles.push({ x: -180, z: pz, hw: 12.5, hd: 5.5, roofY: 9 });
    } else {
      const c = new THREE.Mesh(new THREE.BoxGeometry(13, 4.5, 6.5), new THREE.MeshStandardMaterial({ color: cCols[sl % 4], roughness: 0.3 }));
      c.position.set(-182, 2.4, pz); scene.add(c); mapMeshes.push(c);
      obstacles.push({ x: -182, z: pz, hw: 7, hd: 4, roofY: 5 });
    }
  }

  // =========================================================================
  // 5. СОВРЕМЕННЫЙ ЖК «ЧИСТОЕ НЕБО» (НОВОСТРОЙКИ РЯДОМ СО ШКОЛОЙ)

// =========================================================================
const jkAccentCols = [0x0284c7, 0xea580c, 0x0d9488, 0x2563eb];
let jkIdx = 0;
[-680, -320, 320, 680].forEach(hx => [-680, 300, 680].forEach(hz => {
const towerH = 68 + (jkIdx % 3) * 24; // Высотные новостройки 12–18 этажей
const accMat = new THREE.MeshStandardMaterial({ color: jkAccentCols[jkIdx % 4], roughness: 0.5 });
const jkGroup = new THREE.Group();
// Белоснежный фасад новостройки ЖК «Чистое Небо»
const body = new THREE.Mesh(new THREE.BoxGeometry(56, towerH, 38), whiteMat);
body.position.y = towerH / 2; jkGroup.add(body);
// Цветные архитектурные вставки по бокам и козырёк крыши
const sideStripe = new THREE.Mesh(new THREE.BoxGeometry(58, towerH - 6, 14), accMat);
sideStripe.position.y = towerH / 2; jkGroup.add(sideStripe);
const roofCap = new THREE.Mesh(new THREE.BoxGeometry(60, 3, 42), roofMat);
roofCap.position.y = towerH + 1.5; jkGroup.add(roofCap);
// Панорамное остекление этажей
for (let fy = 12; fy < towerH - 6; fy += 14) {
const winBand = new THREE.Mesh(new THREE.BoxGeometry(56.6, 5.5, 38.6), glassMat);
winBand.position.y = fy; jkGroup.add(winBand);
}
jkGroup.position.set(hx, 0, hz);
scene.add(jkGroup); mapMeshes.push(jkGroup);
obstacles.push({ x: hx, z: hz, hw: 30, hd: 21, roofY: towerH });
jkIdx++;
}));
// Благоустройство и деревья по периметру ЖК «Чистое Небо»
const tM = new THREE.MeshStandardMaterial({ color: 0x78350f }), lM = new THREE.MeshStandardMaterial({ color: 0x15803d });
for (let t = 0; t < 65; t++) {
const tx = ((t * 277) % 1950) - 975, tz = ((t * 359) % 1950) - 975;
if (Math.abs(tx) < 250 && Math.abs(tz) < 270) continue;
const tr = new THREE.Mesh(new THREE.CylinderGeometry(1.1, 1.5, 10, 8), tM); tr.position.set(tx, 5, tz); scene.add(tr); mapMeshes.push(tr);
const cr2 = new THREE.Mesh(new THREE.DodecahedronGeometry(7.5, 0), lM); cr2.position.set(tx, 13, tz); scene.add(cr2); mapMeshes.push(cr2);
}
addBox(0, 1200, 2420, 8, 20, 0x1e293b); addBox(0, -1200, 2420, 8, 20, 0x1e293b);
addBox(-1200, 0, 8, 2420, 20, 0x1e293b); addBox(1200, 0, 8, 2420, 20, 0x1e293b);
if (typeof window.triggerSchoolBellAndKids === 'function') setTimeout(() => window.triggerSchoolBellAndKids(), 1200);
}
"""
s = s[:a] + ps5_school_code + s[b:]
scripts = re.findall(r'<script\b[^>]>([\s\S]?)', s, re.I)
for idx, sc in enumerate(scripts):
tf = tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8')
tf.write(sc); tf.close()
r = subprocess.run(['node', '--check', tf.name], capture_output=True, text=True)
os.remove(tf.name)
if r.returncode != 0:
print(f"SCRIPT #{idx} ERR:", r.stderr); exit(1)
open("index.html", "w", encoding="utf-8").write(s)
print("PS5 BLUE COURT, DETAILED BASKETBALL/FOOTBALL FIELDS & JK CHISTOE NEBO READY!")

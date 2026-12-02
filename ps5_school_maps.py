s = open("index.html", encoding="utf-8").read()

# Включаем улучшенные тени и освещение для красивой картинки
s = s.replace("renderer.shadowMap.enabled = true;", "renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap; renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.15;")

ps5_maps = """
function addBuilding(x, z, w, d, h, wallCol, roofCol) {
  addBox(x, z, w, d, h, wallCol);
  const roof = new THREE.Mesh(new THREE.BoxGeometry(w + 1.5, 1.5, d + 1.5), new THREE.MeshStandardMaterial({ color: roofCol, roughness: 0.6 }));
  roof.position.set(x, h + 0.75, z); scene.add(roof); mapMeshes.push(roof);
  const winMat = new THREE.MeshBasicMaterial({ color: 0xfef08a });
  for (let wx = -w/2 + 5; wx <= w/2 - 5; wx += 9) {
    for (let wy = 4; wy <= h - 3; wy += 5.5) {
      const win = new THREE.Mesh(new THREE.BoxGeometry(3.2, 2.6, d + 0.3), winMat);
      win.position.set(x + wx, wy, z); scene.add(win); mapMeshes.push(win);
    }
  }
}
function buildSchoolYard() {
  floorMat.color.setHex(0x334155); floorMat.roughness = 0.7;
  scene.background.setHex(0x0c4a6e); scene.fog.color.setHex(0x0c4a6e); scene.fog.near = 90; scene.fog.far = 290;
  updateGrid(0x475569, 0x1e293b);
  // Главное здание школы с окнами
  addBuilding(0, -118, 150, 26, 22, 0xd97706, 0x7c2d12);
  // Жилые дома по краям двора
  addBuilding(-112, -55, 34, 42, 26, 0x64748b, 0x1e293b);
  addBuilding( 112, -55, 34, 42, 26, 0x64748b, 0x1e293b);
  addBuilding(-112,  55, 34, 42, 24, 0x475569, 0x0f172a);
  addBuilding( 112,  55, 34, 42, 24, 0x475569, 0x0f172a);
  // Футбольное поле в центре двора с разметкой и воротами
  const field = new THREE.Mesh(new THREE.PlaneGeometry(90, 120), new THREE.MeshStandardMaterial({ color: 0x16a34a, roughness: 0.85 }));
  field.rotation.x = -Math.PI / 2; field.position.set(0, 0.04, 15); field.receiveShadow = true; scene.add(field); mapMeshes.push(field);
  const lineMat = new THREE.MeshBasicMaterial({ color: 0xffffff });
  const midLine = new THREE.Mesh(new THREE.PlaneGeometry(90, 0.8), lineMat);
  midLine.rotation.x = -Math.PI / 2; midLine.position.set(0, 0.06, 15); scene.add(midLine); mapMeshes.push(midLine);
  const ring = new THREE.Mesh(new THREE.RingGeometry(11, 11.8, 32), lineMat);
  ring.rotation.x = -Math.PI / 2; ring.position.set(0, 0.06, 15); scene.add(ring); mapMeshes.push(ring);
  // Футбольные ворота (сверху и снизу поля)
  addBox(0, -45, 18, 2.5, 5, 0xffffff); addBox(0, 75, 18, 2.5, 5, 0xffffff);
  // Забор по периметру
  addBox(0, 145, 300, 4, 6, 0x1e293b); addBox(0, -145, 300, 4, 6, 0x1e293b);
  addBox(-145, 0, 4, 300, 6, 0x1e293b); addBox(145, 0, 4, 300, 6, 0x1e293b);
}
function buildSchoolClass() {
  floorMat.color.setHex(0x92400e); floorMat.roughness = 0.45;
  scene.background.setHex(0x1e1b4b); scene.fog.color.setHex(0x1e1b4b); scene.fog.near = 90; scene.fog.far = 290;
  updateGrid(0xb45309, 0x78350f);
  addBox(0, -140, 290, 8, 18, 0xfef3c7); addBox(0, 140, 290, 8, 18, 0xfef3c7);
  addBox(-140, 0, 8, 290, 18, 0xfef3c7); addBox(140, 0, 8, 290, 18, 0xfef3c7);
  // Огромная школьная доска и учительский стол
  addBox(0, -134, 70, 2, 11, 0x064e3b);
  addBox(0, -115, 26, 10, 4.5, 0x451a03);
  // Аккуратные ряды парт (с широкими проездами для танков)
  for (let x = -75; x <= 75; x += 50) {
    for (let z = -65; z <= 65; z += 45) {
      if (Math.abs(x) < 30 && Math.abs(z) < 30) continue;
      addBox(x, z, 18, 9, 3.2, 0xd97706);
    }
  }
}
function buildSchoolRoof() {
  floorMat.color.setHex(0x1e293b); floorMat.roughness = 0.5;
  scene.background.setHex(0x020617); scene.fog.color.setHex(0x020617); scene.fog.near = 90; scene.fog.far = 290;
  updateGrid(0x38bdf8, 0x0f172a);
  addBox(0, -142, 290, 6, 5, 0x64748b); addBox(0, 142, 290, 6, 5, 0x64748b);
  addBox(-142, 0, 6, 290, 6, 0x64748b); addBox(142, 0, 6, 290, 6, 0x64748b);
  [[-65,-65],[65,-65],[-65,65],[65,65]].forEach(([vx,vz]) => {
    addBox(vx, vz, 16, 16, 7, 0x475569);
    addBox(vx, vz, 12, 12, 8.5, 0x38bdf8);
  });
}
function buildHistoryCabinet() {
  floorMat.color.setHex(0x451a03); floorMat.roughness = 0.35;
  scene.background.setHex(0x271005); scene.fog.color.setHex(0x271005); scene.fog.near = 100; scene.fog.far = 300;
  updateGrid(0xfacc15, 0x78350f);
  // Стены большого зала истории с книжными шкафами
  addBox(0, -142, 290, 8, 22, 0x78350f); addBox(0, 142, 290, 8, 22, 0x78350f);
  addBox(-142, 0, 8, 290, 22, 0x78350f); addBox(142, 0, 8, 290, 22, 0x78350f);
  // Парадная красная ковровая дорожка к столу Исторички
  const carpet = new THREE.Mesh(new THREE.PlaneGeometry(28, 240), new THREE.MeshStandardMaterial({ color: 0xb91c1c, roughness: 0.8 }));
  carpet.rotation.x = -Math.PI / 2; carpet.position.set(0, 0.05, 0); scene.add(carpet); mapMeshes.push(carpet);
  // Гигантский учительский стол Исторички и мраморные колонны
  addBox(0, -108, 48, 16, 6, 0x451a03);
  [[-65,-65],[65,-65],[-65,20],[65,20]].forEach(([cx,cz]) => addCyl(cx, cz, 4.5, 22, 0xfef3c7));
}
"""

s = s.replace("const MAPS = {", ps5_maps + "\nconst MAPS = {\n  1: { name: 'Школьный двор и футбольное поле', build: buildSchoolYard },\n  2: { name: 'Школьные классы', build: buildSchoolClass },\n  3: { name: 'Крыша школы', build: buildSchoolRoof },\n  4: { name: 'Кабинет Исторички (Огромный зал)', build: buildHistoryCabinet },\n};\nconst _OLD_MAPS = {", 1)
open("index.html", "w", encoding="utf-8").write(s)
print("PS5 SCHOOL ARCHITECTURE OK")

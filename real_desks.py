s = open("index.html", encoding="utf-8").read()

old_start = s.find("function addSchoolDesk(x, z) {")
old_end = s.find("function buildMap(mapId)", old_start)

if old_start != -1 and old_end != -1:
    real_desk_code = """function addSchoolDesk(x, z) {
  const g = new THREE.Group();
  const metalMat = new THREE.MeshStandardMaterial({ color: 0x1e293b, metalness: 0.75, roughness: 0.3 });
  const woodMat = new THREE.MeshStandardMaterial({ color: 0xd97706, roughness: 0.45 });
  const frontMat = new THREE.MeshStandardMaterial({ color: 0xb45309, roughness: 0.55 });

  // 4 тонкие металлические ножки парты с полозьями снизу (просвет под партой!)
  [[-6.2, -2.8], [6.2, -2.8], [-6.2, 2.8], [6.2, 2.8]].forEach(([lx, lz]) => {
    const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.18, 2.9, 8), metalMat);
    leg.position.set(lx, 1.45, lz); leg.castShadow = true; g.add(leg);
  });
  [-6.2, 6.2].forEach(lx => {
    const foot = new THREE.Mesh(new THREE.BoxGeometry(0.35, 0.25, 6.4), metalMat);
    foot.position.set(lx, 0.12, 0); g.add(foot);
  });

  // Передняя панель (царга) и полка для портфелей
  const panel = new THREE.Mesh(new THREE.BoxGeometry(12.2, 1.4, 0.25), frontMat);
  panel.position.set(0, 2.0, -2.7); g.add(panel);
  const shelf = new THREE.Mesh(new THREE.BoxGeometry(12.0, 0.2, 3.8), frontMat);
  shelf.position.set(0, 1.9, -0.5); g.add(shelf);

  // Столешница с текстурой дерева
  const top = new THREE.Mesh(new THREE.BoxGeometry(14.2, 0.35, 7.2), woodMat);
  top.position.set(0, 3.05, 0); top.castShadow = true; top.receiveShadow = true; g.add(top);

  // Две открытые тетради на парте
  [-3.6, 3.6].forEach(bx => {
    const nb = new THREE.Mesh(new THREE.BoxGeometry(2.2, 0.12, 2.8), new THREE.MeshStandardMaterial({ color: 0xf8fafc }));
    nb.position.set(bx, 3.28, 0.4); nb.rotation.y = (bx > 0 ? -0.15 : 0.12); g.add(nb);
  });

  // Два реалистичных ученических стула на металлических ножках
  [-3.8, 3.8].forEach(cx => {
    [[-1.5, 4.2], [1.5, 4.2], [-1.5, 6.8], [1.5, 6.8]].forEach(([slx, slz]) => {
      const sleg = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.14, 1.75, 6), metalMat);
      sleg.position.set(cx + slx, 0.88, slz); g.add(sleg);
    });
    const seat = new THREE.Mesh(new THREE.BoxGeometry(3.4, 0.28, 3.2), woodMat);
    seat.position.set(cx, 1.82, 5.5); seat.castShadow = true; g.add(seat);
    // Стойки спинки и сама спинка стула
    [-1.4, 1.4].forEach(bx => {
      const post = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, 1.8, 6), metalMat);
      post.position.set(cx + bx, 2.7, 6.9); g.add(post);
    });
    const back = new THREE.Mesh(new THREE.BoxGeometry(3.4, 1.1, 0.25), woodMat);
    back.position.set(cx, 3.25, 6.95); back.castShadow = true; g.add(back);
  });

  g.position.set(x, 0, z);
  scene.add(g);
  mapMeshes.push(g);
  obstacles.push({ x, z, hw: 7.2, hd: 4.2 });
}
"""
    s = s[:old_start] + real_desk_code + "\n" + s[old_end:]
    open("index.html", "w", encoding="utf-8").write(s)
    print("REALISTIC SCHOOL DESKS AND CHAIRS BUILT")
else:
    print("BLOCK NOT FOUND")

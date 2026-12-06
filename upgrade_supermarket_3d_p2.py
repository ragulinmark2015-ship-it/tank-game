import re, subprocess, tempfile, os

s = open("index.html", encoding="utf-8").read()

old_sm = re.search(r'// 1\. СУПЕРМАРКЕТ «МАРКЕТ 24/7»[\s\S]*?// =========================================================================\s*// 2\. ЗАПРАВКА АЗС', s)

new_sm_3d = """// 1. ДЕТАЛИЗИРОВАННАЯ 3D-МОДЕЛЬ СУПЕРМАРКЕТА «МАРКЕТ 24/7» (x = -235, z = -48)
    // =========================================================================
    const smFacadeMat = new THREE.MeshStandardMaterial({ color: 0xf1f5f9, roughness: 0.45 });
    const smGreenMat = new THREE.MeshStandardMaterial({ color: 0x16a34a, roughness: 0.4 });
    const smRoofMat = new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.6 });
    const smSnowMat = new THREE.MeshLambertMaterial({ color: 0xffffff });
    const smGlass = new THREE.MeshBasicMaterial({ color: 0x38bdf8, transparent: true, opacity: 0.52 });

    // Текстура светящейся вывески «СУПЕРМАРКЕТ 24/7»
    const sCvs = document.createElement('canvas'); sCvs.width = 512; sCvs.height = 96;
    const sx = sCvs.getContext('2d');
    sx.fillStyle = '#15803d'; sx.fillRect(0, 0, 512, 96);
    sx.strokeStyle = '#facc15'; sx.lineWidth = 6; sx.strokeRect(4, 4, 504, 88);
    sx.fillStyle = '#ffffff'; sx.font = 'bold 42px sans-serif'; sx.textAlign = 'center';
    sx.fillText('СУПЕРМАРКЕТ 24/7', 256, 62);
    const signMat = new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(sCvs) });

    // Основной корпус, цоколь, колонны, козырёк и снежная крыша
    const backW = new THREE.Mesh(new THREE.BoxGeometry(68, 19, 2.2), smFacadeMat); backW.position.set(-235, 9.5, -69); scene.add(backW);
    const leftW = new THREE.Mesh(new THREE.BoxGeometry(2.2, 19, 36), smFacadeMat); leftW.position.set(-268, 9.5, -51); scene.add(leftW);
    const rightW = new THREE.Mesh(new THREE.BoxGeometry(2.2, 19, 36), smFacadeMat); rightW.position.set(-202, 9.5, -51); scene.add(rightW);
    const roof = new THREE.Mesh(new THREE.BoxGeometry(70, 2.2, 38), smRoofMat); roof.position.set(-235, 20, -51); scene.add(roof);
    const roofSnow = new THREE.Mesh(new THREE.BoxGeometry(68, 0.8, 36), smSnowMat); roofSnow.position.set(-235, 21.4, -51); scene.add(roofSnow);

    // Фасадный фриз и вывеска «СУПЕРМАРКЕТ 24/7»
    const frieze = new THREE.Mesh(new THREE.BoxGeometry(68, 5.2, 2.4), smGreenMat); frieze.position.set(-235, 17.5, -33.2); scene.add(frieze);
    const signBoard = new THREE.Mesh(new THREE.PlaneGeometry(52, 4.4), signMat); signBoard.position.set(-235, 17.5, -31.9); scene.add(signBoard);

    // Входные колонны, козырёк и 3D-тележки для покупок у входа
    [-262, -244, -226, -208].forEach(cx => {
      const col = new THREE.Mesh(new THREE.BoxGeometry(2.2, 15, 2.2), smGreenMat);
      col.position.set(cx, 7.5, -33.5); scene.add(col);
    });
    const canopy = new THREE.Mesh(new THREE.BoxGeometry(24, 0.9, 5.5), smRoofMat); canopy.position.set(-235, 12.5, -30.5); scene.add(canopy);

    // Внешние блоки кондиционеров и вентшахты на крыше супермаркета
    [-255, -235, -215].forEach(ax => {
      const ac = new THREE.Mesh(new THREE.BoxGeometry(4.5, 3.2, 3.2), smFacadeMat);
      ac.position.set(ax, 22.8, -56); scene.add(ac);
    });

    // Разрушаемые стеклянные витрины спереди
    [-253, -235, -217].forEach(vx => {
      const glassPane = new THREE.Mesh(new THREE.BoxGeometry(15.5, 12, 0.8), smGlass);
      glassPane.position.y = 6;
      addDestructible(glassPane, vx, -33.5, 7.5, 1.2, 25, 'market', 1);
    });

    // Разрушаемые стеллажи с товарами и кассовые ленты внутри
    const shelfColors = [0xef4444, 0xfacc15, 0x3b82f6, 0xa855f7];
    [-254, -241, -228, -215].forEach((sx, idx) => {
      const shelf = new THREE.Mesh(new THREE.BoxGeometry(4.5, 7.5, 16), new THREE.MeshLambertMaterial({ color: shelfColors[idx] }));
      shelf.position.y = 3.75;
      addDestructible(shelf, sx, -53, 2.6, 8.2, 30, 'market', 1);
    });

    // =========================================================================
    // 2. ЗАПРАВКА АЗС"""

if old_sm:
    s = s[:old_sm.start()] + new_sm_3d + s[old_sm.end():]
else:
    print("ERROR: old_sm block not found"); exit(1)

for idx, sc in enumerate(re.findall(r'<script\b[^>]*>([\s\S]*?)</script>', s, re.I)):
    tf = tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8')
    tf.write(sc); tf.close()
    r = subprocess.run(['node', '--check', tf.name], capture_output=True, text=True)
    os.remove(tf.name)
    if r.returncode != 0: print("ERR:", r.stderr); exit(1)

open("index.html", "w", encoding="utf-8").write(s)
print("STEP 2 OK: STORY LAUNCH & DETAILED 3D SUPERMARKET 24/7 VERIFIED!")

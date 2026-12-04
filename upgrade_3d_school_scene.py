import re, subprocess, tempfile, os

s = open("index.html", encoding="utf-8").read()

school_3d_scene = """
<script>
(function(){
  let sceneBuilt = false, podGroup = null, hqTank = null;

  function buildRichSchoolWorld() {
    if (sceneBuilt || typeof scene === 'undefined' || typeof THREE === 'undefined') return;
    sceneBuilt = true;

    // 1. Ясное солнечное небо и мягкая дымка
    scene.background = new THREE.Color(0x60a5fa);
    scene.fog = new THREE.Fog(0x93c5fd, 90, 460);

    // 2. Зелёный луг + многослойные холмы на горизонте
    const meadow = new THREE.Mesh(
      new THREE.PlaneGeometry(1100, 1100),
      new THREE.MeshStandardMaterial({ color: 0x65a30d, roughness: 0.85 })
    );
    meadow.rotation.x = -Math.PI / 2;
    meadow.receiveShadow = true;
    scene.add(meadow);

    const hillMat = new THREE.MeshStandardMaterial({ color: 0x4d7c0f, roughness: 0.9 });
    [[-110, -145, 65], [120, -155, 75], [0, -195, 95], [-180, -95, 55], [175, -100, 60]].forEach(([hx, hz, hr]) => {
      const hill = new THREE.Mesh(new THREE.SphereGeometry(hr, 24, 14, 0, Math.PI * 2, 0, Math.PI / 2), hillMat);
      hill.scale.set(1.55, 0.46, 1.25);
      hill.position.set(hx, -1, hz);
      scene.add(hill);
    });

    // 3. Детализированная 3D-Школа с синей крышей, колоннами, окнами и часами
    const school = new THREE.Group();
    const brickMat = new THREE.MeshStandardMaterial({ color: 0x9a3412, roughness: 0.8 });
    const roofMat = new THREE.MeshStandardMaterial({ color: 0x0284c7, roughness: 0.55 });
    const whiteMat = new THREE.MeshStandardMaterial({ color: 0xf8fafc, roughness: 0.5 });
    const winMat = new THREE.MeshStandardMaterial({ color: 0xbae6fd, emissive: 0x38bdf8, emissiveIntensity: 0.25, roughness: 0.15 });

    const mainBuilding = new THREE.Mesh(new THREE.BoxGeometry(44, 16, 22), brickMat);
    mainBuilding.position.y = 8; mainBuilding.castShadow = true; school.add(mainBuilding);

    const roof = new THREE.Mesh(new THREE.ConeGeometry(31, 10, 4), roofMat);
    roof.position.y = 21; roof.rotation.y = Math.PI / 4; school.add(roof);

    // Белые колонны у входа и школьные часы
    [-6, -2, 2, 6].forEach(cx => {
      const col = new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.55, 12, 12), whiteMat);
      col.position.set(cx, 6, 11.4); school.add(col);
    });
    const clock = new THREE.Mesh(new THREE.CylinderGeometry(2.4, 2.4, 0.5, 24), new THREE.MeshBasicMaterial({ color: 0xfef08a }));
    clock.rotation.x = Math.PI / 2; clock.position.set(0, 12.5, 11.2); school.add(clock);

    // Ряды светящихся окон школы
    [-16, -11, 11, 16].forEach(wx => {
      [5, 11].forEach(wy => {
        const w = new THREE.Mesh(new THREE.BoxGeometry(3.2, 2.8, 0.4), winMat);
        w.position.set(wx, wy, 11.05); school.add(w);
      });
    });
    school.position.set(-18, 0, -56);
    scene.add(school);

    // 4. Школьный двор: жёлтый школьный автобус, забор, грядки и пышные деревья
    const bus = new THREE.Group();
    const bBody = new THREE.Mesh(new THREE.BoxGeometry(4.2, 3.8, 11), new THREE.MeshStandardMaterial({ color: 0xfacc15, roughness: 0.35 }));
    bBody.position.y = 2.2; bBody.castShadow = true; bus.add(bBody);
    const bGlass = new THREE.Mesh(new THREE.BoxGeometry(4.35, 1.3, 9.2), winMat);
    bGlass.position.y = 2.9; bus.add(bGlass);
    bus.position.set(28, 0, -42); bus.rotation.y = -0.55;
    scene.add(bus);

    const soilMat = new THREE.MeshStandardMaterial({ color: 0x78350f, roughness: 0.95 });
    const plantMat = new THREE.MeshStandardMaterial({ color: 0x22c55e, roughness: 0.7 });
    for (let r = 0; r < 3; r++) {
      const bed = new THREE.Mesh(new THREE.BoxGeometry(12, 0.6, 2.4), soilMat);
      bed.position.set(-28, 0.3, -14 + r * 4.2); scene.add(bed);
      for (let p = -4; p <= 4; p += 2.4) {
        const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.38, 2.8, 8), plantMat);
        stem.position.set(-28 + p, 1.7, -14 + r * 4.2); scene.add(stem);
      }
    }

    const trunkMat = new THREE.MeshStandardMaterial({ color: 0x78350f });
    const crownMat = new THREE.MeshStandardMaterial({ color: 0x15803d, roughness: 0.8 });
    [[-46, -42], [-54, -65], [46, -62], [58, -38], [-38, -82], [32, -85]].forEach(([tx, tz]) => {
      const tr = new THREE.Mesh(new THREE.CylinderGeometry(0.6, 0.9, 6, 8), trunkMat); tr.position.set(tx, 3, tz); tr.castShadow = true; scene.add(tr);
      const cr = new THREE.Mesh(new THREE.DodecahedronGeometry(4.5), crownMat); cr.position.set(tx, 8, tz); cr.castShadow = true; scene.add(cr);
    });

    // 5. Голубой светящийся подиум и детализированный 3D-танк по центру
    podGroup = new THREE.Group();
    const pad = new THREE.Mesh(new THREE.CylinderGeometry(6.8, 7.6, 0.6, 36), new THREE.MeshStandardMaterial({ color: 0x0284c7, metalness: 0.6, roughness: 0.2 }));
    pad.position.y = 0.3;
    const ring = new THREE.Mesh(new THREE.TorusGeometry(7.0, 0.15, 12, 48), new THREE.MeshBasicMaterial({ color: 0x7dd3fc }));
    ring.rotation.x = Math.PI / 2; ring.position.y = 0.65;

    hqTank = window.buildHighDetailTank3D(window._selectedTankColor || 0xb45309, window._selectedTankAccent || 0xfacc15);
    hqTank.scale.set(1.45, 1.45, 1.45);
    hqTank.position.y = 0.62;
    podGroup.add(pad, ring, hqTank);
    podGroup.position.set(3, 0, -9);
    scene.add(podGroup);
  }

  // Заполняем карточки Боевого Пропуска (без эмодзи, каждая перекрашивает 3D-танк на подиуме!)
  const BP_3D = [
    { lvl: 1, title: 'НЕОНОВЫЙ ТИТАН',   hull: 0x0284c7, acc: 0x38bdf8 },
    { lvl: 2, title: 'КИБЕР-ПРИЗРАК',    hull: 0x6d28d9, acc: 0xe879f9 },
    { lvl: 3, title: 'ОГНЕННЫЙ ШТУРМ',   hull: 0xc2410c, acc: 0xfde047 },
    { lvl: 4, title: 'ИЗУМРУДНЫЙ СТРАЖ', hull: 0x15803d, acc: 0x86efac },
    { lvl: 5, title: 'ЗОЛОТОЙ КОРОЛЬ',   hull: 0xb45309, acc: 0xfacc15 }
  ];
  const bpRow = document.getElementById('bpRewardsRow');
  if (bpRow) {
    bpRow.innerHTML = BP_3D.map(r => `
      <div onclick="window._selectedTankColor=${r.hull};window._selectedTankAccent=${r.acc};if(window.showToast)window.showToast('3D МОДЕЛЬ НА ПОДИУМЕ: ${r.title}');"
           style="background:rgba(15,23,42,0.92);border:2px solid #fde047;border-radius:12px;padding:14px;text-align:center;cursor:pointer;box-shadow:0 8px 20px rgba(0,0,0,0.5);">
        <div style="height:8px;width:60%;margin:0 auto 8px;border-radius:4px;background:#${r.acc.toString(16).padStart(6,'0')};"></div>
        <div style="font-size:10px;color:#fde047;font-weight:900;">УРОВЕНЬ ${r.lvl}</div>
        <div style="font-size:13px;font-weight:900;margin-top:4px;">${r.title}</div>
        <div style="font-size:10px;color:#93c5fd;margin-top:4px;">3D-осмотр на подиуме</div>
      </div>
    `).join('');
  }

  // Плавный 60 FPS цикл обновления 3D-танка и камеры
  function renderHqLobby() {
    requestAnimationFrame(renderHqLobby);
    const inLobby = !window.gameMode || window.gameMode === 'lobby';
    if (!inLobby) {
      if (podGroup) podGroup.visible = false;
      return;
    }
    buildRichSchoolWorld();
    if (podGroup && hqTank && typeof camera !== 'undefined') {
      podGroup.visible = true;
      hqTank.rotation.y += 0.007;

      const mainCol = window._selectedTankColor || 0xb45309;
      const accCol = window._selectedTankAccent || 0xfacc15;
      hqTank.traverse(ch => {
        if (ch.isMesh && ch.material) {
          if (ch.userData.isTankPaint) ch.material.color.setHex(mainCol);
          if (ch.userData.isTankAccent) {
            ch.material.color.setHex(accCol);
            if (ch.material.emissive) ch.material.emissive.setHex(accCol);
          }
        }
      });

      const isSidePanel = document.getElementById('fnLockerScreen')?.style.display === 'block' ||
                          document.getElementById('fnPassScreen')?.style.display === 'flex';
      // В Гардеробе и БП сдвигаем камеру влево, чтобы крупный 3D-танк стоял точно справа без плоских картинок!
      camera.position.set(isSidePanel ? -4.2 : 0, 6.4, 13.5);
      camera.lookAt(isSidePanel ? -2.2 : 0, 3.0, -16);
    }
  }
  renderHqLobby();
})();
</script>
"""

s = s.replace("</body>", school_3d_scene + "\n</body>", 1)

sc = '\n'.join(re.findall(r'<script[^>]*>([\s\S]*?)</script>', s))
tf = tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8'); tf.write(sc); tf.close()
r = subprocess.run(['node', '--check', tf.name], capture_output=True, text=True); os.remove(tf.name)
if r.returncode != 0:
    print("SYNTAX ERROR:", r.stderr)
    exit(1)

open("index.html", "w", encoding="utf-8").write(s)
print("STEP 2 OK: HIGH-DETAIL 3D TANK ON PODIUM, RICH SCHOOL 3D BACKGROUND & 3D BATTLE PASS READY!")

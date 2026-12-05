import re, subprocess, tempfile, os

s = open("index.html", encoding="utf-8").read()

# 1. Добавляем высокий сетчатый забор по периметру футбольного поля (x=295, z=-130)
fence_target = "obstacles.push({ x: 392, z: -130, hw: 13, hd: 99, roofY: 18 });"
high_fence_code = """obstacles.push({ x: 392, z: -130, hw: 13, hd: 99, roofY: 18 });

  // ВЫСОКИЙ ЗАЩИТНЫЙ ЗАБОР ПО ПЕРИМЕТРУ ФУТБОЛЬНОГО ПОЛЯ (148 x 220, ВЫСОТА 16)
  const fPostMat = new THREE.MeshLambertMaterial({ color: 0x1e293b });
  const fMeshMat = new THREE.MeshBasicMaterial({ color: 0x94a3b8, wireframe: true, transparent: true, opacity: 0.55 });
  const buildFenceWall = (x1, z1, x2, z2) => {
    const dx = x2 - x1, dz = z2 - z1;
    const len = Math.hypot(dx, dz);
    const cx = (x1 + x2) / 2, cz = (z1 + z2) / 2;
    const ang = Math.atan2(dx, dz);

    // Сетчатое полотно забора высотой 16
    const meshPanel = new THREE.Mesh(new THREE.BoxGeometry(0.4, 16, len, 1, 6, Math.max(4, Math.floor(len / 8))), fMeshMat);
    addM(meshPanel, cx, 8, cz, 0, ang, 0);

    // Верхняя и нижняя металлические балки
    addM(new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.7, len), fPostMat), cx, 16, cz, 0, ang, 0);
    addM(new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.8, len), fPostMat), cx, 0.4, cz, 0, ang, 0);

    // Опорные столбы каждые 14 единиц
    const steps = Math.max(2, Math.floor(len / 14));
    for (let i = 0; i <= steps; i++) {
      const t = i / steps;
      addM(new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.55, 16.5, 8), fPostMat), x1 + dx * t, 8.25, z1 + dz * t);
    }
  };

  // Северная, южная, восточная стороны и западная сторона с проходом на стадион
  buildFenceWall(221, -240, 369, -240); // Север
  buildFenceWall(221, -20,  369, -20);  // Юг
  buildFenceWall(369, -240, 369, -20);  // Восток
  buildFenceWall(221, -240, 221, -142); // Запад (верхняя секция до входа)
  buildFenceWall(221, -118, 221, -20);  // Запад (нижняя секция после входа)
  obstacles.push({ x: 295, z: -240, hw: 74, hd: 1.5, roofY: 16 });
  obstacles.push({ x: 295, z: -20,  hw: 74, hd: 1.5, roofY: 16 });
  obstacles.push({ x: 369, z: -130, hw: 1.5, hd: 110, roofY: 16 });
"""

if "ВЫСОКИЙ ЗАЩИТНЫЙ ЗАБОР" not in s and fence_target in s:
    s = s.replace(fence_target, high_fence_code, 1)

# 2. Переводим движение машин строго на дороги, чтобы ни одна машина не заезжала в школу (z < 0 по центру)
old_traffic_loop = re.search(r'// 3\. Едущие 3D-машины[\s\S]*?updateCityLife\(\);', s)

new_traffic_loop = """// 3. Едущие 3D-машины строго по дорогам (не заезжают в школу!) и рейсовый автобус
    const carColors = [0xef4444, 0x3b82f6, 0xe2e8f0, 0x10b981, 0xa855f7, 0xf97316];
    // 4 машины едут по главной поперечной дороге перед школой (z = ±10, x = -520..520)
    for (let i = 0; i < 4; i++) {
      const mesh = typeof window.createCar3DModel === 'function' ? window.createCar3DModel(carColors[i]) : new THREE.Group();
      const dir = i % 2 === 0 ? 1 : -1;
      const lane = dir > 0 ? 10 : -10;
      const startX = -420 + i * 240;
      mesh.position.set(startX, 0, lane);
      mesh.rotation.y = dir > 0 ? Math.PI / 2 : -Math.PI / 2;
      scene.add(mesh);
      trafficCars.push({ mesh, route: 'main_x', dir, lane, speed: 38 + i * 3, isBus: false, stopTimer: 0, didStop: false });
    }

    // 4 машины едут по боковым проспектам (x = -480 и x = 480) и 2 машины по южной аллее до перекрёстка (поворачивают на z=0, не въезжая в школу!)
    [
      { x: -470, z: -300, dir: 1,  route: 'side_z', lane: -470, col: carColors[4] },
      { x: -490, z: 260,  dir: -1, route: 'side_z', lane: -490, col: carColors[5] },
      { x: 470,  z: 220,  dir: -1, route: 'side_z', lane: 470,  col: carColors[0] },
      { x: 490,  z: -280, dir: 1,  route: 'side_z', lane: 490,  col: carColors[1] },
      { x: 10,   z: 360,  dir: -1, route: 'south_turn', lane: 10, col: carColors[2] },
      { x: 10,   z: 180,  dir: -1, route: 'south_turn', lane: 10, col: carColors[3] }
    ].forEach((cfg, idx) => {
      const mesh = typeof window.createCar3DModel === 'function' ? window.createCar3DModel(cfg.col) : new THREE.Group();
      mesh.position.set(cfg.x, 0, cfg.z);
      mesh.rotation.y = cfg.dir > 0 ? 0 : Math.PI;
      scene.add(mesh);
      trafficCars.push({ mesh, route: cfg.route, dir: cfg.dir, lane: cfg.lane, speed: 36 + (idx % 3) * 4, isBus: false, stopTimer: 0, didStop: false });
    });

    // Рейсовый автобус, который останавливается на остановке у школы (x = -65, z = -12)
    const busMesh = typeof window.createBus3DModel === 'function' ? window.createBus3DModel() : new THREE.Group();
    busMesh.position.set(-380, 0, -12);
    busMesh.rotation.y = Math.PI / 2;
    scene.add(busMesh);
    trafficCars.push({ mesh: busMesh, route: 'main_x', dir: 1, lane: -12, speed: 30, isBus: true, stopTimer: 0, didStop: false });
  }

  let lastTs = performance.now();
  function updateCityLife() {
    requestAnimationFrame(updateCityLife);
    const now = performance.now();
    const dt = Math.min((now - lastTs) / 1000, 0.05);
    lastTs = now;

    if (window.gameMode === 'lobby') return;
    initWinterTrafficAndSnow();

    if (snowPoints) {
      const arr = snowPoints.geometry.attributes.position.array;
      for (let i = 0; i < arr.length; i += 3) {
        arr[i + 1] -= 18 * dt;
        arr[i] += Math.sin(now * 0.001 + i) * 3 * dt;
        if (arr[i + 1] < 0) arr[i + 1] = 140;
      }
      snowPoints.geometry.attributes.position.needsUpdate = true;
    }

    lightTimer += dt;
    let nextPhase = 'green';
    const cycle = lightTimer % 15.5;
    if (cycle < 7) nextPhase = 'green';
    else if (cycle < 9.5) nextPhase = 'yellow';
    else nextPhase = 'red';

    if (nextPhase !== lightPhase) {
      lightPhase = nextPhase;
      trafficLights.forEach(tl => {
        tl.rLamp.material.color.setHex(lightPhase === 'red' ? 0xef4444 : 0x450a0a);
        tl.yLamp.material.color.setHex(lightPhase === 'yellow' ? 0xfacc15 : 0x422006);
        tl.gLamp.material.color.setHex(lightPhase === 'green' ? 0x22c55e : 0x052e16);
      });
    }

    for (let i = 0; i < trafficCars.length; i++) {
      const c = trafficCars[i];
      let curSpd = c.speed;

      if (c.isBus) {
        if (c.stopTimer > 0) { c.stopTimer -= dt; curSpd = 0; }
        else if (!c.didStop && Math.abs(c.mesh.position.x - (-65)) < 4) {
          c.stopTimer = 4.0; c.didStop = true; curSpd = 0;
          if (typeof window.showToast === 'function' && window._freeCamMapMode) {
            window.showToast('Рейсовый автобус остановился на остановке у Школы!');
          }
        }
      }

      // Остановка на светофоре перед перекрёстком (0, 0)
      if (c.route === 'main_x') {
        const distStop = c.dir > 0 ? (-34 - c.mesh.position.x) : (c.mesh.position.x - 34);
        if ((lightPhase === 'red' || lightPhase === 'yellow') && distStop > 0 && distStop < 26) curSpd = 0;
      } else if (c.route === 'south_turn') {
        const distStop = c.mesh.position.z - 34;
        if (lightPhase === 'green' && distStop > 0 && distStop < 26) curSpd = 0;
      }

      // Безопасная дистанция до машины впереди
      for (let j = 0; j < trafficCars.length; j++) {
        if (i === j) continue;
        const o = trafficCars[j];
        if (Math.hypot(o.mesh.position.x - c.mesh.position.x, o.mesh.position.z - c.mesh.position.z) < 22) {
          const fwdX = Math.sin(c.mesh.rotation.y), fwdZ = Math.cos(c.mesh.rotation.y);
          const dot = (o.mesh.position.x - c.mesh.position.x) * fwdX + (o.mesh.position.z - c.mesh.position.z) * fwdZ;
          if (dot > 6) { curSpd = 0; break; }
        }
      }

      if (c.route === 'main_x') {
        c.mesh.position.x += c.dir * curSpd * dt;
        if (c.mesh.position.x > 550) { c.mesh.position.x = -550; c.didStop = false; }
        if (c.mesh.position.x < -550) { c.mesh.position.x = 550; c.didStop = false; }
      } else if (c.route === 'side_z') {
        c.mesh.position.z += c.dir * curSpd * dt;
        if (c.mesh.position.z > 550) c.mesh.position.z = -550;
        if (c.mesh.position.z < -550) c.mesh.position.z = 550;
      } else if (c.route === 'south_turn') {
        // Едет вверх по южной аллее до z = 10, затем плавно поворачивает направо на проспект (z = 10) и не едет в школу!
        if (c.mesh.position.z > 10) {
          c.mesh.position.z -= curSpd * dt;
          c.mesh.rotation.y = Math.PI;
        } else {
          c.mesh.position.z = 10;
          c.mesh.rotation.y = Math.PI / 2;
          c.mesh.position.x += curSpd * dt;
          if (c.mesh.position.x > 480) {
            c.mesh.position.set(10, 0, 480);
            c.mesh.rotation.y = Math.PI;
          }
        }
      }
    }
  }
  updateCityLife();"""

if old_traffic_loop:
    s = s[:old_traffic_loop.start()] + new_traffic_loop + s[old_traffic_loop.end():]

# Проверка синтаксиса через node --check
scripts = re.findall(r'<script\b[^>]*>([\s\S]*?)</script>', s, re.I)
for idx, sc in enumerate(scripts):
    tf = tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8')
    tf.write(sc); tf.close()
    r = subprocess.run(['node', '--check', tf.name], capture_output=True, text=True)
    os.remove(tf.name)
    if r.returncode != 0:
        print(f"SCRIPT #{idx} ERR:", r.stderr); exit(1)

open("index.html", "w", encoding="utf-8").write(s)
print("TRAFFIC ROUTE FIXED (NO CARS IN SCHOOL) & HIGH STADIUM FENCE BUILT!")

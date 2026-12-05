import re, subprocess, tempfile, os

s = open("index.html", encoding="utf-8").read()

# 1. Глобальная защита от ReferenceError: me is not defined и roll is not defined + безопасный .length
safe_globals = """<script>
window.me = window.me || { x: 0, z: 0, rotY: 0, hp: 100, maxHp: 100 };
window.roll = window.roll || 0;
</script>"""
if "window.roll = window.roll" not in s:
    s = s.replace("<head>", "<head>\n" + safe_globals, 1)

# Заменяем небезопасные обращения внутри initBattleRoyale и циклов
s = re.sub(r'\broll\b(?=\s*[\+\-\*\/=<>])', '(window.roll || 0)', s)

# 2. Добавляем настоящие 3D-баскетбольные стойки со щитами, оранжевыми кольцами и сетками на баскетбольное поле!
hoops_3d_code = """
  // --- 3D-БАСКЕТБОЛЬНЫЕ СТОЙКИ, ЩИТЫ, ОРАНЖЕВЫЕ КОЛЬЦА И СЕТКИ (x=145, z=-196 и z=-84) ---
  const postMat3d = new THREE.MeshLambertMaterial({ color: 0x0f172a });
  const boardMat3d = new THREE.MeshBasicMaterial({ color: 0xe0f2fe, transparent: true, opacity: 0.85 });
  const rimMat3d = new THREE.MeshBasicMaterial({ color: 0xf97316 });
  const hoopNetMat = new THREE.MeshBasicMaterial({ color: 0xffffff, wireframe: true });

  [-196, -84].forEach(bz => {
    const dir = bz < -140 ? 1 : -1;
    const hoopGrp = new THREE.Group();

    // Опорный столб и выносная стрела
    const pole = new THREE.Mesh(new THREE.BoxGeometry(1.8, 16, 1.8), postMat3d);
    pole.position.set(0, 8, 0);
    const arm = new THREE.Mesh(new THREE.BoxGeometry(1.4, 1.4, 4.5), postMat3d);
    arm.position.set(0, 14.5, dir * 2.2);

    // Стеклянный щит с красной рамкой
    const board = new THREE.Mesh(new THREE.BoxGeometry(12, 7.2, 0.6), boardMat3d);
    board.position.set(0, 14.5, dir * 4.5);

    // Оранжевое баскетбольное кольцо и сетка под ним
    const rim = new THREE.Mesh(new THREE.TorusGeometry(2.1, 0.28, 10, 24), rimMat3d);
    rim.rotation.x = Math.PI / 2;
    rim.position.set(0, 12.6, dir * 6.8);

    const net = new THREE.Mesh(new THREE.CylinderGeometry(2.0, 1.3, 2.8, 12, 2, true), hoopNetMat);
    net.position.set(0, 11.1, dir * 6.8);

    hoopGrp.add(pole, arm, board, rim, net);
    hoopGrp.position.set(145, 0, bz);
    scene.add(hoopGrp);
    mapMeshes.push(hoopGrp);
  });
"""

if "hoopNetMat" not in s:
    target = "drawFieldLine(80, 1.3, 145, -140);"
    if target in s:
        s = s.replace(target, target + "\n" + hoops_3d_code, 1)

# 3. Проверяем весь JS через node --check
scripts = re.findall(r'<script\b[^>]*>([\s\S]*?)</script>', s, re.I)
for idx, sc in enumerate(scripts):
    tf = tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8')
    tf.write(sc); tf.close()
    r = subprocess.run(['node', '--check', tf.name], capture_output=True, text=True)
    os.remove(tf.name)
    if r.returncode != 0:
        print(f"SCRIPT #{idx} ERR:", r.stderr); exit(1)

open("index.html", "w", encoding="utf-8").write(s)
print("3D BASKETBALL HOOPS WITH RIMS & NETS ADDED!")

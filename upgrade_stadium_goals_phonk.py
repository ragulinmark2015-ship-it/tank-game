import re, subprocess, tempfile, os

s = open("index.html", encoding="utf-8").read()

# 1. Заменяем старый блок баскетбольной площадки и стадиона на детализированные 3D-ворота, все линии разметки и 3D-кольца с сеткой
old_courts = re.search(r'// 3\. ФУТБОЛЬНЫЙ СТАДИОН[\s\S]*?obstacles\.push\(\{ x: 372, z: -130, hw: 13, hd: 99, roofY: 18 \}\);', s)

new_courts_3d = """// =========================================================================
  // 3. ДЕТАЛИЗИРОВАННЫЙ ФУТБОЛЬНЫЙ СТАДИОН (ВСЕ ЛИНИИ, ШТРАФНЫЕ И 3D-ВОРОТА С СЕТКОЙ)
  // =========================================================================
  const fld = new THREE.Mesh(new THREE.PlaneGeometry(144, 216), grassFieldMat);
  fld.rotation.x = -Math.PI / 2; fld.position.set(285, 0.06, -130);
  scene.add(fld); mapMeshes.push(fld);

  for (let sIdx = -4; sIdx <= 4; sIdx += 2) {
    const stripe = new THREE.Mesh(new THREE.PlaneGeometry(140, 20), stripeGrassMat);
    stripe.rotation.x = -Math.PI / 2; stripe.position.set(285, 0.07, -130 + sIdx * 21);
    scene.add(stripe); mapMeshes.push(stripe);
  }

  // Белые линии разметки поля: боковые, лицевые, центральная, центральный круг и точка
  const mkLine = (w, d, lx, lz) => {
    const ln = new THREE.Mesh(new THREE.PlaneGeometry(w, d), whiteMat);
    ln.rotation.x = -Math.PI / 2; ln.position.set(lx, 0.095, lz);
    scene.add(ln); mapMeshes.push(ln);
  };
  mkLine(136, 1.4, 285, -234); // Северная лицевая
  mkLine(136, 1.4, 285, -26);  // Южная лицевая
  mkLine(1.4, 209, 217, -130); // Левая боковая
  mkLine(1.4, 209, 353, -130); // Правая боковая
  mkLine(136, 1.4, 285, -130); // Центральная линия

  const cr = new THREE.Mesh(new THREE.RingGeometry(17.5, 19.2, 32), whiteMat);
  cr.rotation.x = -Math.PI / 2; cr.position.set(285, 0.095, -130);
  scene.add(cr); mapMeshes.push(cr);

  const centerSpot = new THREE.Mesh(new THREE.CircleGeometry(1.6, 16), whiteMat);
  centerSpot.rotation.x = -Math.PI / 2; centerSpot.position.set(285, 0.1, -130);
  scene.add(centerSpot); mapMeshes.push(centerSpot);

  // Штрафные площади, вратарские зоны и настоящие 3D-ворота со штангами и сеткой
  const netMat = new THREE.MeshBasicMaterial({ color: 0xf8fafc, wireframe: true, transparent: true, opacity: 0.45 });
  [-234, -26].forEach(gz => {
    const dir = gz < -130 ? 1 : -1;
    // Линии штрафной площади (64 x 32)
    mkLine(64, 1.3, 285, gz + dir * 32);
    mkLine(1.3, 32, 253, gz + dir * 16);
    mkLine(1.3, 32, 317, gz + dir * 16);
    // Линии вратарской площади (32 x 12)
    mkLine(32, 1.2, 285, gz + dir * 12);
    mkLine(1.2, 12, 269, gz + dir * 6);
    mkLine(1.2, 12, 301, gz + dir * 6);
    // Точка пенальти
    const penSpot = new THREE.Mesh(new THREE.CircleGeometry(1.1, 14), whiteMat);
    penSpot.rotation.x = -Math.PI / 2; penSpot.position.set(285, 0.1, gz + dir * 22);
    scene.add(penSpot); mapMeshes.push(penSpot);

    // Настоящая 3D-модель футбольных ворот (2 штанги, перекладина, каркас и сетка)
    const goalGroup = new THREE.Group();
    const postGeo = new THREE.CylinderGeometry(0.55, 0.55, 10, 10);
    const leftPost = new THREE.Mesh(postGeo, whiteMat); leftPost.position.set(-14, 5, 0);
    const rightPost = new THREE.Mesh(postGeo, whiteMat); rightPost.position.set(14, 5, 0);
    const crossBar = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.55, 28.8, 10), whiteMat);
    crossBar.rotation.z = Math.PI / 2; crossBar.position.set(0, 10, 0);

    // Задний каркас и сетка ворот
    const backBar = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.35, 28.4, 8), whiteMat);
    backBar.rotation.z = Math.PI / 2; backBar.position.set(0, 10, -dir * 6);
    const netBox = new THREE.Mesh(new THREE.BoxGeometry(28, 10, 6, 10, 4, 3), netMat);
    netBox.position.set(0, 5, -dir * 3);

    goalGroup.add(leftPost, rightPost, crossBar, backBar, netBox);
    goalGroup.position.set(285, 0, gz);
    scene.add(goalGroup); mapMeshes.push(goalGroup);
  });

  const st = new THREE.Mesh(new THREE.BoxGeometry(24, 18, 196), roofMat);
  st.position.set(372, 9, -130); scene.add(st); mapMeshes.push(st);
  obstacles.push({ x: 372, z: -130, hw: 13, hd: 99, roofY: 18 });"""

if old_courts:
    s = s[:old_courts.start()] + new_courts_3d + s[old_courts.end():]

# 2. Добавляем боковые линии и сетку на баскетбольные кольца
bball_lines_patch = """  const bMidLine = new THREE.Mesh(new THREE.PlaneGeometry(80, 1.2), whiteMat);
  bMidLine.rotation.x = -Math.PI / 2; bMidLine.position.set(145, 0.09, -140);
  scene.add(bMidLine); mapMeshes.push(bMidLine);
  // Внешний контур баскетбольной площадки
  [[-198, 80, 1.2], [-82, 80, 1.2]].forEach(([bz, w, d]) => {
    const l = new THREE.Mesh(new THREE.PlaneGeometry(w, d), whiteMat); l.rotation.x = -Math.PI / 2; l.position.set(145, 0.09, bz); scene.add(l); mapMeshes.push(l);
  });
  [[105, 1.2, 117], [185, 1.2, 117]].forEach(([bx, w, d]) => {
    const l = new THREE.Mesh(new THREE.PlaneGeometry(w, d), whiteMat); l.rotation.x = -Math.PI / 2; l.position.set(bx, 0.09, -140); scene.add(l); mapMeshes.push(l);
  });"""

s = s.replace("""  const bMidLine = new THREE.Mesh(new THREE.PlaneGeometry(80, 1.2), whiteMat);
  bMidLine.rotation.x = -Math.PI / 2; bMidLine.position.set(145, 0.09, -140);
  scene.add(bMidLine); mapMeshes.push(bMidLine);""", bball_lines_patch)

# 3. Добавляем качающий фонк-бит (в стиле футбольного эдита из видео) с кнопкой включения/выключения
phonk_music_js = """
<button id="phonkMusicBtn" onclick="window.toggleStadiumPhonk()" style="position:fixed;bottom:18px;left:18px;z-index:2600;background:linear-gradient(90deg,#f43f5e,#e11d48);color:#fff;border:1.5px solid #fda4af;padding:8px 14px;border-radius:10px;font-weight:900;font-size:11px;cursor:pointer;box-shadow:0 4px 14px rgba(0,0,0,0.6);">🎵 ФОНК-ТРЕК: ВЫКЛ</button>

<script>
(function(){
  let phonkTimer = null, phonkStep = 0, phonkCtx = null;

  function playPhonkBeatStep() {
    if (!phonkCtx) phonkCtx = new (window.AudioContext || window.webkitAudioContext)();
    if (phonkCtx.state === 'suspended') phonkCtx.resume();
    const now = phonkCtx.currentTime;

    // 808-бас и ударные (качающий ритм 130 BPM как в видео)
    const kickSteps =;
    const cowbellNotes = [523.25, 0, 622.25, 523.25, 698.46, 0, 622.25, 466.16, 523.25, 0, 622.25, 783.99, 698.46, 622.25, 523.25, 466.16];

    if (kickSteps.includes(phonkStep % 16)) {
      const osc = phonkCtx.createOscillator(), g = phonkCtx.createGain();
      osc.type = 'sine';
      osc.frequency.setValueAtTime(135, now);
      osc.frequency.exponentialRampToValueAtTime(36, now + 0.16);
      g.gain.setValueAtTime(0.24, now);
      g.gain.exponentialRampToValueAtTime(0.001, now + 0.18);
      osc.connect(g); g.connect(phonkCtx.destination);
      osc.start(now); osc.stop(now + 0.19);
    }

    const freq = cowbellNotes[phonkStep % 16];
    if (freq > 0) {
      const osc = phonkCtx.createOscillator(), g = phonkCtx.createGain();
      osc.type = 'triangle';
      osc.frequency.setValueAtTime(freq, now);
      g.gain.setValueAtTime(0.09, now);
      g.gain.exponentialRampToValueAtTime(0.001, now + 0.13);
      osc.connect(g); g.connect(phonkCtx.destination);
      osc.start(now); osc.stop(now + 0.14);
    }
    phonkStep++;
  }

  window.toggleStadiumPhonk = function() {
    const btn = document.getElementById('phonkMusicBtn');
    if (phonkTimer) {
      clearInterval(phonkTimer); phonkTimer = null;
      if (btn) { btn.textContent = '🎵 ФОНК-ТРЕК: ВЫКЛ'; btn.style.background = 'linear-gradient(90deg,#f43f5e,#e11d48)'; }
    } else {
      phonkTimer = setInterval(playPhonkBeatStep, 115);
      if (btn) { btn.textContent = '🔊 ФОНК-ТРЕК: ИГРАЕТ'; btn.style.background = '#16a34a'; }
      if (typeof window.showToast === 'function') window.showToast('🔊 Стадионный фонк-трек запущен!');
    }
  };
})();
</script>
"""

if "toggleStadiumPhonk" not in s:
    s = s.replace("</body>", phonk_music_js + "\n</body>", 1)

scripts = re.findall(r'<script\b[^>]*>([\s\S]*?)</script>', s, re.I)
for idx, sc in enumerate(scripts):
    tf = tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8')
    tf.write(sc); tf.close()
    r = subprocess.run(['node', '--check', tf.name], capture_output=True, text=True)
    os.remove(tf.name)
    if r.returncode != 0:
        print(f"SCRIPT #{idx} ERR:", r.stderr); exit(1)

open("index.html", "w", encoding="utf-8").write(s)
print("3D GOALS WITH NETS, PENALTY BOXES, BASKETBALL LINES & PHONK BEAT READY!")

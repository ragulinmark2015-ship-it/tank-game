import re, subprocess, tempfile, os

s = open("index.html", encoding="utf-8").read()

# 1. Увеличиваем карту до 300x300 и раздвигаем точки появления
s = re.sub(r"const ARENA_SIZE = \d+;", "const ARENA_SIZE = 300;", s)
s = s.replace("85, z: -85", "115, z: -115").replace("85, z:  85", "115, z:  115")

# 2. Заменяем "Отличников" на 3D-тетради с красной двойкой (2), стреляющие красными двойками (2)
notebook_code = """function createNotebook2Mesh() {
  const g = new THREE.Group();
  const c = document.createElement('canvas'); c.width = 256; c.height = 256;
  const ctx = c.getContext('2d');
  ctx.fillStyle = '#f8fafc'; ctx.fillRect(0, 0, 256, 256);
  ctx.strokeStyle = '#93c5fd'; ctx.lineWidth = 2;
  for (let i = 16; i < 256; i += 16) {
    ctx.beginPath(); ctx.moveTo(i, 0); ctx.lineTo(i, 256); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(0, i); ctx.lineTo(256, i); ctx.stroke();
  }
  ctx.strokeStyle = '#ef4444'; ctx.lineWidth = 5;
  ctx.beginPath(); ctx.moveTo(38, 0); ctx.lineTo(38, 256); ctx.stroke();
  ctx.fillStyle = '#dc2626'; ctx.font = 'bold 155px sans-serif';
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.fillText('2', 142, 138);
  const tex = new THREE.CanvasTexture(c);
  const coverMat = new THREE.MeshStandardMaterial({ map: tex, roughness: 0.55 });
  const sideMat = new THREE.MeshStandardMaterial({ color: 0xe2e8f0 });
  const book = new THREE.Mesh(new THREE.BoxGeometry(2.6, 3.3, 0.55), [sideMat, sideMat, sideMat, sideMat, coverMat, coverMat]);
  book.position.y = 1.8; book.castShadow = true;
  g.add(book);
  return g;
}
function createBullet2Sprite() {
  const c = document.createElement('canvas'); c.width = 128; c.height = 128;
  const ctx = c.getContext('2d');
  ctx.fillStyle = '#ef4444'; ctx.font = 'bold 108px sans-serif';
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.strokeStyle = '#ffffff'; ctx.lineWidth = 8;
  ctx.strokeText('2', 64, 68);
  ctx.fillText('2', 64, 68);
  const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(c), transparent: true }));
  sp.scale.set(1.9, 1.9, 1.9);
  return sp;
}
"""
if "function createNotebook2Mesh()" not in s:
    s = s.replace("const tankMeshes = {};", notebook_code + "\nconst tankMeshes = {};", 1)

s = s.replace("createEnemyTank3D()", "createNotebook2Mesh()")
s = s.replace("Отличник ", "Тетрадь «2» #").replace("Отличников:", "Тетрадей с 2:")
s = re.sub(
    r"const color = b\.enemy \? 0xef4444 : 0xfacc15;\s*const mesh = new THREE\.Mesh\(\s*new THREE\.SphereGeometry\(0\.28, 8, 8\),\s*new THREE\.MeshBasicMaterial\(\{ color \}\)\s*\);",
    "const mesh = b.enemy ? createBullet2Sprite() : new THREE.Mesh(new THREE.SphereGeometry(0.32, 8, 8), new THREE.MeshBasicMaterial({ color: 0xfacc15 }));",
    s
)

# 3. Чиним запуск кооперативного сюжета из Fortnite-лобби + катсцена с главой 1 и переключением глав
story_patch = """
  function showStoryCutscene(chNum, subText) {
    const cin = document.getElementById('cinematic');
    if (!cin) return;
    document.getElementById('cinematicTitle').textContent = 'ГЛАВА ' + chNum;
    document.getElementById('cinematicSubtitle').textContent = subText;
    cin.style.display = 'flex';
    state.paused = true;
  }

  function launchStoryChapter(chNum) {
    const titles = {
      1: 'Тетради с двойками наступают!',
      2: 'Контрольная работа в джунглях!',
      3: 'Пески невыученных параграфов!',
      4: 'Ледяной кабинет истории!',
      5: 'ФИНАЛ: Учительница Истории!'
    };
    state.chapter = chNum;
    state.chapterStatus = 'playing';
    state.bullets = [];
    state.boss = null;
    state.enemies = [];
    if (typeof buildMap === 'function') buildMap(((chNum - 1) % 3) + 1);
    if (isHost) {
      const count = 4 + chNum * 2;
      for (let i = 0; i < count; i++) {
        const ang = (i / count) * Math.PI * 2;
        state.enemies.push({
          id: ++bulletCounter,
          x: Math.cos(ang) * 75,
          z: Math.sin(ang) * 75,
          rotY: 0,
          hp: 55 + chNum * 15,
          maxHp: 55 + chNum * 15,
          cooldown: 35
        });
      }
      if (chNum === 5) {
        state.boss = { x: 0, z: -85, rotY: 0, hp: 900, maxHp: 900, cooldown: 55, isSwinging: false, swingTimer: 0 };
      }
    }
    showStoryCutscene(chNum, titles[chNum] || 'Вперёд!');
  }
  window.launchStoryChapter = launchStoryChapter;
"""

s = s.replace("function startMatchNow(mode) {", story_patch + "\n  function startMatchNow(mode) {", 1)

s = re.sub(
    r"if \(gameMode === 'story'\) \{[\s\S]*?return;\s*\}",
    """if (gameMode === 'story') {
      document.getElementById('fnLobby').style.display = 'none';
      document.getElementById('battleChat').style.display = 'block';
      for (const pid in state.players) { state.players[pid].maxHp = 200; state.players[pid].hp = 200; }
      launchStoryChapter(1);
      return;
    }""",
    s,
    count=1
)

# 4. Закрытие катсцены по Пробелу снимает паузу и запускает бой
s = re.sub(
    r"if \(cin && cin\.style\.display === 'flex'\) cin\.style\.display = 'none';",
    "if (cin && cin.style.display === 'flex') { cin.style.display = 'none'; state.paused = false; }",
    s
)

# 5. При смене главы в бою открываем следующую катсцену
s = re.sub(
    r"if \(state\.chapter < 5\) \{[\s\S]*?state\.boss = \{[^}]*\};\s*\}",
    "if (state.chapter < 5) { launchStoryChapter(state.chapter + 1); }",
    s,
    count=1
)

# 6. Синхронизация режима 'story' при входе гостя и при старте матча
s = s.replace(
    "ws.send(JSON.stringify({ _chat: true, sys: 'start', mode: document.getElementById('fnMode').value }));",
    "gameMode = document.getElementById('fnMode').value; ws.send(JSON.stringify({ _chat: true, sys: 'start', mode: gameMode }));"
)
s = s.replace(
    "if (!isHost && m.sys === 'start') {",
    "if (!isHost && m.sys === 'start') { gameMode = m.mode; document.getElementById('gameMode').value = m.mode;"
)

scripts = re.findall(r'<script[^>]*>([\s\S]*?)</script>', s)
tf = tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8')
tf.write('\n'.join(scripts))
tf.close()
res = subprocess.run(['node', '--check', tf.name], capture_output=True, text=True)
os.remove(tf.name)
if res.returncode != 0:
    print("SYNTAX ERROR:", res.stderr)
    exit(1)

open("index.html", "w", encoding="utf-8").write(s)
print("STORY CUTSCENES, NOTEBOOK-2 ENEMIES AND 300x300 MAP READY!")

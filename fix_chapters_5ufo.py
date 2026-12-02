import re, subprocess, tempfile, os

s = open("index.html", encoding="utf-8").read()

# 1. В 3-й главе спавним ровно 5 инопланетян на тарелках: 2 слева и 3 справа
old_spawn_loop = re.search(r"for \(let i = 0; i < 4 \+ ch \* 2; i\+\+\) \{[\s\S]*?\}\s*\}", s)
new_spawn_loop = """if (ch === 3) {
        const flanks = [
          { x: -85, z: -35 }, { x: -85, z: 35 },
          { x:  85, z: -45 }, { x:  85, z:  0 }, { x: 85, z: 45 }
        ];
        flanks.forEach((pos, idx) => {
          state.enemies.push({
            id: ++bulletCounter, ufo: true,
            x: pos.x, z: pos.z, y: 12,
            phase: 'fly', timer: 160 + idx * 95,
            tx: pos.x, tz: pos.z, rotY: 0,
            hp: 55, maxHp: 55, cooldown: 40
          });
        });
      } else {
        const cnt = 4 + ch * 2;
        for (let i = 0; i < cnt; i++) {
          const a = (i / cnt) * Math.PI * 2;
          state.enemies.push({ id: ++bulletCounter, ufo: false, x: Math.cos(a)*85, z: Math.sin(a)*85, rotY: 0, hp: 55 + ch*15, maxHp: 55 + ch*15, cooldown: 35 });
        }
      }"""
if old_spawn_loop:
    s = s[:old_spawn_loop.start()] + new_spawn_loop + s[old_spawn_loop.end():]

# 2. Чёткое выделение каждой главы сверху экрана + заставка при переходе после 3-й главы
s = s.replace("launchStoryChapter(3);", "launchStoryChapter(1);")
s = s.replace("startChapter(3)", "startChapter(1)")

ch_banner_update = """
    const cl = document.getElementById('chapterLabel');
    if (cl) {
      cl.style.display = 'block';
      cl.style.background = 'rgba(225,29,72,0.85)';
      cl.style.color = '#fff';
      cl.style.fontSize = '15px';
      cl.textContent = '★ ГЛАВА ' + ch + ' ИЗ 5: ' + (sub[ch] || '') + ' ★';
    }
"""
s = s.replace("const cin = document.getElementById('cinematic');", ch_banner_update + "\n    const cin = document.getElementById('cinematic');", 1)

# 3. Убеждаемся, что при победе над всеми 5 инопланетянами в 3-й главе открывается Глава 4 с заставкой
s = s.replace(
    "if (state.chapter < 5) { launchStoryChapter(state.chapter + 1); }",
    "if (state.chapter < 5) { launchStoryChapter(state.chapter + 1); if (isHost && ws && ws.readyState === 1) ws.send(JSON.stringify({ _chat: true, sys: 'nextCh', ch: state.chapter })); }"
)
s = s.replace(
    "if (!isHost && m.sys === 'start') {",
    "if (!isHost && m.sys === 'nextCh' && typeof launchStoryChapter === 'function') { launchStoryChapter(m.ch); }\n      if (!isHost && m.sys === 'start') {"
)

sc = '\n'.join(re.findall(r'<script[^>]*>([\s\S]*?)</script>', s))
tf = tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8'); tf.write(sc); tf.close()
r = subprocess.run(['node', '--check', tf.name], capture_output=True, text=True); os.remove(tf.name)
if r.returncode != 0:
    print("SYNTAX ERROR:", r.stderr)
    exit(1)

open("index.html", "w", encoding="utf-8").write(s)
print("5 UFO FLANKS AND CHAPTER BANNERS READY!")

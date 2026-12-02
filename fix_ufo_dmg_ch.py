import re, subprocess, tempfile, os

s = open("index.html", encoding="utf-8").read()

# 1. Чиним урон по игрокам от удара инопланетянина сверху (честное снятие -35 HP + респавн при 0 HP)
old_slam = re.search(r"for \(const id of pIds\) \{[\s\S]*?pl\.hp -= \d+;[\s\S]*?\}\s*\}", s)
new_slam = """for (const id of pIds) {
          const pl = state.players[id];
          if (Math.hypot(pl.x - e.tx, pl.z - e.tz) < 11) {
            pl.hp = Math.max(0, pl.hp - 35);
            if (pl.hp <= 0) {
              const sp = SPAWNS[0];
              pl.x = sp.x; pl.z = sp.z; pl.hp = pl.maxHp;
            }
          }
        }"""
if old_slam:
    s = s[:old_slam.start()] + new_slam + s[old_slam.end():]

# 2. Заменяем старый блок смены глав на прямой вызов launchStoryChapter(state.chapter + 1), чтобы баннер и катсцена ГЛАВА 4 / ГЛАВА 5 срабатывали 100%
old_ch_block = re.search(r"// --- Кооперативный Сюжет \(5 глав\) ---[\s\S]*?state\.chapterStatus = 'won';[\s\S]*?\}\s*\}\s*\}", s)
new_ch_block = """// --- Кооперативный Сюжет (5 глав) ---
  if (gameMode === 'story' && state.chapterStatus === 'playing') {
    if (state.enemies.length === 0 && (!state.boss || state.boss.hp <= 0)) {
      if (state.chapter < 5) {
        const nextCh = state.chapter + 1;
        if (typeof launchStoryChapter === 'function') {
          launchStoryChapter(nextCh);
        } else {
          state.chapter = nextCh;
        }
        if (isHost && ws && ws.readyState === 1) {
          ws.send(JSON.stringify({ _chat: true, sys: 'nextCh', ch: nextCh }));
        }
      } else {
        state.chapterStatus = 'won';
        clearAllEnemiesAndZones();
        const hud = document.getElementById('topChapterHud');
        if (hud) { hud.style.display = 'block'; hud.textContent = '🏆 ПОБЕДА! ВСЕ 5 ГЛАВ ПРОЙДЕНЫ!'; }
        const wsEl = document.getElementById('winScreen');
        if (wsEl) wsEl.style.display = 'flex';
      }
    }
  }"""
if old_ch_block:
    s = s[:old_ch_block.start()] + new_ch_block + s[old_ch_block.end():]

# 3. Выносим launchStoryChapter и clearAllEnemiesAndZones в window, чтобы updateHost гарантированно их видел
s = s.replace("function clearAllEnemiesAndZones()", "window.clearAllEnemiesAndZones = function()")
s = s.replace("function launchStoryChapter(ch)", "window.launchStoryChapter = function(ch)")

sc = '\n'.join(re.findall(r'<script[^>]*>([\s\S]*?)</script>', s))
tf = tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8'); tf.write(sc); tf.close()
r = subprocess.run(['node', '--check', tf.name], capture_output=True, text=True); os.remove(tf.name)
if r.returncode != 0:
    print("SYNTAX ERROR:", r.stderr)
    exit(1)

open("index.html", "w", encoding="utf-8").write(s)
print("UFO DAMAGE AND CHAPTER 4/5 TRANSITION FIXED!")

import re, subprocess, tempfile, os
s = open("index.html", encoding="utf-8").read()

# 1. Фиксим урон от удара тарелки сверху по игрокам в красном круге
s = s.replace("const sp = SPAWNS; pl.x = sp.x; pl.z = sp.z; pl.hp = pl.maxHp;", "const sp = SPAWNS; pl.x = sp.x; pl.z = sp.z; pl.hp = pl.maxHp;")
s = s.replace("pl.hp -= 25;", "pl.hp = Math.max(0, pl.hp - 35);")

# 2. Делаем функции глав глобальными, чтобы переход на Главу 4 и Главу 5 всегда обновлял баннер и катсцену
s = s.replace("function clearAllEnemiesAndZones()", "window.clearAllEnemiesAndZones = function()")
s = s.replace("function launchStoryChapter(ch)", "window.launchStoryChapter = function(ch)")
s = re.sub(
    r"if \(state\.chapter < 5\) \{[\s\S]*?state\.boss = \{[^}]*\};\s*\}",
    "if (state.chapter < 5) { window.launchStoryChapter(state.chapter + 1); if (isHost && ws && ws.readyState === 1) ws.send(JSON.stringify({ _chat: true, sys: 'nextCh', ch: state.chapter })); }",
    s,
    count=1
)

sc = '\n'.join(re.findall(r'<script[^>]*>([\s\S]*?)</script>', s))
tf = tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8'); tf.write(sc); tf.close()
r = subprocess.run(['node', '--check', tf.name], capture_output=True, text=True); os.remove(tf.name)
if r.returncode != 0: print("ERR:", r.stderr); exit(1)

open("index.html", "w", encoding="utf-8").write(s)
print("ALL FIXED OK!")

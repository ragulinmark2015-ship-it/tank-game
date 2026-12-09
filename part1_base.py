import subprocess, re

log = subprocess.check_output(["git", "log", "--oneline", "-n", "60"], text=True)
target = None
for line in log.splitlines():
    if "build 3D 5-floor" in line or "winter city with snow" in line:
        target = line.split()[0]
        break
assert target, "базовый коммит не найден — посмотри git log --oneline -n 60"

subprocess.run(["git", "checkout", target, "--", "index.html", "tank-server/server.js"], check=True)
print("BASE:", target)

s = open("index.html", encoding="utf-8").read()
old_sel = re.search(r'<select id="fnMode"[\s\S]*?</select>', s)
assert old_sel, "не найден #fnMode"
s = s[:old_sel.start()] + """<select id="fnMode" style="width:100%;padding:10px;border-radius:8px;background:#1e293b;color:#fff;border:2px solid #38bdf8;font-weight:bold;margin-bottom:10px;">
          <option value="pvp">⚔️ КОРОЛЕВСКАЯ БИТВА (PvP)</option>
          <option value="story">📖 СЮЖЕТ: УЧИТЕЛЬНИЦА ИСТОРИИ</option>
          <option value="br">👑 КОРОЛЕВСКАЯ БИТВА (Буря + Возрождение)</option>
          <option value="football">⚽ ФУТБОЛ (1 игрок)</option>
        </select>""" + s[old_sel.end():]

open("index.html", "w", encoding="utf-8").write(s)
print("STEP 1 OK")

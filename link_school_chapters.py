import re, subprocess, tempfile, os
s = open("index.html", encoding="utf-8").read()

# 1. Возвращаем старт сюжета строго с 1-й главы!
s = s.replace("launchStoryChapter(3);", "launchStoryChapter(1);")
s = s.replace("startChapter(3)", "startChapter(1)")

# 2. Каждая глава (1..5) загружает свою школьную карту (в 5-й главе — огромный Кабинет Исторички №4!)
s = s.replace(
    "if (typeof buildMap === 'function') buildMap(((ch - 1) % 3) + 1);",
    "const chMap = {1:1, 2:2, 3:3, 4:1, 5:4}; if (typeof buildMap === 'function') buildMap(chMap[ch] || 1);"
)

# 3. Точные названия глав, совпадающие с картами
old_sub = re.search(r"const sub = \{[^}]+\};", s)
if old_sub:
    s = s[:old_sub.start()] + "const sub = {1:'Школьный двор и футбольное поле',2:'Школьные классы',3:'Крыша школы (5 инопланетян)',4:'Школьный двор (Оборона поля)',5:'Кабинет Исторички (Финал)'};" + s[old_sub.end():]

# 4. Безопасные точки появления танков (во дворе/классах/кабинете без застревания в стенах и партах)
s = re.sub(
    r"const SPAWNS = \[[\s\S]*?\];",
    """const SPAWNS = [
  { x: -25, z:  95, rotY: 0 },
  { x:  25, z:  95, rotY: 0 },
  { x: -45, z:  95, rotY: 0 },
  { x:  45, z:  95, rotY: 0 },
  { x: -25, z:  80, rotY: 0 },
  { x:  25, z:  80, rotY: 0 }
];""",
    s,
    count=1
)

sc = '\n'.join(re.findall(r'<script[^>]*>([\s\S]*?)</script>', s))
tf = tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8'); tf.write(sc); tf.close()
r = subprocess.run(['node', '--check', tf.name], capture_output=True, text=True); os.remove(tf.name)
if r.returncode != 0: print("ERR:", r.stderr); exit(1)

open("index.html", "w", encoding="utf-8").write(s)
print("ALL 5 CHAPTERS LINKED TO PS5 SCHOOL MAPS!")

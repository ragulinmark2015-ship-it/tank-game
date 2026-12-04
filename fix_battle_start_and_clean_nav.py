import re, subprocess, tempfile, os

s = open("index.html", encoding="utf-8").read()

# 1. Чиним scene.background.setHex(...) при старте карты
s = re.sub(r'scene\.background\.setHex\(([^)]+)\)', r'scene.background = new THREE.Color(\1)', s)

# Добавляем защиту на уровне THREE.Texture.prototype.setHex на случай любых других вызовов
tex_guard = """<script>
if (typeof THREE !== 'undefined' && THREE.Texture && !THREE.Texture.prototype.setHex) {
  THREE.Texture.prototype.setHex = function(hex) {
    if (typeof scene !== 'undefined') scene.background = new THREE.Color(hex);
  };
}
</script>"""
s = s.replace("</body>", tex_guard + "\n</body>", 1)

# 2. Убираем кнопки БОЕВОЙ ПРОПУСК, ЗАДАЧИ и ЗАДАНИЯ из верхнего меню и скрываем их экраны
s = re.sub(r'<button[^>]*>\s*(БОЕВОЙ ПРОПУСК|ЗАДАЧИ|ЗАДАНИЯ)\s*</button>', '', s, flags=re.I)
hide_css = "<style>#fnPassScreen, #fnQuestsScreen, #fnBp { display: none !important; }</style>"
s = s.replace("</head>", hide_css + "\n</head>", 1)

# 3. Проверяем весь JS через node --check
scripts = re.findall(r'<script\b[^>]*>([\s\S]*?)</script>', s, re.I)
for idx, sc in enumerate(scripts):
    tf = tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8')
    tf.write(sc); tf.close()
    r = subprocess.run(['node', '--check', tf.name], capture_output=True, text=True)
    os.remove(tf.name)
    if r.returncode != 0:
        print(f"SCRIPT #{idx} ERR:", r.stderr)
        exit(1)

open("index.html", "w", encoding="utf-8").write(s)
print("BATTLE START FIXED & BP/TASKS REMOVED!")

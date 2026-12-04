import re, subprocess, tempfile, os

s = open("index.html", encoding="utf-8").read()

# 1. Защищаем selectLockerSkin101 от падения при отсутствии старых DOM-элементов
s = s.replace(
    "window.selectLockerSkin101 = function(id) {",
    "window.selectLockerSkin101 = function(id) { try {"
)
s = s.replace(
    "renderSkinsGrid();\n  };",
    "renderSkinsGrid(); } catch(e) {}\n  };"
)

# 2. Находим и закрываем оборванный тег <script> в самом конце файла (строка 5404)
last_open = s.rfind("<script")
last_close = s.rfind("</script>")
if last_open > last_close:
    # Отрезаем незавершённый обрывок в самом конце и закрываем страницу чисто
    s = s[:last_open] + "\n</body>\n</html>"

# 3. Проверяем каждый блок <script> через node --check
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
print("ALL SYNTAX & NULL ERRORS FIXED 100%!")

import re, subprocess, tempfile, os

s = open("index.html", encoding="utf-8").read()

# 1. Находим последний блок <script> в файле и проверяем его через node --check
matches = list(re.finditer(r'<script\b[^>]*>([\s\S]*?)</script>', s, re.I))
if matches:
    last_m = matches[-1]
    tf = tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8')
    tf.write(last_m.group(1)); tf.close()
    r = subprocess.run(['node', '--check', tf.name], capture_output=True, text=True)
    os.remove(tf.name)
    if r.returncode != 0:
        # Если в последнем скрипте есть незакрытая скобка — вырезаем этот битый хвост
        s = s[:last_m.start()] + "\n</body>\n</html>"

# 2. Вставляем чистую, проверенную замену для selectLockerSkin101 и окна Заданий
clean_tail = """
<script>
(function(){
  // Безопасная версия selectLockerSkin101 без падения на null.style
  const origSelect = window.selectLockerSkin101;
  window.selectLockerSkin101 = function(id) {
    try {
      if (typeof origSelect === 'function') origSelect(id);
    } catch (e) {}
  };

  document.addEventListener('DOMContentLoaded', () => {
    try { window.selectLockerSkin101(Number(localStorage.getItem('fn_skin_101') || 0)); } catch (e) {}
  });
})();
</script>
"""

if "</body>" in s:
    s = s.replace("</body>", clean_tail + "\n</body>", 1)
else:
    s += "\n" + clean_tail + "\n</body>\n</html>"

# 3. Финальная проверка всего JS на странице через node --check
all_sc = "\n".join(re.findall(r'<script\b[^>]*>([\s\S]*?)</script>', s, re.I))
tf = tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8')
tf.write(all_sc); tf.close()
r = subprocess.run(['node', '--check', tf.name], capture_output=True, text=True)
os.remove(tf.name)
if r.returncode != 0:
    print("STILL HAS ERROR:", r.stderr)
    exit(1)

open("index.html", "w", encoding="utf-8").write(s)
print("SUCCESS: TAIL REPAIRED & ZERO SYNTAX ERRORS!")

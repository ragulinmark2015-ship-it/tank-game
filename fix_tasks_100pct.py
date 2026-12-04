import re, subprocess, tempfile, os

s = open("index.html", encoding="utf-8").read()

# 1. Вырезаем кнопку БОЕВОЙ ПРОПУСК из верхнего меню
s = re.sub(r'<button[^>]*>\s*БОЕВОЙ ПРОПУСК\s*</button>', '', s, flags=re.IGNORECASE)

# 2. Добавляем полноэкранное окно ЗАДАЧИ в самый конец перед </body>
quests_html = """
<style id="tasksPageCss">
  #fnQuestsScreen {
    display: none; position: fixed; inset: 0; z-index: 99999;
    background: radial-gradient(circle at 45% 45%, #1d4ed8 0%, #1e3a8a 55%, #0f172a 100%);
    font-family: 'Segoe UI', sans-serif; color: #fff; padding: 68px 28px 20px;
  }
</style>

<div id="fnQuestsScreen">
  <div style="max-width:1360px;margin:0 auto;display:grid;grid-template-columns:260px 1fr 300px;gap:18px;height:100%;">
    <!-- Левая колонка: Категории -->
    <div id="qCatsBox" style="display:flex;flex-direction:column;gap:8px;overflow-y:auto;"></div>

    <!-- Центральная колонка: Список заданий с XP -->
    <div style="display:flex;flex-direction:column;overflow-y:auto;padding-right:6px;">
      <div style="background:linear-gradient(90deg,#0f172a,#1e3a8a);border-left:5px solid #facc15;padding:12px 18px;border-radius:8px;margin-bottom:14px;">
        <div id="qTitleText" style="font-size:20px;font-weight:900;">ШКОЛЬНЫЕ ИСПЫТАНИЯ (СЕЗОН 1)</div>
        <div style="display:flex;justify-content:space-between;font-size:12px;color:#93c5fd;margin-top:6px;">
          <span>Выполняйте задания на острове Школа</span>
          <span id="qProgText" style="color:#fff;font-weight:900;">3 / 10</span>
        </div>
        <div style="height:6px;background:rgba(255,255,255,0.15);border-radius:3px;margin-top:6px;">
          <div id="qProgBar" style="width:30%;height:100%;background:#38bdf8;"></div>
        </div>
      </div>
      <div id="qItemsBox" style="display:flex;flex-direction:column;gap:10px;"></div>
    </div>

    <!-- Правая колонка: Карта острова Школа и кнопка ВЫЙТИ -->
    <div style="display:flex;flex-direction:column;justify-content:space-between;">
      <div style="background:rgba(15,23,42,0.8);border:1.5px solid #38bdf8;border-radius:12px;padding:10px;">
        <div style="font-size:11px;font-weight:900;color:#38bdf8;margin-bottom:6px;">КАРТА ОСТРОВА: ШКОЛА</div>
        <canvas id="qSchoolMap" width="270" height="310" style="width:100%;border-radius:8px;display:block;"></canvas>
      </div>
      <button onclick="window.closeTasksOverlay()" style="width:100%;background:#facc15;color:#090d16;border:none;padding:12px;border-radius:8px;font-weight:900;font-size:13px;cursor:pointer;margin-top:10px;">[ESC] ВЫЙТИ В ЛОББИ</button>
    </div>
  </div>
</div>

<script>
(function(){
  const DATA = {
    school: {
      title: 'ШКОЛЬНЫЕ ИСПЫТАНИЯ (СЕЗОН 1)', prog: '3 / 10', pct: 30,
      list: Array.from({length: 10}, (_, i) => ({
        t: `Этап ${i+1} из 10. Уничтожьте ${3 + i*2} танков возле Главной Школы`,
        p: `${i < 3 ? 3 + i*2 : 0} / ${3 + i*2}`, xp: '20Т.'
      }))
    },
    weekly: {
      title: 'ЕЖЕНЕДЕЛЬНЫЕ ЗАДАНИЯ', prog: '2 / 10', pct: 20,
      list: Array.from({length: 10}, (_, i) => ({
        t: `Неделя ${i+1}. Нанесите ${(i+1)*500} ед. урона из снайперского прицела [V]`,
        p: `${i < 2 ? (i+1)*500 : 0} / ${(i+1)*500}`, xp: '25Т.'
      }))
    },
    daily: {
      title: 'ЕЖЕДНЕВНЫЕ ИСПЫТАНИЯ', prog: '1 / 10', pct: 10,
      list: Array.from({length: 10}, (_, i) => ({
        t: `День ${i+1}. Сыграйте ${i+1} матчей на Школьном дворе`,
        p: `${i === 0 ? 1 : 0} / ${i+1}`, xp: '15Т.'
      }))
    },
    milestones: {
      title: 'ВЕХИ ТАНКИСТА', prog: '4 / 10', pct: 40,
      list: Array.from({length: 10}, (_, i) => ({
        t: `Веха ${i+1}. Победите в ${(i+1)*3} матчах Королевской битвы`,
        p: `${i < 4 ? (i+1)*3 : 0} / ${(i+1)*3}`, xp: '50Т.'
      }))
    }
  };

  window.switchQCat = function(key) {
    const d = DATA[key] || DATA.school;
    const cats = document.getElementById('qCatsBox');
    if (cats) {
      cats.innerHTML = [
        ['school', 'ШКОЛЬНЫЕ ИСПЫТАНИЯ', '10 ЭТАПОВ'],
        ['weekly', 'ЕЖЕНЕДЕЛЬНО', '10 ЗАДАНИЙ'],
        ['daily', 'ЕЖЕДНЕВНО', '10 ЗАДАНИЙ'],
        ['milestones', 'ВЕХИ', '10 РЕКОРДОВ']
      ].map(([k, name, sub]) => {
        const on = k === key;
        return `<div onclick="window.switchQCat('${k}')" style="padding:12px 14px;border-radius:10px;cursor:pointer;background:${on?'#fff':'rgba(15,23,42,0.85)'};color:${on?'#090d16':'#fff'};border:1.5px solid ${on?'#fff':'#38bdf8'};">
          <div style="font-size:13px;font-weight:900;">${name}</div>
          <div style="font-size:10px;opacity:0.8;margin-top:2px;">${sub}</div>
        </div>`;
      }).join('');
    }
    document.getElementById('qTitleText').textContent = d.title;
    document.getElementById('qProgText').textContent = d.prog;
    document.getElementById('qProgBar').style.width = d.pct + '%';
    document.getElementById('qItemsBox').innerHTML = d.list.map(it => `
      <div style="background:rgba(30,58,138,0.8);border:1.5px solid #60a5fa;border-radius:10px;padding:11px 15px;display:flex;justify-content:space-between;align-items:center;gap:10px;">
        <div>
          <div style="font-size:13px;font-weight:800;">${it.t}</div>
          <div style="font-size:11px;color:#93c5fd;margin-top:3px;">Прогресс: <b style="color:#fff;">${it.p}</b></div>
        </div>
        <div style="background:#1d4ed8;border:1.5px solid #93c5fd;border-radius:8px;padding:5px 11px;text-align:center;flex-shrink:0;">
          <div style="font-size:9px;color:#bfdbfe;font-weight:900;">XP</div>
          <div style="font-size:13px;font-weight:900;">${it.xp}</div>
        </div>
      </div>
    `).join('');
  };

  function drawMap() {
    const c = document.getElementById('qSchoolMap');
    if (!c) return;
    const x = c.getContext('2d');
    x.fillStyle = '#0369a1'; x.fillRect(0, 0, 270, 310);
    x.fillStyle = '#4d7c0f'; x.beginPath(); x.roundRect(20, 20, 230, 270, 36); x.fill();
    x.strokeStyle = '#fde047'; x.lineWidth = 2; x.stroke();
    x.strokeStyle = '#334155'; x.lineWidth = 4;
    x.beginPath(); x.moveTo(135, 20); x.lineTo(135, 290); x.moveTo(20, 155); x.lineTo(250, 155); x.stroke();
    x.fillStyle = '#fff'; x.font = 'bold 10px sans-serif'; x.textAlign = 'center';
    x.fillText('ГЛАВНАЯ ШКОЛА', 135, 125); x.fillText('СПОРТ-СТАДИОН', 192, 145);
    x.fillText('ШКОЛЬНЫЙ ДВОР', 135, 200); x.fillText('ЧАСТНЫЕ ДОМА', 78, 88);
  }

  window.openTasksOverlay = function() {
    const qs = document.getElementById('fnQuestsScreen');
    const lk = document.getElementById('fnLockerScreen');
    if (lk) lk.style.display = 'none';
    if (qs) {
      qs.style.display = 'block';
      window.switchQCat('school');
      drawMap();
    }
  };

  window.closeTasksOverlay = function() {
    const qs = document.getElementById('fnQuestsScreen');
    if (qs) qs.style.display = 'none';
  };

  // Перехват клика по кнопке ЗАДАЧИ / ЗАДАНИЯ сверху
  document.addEventListener('click', function(e) {
    const btn = e.target.closest('button');
    if (!btn) return;
    const t = (btn.textContent || '').trim().toUpperCase();
    if (t === 'ЗАДАЧИ' || t === 'ЗАДАНИЯ') {
      e.preventDefault();
      e.stopImmediatePropagation();
      window.openTasksOverlay();
    } else if (t === 'ГЛАВНАЯ' || t === 'ИГРАТЬ' || t === 'ШКАФЧИК' || t === 'ГАРДЕРОБ') {
      window.closeTasksOverlay();
    }
  }, true);

  window.addEventListener('keydown', e => { if (e.code === 'Escape') window.closeTasksOverlay(); });
})();
</script>
"""

if 'id="fnQuestsScreen"' not in s:
    s = s.replace("</body>", quests_html + "\n</body>", 1)

sc = '\n'.join(re.findall(r'<script[^>]*>([\s\S]*?)</script>', s))
tf = tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8'); tf.write(sc); tf.close()
r = subprocess.run(['node', '--check', tf.name], capture_output=True, text=True); os.remove(tf.name)
if r.returncode != 0:
    print("SYNTAX ERROR:", r.stderr)
    exit(1)

open("index.html", "w", encoding="utf-8").write(s)
print("TASKS SCREEN INSTALLED & BATTLE PASS BUTTON REMOVED!")

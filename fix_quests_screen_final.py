import re, subprocess, tempfile, os

s = open("index.html", encoding="utf-8").read()

# 1. Удаляем старые заготовки экрана Заданий, чтобы не было дубликатов
s = re.sub(r'<div id="fnQuestsScreen"[\s\S]*?</div>\s*</div>\s*</div>', '', s)

# 2. Добавляем полноэкранную страницу ЗАДАНИЯ в стиле Fortnite с картой острова «Школа»
quests_block = """
<div id="fnQuestsScreen" style="display:none;position:fixed;inset:0;z-index:2900;background:radial-gradient(circle at 45% 45%, #1d4ed8 0%, #1e3a8a 55%, #0f172a 100%);font-family:'Segoe UI',sans-serif;color:#fff;padding:68px 28px 20px;">
  <div style="max-width:1380px;margin:0 auto;display:grid;grid-template-columns:280px 1fr 310px;gap:18px;height:100%;">
    <div id="qCategoriesCol" style="display:flex;flex-direction:column;gap:8px;overflow-y:auto;"></div>
    <div style="display:flex;flex-direction:column;overflow-y:auto;">
      <div style="background:linear-gradient(90deg,#0f172a,#1e3a8a);border-left:5px solid #facc15;padding:12px 18px;border-radius:8px;margin-bottom:14px;">
        <div id="qHeaderTitle" style="font-size:20px;font-weight:900;">ШКОЛЬНЫЕ ИСПЫТАНИЯ</div>
        <div style="display:flex;justify-content:space-between;font-size:12px;color:#93c5fd;margin-top:6px;">
          <span>Выполняйте задания сезона</span><span id="qHeaderProg" style="color:#fff;font-weight:900;">1 / 3</span>
        </div>
        <div style="height:6px;background:rgba(255,255,255,0.15);border-radius:3px;margin-top:6px;"><div id="qHeaderBar" style="width:45%;height:100%;background:#38bdf8;"></div></div>
      </div>
      <div id="qTasksList" style="display:flex;flex-direction:column;gap:10px;"></div>
    </div>
    <div style="display:flex;flex-direction:column;justify-content:space-between;">
      <div style="background:rgba(15,23,42,0.75);border:1.5px solid #38bdf8;border-radius:12px;padding:10px;">
        <div style="font-size:11px;font-weight:900;color:#38bdf8;margin-bottom:6px;">КАРТА ОСТРОВА: ШКОЛА</div>
        <canvas id="schoolMapCvs" width="280" height="320" style="width:100%;border-radius:8px;display:block;"></canvas>
      </div>
      <div style="display:flex;gap:8px;margin-top:10px;">
        <button onclick="if(window.showToast)window.showToast('Категория отслеживается!');" style="flex:1;background:rgba(15,23,42,0.85);color:#fff;border:1.5px solid #60a5fa;padding:10px;border-radius:8px;font-weight:900;font-size:11px;cursor:pointer;">ОТСЛЕЖИВАТЬ</button>
        <button onclick="window.closeQuestsPage()" style="background:#fff;color:#090d16;border:none;padding:10px 16px;border-radius:8px;font-weight:900;font-size:11px;cursor:pointer;">[Esc] ВЫЙТИ</button>
      </div>
    </div>
  </div>
</div>

<script>
(function(){
  function drawTankThumb(c1, c2, hull, turret, acc) {
    const c = document.createElement('canvas'); c.width = 280; c.height = 130;
    const x = c.getContext('2d');
    const g = x.createLinearGradient(0, 0, 280, 130); g.addColorStop(0, c1); g.addColorStop(1, c2);
    x.fillStyle = g; x.fillRect(0, 0, 280, 130);
    x.fillStyle = '#94a3b8'; x.fillRect(152, 46, 76, 8);
    x.fillStyle = turret; x.beginPath(); x.moveTo(95, 62); x.lineTo(108, 38); x.lineTo(164, 38); x.lineTo(176, 62); x.fill();
    x.fillStyle = acc; x.fillRect(114, 46, 44, 5);
    x.fillStyle = hull; x.beginPath(); x.moveTo(64, 86); x.lineTo(80, 62); x.lineTo(196, 62); x.lineTo(212, 86); x.fill();
    x.fillStyle = '#0f172a'; x.beginPath(); x.roundRect(68, 86, 140, 22, 10); x.fill();
    return c.toDataURL();
  }

  const Q_CATS = [
    { id: 'mid', name: 'НАГРАДЫ СЕРЕДИНЫ СЕЗОНА', sub: 'ОКРАСЫ ТАНКА', prog: '2 / 4', pct: 50, thumb: drawTankThumb('#b45309','#451a03','#facc15','#fde047','#38bdf8'),
      tasks: [{ text: 'Этап 1 из 4. Уничтожьте 5 танков возле Главной Школы', count: '5 / 5', xp: '20Т.' }, { text: 'Этап 2 из 4. Займите Спорт-стадион', count: '1 / 1', xp: '20Т.' }] },
    { id: 'school', name: 'ШКОЛЬНЫЕ ИСПЫТАНИЯ', sub: 'СЕЗОН 1: ШКОЛА', prog: '1 / 3', pct: 33, thumb: drawTankThumb('#0284c7','#1e3a8a','#38bdf8','#7dd3fc','#facc15'),
      tasks: [{ text: 'Этап 1 из 3. Выживите среди 25 танков на Школьном дворе', count: '1 / 1', xp: '20Т.' }, { text: 'Этап 2 из 3. Уничтожьте 3 противников у школьных автобусов', count: '0 / 3', xp: '20Т.' }] },
    { id: 'weekly', name: 'ЕЖЕНЕДЕЛЬНО', sub: 'НОВЫЕ ЗАДАНИЯ', prog: '3 / 5', pct: 60, thumb: drawTankThumb('#6d28d9','#2e1065','#a855f7','#d8b4fe','#f43f5e'),
      tasks: [{ text: 'Нанесите 1500 урона из снайперского прицела [V]', count: '800 / 1500', xp: '20Т.' }] },
    { id: 'daily', name: 'ЕЖЕДНЕВНО', sub: 'ОПЫТ СЕЗОНА', prog: '1 / 3', pct: 33, thumb: drawTankThumb('#15803d','#052e16','#22c55e','#86efac','#fde047'),
      tasks: [{ text: 'Сыграйте 2 матча в Нулевой высоте', count: '1 / 2', xp: '15Т.' }] }
  ];

  window.selectQuestCategory = function(id) {
    const cat = Q_CATS.find(c => c.id === id) || Q_CATS[1];
    document.getElementById('qCategoriesCol').innerHTML = Q_CATS.map(c => {
      const on = c.id === cat.id;
      return `<div onclick="window.selectQuestCategory('${c.id}')" style="display:flex;align-items:center;gap:10px;padding:8px;border-radius:10px;cursor:pointer;background:${on?'#fff':'rgba(15,23,42,0.8)'};color:${on?'#090d16':'#fff'};border:1.5px solid ${on?'#fff':'#38bdf8'};">
        <img src="${c.thumb}" style="width:52px;height:52px;border-radius:8px;object-fit:cover;" />
        <div><div style="font-size:12px;font-weight:900;">${c.name}</div><div style="font-size:10px;opacity:0.8;">${c.sub}</div></div>
      </div>`;
    }).join('');
    document.getElementById('qHeaderTitle').textContent = cat.name;
    document.getElementById('qHeaderProg').textContent = cat.prog;
    document.getElementById('qHeaderBar').style.width = cat.pct + '%';
    document.getElementById('qTasksList').innerHTML = cat.tasks.map(t => `<div style="background:rgba(30,58,138,0.8);border:1.5px solid #60a5fa;border-radius:10px;padding:12px 16px;display:flex;justify-content:space-between;align-items:center;">
      <div><div style="font-size:13px;font-weight:800;">${t.text}</div><div style="font-size:11px;color:#93c5fd;margin-top:4px;">Прогресс: <b style="color:#fff;">${t.count}</b></div></div>
      <div style="background:#1d4ed8;border:1.5px solid #93c5fd;border-radius:8px;padding:6px 12px;text-align:center;"><div style="font-size:10px;color:#bfdbfe;font-weight:900;">XP</div><div style="font-size:13px;font-weight:900;">${t.xp}</div></div>
    </div>`).join('');
  };

  function drawSchoolIsland() {
    const c = document.getElementById('schoolMapCvs');
    if (!c) return;
    const x = c.getContext('2d');
    x.fillStyle = '#0369a1'; x.fillRect(0, 0, 280, 320);
    x.fillStyle = '#4d7c0f'; x.beginPath(); x.roundRect(22, 22, 236, 276, 40); x.fill();
    x.strokeStyle = '#fde047'; x.lineWidth = 2; x.stroke();
    x.strokeStyle = '#334155'; x.lineWidth = 5;
    x.beginPath(); x.moveTo(140, 22); x.lineTo(140, 298); x.moveTo(22, 160); x.lineTo(258, 160); x.stroke();
    x.fillStyle = '#fff'; x.font = 'bold 10px sans-serif'; x.textAlign = 'center';
    x.fillText('ГЛАВНАЯ ШКОЛА', 140, 130); x.fillText('СПОРТ-СТАДИОН', 198, 150);
    x.fillText('ШКОЛЬНЫЙ ДВОР', 140, 205); x.fillText('ЧАСТНЫЕ ДОМА', 82, 90);
  }

  window.openQuestsPage = function() {
    const qs = document.getElementById('fnQuestsScreen');
    if (qs) qs.style.display = 'block';
    window.selectQuestCategory('school');
    drawSchoolIsland();
  };

  window.closeQuestsPage = function() {
    const qs = document.getElementById('fnQuestsScreen');
    if (qs) qs.style.display = 'none';
    if (typeof window.fnSwitchTab === 'function') window.fnSwitchTab('play');
    if (typeof window.openFnPage === 'function') window.openFnPage('play');
  };

  // Перехватываем клик по кнопке ЗАДАЧИ / ЗАДАНИЯ сверху независимо от того, какая функция на ней висит
  document.addEventListener('click', function(e) {
    const btn = e.target.closest('button');
    if (!btn) return;
    const txt = (btn.textContent || '').trim().toUpperCase();
    if (txt === 'ЗАДАЧИ' || txt === 'ЗАДАНИЯ') {
      e.preventDefault();
      e.stopPropagation();
      window.openQuestsPage();
    } else if (txt === 'ГЛАВНАЯ' || txt === 'ИГРАТЬ' || txt === 'ШКАФЧИК' || txt === 'ГАРДЕРОБ' || txt === 'БОЕВОЙ ПРОПУСК') {
      const qs = document.getElementById('fnQuestsScreen');
      if (qs) qs.style.display = 'none';
    }
  }, true);

  window.addEventListener('keydown', function(e) {
    if (e.code === 'Escape') window.closeQuestsPage();
  });
})();
</script>
"""

s = s.replace("</body>", quests_block + "\n</body>", 1)

sc = '\n'.join(re.findall(r'<script[^>]*>([\s\S]*?)</script>', s))
tf = tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8'); tf.write(sc); tf.close()
r = subprocess.run(['node', '--check', tf.name], capture_output=True, text=True); os.remove(tf.name)
if r.returncode != 0:
    print("SYNTAX ERROR:", r.stderr)
    exit(1)

open("index.html", "w", encoding="utf-8").write(s)
print("QUESTS PAGE FIXED & CONNECTED TO TOP TAB!")

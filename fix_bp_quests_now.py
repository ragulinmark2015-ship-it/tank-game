import re, subprocess, tempfile, os

s = open("index.html", encoding="utf-8").read()

# Удаляем возможные старые заготовки экранов БП и Заданий
s = re.sub(r'<div id="fnPassScreen"[\s\S]*?</div>\s*</div>\s*</div>', '', s)
s = re.sub(r'<div id="fnQuestsScreen"[\s\S]*?</div>\s*</div>\s*</div>', '', s)

# Вставляем точные экраны Боевого Пропуска (золотой, 3D-танк по центру) и Заданий (синий, карта Школы справа)
bp_quests_block = """
<!-- ЭКРАН БОЕВОГО ПРОПУСКА (ЗОЛОТОЙ ФОН + 3D-ТАНК ПО ЦЕНТРУ + 5 КАРТОЧЕК) -->
<div id="fnPassScreen" style="display:none;position:fixed;inset:0;z-index:2750;background:radial-gradient(circle at 50% 45%, rgba(245,158,11,0.12) 0%, rgba(180,83,9,0.78) 42%, rgba(92,38,6,0.96) 100%);font-family:'Segoe UI',sans-serif;color:#fff;padding:68px 36px 20px;flex-direction:column;justify-content:space-between;pointer-events:none;">
  <div style="max-width:1380px;width:100%;margin:0 auto;display:flex;justify-content:space-between;align-items:flex-start;">
    <div style="max-width:340px;pointer-events:auto;">
      <span style="background:#facc15;color:#090d16;font-size:11px;font-weight:900;padding:2px 8px;border-radius:4px;">СЕЗОН 1: ШКОЛА</span>
      <div style="font-size:38px;font-weight:900;line-height:1.02;text-transform:uppercase;margin-top:6px;text-shadow:0 4px 18px rgba(0,0,0,0.5);">НАГРАДЫ<br>БОЕВОГО<br>ПРОПУСКА</div>
      <div style="font-size:12px;color:#fef3c7;margin:10px 0 14px;">Выбери карточку снизу, чтобы осмотреть 3D-танк на подиуме по центру!</div>
      <div style="display:flex;gap:18px;">
        <div><b id="bpDoneCount" style="font-size:18px;color:#4ade80;">12/100 ✓</b><div style="font-size:10px;color:#fde68a;font-weight:800;">НАГРАДЫ</div></div>
        <div><b style="font-size:18px;color:#4ade80;">2/14 ✓</b><div style="font-size:10px;color:#fde68a;font-weight:800;">СТРАНИЦЫ</div></div>
      </div>
    </div>

    <div style="width:300px;pointer-events:auto;">
      <div style="display:flex;justify-content:flex-end;gap:12px;font-size:18px;font-weight:900;margin-bottom:8px;">
        <span>УР. <span id="bpPassLvl">1</span></span>
        <span style="color:#fde047;">★ <span id="bpStarsVal">25</span></span>
      </div>
      <div style="background:rgba(0,0,0,0.45);padding:8px 10px;border-radius:8px;margin-bottom:10px;">
        <div style="font-size:10px;font-weight:800;color:#fef3c7;margin-bottom:4px;">12 400 ОП до следующего уровня</div>
        <div style="height:7px;background:rgba(255,255,255,0.2);border-radius:4px;overflow:hidden;"><div style="width:65%;height:100%;background:#fde047;"></div></div>
      </div>
      <button onclick="window.buyBpLevel()" style="width:100%;background:linear-gradient(180deg,#fef08a,#facc15);color:#090d16;border:none;padding:12px;border-radius:8px;font-weight:900;font-size:13px;cursor:pointer;margin-bottom:8px;">КУПИТЬ УРОВНИ</button>
      <button onclick="window.openFnPage('play')" style="width:100%;background:#0284c7;color:#fff;border:none;padding:10px;border-radius:8px;font-weight:900;font-size:12px;cursor:pointer;">[ESC] В ЛОББИ</button>
    </div>
  </div>
  <div id="bpRewardsRow" style="pointer-events:auto;max-width:1380px;width:100%;margin:0 auto;display:grid;grid-template-columns:repeat(5,1fr);gap:12px;"></div>
</div>

<!-- ЭКРАН ЗАДАНИЙ (СИНИЙ ФОН + КАТЕГОРИИ СЛЕВА + ЭТАПЫ ПО ЦЕНТРУ + КАРТА ШКОЛЫ СПРАВА) -->
<div id="fnQuestsScreen" style="display:none;position:fixed;inset:0;z-index:2750;background:radial-gradient(circle at 45% 45%, #1d4ed8 0%, #1e3a8a 55%, #0f172a 100%);font-family:'Segoe UI',sans-serif;color:#fff;padding:68px 28px 20px;">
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
        <button onclick="window.openFnPage('play')" style="background:#fff;color:#090d16;border:none;padding:10px 16px;border-radius:8px;font-weight:900;font-size:11px;cursor:pointer;">[Esc] ВЫЙТИ</button>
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

  const BP_ITEMS = [
    { title: 'НАГРАДЫ БОЕВОГО ПРОПУСКА', hull: 0x0284c7, acc: 0x38bdf8, img: drawTankThumb('#0284c7','#1e3a8a','#0284c7','#38bdf8','#facc15') },
    { title: 'ДОПОЛНИТЕЛЬНЫЕ НАГРАДЫ',   hull: 0x6d28d9, acc: 0xe879f9, img: drawTankThumb('#7e22ce','#3b0764','#6d28d9','#a855f7','#f43f5e') },
    { title: 'НАГРАДЫ ЗА ЗАДАНИЯ',       hull: 0x0f766e, acc: 0x5eead4, img: drawTankThumb('#0d9488','#115e59','#0f766e','#2dd4bf','#fde047') },
    { title: 'ШКОЛЬНЫЙ ТИТАН',           hull: 0xc2410c, acc: 0xfde047, img: drawTankThumb('#ea580c','#7c2d12','#c2410c','#f97316','#fef08a') },
    { title: 'ОТРЯД ТАНКИСТОВ',          hull: 0xb45309, acc: 0xfacc15, img: drawTankThumb('#be123c','#4c0519','#b45309','#facc15','#38bdf8') }
  ];
  const bpRow = document.getElementById('bpRewardsRow');
  if (bpRow) {
    bpRow.innerHTML = BP_ITEMS.map(c => `
      <div onclick="window._selectedTankColor=${c.hull};window._selectedTankAccent=${c.acc};if(window.showToast)window.showToast('3D-МОДЕЛЬ: ${c.title}');"
           style="background:#0f172a;border:2px solid #fde047;border-radius:10px;overflow:hidden;cursor:pointer;">
        <div style="height:92px;background:url('${c.img}') center/cover no-repeat;"></div>
        <div style="padding:8px;text-align:center;font-size:11px;font-weight:900;">${c.title}</div>
      </div>
    `).join('');
  }

  let bpLvl = Number(localStorage.getItem('fn_bpl') || 1), bpStars = Number(localStorage.getItem('fn_bps') || 25);
  window.buyBpLevel = function() {
    bpLvl++; bpStars += 15;
    localStorage.setItem('fn_bpl', bpLvl); localStorage.setItem('fn_bps', bpStars);
    document.getElementById('bpPassLvl').textContent = bpLvl;
    document.getElementById('bpStarsVal').textContent = bpStars;
    document.getElementById('bpDoneCount').textContent = Math.min(100, 11 + bpLvl) + '/100 ✓';
    if (window.playSfx) window.playSfx('loot');
  };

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

return <div onclick="window.selectQuestCategory('${c.id}')" style="display:flex;align-items:center;gap:10px;padding:8px;border-radius:10px;cursor:pointer;background:${on?'#fff':'rgba(15,23,42,0.8)'};color:${on?'#090d16':'#fff'};border:1.5px solid ${on?'#fff':'#38bdf8'};"> <img src="${c.thumb}" style="width:52px;height:52px;border-radius:8px;object-fit:cover;" /> <div><div style="font-size:12px;font-weight:900;">${c.name}</div><div style="font-size:10px;opacity:0.8;">${c.sub}</div></div> </div>;
}).join('');
document.getElementById('qHeaderTitle').textContent = cat.name;
document.getElementById('qHeaderProg').textContent = cat.prog;
document.getElementById('qHeaderBar').style.width = cat.pct + '%';
document.getElementById('qTasksList').innerHTML = cat.tasks.map(t => <div style="background:rgba(30,58,138,0.8);border:1.5px solid #60a5fa;border-radius:10px;padding:12px 16px;display:flex;justify-content:space-between;align-items:center;"> <div><div style="font-size:13px;font-weight:800;">${t.text}</div><div style="font-size:11px;color:#93c5fd;margin-top:4px;">Прогресс: <b style="color:#fff;">${t.count}</b></div></div> <div style="background:#1d4ed8;border:1.5px solid #93c5fd;border-radius:8px;padding:6px 12px;text-align:center;"><div style="font-size:10px;color:#bfdbfe;font-weight:900;">XP</div><div style="font-size:13px;font-weight:900;">${t.xp}</div></div> </div>).join('');
};
window.selectQuestCategory('school');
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
drawSchoolIsland();
const oldOpen = window.openFnPage;
window.openFnPage = function(tab) {
if (typeof oldOpen === 'function') oldOpen(tab);
if (tab === 'quests') drawSchoolIsland();
};
})();

"""
s = s.replace("", bp_quests_block + "\n", 1)

Ставим 3D-танк строго по центру в Боевом Пропуске (как персонаж на фото) и справа только в Гардеробе

s = s.replace(
"const isSide = document.getElementById('fnLockerScreen')?.style.display === 'block' ||\n                     document.getElementById('fnPassScreen')?.style.display === 'flex';",
"const isSide = document.getElementById('fnLockerScreen')?.style.display === 'block';"
)
sc = '\n'.join(re.findall(r'<script[^>]>([\s\S]?)', s))
tf = tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8'); tf.write(sc); tf.close()
r = subprocess.run(['node', '--check', tf.name], capture_output=True, text=True); os.remove(tf.name)
if r.returncode != 0:
print("SYNTAX ERROR:", r.stderr)
exit(1)
open("index.html", "w", encoding="utf-8").write(s)
print("BATTLE PASS & QUESTS SCREENS INSTALLED CLEANLY!")

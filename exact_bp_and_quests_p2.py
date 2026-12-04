import re, subprocess, tempfile, os

s = open("index.html", encoding="utf-8").read()

quests_and_js = """
<!-- ТОЧНЫЙ ЭКРАН ЗАДАНИЙ КАК НА 2-М ФОТО (КАТЕГОРИИ СЛЕВА, ЭТАПЫ И XP ПО ЦЕНТРУ, КАРТА СПРАВА) -->
<div id="fnQuestsScreen" style="display:none;position:fixed;inset:0;z-index:2700;background:radial-gradient(circle at 45% 45%, #1d4ed8 0%, #1e3a8a 55%, #0f172a 100%);font-family:'Segoe UI',sans-serif;color:#fff;padding:68px 28px 20px;">
  <div style="max-width:1380px;margin:0 auto;display:grid;grid-template-columns:280px 1fr 310px;gap:18px;height:100%;">
    
    <!-- Левая колонка: Категории с танковыми превью как на 2-м фото -->
    <div id="qCategoriesCol" style="display:flex;flex-direction:column;gap:8px;overflow-y:auto;padding-right:4px;"></div>

    <!-- Центральная колонка: Заголовок категории, прогресс и этапы с синими бейджами XP 20Т. -->
    <div style="display:flex;flex-direction:column;overflow-y:auto;padding-right:6px;">
      <div id="qBannerHeader" style="background:linear-gradient(90deg,#0f172a,#1e3a8a);border-left:5px solid #facc15;padding:12px 18px;border-radius:8px;margin-bottom:14px;">
        <div id="qHeaderTitle" style="font-size:20px;font-weight:900;text-transform:uppercase;">ДОПОЛНИТЕЛЬНЫЕ НАГРАДЫ СЕЗОНА 1</div>
        <div style="display:flex;justify-content:space-between;align-items:center;margin-top:8px;font-size:12px;color:#93c5fd;">
          <span>Выполните задания выбранной категории</span>
          <span id="qHeaderProg" style="font-weight:900;color:#fff;">2 / 4</span>
        </div>
        <div style="height:6px;background:rgba(255,255,255,0.15);border-radius:3px;margin-top:6px;overflow:hidden;">
          <div id="qHeaderBar" style="width:50%;height:100%;background:#38bdf8;"></div>
        </div>
      </div>

      <div style="font-size:14px;font-weight:900;color:#fff;margin-bottom:8px;letter-spacing:0.5px;">АКТИВНЫЕ ЗАДАНИЯ</div>
      <div id="qTasksList" style="display:flex;flex-direction:column;gap:10px;margin-bottom:16px;"></div>

      <div style="font-size:14px;font-weight:900;color:#93c5fd;margin-bottom:8px;letter-spacing:0.5px;">СЛЕДУЮЩИЙ ЭТАП</div>
      <div style="background:rgba(15,23,42,0.55);border:1px solid rgba(147,197,253,0.25);border-radius:10px;padding:16px;text-align:center;color:#cbd5e1;font-size:12px;">
        Новые испытания откроются после завершения текущих этапов
      </div>
    </div>

    <!-- Правая колонка: Карта острова «Школа» и 2 кнопки снизу как на 2-м фото -->
    <div style="display:flex;flex-direction:column;justify-content:space-between;">
      <div style="background:rgba(15,23,42,0.75);border:1.5px solid #38bdf8;border-radius:12px;padding:10px;">
        <div style="font-size:11px;font-weight:900;color:#38bdf8;margin-bottom:6px;letter-spacing:1px;">КАРТА ОСТРОВА: ШКОЛА</div>
        <canvas id="schoolMapCvs" width="280" height="330" style="width:100%;border-radius:8px;display:block;"></canvas>
      </div>

      <div style="display:flex;gap:8px;margin-top:10px;">
        <button onclick="if(window.showToast)window.showToast('Категория закреплена на экране!');" style="flex:1;background:rgba(15,23,42,0.85);color:#fff;border:1.5px solid #60a5fa;padding:10px 8px;border-radius:8px;font-weight:900;font-size:11px;cursor:pointer;">ОТСЛЕЖИВАТЬ</button>
        <button onclick="window.openFnPage('play')" style="background:#fff;color:#090d16;border:none;padding:10px 14px;border-radius:8px;font-weight:900;font-size:11px;cursor:pointer;">[Esc] ВЫЙТИ</button>
      </div>
    </div>

  </div>
</div>

<script>
(function(){
  // Генератор танковых карточек-артов на Canvas (без эмодзи!)
  function tankCardArt(c1, c2, hullCol, turretCol, accCol) {
    const c = document.createElement('canvas'); c.width = 280; c.height = 130;
    const x = c.getContext('2d');
    const g = x.createLinearGradient(0, 0, 280, 130);
    g.addColorStop(0, c1); g.addColorStop(1, c2);
    x.fillStyle = g; x.fillRect(0, 0, 280, 130);
    // Свечение позади танка
    x.fillStyle = accCol; x.globalAlpha = 0.25;
    x.beginPath(); x.arc(140, 70, 56, 0, Math.PI * 2); x.fill();
    x.globalAlpha = 1;
    // Танк в нашем стиле
    x.fillStyle = '#94a3b8'; x.fillRect(152, 46, 76, 8);
    x.fillStyle = turretCol; x.beginPath(); x.moveTo(95, 62); x.lineTo(108, 38); x.lineTo(164, 38); x.lineTo(176, 62); x.fill();
    x.fillStyle = accCol; x.fillRect(114, 46, 44, 5);
    x.fillStyle = hullCol; x.beginPath(); x.moveTo(64, 86); x.lineTo(80, 62); x.lineTo(196, 62); x.lineTo(212, 86); x.fill();
    x.fillStyle = '#0f172a'; x.beginPath(); x.roundRect(68, 86, 140, 22, 10); x.fill();
    return c.toDataURL();
  }

  // 1. Заполняем 5 карточек БОЕВОГО ПРОПУСКА (как на 1-м фото, при клике меняют 3D-танк по центру!)
  const BP_CARDS = [
    { lvl: 1, title: 'НАГРАДЫ БОЕВОГО ПРОПУСКА', hull: 0x0284c7, acc: 0x38bdf8, img: tankCardArt('#0284c7','#1e3a8a','#0284c7','#38bdf8','#facc15') },
    { lvl: 2, title: 'ДОПОЛНИТЕЛЬНЫЕ НАГРАДЫ',   hull: 0x6d28d9, acc: 0xe879f9, img: tankCardArt('#7e22ce','#3b0764','#6d28d9','#a855f7','#f43f5e') },
    { lvl: 3, title: 'НАГРАДЫ ЗА ЗАДАНИЯ',       hull: 0x0f766e, acc: 0x5eead4, img: tankCardArt('#0d9488','#115e59','#0f766e','#2dd4bf','#fde047') },
    { lvl: 4, title: 'ШКОЛЬНЫЙ ТИТАН',           hull: 0xc2410c, acc: 0xfde047, img: tankCardArt('#ea580c','#7c2d12','#c2410c','#f97316','#fef08a') },
    { lvl: 5, title: 'ОТРЯД ТАНКИСТОВ',          hull: 0xb45309, acc: 0xfacc15, img: tankCardArt('#be123c','#4c0519','#b45309','#facc15','#38bdf8') }
  ];
  const bpRow = document.getElementById('bpRewardsRow');
  if (bpRow) {
    bpRow.innerHTML = BP_CARDS.map(c => `
      <div onclick="window._selectedTankColor=${c.hull};window._selectedTankAccent=${c.acc};if(window.showToast)window.showToast('3D-МОДЕЛЬ: ${c.title}');"
           style="background:#0f172a;border:2px solid #fde047;border-radius:10px;overflow:hidden;cursor:pointer;box-shadow:0 8px 22px rgba(0,0,0,0.55);transition:0.15s;">
        <div style="height:96px;background:url('${c.img}') center/cover no-repeat;"></div>
        <div style="background:rgba(15,23,42,0.95);padding:8px;text-align:center;font-size:11px;font-weight:900;letter-spacing:0.5px;">${c.title}</div>
      </div>
    `).join('');
  }

  let bpLvl = Number(localStorage.getItem('fn_bpl') || 1);
  let bpStars = Number(localStorage.getItem('fn_bps') || 25);
  window.buyBpLevel = function() {
    bpLvl = Math.min(100, bpLvl + 1);
    bpStars += 15;
    localStorage.setItem('fn_bpl', bpLvl);
    localStorage.setItem('fn_bps', bpStars);
    document.getElementById('bpPassLvl').textContent = bpLvl;
    document.getElementById('bpLvlSmall').textContent = bpLvl;
    document.getElementById('bpStarsVal').textContent = bpStars;
    document.getElementById('bpDoneCount').textContent = Math.min(100, 11 + bpLvl);
    if (window.playSfx) window.playSfx('loot');
    if (window.showToast) window.showToast('УРОВЕНЬ БОЕВОГО ПРОПУСКА ПОВЫШЕН: УР. ' + bpLvl);
  };

  // 2. Заполняем ЗАДАНИЯ (как на 2-м фото: категории слева + этапы и XP 20Т. по центру)
  const Q_CATS = [
    {
      id: 'mid', name: 'НАГРАДЫ СЕРЕДИНЫ СЕЗОНА', sub: 'ЭКСКЛЮЗИВНЫЕ ОКРАСЫ', prog: '2 / 4', pct: 50,
      thumb: tankCardArt('#b45309','#451a03','#facc15','#fde047','#38bdf8'),
      tasks: [
        { text: 'Этап 1 из 4. Уничтожьте 5 танков возле Главной Школы', count: '5 / 5', xp: '20Т.' },
        { text: 'Этап 2 из 4. Займите крышу Спорт-стадиона в Нулевой высоте', count: '1 / 1', xp: '20Т.' },
        { text: 'Этап 3 из 4. Нанесите 1200 ед. урона из снайперского прицела [V]', count: '0 / 1200', xp: '20Т.' }
      ]
    },
    {
      id: 'school', name: 'ШКОЛЬНЫЕ ИСПЫТАНИЯ', sub: 'РАСКРОЙТЕ ТАЙНЫ СЕЗОНА 1', prog: '1 / 3', pct: 33,
      thumb: tankCardArt('#0284c7','#1e3a8a','#38bdf8','#7dd3fc','#facc15'),
      tasks: [
        { text: 'Этап 1 из 3. Выживите среди 25 танков на Школьном дворе', count: '1 / 1', xp: '20Т.' },
        { text: 'Этап 2 из 3. Уничтожьте 3 противников у жёлтых школьных автобусов', count: '0 / 3', xp: '20Т.' }
      ]
    },
    {
      id: 'weekly', name: 'ЕЖЕНЕДЕЛЬНО', sub: 'ОБНОВЛЯЕТСЯ РАЗ В НЕДЕЛЮ', prog: '3 / 5', pct: 60,
      thumb: tankCardArt('#6d28d9','#2e1065','#a855f7','#d8b4fe','#f43f5e'),
      tasks: [
        { text: 'Одержите 2 победы в режиме Королевская битва: Школа', count: '1 / 2', xp: '20Т.' },
        { text: 'Поставьте тактическую метку [T] на карте 5 раз', count: '3 / 5', xp: '20Т.' }
      ]
    },
    {
      id: 'daily', name: 'ЕЖЕДНЕВНО', sub: 'БЫСТРЫЙ ОПЫТ СЕЗОНА', prog: '1 / 3', pct: 33,
      thumb: tankCardArt('#15803d','#052e16','#22c55e','#86efac','#fde047'),
      tasks: [
        { text: 'Сыграйте 2 матча в Нулевой высоте', count: '1 / 2', xp: '15Т.' }
      ]
    },
    {
      id: 'milestones', name: 'ВЕХИ', sub: 'РЕКОРДЫ ТАНКИСТА', prog: '4 / 10', pct: 40,
      thumb: tankCardArt('#334155','#0f172a','#94a3b8','#e2e8f0','#38bdf8'),
      tasks: [
        { text: 'Уничтожьте 50 вражеских танков за Сезон 1', count: '18 / 50', xp: '50Т.' }
      ]
    }
  ];

  let activeCatId = 'school';
  window.selectQuestCategory = function(catId) {
    activeCatId = catId;
    const cat = Q_CATS.find(c => c.id === catId) || Q_CATS[0];

    const col = document.getElementById('qCategoriesCol');
    if (col) {
      col.innerHTML = Q_CATS.map(c => {
        const active = c.id === activeCatId;
        return `
          <div onclick="window.selectQuestCategory('${c.id}')"
               style="display:flex;align-items:center;gap:10px;padding:8px;border-radius:10px;cursor:pointer;transition:0.15s;
                      background:${active ? '#fff' : 'rgba(15,23,42,0.75)'};
                      color:${active ? '#090d16' : '#fff'};
                      border:${active ? '2px solid #fff' : '1.5px solid rgba(56,189,248,0.35)'};">
            <img src="${c.thumb}" style="width:54px;height:54px;border-radius:8px;object-fit:cover;flex-shrink:0;" />
            <div>

${c.name}
${c.sub}


`;
}).join('');
}
document.getElementById('qHeaderTitle').textContent = cat.name;
document.getElementById('qHeaderProg').textContent = cat.prog;
document.getElementById('qHeaderBar').style.width = cat.pct + '%';
const list = document.getElementById('qTasksList');
if (list) {
list.innerHTML = cat.tasks.map(t => <div style="background:rgba(30,58,138,0.75);border:1.5px solid rgba(96,165,250,0.5);border-radius:10px;padding:12px 16px;display:flex;justify-content:space-between;align-items:center;gap:12px;"> <div> <div style="font-size:13px;font-weight:800;color:#fff;">${t.text}</div> <div style="font-size:11px;color:#93c5fd;margin-top:4px;font-weight:700;">Прогресс: <b style="color:#fff;">${t.count}</b></div> </div> <div style="background:linear-gradient(180deg,#3b82f6,#1d4ed8);border:1.5px solid #93c5fd;border-radius:8px;padding:6px 12px;text-align:center;flex-shrink:0;"> <div style="font-size:10px;font-weight:900;color:#bfdbfe;">XP</div> <div style="font-size:13px;font-weight:900;color:#fff;">${t.xp}</div> </div> </div>).join('');
}
};
window.selectQuestCategory('school');
// Отрисовка карты острова «Школа» справа на экране Заданий
function renderIslandMapRight() {
const c = document.getElementById('schoolMapCvs');
if (!c) return;
const x = c.getContext('2d');
x.fillStyle = '#0369a1'; x.fillRect(0, 0, 280, 330);
// Контур острова
x.fillStyle = '#4d7c0f';
x.beginPath(); x.roundRect(24, 24, 232, 282, 42); x.fill();
x.strokeStyle = '#fde047'; x.lineWidth = 2; x.stroke();
// Дороги
x.strokeStyle = '#334155'; x.lineWidth = 5;
x.beginPath(); x.moveTo(140, 24); x.lineTo(140, 306); x.moveTo(24, 165); x.lineTo(256, 165); x.stroke();
// Подписи локаций как на карте Fortnite
x.fillStyle = '#fff'; x.font = 'bold 10px sans-serif'; x.textAlign = 'center';
x.fillText('ГЛАВНАЯ ШКОЛА', 140, 135);
x.fillText('СПОРТ-СТАДИОН', 198, 155);
x.fillText('ШКОЛЬНЫЙ ДВОР', 140, 210);
x.fillText('ЧАСТНЫЕ ДОМА', 82, 95);
// Метка игрока
x.fillStyle = '#38bdf8'; x.beginPath(); x.arc(140, 165, 6, 0, Math.PI * 2); x.fill();
}
renderIslandMapRight();
// Центрируем 3D-танк на экране Боевого Пропуска (как персонаж на фото #1) и сдвигаем вправо в Гардеробе
const origOpenFnPage = window.openFnPage;
window.openFnPage = function(tab) {
if (typeof origOpenFnPage === 'function') origOpenFnPage(tab);
if (tab === 'quests') renderIslandMapRight();
};
})();

"""
s = s.replace("", quests_and_js + "\n", 1)

Корректируем позицию камеры для БП (танк строго по центру как на фото #1) и Гардероба (танк справа)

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
print("STEP 2 OK: EXACT FORTNITE BATTLE PASS (3D CENTER TANK) & QUESTS SCREEN READY!")

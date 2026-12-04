import re, subprocess, tempfile, os

s = open("index.html", encoding="utf-8").read()

# 1. Полностью вырезаем кнопку БОЕВОЙ ПРОПУСК из верхнего меню и старый экран fnPassScreen
s = re.sub(r'<button[^>]*>[^<]*БОЕВОЙ ПРОПУСК[^<]*</button>', '', s, flags=re.IGNORECASE)
s = re.sub(r'<div id="fnPassScreen"[\s\S]*?</div>\s*</div>', '', s)

# 2. Добавляем гарантированный обработчик клика и генератор 40+ заданий в самом конце файла
force_quests = """
<style>
  #fnPassScreen, #fnBp { display: none !important; }
  #fnQuestsScreen { z-index: 99999 !important; }
</style>
<script>
(function(){
  // Авто-наполнение 40 заданий по категориям, если список пуст
  function fillAllQuests() {
    const col = document.getElementById('qCategoriesCol');
    const list = document.getElementById('qTasksList');
    if (!col || !list) return;

    const CATS = {
      school: {
        title: 'ШКОЛЬНЫЕ ИСПЫТАНИЯ (СЕЗОН 1)', prog: '3 / 10', pct: 30,
        items: Array.from({length: 10}, (_, i) => ({
          t: `Этап ${i+1} из 10. Уничтожьте ${3 + i*2} врагов на территории Главной Школы`,
          p: `${i < 3 ? 3 + i*2 : 0} / ${3 + i*2}`, xp: '20Т.'
        }))
      },
      weekly: {
        title: 'ЕЖЕНЕДЕЛЬНЫЕ ЗАДАНИЯ', prog: '2 / 10', pct: 20,
        items: Array.from({length: 10}, (_, i) => ({
          t: `Неделя ${i+1}. Нанесите ${(i+1)*500} ед. урона в режиме Нулевая высота`,
          p: `${i < 2 ? (i+1)*500 : 0} / ${(i+1)*500}`, xp: '25Т.'
        }))
      },
      daily: {
        title: 'ЕЖЕДНЕВНЫЕ ИСПЫТАНИЯ', prog: '1 / 10', pct: 10,
        items: Array.from({length: 10}, (_, i) => ({
          t: `День ${i+1}. Сыграйте ${i+1} матчей и выживите в топ-5 на Школьном дворе`,
          p: `${i === 0 ? 1 : 0} / ${i+1}`, xp: '15Т.'
        }))
      },
      milestones: {
        title: 'ВЕХИ ТАНКИСТА', prog: '4 / 10', pct: 40,
        items: Array.from({length: 10}, (_, i) => ({
          t: `Веха ${i+1}. Одержите ${(i+1)*3} побед в Королевской битве: Школа`,
          p: `${i < 4 ? (i+1)*3 : 0} / ${(i+1)*3}`, xp: '50Т.'
        }))
      }
    };

    window.renderQTab = function(key) {
      const cat = CATS[key] || CATS.school;
      col.innerHTML = [
        ['school', 'ШКОЛЬНЫЕ ИСПЫТАНИЯ', '10 ЭТАПОВ'],
        ['weekly', 'ЕЖЕНЕДЕЛЬНО', '10 ЗАДАНИЙ'],
        ['daily', 'ЕЖЕДНЕВНО', '10 ЗАДАНИЙ'],
        ['milestones', 'ВЕХИ', '10 РЕКОРДОВ']
      ].map(([k, name, sub]) => {
        const active = k === key;
        return `<div onclick="window.renderQTab('${k}')" style="padding:12px 14px;border-radius:10px;cursor:pointer;background:${active ? '#fff' : 'rgba(15,23,42,0.85)'};color:${active ? '#090d16' : '#fff'};border:1.5px solid ${active ? '#fff' : '#38bdf8'};">
          <div style="font-size:13px;font-weight:900;">${name}</div>
          <div style="font-size:10px;opacity:0.8;margin-top:2px;">${sub}</div>
        </div>`;
      }).join('');

      const ht = document.getElementById('qHeaderTitle');
      const hp = document.getElementById('qHeaderProg');
      const hb = document.getElementById('qHeaderBar');
      if (ht) ht.textContent = cat.title;
      if (hp) hp.textContent = cat.prog;
      if (hb) hb.style.width = cat.pct + '%';

      list.innerHTML = cat.items.map(it => `
        <div style="background:rgba(30,58,138,0.8);border:1.5px solid #60a5fa;border-radius:10px;padding:11px 15px;display:flex;justify-content:space-between;align-items:center;gap:10px;">
          <div>
            <div style="font-size:13px;font-weight:800;color:#fff;">${it.t}</div>
            <div style="font-size:11px;color:#93c5fd;margin-top:3px;">Прогресс: <b style="color:#fff;">${it.p}</b></div>
          </div>
          <div style="background:#1d4ed8;border:1.5px solid #93c5fd;border-radius:8px;padding:5px 11px;text-align:center;flex-shrink:0;">
            <div style="font-size:9px;color:#bfdbfe;font-weight:900;">XP</div>
            <div style="font-size:13px;font-weight:900;color:#fff;">${it.xp}</div>
          </div>
        </div>
      `).join('');
    };

    window.renderQTab('school');
  }

  window.forceShowQuests = function() {
    const qs = document.getElementById('fnQuestsScreen');
    const lk = document.getElementById('fnLockerScreen');
    if (lk) lk.style.display = 'none';
    if (qs) {
      qs.style.setProperty('display', 'block', 'important');
      fillAllQuests();
    }
  };

  // Перехват нажатия на вкладку ЗАДАНИЯ / ЗАДАЧИ сверху
  document.addEventListener('click', function(e) {
    const el = e.target.closest('button, div, span');
    if (!el) return;
    const txt = (el.textContent || '').trim().toUpperCase();
    if (txt === 'ЗАДАНИЯ' || txt === 'ЗАДАЧИ') {
      e.preventDefault();
      e.stopPropagation();
      window.forceShowQuests();
    } else if (txt === 'ИГРАТЬ' || txt === 'ГЛАВНАЯ' || txt.includes('ВЫЙТИ')) {
      const qs = document.getElementById('fnQuestsScreen');
      if (qs) qs.style.setProperty('display', 'none', 'important');
    }
  }, true);
})();
</script>
"""

s = s.replace("</body>", force_quests + "\n</body>", 1)

sc = '\n'.join(re.findall(r'<script[^>]*>([\s\S]*?)</script>', s))
tf = tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8'); tf.write(sc); tf.close()
r = subprocess.run(['node', '--check', tf.name], capture_output=True, text=True); os.remove(tf.name)
if r.returncode != 0:
    print("SYNTAX ERROR:", r.stderr)
    exit(1)

open("index.html", "w", encoding="utf-8").write(s)
print("BATTLE PASS REMOVED & QUESTS (40 TASKS) FIXED!")

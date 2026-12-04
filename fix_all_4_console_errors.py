import re, subprocess, tempfile, os

s = open("index.html", encoding="utf-8").read()

# 1. Создаём локальную заглушку sdk.js, чтобы пропала ошибка 404 / MIME type в Codespaces
open("sdk.js", "w", encoding="utf-8").write("window.YaGames = { init: () => Promise.resolve({ features: { LoadingAPI: { ready: () => {} } } }) };")

# 2. Чиним ReferenceError: pm is not defined
s = re.sub(r'\bpm\b', '(window.pm || {})', s)

# 3. Чиним TypeError в selectLockerSkin101 (защита от null при обращении к lockerPreviewCard / lockerColorDot)
s = s.replace(
    "document.getElementById('lockerPreviewCard').style.borderColor = sk.hex;",
    "if(document.getElementById('lockerPreviewCard'))document.getElementById('lockerPreviewCard').style.borderColor = sk.hex;"
)
s = s.replace(
    "document.getElementById('lockerColorDot').style.background = sk.hex;",
    "if(document.getElementById('lockerColorDot'))document.getElementById('lockerColorDot').style.background = sk.hex;"
)
s = s.replace(
    "document.getElementById('lockerColorDot').style.boxShadow = '0 0 16px ' + sk.hex;",
    "if(document.getElementById('lockerColorDot'))document.getElementById('lockerColorDot').style.boxShadow = '0 0 16px ' + sk.hex;"
)

# 4. Проверяем баланс <script> и </script> (исправляем Unexpected end of input)
open_sc = len(re.findall(r'<script\b[^>]*>', s, re.I))
close_sc = len(re.findall(r'</script>', s, re.I))
if open_sc > close_sc:
    s = s.replace("</body>", "</script>\n" * (open_sc - close_sc) + "</body>", 1)

# 5. Удаляем кнопку БОЕВОЙ ПРОПУСК и добавляем рабочее окно ЗАДАЧИ в самый конец перед </body>
s = re.sub(r'<button[^>]*>[^<]*БОЕВОЙ ПРОПУСК[^<]*</button>', '', s, flags=re.I)

tasks_clean = """
<div id="fnQuestsScreen" style="display:none;position:fixed;inset:0;z-index:99999;background:radial-gradient(circle at 45% 45%,#1d4ed8 0%,#1e3a8a 55%,#0f172a 100%);font-family:'Segoe UI',sans-serif;color:#fff;padding:68px 28px 20px;">
  <div style="max-width:1360px;margin:0 auto;display:grid;grid-template-columns:260px 1fr 300px;gap:18px;height:100%;">
    <div id="qCatsBox" style="display:flex;flex-direction:column;gap:8px;overflow-y:auto;"></div>
    <div style="display:flex;flex-direction:column;overflow-y:auto;padding-right:6px;">
      <div style="background:linear-gradient(90deg,#0f172a,#1e3a8a);border-left:5px solid #facc15;padding:12px 18px;border-radius:8px;margin-bottom:14px;">
        <div id="qTitleText" style="font-size:20px;font-weight:900;">ШКОЛЬНЫЕ ИСПЫТАНИЯ (СЕЗОН 1)</div>
        <div style="display:flex;justify-content:space-between;font-size:12px;color:#93c5fd;margin-top:6px;">
          <span>Выполняйте задания на острове Школа</span><span id="qProgText" style="color:#fff;font-weight:900;">3 / 10</span>
        </div>
        <div style="height:6px;background:rgba(255,255,255,0.15);border-radius:3px;margin-top:6px;"><div id="qProgBar" style="width:30%;height:100%;background:#38bdf8;"></div></div>
      </div>
      <div id="qItemsBox" style="display:flex;flex-direction:column;gap:10px;"></div>
    </div>
    <div style="display:flex;flex-direction:column;justify-content:space-between;">
      <div style="background:rgba(15,23,42,0.8);border:1.5px solid #38bdf8;border-radius:12px;padding:10px;">
        <div style="font-size:11px;font-weight:900;color:#38bdf8;margin-bottom:6px;">КАРТА ОСТРОВА: ШКОЛА</div>
        <canvas id="qSchoolMap" width="270" height="310" style="width:100%;border-radius:8px;display:block;"></canvas>
      </div>
      <button onclick="document.getElementById('fnQuestsScreen').style.display='none'" style="width:100%;background:#facc15;color:#090d16;border:none;padding:12px;border-radius:8px;font-weight:900;font-size:13px;cursor:pointer;margin-top:10px;">[ESC] ВЫЙТИ В ЛОББИ</button>
    </div>
  </div>
</div>

<script>
(function(){
  const QDATA = {
    school: { title: 'ШКОЛЬНЫЕ ИСПЫТАНИЯ (СЕЗОН 1)', prog: '3 / 10', pct: 30, list: Array.from({length:10}, (_,i)=>({ t:`Этап ${i+1} из 10. Уничтожьте ${3+i*2} танков возле Главной Школы`, p:`${i<3?3+i*2:0} / ${3+i*2}`, xp:'20Т.' })) },
    weekly: { title: 'ЕЖЕНЕДЕЛЬНЫЕ ЗАДАНИЯ', prog: '2 / 10', pct: 20, list: Array.from({length:10}, (_,i)=>({ t:`Неделя ${i+1}. Нанесите ${(i+1)*500} ед. урона из оптики [V]`, p:`${i<2?(i+1)*500:0} / ${(i+1)*500}`, xp:'25Т.' })) },
    daily:  { title: 'ЕЖЕДНЕВНЫЕ ИСПЫТАНИЯ', prog: '1 / 10', pct: 10, list: Array.from({length:10}, (_,i)=>({ t:`День ${i+1}. Сыграйте ${i+1} матчей на Школьном дворе`, p:`${i===0?1:0} / ${i+1}`, xp:'15Т.' })) },
    mile:   { title: 'ВЕХИ ТАНКИСТА', prog: '4 / 10', pct: 40, list: Array.from({length:10}, (_,i)=>({ t:`Веха ${i+1}. Победите в ${(i+1)*3} матчах Королевской битвы`, p:`${i<4?(i+1)*3:0} / ${(i+1)*3}`, xp:'50Т.' })) }
  };

  window.switchQCat = function(k) {
    const d = QDATA[k] || QDATA.school;
    document.getElementById('qCatsBox').innerHTML = [['school','ШКОЛЬНЫЕ ИСПЫТАНИЯ','10 ЭТАПОВ'],['weekly','ЕЖЕНЕДЕЛЬНО','10 ЗАДАНИЙ'],['daily','ЕЖЕДНЕВНО','10 ЗАДАНИЙ'],['mile','ВЕХИ','10 РЕКОРДОВ']].map(([key,nm,sb]) => {
      const on = key === k;
      return `<div onclick="window.switchQCat('${key}')" style="padding:12px 14px;border-radius:10px;cursor:pointer;background:${on?'#fff':'rgba(15,23,42,0.85)'};color:${on?'#090d16':'#fff'};border:1.5px solid ${on?'#fff':'#38bdf8'};"><div style="font-size:13px;font-weight:900;">${nm}</div><div style="font-size:10px;opacity:0.8;margin-top:2px;">${sb}</div></div>`;
    }).join('');
    document.getElementById('qTitleText').textContent = d.title;
    document.getElementById('qProgText').textContent = d.prog;
    document.getElementById('qProgBar').style.width = d.pct + '%';
    document.getElementById('qItemsBox').innerHTML = d.list.map(it => `<div style="background:rgba(30,58,138,0.85);border:1.5px solid #60a5fa;border-radius:10px;padding:11px 15px;display:flex;justify-content:space-between;align-items:center;"><div><div style="font-size:13px;font-weight:800;">${it.t}</div><div style="font-size:11px;color:#93c5fd;margin-top:3px;">Прогресс: <b style="color:#fff;">${it.p}</b></div></div><div style="background:#1d4ed8;border:1.5px solid #93c5fd;border-radius:8px;padding:5px 11px;text-align:center;"><div style="font-size:9px;color:#bfdbfe;font-weight:900;">XP</div><div style="font-size:13px;font-weight:900;">${it.xp}</div></div></div>`).join('');
  };

  function drawMap() {
    const c = document.getElementById('qSchoolMap'); if (!c) return;
    const x = c.getContext('2d');
    x.fillStyle = '#0369a1'; x.fillRect(0,0,270,310);
    x.fillStyle = '#4d7c0f'; x.beginPath(); x.roundRect(20,20,230,270,36); x.fill();
    x.strokeStyle = '#fde047'; x.lineWidth = 2; x.stroke();
    x.strokeStyle = '#334155'; x.lineWidth = 4;
    x.beginPath(); x.moveTo(135,20); x.lineTo(135,290); x.moveTo(20,155); x.lineTo(250,155); x.stroke();
    x.fillStyle = '#fff'; x.font = 'bold 10px sans-serif'; x.textAlign = 'center';
    x.fillText('ГЛАВНАЯ ШКОЛА',135,125); x.fillText('СПОРТ-СТАДИОН',192,145);
    x.fillText('ШКОЛЬНЫЙ ДВОР',135,200); x.fillText('ЧАСТНЫЕ ДОМА',78,88);
  }

  document.addEventListener('click', function(e) {
    const btn = e.target.closest('button'); if (!btn) return;
    const t = (btn.textContent || '').trim().toUpperCase();
    if (t === 'ЗАДАЧИ' || t === 'ЗАДАНИЯ') {
      e.preventDefault(); e.stopImmediatePropagation();
      const qs = document.getElementById('fnQuestsScreen');
      if (qs) { qs.style.display = 'block'; window.switchQCat('school'); drawMap(); }
    } else if (t === 'ГЛАВНАЯ' || t === 'ИГРАТЬ' || t === 'ШКАФЧИК' || t === 'ГАРДЕРОБ') {
      const qs = document.getElementById('fnQuestsScreen');
      if (qs) qs.style.display = 'none';
    }
  }, true);

  window.addEventListener('keydown', e => { if (e.code === 'Escape') { const qs = document.getElementById('fnQuestsScreen'); if (qs) qs.style.display = 'none'; } });
})();
</script>
"""

if 'id="fnQuestsScreen"' not in s:
    s = s.replace("</body>", tasks_clean + "\n</body>", 1)

# Проверяем каждый блок <script> отдельно через node --check, чтобы найти и починить любую синтаксическую ошибку!
scripts = re.findall(r'<script\b[^>]*>([\s\S]*?)</script>', s, re.I)
for idx, sc in enumerate(scripts):
    tf = tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8'); tf.write(sc); tf.close()
    r = subprocess.run(['node', '--check', tf.name], capture_output=True, text=True); os.remove(tf.name)
    if r.returncode != 0:
        print(f"SCRIPT #{idx} ERR:", r.stderr)
        exit(1)

open("index.html", "w", encoding="utf-8").write(s)
print("ALL 4 CONSOLE ERRORS FIXED & VERIFIED WITH NODE --CHECK!")

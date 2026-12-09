import os, re, subprocess, tempfile

srv_path = "tank-server/server.js"
assert os.path.exists(srv_path), "нет tank-server/server.js"
srv = open(srv_path, encoding="utf-8").read()

if "__READY_FIX__" not in srv:
    srv_hook = """
      // __READY_FIX__
      if (msg && (msg.type === 'ready' || msg.type === 'toggle_ready' || typeof msg.ready === 'boolean') && room && room.players) {
        const me = Object.values(room.players).find(p => p && p.ws === ws) || room.players[msg.playerId || msg.id];
        if (me) me.ready = (typeof msg.ready === 'boolean') ? msg.ready : !me.ready;
        const list = Object.values(room.players).filter(Boolean);
        const snap = list.map(p => ({ id: p.id, name: p.name, ready: !!p.ready }));
        list.forEach(p => {
          if (p.ws && p.ws.readyState === 1) {
            p.ws.send(JSON.stringify({ type: 'room_update', players: snap }));
          }
        });
        if (list.length >= 2 && list.every(p => !!p.ready)) {
          const mode = (document_mode => document_mode)(msg.mode || room.mode || 'pvp');
          room.started = true;
          list.forEach(p => {
            if (p.ws && p.ws.readyState === 1) {
              p.ws.send(JSON.stringify({ type: 'start_game', mode }));
            }
          });
        }
      }
"""
    assert "if (msg.type === 'shoot'" in srv, "не найден якорь msg.type === 'shoot' в server.js"
    srv = srv.replace("if (msg.type === 'shoot'", srv_hook + "\n      if (msg.type === 'shoot'", 1)
    open(srv_path, "w", encoding="utf-8").write(srv)

s = open("index.html", encoding="utf-8").read()
if "__READY_CLIENT_FIX__" not in s:
    cli_hook = """
<script>
(function(){
  if (window.__READY_CLIENT_FIX__) return;
  window.__READY_CLIENT_FIX__ = true;

  document.addEventListener('click', (e) => {
    const btn = e.target.closest('button');
    if (!btn) return;
    const t = (btn.textContent || '').toUpperCase();
    if (btn.id !== 'fnReadyBtn' && !t.includes('ГОТОВ')) return;
    const sel = document.getElementById('fnMode');
    if (typeof ws !== 'undefined' && ws && ws.readyState === 1) {
      try {
        ws.send(JSON.stringify({
          type: 'ready',
          ready: true,
          playerId: typeof myId !== 'undefined' ? myId : undefined,
          mode: sel ? sel.value : 'pvp'
        }));
      } catch (err) {}
    }
  });

  setInterval(() => {
    if (typeof ws === 'undefined' || !ws || ws.__readyBound) return;
    ws.__readyBound = true;
    ws.addEventListener('message', (ev) => {
      let m; try { m = JSON.parse(ev.data); } catch (err) { return; }
      if (m.type === 'start_game') {
        ['fnLobby', 'lobbyOverlay', 'startScreen', 'fnPlayDock'].forEach(id => {
          const el = document.getElementById(id);
          if (el) el.style.display = 'none';
        });
        if (m.mode === 'football' && typeof window.fbStart === 'function') {
          window.fbStart();
        } else {
          window.gameMode = m.mode || 'pvp';
          if (typeof floor !== 'undefined' && floor) floor.visible = true;
          if (typeof buildGiantBrCity === 'function') buildGiantBrCity();
        }
      }
    });
  }, 200);
})();
</script>
"""
    s = s.replace("</body>", cli_hook + "\n</body>", 1)
    open("index.html", "w", encoding="utf-8").write(s)

for i, sc in enumerate(re.findall(r"<script\b[^>]*>([\s\S]*?)</script>", s, re.I)):
    f = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    f.write(sc); f.close()
    r = subprocess.run(["node", "--check", f.name], capture_output=True, text=True)
    os.remove(f.name)
    if r.returncode:
        print(i, r.stderr); exit(1)

print("OK: READY SYNC FIXED")

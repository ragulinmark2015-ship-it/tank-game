import re, subprocess, tempfile, os

p = "tank-server/server.js"
srv = open(p, encoding="utf-8").read()
if "fb_pos" not in srv:
    relay = """
      if ((msg.type === 'fb_pos' || msg.type === 'fb_state' || msg.type === 'fb_start') && room && room.players) {
        const raw = JSON.stringify(msg);
        Object.values(room.players).forEach(pl => {
          if (pl && pl.ws && pl.ws !== ws && pl.ws.readyState === 1) pl.ws.send(raw);
        });
      }
"""
    srv = srv.replace("if (msg.type === 'shoot'", relay + "\n      if (msg.type === 'shoot'", 1)
    open(p, "w", encoding="utf-8").write(srv)

s = open("index.html", encoding="utf-8").read()
for i, sc in enumerate(re.findall(r"<script\b[^>]*>([\s\S]*?)</script>", s, re.I)):
    f = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    f.write(sc); f.close()
    r = subprocess.run(["node", "--check", f.name], capture_output=True, text=True)
    os.remove(f.name)
    if r.returncode: print(i, r.stderr); exit(1)
print("STEP 2 OK")

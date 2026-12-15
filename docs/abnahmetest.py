# Abnahmetest für einen Stand: python3 integ.py <verzeichnis> <port> <name>
import asyncio, sys, subprocess, time, os
from playwright.async_api import async_playwright
from PIL import Image
d, port, name = sys.argv[1], sys.argv[2], sys.argv[3]
s = open(os.path.join(d, 'index.html')).read()
a = "// ---------- Loop ----------"
assert s.count(a) == 1, 'Loop-Marker fehlt'
s = s.replace(a, "window.__qa = { get game(){return game}, get state(){return state}, set state(v){state=v}, move, activatePower, update, startGame, die, get bank(){return bank} };\n" + a)
open(os.path.join(d, '_integ.html'), 'w').write(s)
srv = subprocess.Popen(['python3', '-m', 'http.server', port], cwd=d, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
SIM = """() => { const q = window.__qa; const g = q.game; let n = 0;
  for (let i = 0; i < 120 * 40 && !g.dead; i++) { g.invuln = 5; if (i % 90 === 0) q.move(['left','right','up','down'][(i / 90) % 4 | 0]); if (i % 700 === 0) { g.energy = 100; q.activatePower(); } q.update(1 / 120); n++; }
  return { steps: n, dist: Math.round(g.dist), coins: g.coins, dead: g.dead, y: +g.p.y.toFixed(2), nan: [g.dist, g.p.x, g.p.y, g.energy].some(v => !Number.isFinite(v)) }; }"""
async def main():
    shots = []
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        ctx = await b.new_context(viewport={'width':390,'height':844})
        await ctx.add_init_script("try{ if(!localStorage.getItem('herorush_bank')) { localStorage.setItem('herorush_bank','1200'); localStorage.setItem('herorush_gfx','\"2\"'); } }catch(e){}")
        pg = await ctx.new_page()
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
        async def shot(tag):
            f = f'/home/claude/integ_{name}_{tag}.png'; await pg.screenshot(path=f); shots.append(f)
        await pg.goto(f'http://localhost:{port}/_integ.html'); await pg.wait_for_timeout(1800); await shot('menu')
        await pg.click('#heroChip'); await pg.wait_for_timeout(2700); await shot('show')
        await pg.click('#showNext'); await pg.wait_for_timeout(600); await pg.click('#showBack'); await pg.wait_for_timeout(300)
        await pg.click('#missionsBtn'); await pg.wait_for_timeout(400); await shot('missions'); await pg.click('#panelClose'); await pg.wait_for_timeout(300)
        await pg.click('#upgradesBtn'); await pg.wait_for_timeout(400); await shot('upgrades'); await pg.click('#panelClose'); await pg.wait_for_timeout(300)
        await pg.click('#playBtn'); await pg.wait_for_timeout(1800); await shot('run')
        await pg.keyboard.press('ArrowDown'); await pg.wait_for_timeout(250); await shot('roll')
        print('SIM', await pg.evaluate(SIM))
        await pg.evaluate("() => { const g = window.__qa.game; g.pu.magnet = 8; g.pu.jet = 0; g.combo = 12; g.comboT = 5; g.energy = 100; g.invuln = 3; }")
        await pg.wait_for_timeout(500); await shot('hud')
        await pg.click('#pauseBtn'); await pg.wait_for_timeout(400); await shot('pause'); await pg.click('#resumeBtn'); await pg.wait_for_timeout(300)
        await pg.evaluate("window.__qa.game.invuln = 0; window.__qa.die('Abnahmetest')"); await pg.wait_for_timeout(1700); await shot('over')
        await pg.click('#againBtn'); await pg.wait_for_timeout(800)
        print('STATE', await pg.evaluate("window.__qa.state"), 'ERRORS', errs)
        await b.close()
    ims = [Image.open(f) for f in shots]; w, h = ims[0].size
    cols = 5; rows = (len(ims) + cols - 1) // cols
    sheet = Image.new('RGB', (w * cols, h * rows))
    for i, im in enumerate(ims): sheet.paste(im, ((i % cols) * w, (i // cols) * h))
    sheet.save(f'/home/claude/integ_{name}.png'); print('SHEET', f'/home/claude/integ_{name}.png')
try: asyncio.run(main())
finally:
    srv.terminate(); os.remove(os.path.join(d, '_integ.html'))

"""Luoghi della Forgia che si illuminano e trasformazione del prescelto in eroe (alpha 44).
Uso: python tools/patch_luoghi.py alpha|beta  (dopo patch_forgia.py; si può rilanciare)."""
import sys, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
f = root / (sys.argv[1] if len(sys.argv) > 1 else 'alpha') / 'index.html'
s = f.read_text(encoding='utf-8')
H = [
    ("if(right){command(fx,fy,e&&e.kind==='f'?null:e);S('ack');return}", "if(right){command(fx,fy,e);S('ack');return}"),
    ("if(touch&&myU){command(fx,fy,e&&e.kind==='f'?null:e);S('ack');return}", "if(touch&&myU){command(fx,fy,e);S('ack');return}"),
    ("function command(fx,fy,e){const us=sel.filter(s=>s.kind==='u'&&s.ow===ME);",
     "function command(fx,fy,e){const us=sel.filter(s=>s.kind==='u'&&s.ow===ME);if(e&&e.kind==='f'){const q=e.p;if(q&&us.length){issue({c:'move',u:ids(us),x:q.x,y:q.y+.3});FL={e,t0:performance.now(),c:'255,214,80'};marker(q.x,q.y,'#f2c14e');FG.go(us,q)}return}"),
    ("const hl=fl&&fl.e===e;", "const hl=fl&&fl.e===e,lt=!hl&&e.kind==='f'&&FG.lit(e);if(lt){ctx.save();ctx.filter='brightness('+(1.16+.08*Math.sin(now*5)).toFixed(3)+')'}"),
    ("else drawU(e,x,y);if(hl)ctx.restore()}", "else drawU(e,x,y);if(hl||lt)ctx.restore()}"),
    ("if(u.hid>now)ctx.globalAlpha=.4;", "if(u.hid>now)ctx.globalAlpha=.4;if(u.tfA!=null)ctx.globalAlpha=u.tfA;"),
]
for a, b in H:
    if b in s: continue
    assert s.count(a) == 1, ('gancio', a[:70], s.count(a))
    s = s.replace(a, b, 1)
f.write_text(s, encoding='utf-8'); print('ganci luoghi ok', f.parent.name)

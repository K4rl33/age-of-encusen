#!/usr/bin/env python3
"""Riordino del menu (telefono in verticale).
Uso: python tools/patch_menu_telefono.py <cartella canale>. Riapplicabile: il blocco di stile viene sostituito."""
import io,re,sys
d=sys.argv[1];p=d+'/index.html';s=io.open(p,encoding='utf-8',newline='').read()
def rep(o,n,mark):
    global s
    if mark in s:return
    assert s.count(o)==1,(s.count(o),o[:80]);s=s.replace(o,n)
# 1. ogni tendina sta dentro lo stesso gruppo della sua etichetta; il terzo si chiama "Aggressivita'" (come nel multiplayer)
m=re.search(r'<div class="row"><label for="mode">.*?</select></div><p class="help" style="margin:2px 0 0">.*?</p>',s,re.S)
if m:
    b=m.group(0).replace('<div class="row">','<div class="set">',1).replace('<label for="agg">Avversari</label>','<label for="agg">Aggressività</label>')
    b=re.sub(r'(<label for="\w+">.*?</label><select.*?</select>)',r'<div class="sf">\1</div>',b,flags=re.S)
    b=b[:b.index('<p class="help"')]+'<p class="help" style="margin:6px 0 0"><b>Difficoltà:</b> quanto sono bravi gli avversari.<br><b>Aggressività:</b> quanto presto e quanto spesso ti attaccano.</p>'
    s=s.replace(m.group(0),b)
assert 'class="set"' in s
s=re.sub(r'(?<!<div class="sf">)(<label for="mpAgg">.*?</label><select id="mpAgg">.*?</select>)',r'<div class="sf">\1</div>',s,flags=re.S)
# 2. Aiuto > Comandi: un paragrafo per voce invece di un blocco unico
i=s.index('<h2>Comandi</h2>');j=s.index('<p class="note">',i);k=s[i:j]
s=s[:i]+k.replace('<br><b>','</p>\n <p class="help"><b>')+s[j:]
# 3. la bacheca parte sotto il nome del gioco anche nelle finestre larghe
s=s.replace('min(37vw,240px)','37vw')
CSS='''<style id="menuTel">
/* --- menu: misure comuni --- */
#menu .tabs .tb{min-height:36px;height:36px;padding:0 8px;border-width:5px 8px;border-image-width:5px 8px;font-size:15px;line-height:1;white-space:nowrap}
#menu .set{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:10px 0 0}#menu .sf{display:flex;flex-direction:column;gap:2px;min-width:0}#menu .sf label{font-size:13px;color:#e9d9b4}#menu .sf select{width:100%}#menu .row .sf{flex-direction:row;align-items:center;gap:10px}#menu .row .sf select{width:auto}
@media (max-height:500px){#menu .sf select{font-size:14px;padding:0;border-right-width:22px}}
#menu .mzf #bStart,#menu .mzf #bLoad{box-sizing:border-box;min-width:180px;min-height:44px;height:44px;padding:0 6px;font-size:16px;line-height:1.1}
#menu .mzf #bStart{border-width:8px 18px;border-image-width:8px 18px}
#menu #tabHelp p.help{margin:8px 0}
#menu #mycards>.help{grid-column:1/-1}
/* --- telefono in verticale: una sola griglia, stessi margini in tutte le schede --- */
@media (orientation:portrait){
 #menu{background:#120c07;isolation:isolate}
 #menu::before{content:'';position:absolute;inset:0;background:url(assets/menu.jpg) center bottom/cover;filter:blur(8px) brightness(.45);z-index:-1}
 #menu::after{content:'';position:absolute;inset:0;background:url(assets/menu.jpg) center top/100% auto no-repeat;-webkit-mask:linear-gradient(#000 60vw,#0000 120vw);mask:linear-gradient(#000 60vw,#0000 120vw);z-index:-1}
 #menu:not(:has(#onlChip))>.mz>h1:not(:has(small)){min-height:0;margin:0} /* niente riga vuota sopra le schede */
}
@media (orientation:portrait) and (max-width:600px){
 #menu .tabs{gap:2px;margin:4px 0 0;padding-bottom:9px;background:url(assets/ui2_sep.webp) center bottom/100% 7px no-repeat}
 #menu .tabs .tb{flex:1 1 auto;padding:0 1px;border-width:5px;border-image-width:5px;font-size:clamp(11px,3.5vw,14px)}
 #menu .mzb{padding:0 0 8px;scrollbar-width:none}#menu .mzb::-webkit-scrollbar{display:none}
 #menu .mzb h2{font-size:16px;line-height:1.25;margin:14px 0 8px;padding-bottom:9px}
 #menu .mzb>div>h2:first-child,#menu #onl>h2:first-child{margin-top:8px}
 #menu .mzb .help,#menu .mzb .note{font-size:13px;line-height:1.4;opacity:.9;text-align:left!important}
 #menu .mzb>div>.help:first-child{margin-top:8px!important}
 /* tasti: larghezza piena, in coppia quando sono due */
 #menu .mzb .row{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:8px;margin:10px 0}
 #menu .mzb .row>button,#menu .forge>button,#menu .mzb .sec,#menu .mzb .go{min-width:0;width:100%;min-height:44px;padding:0 2px;font-size:clamp(12px,3.6vw,15px);line-height:1.15}
 #menu .mzb .hc button{width:auto}
 #menu .mzb select{width:100%;min-height:42px;font-size:15px;padding:0 4px}
 /* Gioca */
 #menu #rzSel{gap:6px;margin:0}#menu #rzSel button{min-height:42px;font:700 15px Rubik,system-ui,sans-serif}
 #menu .civs{grid-template-columns:1fr 1fr;gap:6px;margin:0}
 #menu .civ{min-width:0;padding:2px 2px;gap:7px;align-items:flex-start}
 #menu .civ>div{min-width:0}#menu .civ .em{flex:none;margin-top:2px}
 #menu .civ b{font-size:14px;line-height:1.2}#menu .civ div>i{display:block;font-size:11px;line-height:1.25;margin-top:1px}#menu .civ span{font-size:12px;line-height:1.25;margin-top:3px}
 #menu .civ:last-child:nth-child(odd){grid-column:1/-1}
 #menu .foes{display:grid;grid-template-columns:1fr 1fr;gap:6px;margin:8px 0 0}
 #menu .fo{min-width:0;min-height:42px;font-size:clamp(12px,3.5vw,14px);line-height:1.15;text-align:left;gap:6px;padding:0;border-width:7px 9px;border-image-width:7px 9px}
 #menu .set{grid-template-columns:1fr;gap:6px;margin:12px 0 0}
 #menu .sf{display:grid;grid-template-columns:104px 1fr;align-items:center;gap:8px}#menu .sf label{font-size:14px;color:#f4e6c8}#menu .sf select{font-size:clamp(13px,3.9vw,15px);border-right-width:24px}
 /* Eroi */
 #menu .fgm{min-width:0}#menu .fgm b{font-size:12px;line-height:1.25;overflow:visible;display:grid;place-items:center;min-height:2.5em}#menu .fgm i{font-size:11px;line-height:1.25}
 #menu .forge{display:grid;grid-template-columns:1fr;gap:8px;margin:0;padding:4px 2px}#menu .forge b{font-size:15px}
 /* Profilo */
 #menu .pf{margin:14px 0 0;padding:2px}#menu .pf .lv{display:grid;grid-template-columns:auto 1fr auto;gap:8px}#menu .pf .xb{min-width:0}
 #menu .mi{font-size:14px;gap:5px 10px;margin-top:10px}#menu .mi>:nth-child(3n+2){text-align:right}
 #menu .mpr{margin:10px 0 0}#menu .mpr .row .sf{grid-column:1/-1;gap:8px}#menu #mpAddPc{grid-column:1/-1}#menu .mpr .row .sf select{width:100%}
 #menu .how{padding-left:20px;font-size:14px}
 /* fondo: i due tasti affiancati */
 #menu .mzf{flex-direction:row;justify-content:center;gap:6px;padding:12px 0 0}
 #menu .mzf #bStart,#menu .mzf #bLoad{flex:1 1 54%;max-width:220px;min-width:0;font-size:clamp(13px,3.9vw,16px);white-space:nowrap}#menu .mzf #bStart{border-width:8px 12px;border-image-width:8px 16px;padding:0}
 #menu .mzf #bLoad{flex:1 1 46%;padding:0;font-size:clamp(12px,3.6vw,14px)}#menu .mzf #bLoad small{display:none}
}
</style>
'''
s=re.sub(r'<style id="menuTel">.*?</style>\r?\n','',s,flags=re.S)
q=s.rindex('</body>') if '</body>' in s else len(s)
s=s[:q]+CSS+s[q:]
io.open(p,'w',encoding='utf-8',newline='').write(s);print('ok',d)

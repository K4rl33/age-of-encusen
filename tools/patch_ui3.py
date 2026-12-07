# Build "UI3": sfondi e interfacce rimesse in ordine (menu, HUD, fine partita, splash, crea eroe).
# Uso: python3 patch_ui3.py <cartella alpha>   (riapplicabile: sostituisce il blocco UI3 precedente)
import sys,re,pathlib
p=pathlib.Path(sys.argv[1])/'index.html';s=p.read_text(encoding='utf-8')
CSS=pathlib.Path(__file__).with_name('ui3.css').read_text(encoding='utf-8')
s=re.sub(r'\n/\* UI3 inizio \*/.*?/\* UI3 fine \*/\n','\n',s,flags=re.S)
i=s.rindex('</style>');s=s[:i]+'\n/* UI3 inizio */\n'+CSS.strip()+'\n/* UI3 fine */\n'+s[i:]
# fine partita: contenuto dentro la bacheca, immagine come copertina
old='<div class="ov" id="end" hidden><img id="endImg" src="assets/vittoria.jpg" alt="Vittoria" hidden><h1 id="endT"></h1><p id="endP"></p><ul class="sum" id="endS"></ul><div id="endL"></div><div class="row"><button class="go" id="bAgain">Nuova partita</button></div></div>'
new='<div class="ov" id="end" hidden><img id="endImg" src="assets/vittoria.jpg" alt="Vittoria" hidden><div class="ez"><h1 id="endT"></h1><p id="endP"></p><ul class="sum" id="endS"></ul><div id="endL"></div><div class="row"><button class="go" id="bAgain">Nuova partita</button></div></div></div>'
if old in s:s=s.replace(old,new)
else:assert new in s,'blocco #end non trovato'
p.write_text(s,encoding='utf-8');print('ok',len(s))

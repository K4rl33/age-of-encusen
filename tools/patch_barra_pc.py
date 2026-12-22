#!/usr/bin/env python3
"""Barra di scorrimento su PC nello stile del gioco: un filo di ferro opaco in un solco scuro.
Uso: python tools/patch_barra_pc.py <cartella canale>. Riapplicabile: il blocco di stile viene sostituito.
Vale per tutti i riquadri che scorrono, solo con il mouse: sul telefono resta la barra del sistema."""
import io,re,sys
p=sys.argv[1]+'/index.html';s=io.open(p,encoding='utf-8',newline='').read()
CSS='''<style id="barraPc">
@media (hover:hover) and (pointer:fine){
/* si vedono solo 4 px, ma la presa per il mouse e' larga 10 */
::-webkit-scrollbar{width:10px;height:10px}
::-webkit-scrollbar-button{display:none;width:0;height:0}
::-webkit-scrollbar-corner{background:transparent}
::-webkit-scrollbar-track{background:linear-gradient(90deg,transparent 4px,#0d0705 4px 6px,transparent 6px)}
::-webkit-scrollbar-track:horizontal{background:linear-gradient(transparent 4px,#0d0705 4px 6px,transparent 6px)}
::-webkit-scrollbar-thumb{min-height:40px;min-width:40px;border:3px solid transparent;border-radius:5px;background:linear-gradient(90deg,#8b8378,#6e675d 50%,#4a443d) padding-box}
::-webkit-scrollbar-thumb:horizontal{background:linear-gradient(#8b8378,#6e675d 50%,#4a443d) padding-box}
::-webkit-scrollbar-thumb:hover{border-width:2px;background-color:#a39a8c;background-image:none}
::-webkit-scrollbar-thumb:active{border-width:2px;background-color:#b8ae9c;background-image:none}
/* Firefox non ha le regole sopra: solo colori */
@supports not selector(::-webkit-scrollbar){*{scrollbar-width:thin;scrollbar-color:#6e675d #170e08}}
}
</style>
'''
s=re.sub(r'<style id="barraPc">.*?</style>\n','',s,flags=re.S)
i=s.index('</head>');s=s[:i]+CSS+s[i:]
io.open(p,'w',encoding='utf-8',newline='').write(s)

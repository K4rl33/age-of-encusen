#!/usr/bin/env python3
"""Strade e piazze dipinte col dito: la strada vera compare al passaggio del dito, un secondo tocco la conferma e la paga.
Uso: python tools/patch_pennello.py <cartella canale>   (dopo patch_linea.py; poi patch_grafica.py e patch_leggero.py)
Il gesto sta in tools/pennello.js: se il blocco c'è già viene solo aggiornato (con quello di tools/linea.js), altrimenti si collegano anche i ganci.
Aggiorna allo stesso modo tools/strade.js, vg.js e patch_strade.py, così rilanciando i loro script i ganci restano."""
import io,re,sys,os
H=os.path.dirname(os.path.abspath(__file__));p=sys.argv[1]+'/index.html'
leggi=lambda f:io.open(f,encoding='utf-8',newline='').read()
def scrivi(f,t):
    with io.open(f,'w',encoding='utf-8',newline='') as h:h.write(t)
s=leggi(p);JS=leggi(os.path.join(H,'pennello.js')).strip();LI=leggi(os.path.join(H,'linea.js')).strip()
s=re.sub(r'/\* LINEA inizio.*?/\* LINEA fine \*/',lambda m:LI,s,flags=re.S)
if '/* PENNELLO inizio' in s:
    s=re.sub(r'/\* PENNELLO inizio.*?/\* PENNELLO fine \*/',lambda m:JS,s,flags=re.S);scrivi(p,s);print('blocco aggiornato');sys.exit()
AN={}
def r(a,b,*anche):
    """a -> b una volta sola nell'index; nei sorgenti dei blocchi solo se c'è ancora il testo di prima"""
    global s
    if s.count(a)!=1:sys.exit('gancio trovato %d volte: %s'%(s.count(a),a[:110]))
    s=s.replace(a,b)
    for f in anche:
        t=AN.get(f) or leggi(os.path.join(H,f))
        if t.count(a)==1:t=t.replace(a,b)
        elif b not in t:sys.exit('gancio non trovato in '+f+': '+a[:90])
        AN[f]=t
r("/* LINEA fine */","/* LINEA fine */\n"+JS)
# caselle in prova: si disegnano come strada, il gioco non le conta
r("rdUp=[],rdE=false;\nfunction rdReset(){","rdUp=[],rdE=false,rdG=new Map();/* rdG = caselle in prova, dipinte e non ancora ordinate: 1, o 2 se le risorse non bastano (tools/pennello.js) */\nfunction rdReset(){rdG=new Map();",'strade.js')
r("const rdAt=(i,j)=>inb(i,j)&&rdOn(j*MW+i);","const rdAt=(i,j)=>inb(i,j)&&(rdOn(j*MW+i)||rdG.has(j*MW+i)),rdDi=k=>rdOn(k)?rdO[k]-1:ME;",'strade.js')
r("const l=rdLv(rdO[(j+b)*MW+i+a]-1),d=","const k2=(j+b)*MW+i+a,l=rdLv(rdDi(k2)),d=",'strade.js')
r("if(d<ad){ad=d;ag=l}}","if(d<ad){ad=d;ag=l+(rdOn(k2)?0:rdG.get(k2)*8)}}",'strade.js')
r("la distanza dal bordo della strada (R) e della piazza (G) l'epoca (B)","la distanza dal bordo della strada (R) e della piazza (G), l'epoca (B, più 8 se è in prova e 16 se non ci sono le risorse)",'strade.js')
# shader del terreno: la strada in prova è un po' più chiara e ha il bordo acceso (rossa se le risorse non bastano)
r("vec3 rdM(vec2 u,int e){","vec3 prova(vec3 g,float d,float aw,int pr){vec3 l=pr>1?vec3(.95,.30,.20):vec3(1.,.90,.66);g=mix(g,l,S(.5-d/aw)*(pr>1?.45:.15));return mix(g,l,S(1.-abs(d)/max(.05,aw*1.1))*.9);}\nvec3 rdM(vec2 u,int e){",'patch_strade.py')
r("int e=int(texelFetch(RM,ivec2(uv*8.),0).b*255.+.5);if(e>0","int e=int(texelFetch(RM,ivec2(uv*8.),0).b*255.+.5),pr=e/8;e-=pr*8;if(e>0",'patch_strade.py')
r("g=mix(g,c,S(.5-(dn+.02)/max(.07,aw)));\n  }else{","g=mix(g,c,S(.5-(dn+.02)/max(.07,aw)));if(pr>0)g=prova(g,max(min(.5-q.r,.5-q.g)+.07,min((.84-f)*1.8,(.5-q.a)*3.)),max(aw,.045),pr);\n  }else{",'patch_grafica.py')
r("g=mix(g,c,S(.5-d/aw));}}}\n g=pow(","g=mix(g,c,S(.5-d/aw));if(pr>0)g=prova(g,max(min(.5-q.r,.5-q.g),min((.84-f)*1.8,(.5-q.a)*3.)),aw,pr);}}}\n g=pow(")
for f in('patch_strade.py','patch_grafica.py'):# lì la stessa riga è scritta in altro modo
    t=AN.get(f) or leggi(os.path.join(H,f));a='g=mix(g,c,S(.5-d/aw));}}'
    if a in t:AN[f]=t.replace(a,'g=mix(g,c,S(.5-d/aw));if(pr>0)g=prova(g,max(min(.5-q.r,.5-q.g),min((.84-f)*1.8,(.5-q.a)*3.)),aw,pr);}}')
# erba, sassi e alberi si tolgono già sotto la strada in prova, e tornano se la si cancella
r("rdDi=k=>rdOn(k)?rdO[k]-1:ME;","rdDi=k=>rdOn(k)?rdO[k]-1:ME,rdVe=k=>rdOn(k)||rdG.has(k);",'strade.js')
r("else if(r&&!r.vg)return false;return!bAt[o.c]&&!rdOn(o.c)}","else if(r&&!r.vg)return false;return!bAt[o.c]&&!rdVe(o.c)}")
r("const k=o.c+b*W+a;if(bAt[k]||rdO[k])return false}return true}","const k=o.c+b*W+a;if(bAt[k]||rdO[k]||rdG.has(k))return false}return true}",'patch_grafica.py')
r("if(bAt[c]||rdOn(c))return false}}if(o.nb)","if(bAt[c]||rdVe(c))return false}}if(o.nb)",'patch_grafica.py')
r("if(bAt[o.c+b*W+a]||rdOn(o.c+b*W+a))return false;","if(bAt[o.c+b*W+a]||rdVe(o.c+b*W+a))return false;",'patch_grafica.py')
for f in('vg.js','patch_strade.py','patch_grafica.py'):
    t=AN.get(f) or leggi(os.path.join(H,f));a="return!bAt[o.c]&&!rdOn(o.c)}"
    if a in t:AN[f]=t.replace(a,a.replace('rdOn','rdVe'))
r("function cambiate(D){for(const[x,y,a,b]of D)sporcaC(x,y,x+a,y+b);","function cambiate(D){for(const[x,y,a,b]of D){sporcaC(x,y,x+a,y+b);for(let j=y;j<y+b;j++)for(let i=x;i<x+a;i++){const l=CL[j*W+i];if(l)TOC.push(...l)}}",'grafica/leggero.js')
# le piastrelle del terreno si rifanno subito dove passa il dito, e più in fretta finché si dipinge
r("const L=[],mx=(a0+a1)/2,my=(b0+b1)/2;for(let b=b0-1;","const L=[],pn=placing==='road',dt=pn&&drag&&drag.tr&&drag.tr.on?drag:null,mx=dt?(X+dt.x*VW/innerWidth)/TL-.5:(a0+a1)/2,my=dt?(Y+dt.y*VH/innerHeight)/TL-.5:(b0+b1)/2;for(let b=b0-1;",'grafica/leggero.js')
r("?manca:BUD:Math.min(4,BUD),F0=","?manca:BUD:pn?Math.max(4,BUD):Math.min(4,BUD),F0=",'grafica/leggero.js')
# sul telefono in verticale i cinque tasti stanno in una riga
r("#panel .r2 .ab[data-a^=\"dem\"]{grid-column:auto}","#panel .rw:has([data-a=\"pnl\"]) .ab[data-a=\"cancel\"],#panel .r2 .ab[data-a^=\"dem\"]{grid-column:auto}",'basso.css')
r("if(rdA)for(let k=0;k<N;k++)if(rdO[k])rdD.add(k);rdA=sig}","if(rdA)for(let k=0;k<N;k++)if(rdO[k]||rdG.has(k))rdD.add(k);rdA=sig}",'strade.js')
r("players.filter(p=>rdC[p.id]>0).map(","players.filter(p=>rdC[p.id]>0||p.id===ME&&placing==='road').map(",'vg.js','patch_strade.py')
r("RDMAX=120,","RDMAX=240,",'strade.js')
# il vecchio inizio e i tasti di prima stanno ora nel pennello
i=s.index("const rdBtns=()=>[");j=s.index("\n",i)+1;v=s[i:j]
s=s[:i]+s[j:];t=AN['strade.js'];i=t.index("const rdBtns=()=>[");j=t.index("\n",i)+1;AN['strade.js']=t[:i]+t[j:]
r("function rdStart(){rdE=false;rdLoadIm();trHint()}\n","",'strade.js')
# tasti
r("else if(a==='trb')TR=TR&&TR.prev;","else if(a==='trb')TR=TR&&TR.prev;\n else if(a==='pnl')PNL=PNL?0:1;")
r("else if(a==='rdx'){rdE=!rdE;TR=null;trHint()}","else if(a==='rdx'){rdE=!rdE;pnHint()}")
# guida
r("Con un villico selezionato tocca «Strada» e trascina: le tue persone","Con un villico selezionato tocca «Strada» e dipingila col dito; quando ti piace, un tocco sulla strada la costruisce. Le tue persone",'patch_strade.py')
r("e più strade affiancate diventano una piazza.</li>","e più strade affiancate diventano una piazza: con «Largo» il pennello è di tre caselle.</li>",'patch_strade.py')
scrivi(p,s)
for f,t in AN.items():scrivi(os.path.join(H,f),t)
print('fatto')

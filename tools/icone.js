/* ICONE inizio — iconcine dei tasti dai disegni della grafica nuova, dell'epoca in cui si è (Carlo, 28/12/2026: «le iconcine forse è meglio aggiornarle»). Blocco gestito da tools/patch_icone.py: modifica tools/icone.js e rilancia lo script.
   Foglio assets/nu/tasti.webp: una riga per epoca, prima le caselle larghe (edifici), poi quelle quadrate (persone) */
const TSX={casa:0,fattoria:112,deposito:224,caserma:336,torre:448,mura:560,chiesa:672,ponte:784,strada:896,mercato:1008,mezzo:1120,centro:1232,porta:1344,portona:1456,uomo:1568,donna:1644,guerriero:1720,arciere:1796,prete:1872},
 TSA={'b:house':'casa','b:farm':'fattoria','b:depot':'deposito','b:barracks':'caserma','b:tower':'torre','b:wall':'mura','b:church':'chiesa','b:bridge':'ponte','b:road':'strada','b:market':'mercato','t:cart':'mezzo','t:villager':'uomo','t:warrior':'guerriero','t:archer':'arciere','t:priest':'prete',rlall:'caserma',snd:'uomo',age:'centro'};
/* posizione e grandezza in percentuale: quanto è grande l'icona lo decide lo stile */
const tsSt=(e,n)=>{const x=TSX[n],w=x<1568?108:72;return `background:url(assets/nu/tasti.webp) ${x/(1948-w)*100}% ${(e-1)*76/460*100}%/${1948/w*100}% ${532/72*100}% no-repeat`};
/* comandi che avevano solo la scritta: stesso tratto di Esplora e Fermi */
const TSV={mvb:'<path d="M12 3v18M3 12h18M9.200 5.800L12 3l2.800 2.800M9.200 18.200L12 21l2.800-2.800M5.800 9.200L3 12l2.800 2.800M18.200 9.200L21 12l-2.800 2.800"/>',
 rep:'<path d="M4 20.500L13.200 11.300M10.300 8.400l5.300 5.300M8.700 6.800c2.500-3 6-4 9-2.900l-2.300 2.700 5.200 5.200-2.700 2.700-9.200-7.700z"/>',
 cancel:'<path d="M6 6l12 12M18 6L6 18"/>',unq:'<path d="M4 6h9M4 12h6M4 18h9M15.500 9.500l5 5M20.500 9.500l-5 5"/>',rloff:'<path d="M7 21V4M7 5c4-2 6.500 2 11.500 0v7.500c-5 2-7.500-2-11.500 0M3.500 20.500l17-17"/>'};
/* chi passa all'epoca dopo vede il centro che avrà */
function tsIc(b,e){const n=NGON&&(b.a==='gate'?b.big?'portona':'porta':TSA[b.a]);return n?`<i class="ic${TSX[n]<1568?' iw':''}" style="${tsSt(b.ep||e,n)}"></i>`:TSV[b.a]&&!b.st?rpSvg(TSV[b.a]):''}
/* in verticale il tasto porta il nome corto (Fante con archibugio -> Fante), quello intero resta nella scheda (Carlo, 28/12: «conviene anche rimpicciolire tanti nomi») */
const TSN={Osservatorio:'Vedetta',Baraccamenti:'Baracche'};
function tsNome(b){if(innerHeight<innerWidth)return;const l=/^t:(villager|warrior|archer)$/.test(b.a)&&b.l.length>11?b.l.split(' ')[0]:b.a==='age'?b.l.split(',')[0]:b.a.startsWith('b:')&&TSN[b.l]||b.l;if(l!==b.l){b.t=b.t||b.l;b.l=l}}
/* COLORE DEL TASTO (Carlo, 28/12: «mettere colore diverso a cose di guerra e cose di risorse e fede»): dice a cosa serve; co = si costruisce. Stile in tools/colori.css */
function tsTema(b){const a=b.a,k=a.startsWith('b:');
 return (/^(b:(barracks|tower|wall)$|t:(warrior|archer|hero)$|gate$|abil$|at:|fm:|pro$|sgu$)/.test(a)?' tg':/^(g:|b:(farm|depot|market)$|t:cart$|mktr$|cgo$)/.test(a)||a==='snd'&&b.l==='Coltiva'?' tr':/^(b:church$|t:priest$|pw:|lib$)/.test(a)||a==='snd'&&b.l==='Prega'?' tf':k?' tc':'')+(k?' co':'')}
/* FILE CHE SCORRONO (Carlo, 28/12/2026: «ci sono nomi che si sovrappongono. Piuttosto crea uno scorrimento per farli leggere»): ogni tasto è largo quanto la sua scritta, chi non ci sta si raggiunge col dito.
   Chi ridisegna la barra cambia solo i tasti diversi, così la fila resta dov'era e un dito che scorre non viene interrotto */
function tsBarra(h){const A=$('#acts'),t=document.createElement('div');t.innerHTML=h;const V=[...A.children],N=[...t.children],k=r=>r.className.replace(/ (sx|dx|drag)\b/g,'')+[...r.children].map(b=>b.dataset.a).join();
 if(V.length&&V.length===N.length&&V.every((r,i)=>k(r)===k(N[i])))V.forEach((r,i)=>{const n=[...N[i].children];[...r.children].forEach((b,j)=>{if(b.outerHTML!==n[j].outerHTML)b.replaceWith(n[j])})});
 else A.replaceChildren(...N);
 tsSegni()}
/* freccine ai bordi: dicono che di là c'è altro */
function tsSegni(){for(const r of $('#acts').children){const m=r.scrollWidth-r.clientWidth;r.classList.toggle('sx',m>4&&r.scrollLeft>4);r.classList.toggle('dx',m>4&&r.scrollLeft<m-4)}}
$('#acts').addEventListener('scroll',tsSegni,{capture:true,passive:true});addEventListener('resize',()=>requestAnimationFrame(tsSegni));
function tsInfo(h){const I=$('#info'),n=()=>(I.querySelector('b')||I).textContent,a=n(),s=I.scrollLeft;I.innerHTML=h;I.scrollLeft=a===n()?s:0}
/* ICONE fine */

/* VOCI inizio — la gente parla in dialetto camuno quando la tocchi o le dai un ordine (Carlo, 27/12/2026), con le frasi registrate da lui.
   File in assets/voci/: <persona>-<n>.mp3 (u1..u5 uomini, d1..d5 donne), voci.json = {frasi, quando}; si fanno con tools/prep_voci.py. Senza file nessuno parla.
   quando = una o più lettere per frase, decise da Carlo: t villico toccato, o villico che riceve un ordine, s soldato toccato, m soldato che riceve
   un ordine, a soldato che attacca, p prete toccato o villico toccato mentre prega. Una situazione senza frasi resta muta.
   Il volume e il muto sono quelli di «Effetti». Ognuno ha la sua voce, sempre la stessa: una delle
   persone, un po' più acuta o più grave; la stessa frase non esce mai due volte identica. */
const VO={n:0,st:0,q:[],us:[],k:0,tocco:0,ord:0,grido:0,chi:0,g:0};
const VOP=4,VOS=12,VOO=6,VOG=10,VOV=.9; /* secondi di silenzio: dopo una frase, per la stessa persona, tra due risposte agli ordini, tra due gridi in battaglia; volume */
const VOPE=5; /* persone per sesso */
function voUrl(p,i){return 'assets/voci/'+p+'-'+(i+1)+'.mp3'}
const voChi=u=>(uSet(u)==='donna'?'d':'u')+(1+(u.id>>1)%VOPE);
/* all'inizio della partita: elenco, poi le frasi una alla volta, prima quelle del tocco, così la prima selezione risponde subito */
function voPrep(){if(VO.st||!window.SND||!SND.carica||!SND.get('e'))return;VO.st=1;
 fetch('assets/voci/voci.json').then(r=>r.ok?r.json():null).then(async j=>{if(!j||!j.frasi||!j.quando)return;VO.q=j.quando;VO.us=j.frasi.map(()=>0);VO.n=j.frasi.length;for(const q of'toap')for(let i=0;i<VO.n;i++)if((VO.q[i]||'').includes(q))await Promise.all([1,2,3,4,5].flatMap(n=>['u'+n,'d'+n]).map(p=>SND.carica(voUrl(p,i))));VO.st=2}).catch(()=>{})}
/* tra le frasi adatte esce a caso una di quelle che non si sentono da più tempo: mai due volte di fila, se ce n'è più d'una */
function voPesca(q){const l=[];for(let i=0;i<VO.n;i++)if((VO.q[i]||'').includes(q))l.push(i);if(!l.length)return -1;l.sort((a,b)=>VO.us[a]-VO.us[b]||Math.random()-.5);
 const m=VO.us[l[0]]?Math.ceil(l.length/2):l.filter(i=>!VO.us[i]).length;return l[Math.random()*m|0]}
function voParla(u,q){const i=voPesca(q);if(i<0)return false;const t=performance.now()/1000,g=++VO.g;VO.us[i]=++VO.k;VO.tocco=t+1.5+VOP;if('oma'.includes(q))VO.ord=t+1.5+VOO;VO.chi=u.id;
 SND.voce(voUrl(voChi(u),i),VOV,1+((u.id*7%9)-4)*.009+(Math.random()-.5)*.03).then(d=>{if(g!==VO.g)return;VO.tocco=d?t+d+VOP:0;if(!d)VO.ord=0;else if('oma'.includes(q))VO.ord=t+d+VOO});return true}
const voPuo=l=>VO.n&&SND.get('e')&&l.length&&l.every(u=>u.kind==='u'&&u.ow===ME&&!u.dead);
/* l = selezione appena fatta: parla uno solo (eroi e mercanti tacciono) */
function voDi(l){if(!voPuo(l))return false;const u=l.find(u=>/^(villager|warrior|archer|priest)$/.test(u.type)),t=performance.now()/1000;if(!u||t<VO.tocco+(VO.chi===u.id?VOS-VOP:0))return false;
 return voParla(u,u.type==='priest'||u.st==='pray'?'p':u.type==='villager'?'t':'s')}
/* ordine appena dato dal giocatore: risponde uno, preferibilmente chi hai toccato. Copre la frase del tocco («Alura?» … «Andóm!»), non un'altra risposta */
const VOC=/^(move|gather|use|place|wall|road|repair|seek|explore|guard|follow|attack)$/;
function voOrd(c){if(!c.u||!VOC.test(c.c))return false;const l=[].concat(c.u).map(byId).filter(Boolean);if(!voPuo(l)||performance.now()/1000<VO.ord)return false;
 const a=c.c==='attack',mil=l.filter(u=>/^(warrior|archer)$/.test(u.type)),v=l.filter(u=>u.type==='villager'),L=mil.length?mil:v;if(!L.length)return false;
 return voParla(L.find(u=>u.id===VO.chi)||L[0],mil.length?(a?'a':'m'):a?'a':'o')}
/* un mio soldato attacca da solo: grida, se è sullo schermo e nessuno ha appena parlato (chiamata da setAttack, anche a ogni ordine d'attacco) */
function voGrida(u){if(u.ow!==ME||u.st==='attack'||!UT[u.type].mil||u.type==='hero'||!voPuo([u]))return;const t=performance.now()/1000;if(t<VO.grido||t<VO.tocco||t<VO.ord||!onScr(u.x,u.y))return;if(voParla(u,'a'))VO.grido=t+VOG}
/* VOCI fine */

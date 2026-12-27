/* RITMO inizio — quadri regolari e disegno che si adatta al telefono (Carlo, 27/12/2026: «vedo gli omini che scattano da cell»). Blocco gestito da tools/patch_leggero.py: modifica tools/grafica/ritmo.js e rilancia lo script.
   1) Gli schermi a 120, 144 o 240 Hz chiedono un quadro ogni 4-8 millesimi: chi non ce la fa ne salta a caso e gli omini scattano. Qui si disegna un quadro ogni tanti, sempre lo stesso numero, fra 60 e 100 al secondo; a 60, 75, 90 e 100 Hz si disegnano tutti.
   2) Se per 3 secondi il telefono resta sotto i 42 quadri al secondo, la mappa si disegna con meno punti (QR, un gradino alla volta; scritte e pulsanti restano nitidi). Se il gradino non serve si torna indietro e non si prova più: vuol dire che il peso non era lì.
   Nelle prove (?nostat) la risoluzione resta piena, così le foto si confrontano; ?nostat&adatta la lascia libera. */
const RIT={ult:-1e9,q:[],da:0,g:0,prima:0,fermo:/nostat/.test(location.search)&&!/adatta/.test(location.search),GR:[1,.8,.65],
 /* true = questo quadro si disegna */
 vai(t){const d=t-this.ult;if(d>0&&d<9.2)return false;this.ult=t;if(!this.fermo)this.guarda(t,d);return true},
 /* d = millesimi dall'ultimo quadro disegnato */
 guarda(t,d){if(!running||over||d>400||d<=0||document.hidden){this.q.length=0;this.da=t+4000;return}if(t<this.da)return;this.q.push(d);let n=0;for(const v of this.q)n+=v;if(n<3000)return;
  const m=this.q.sort((a,b)=>a-b)[this.q.length>>1];this.q.length=0;this.da=t+1500;
  if(this.prima){if(m>this.prima*.9){this.fermo=true;this.passo(this.g-1);return}this.prima=0}
  if(m>24&&this.g<this.GR.length-1){this.prima=m;this.passo(this.g+1)}},
 passo(g){this.g=g;QR=this.GR[g];const x=cam.x,y=cam.y;resize();cam.x=x;cam.y=y;clampCam()}};
/* RITMO fine */

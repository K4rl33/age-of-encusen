import sys,re
p=sys.argv[1];s=open(p,encoding='utf-8').read()
def rep(a,b,n=1):
    global s
    c=s.count(a)
    assert c==n,(a[:60],c)
    s=s.replace(a,b)
CSS=r'''
/* build 10: interfaccia ChatGPT (ui2_*) */
#menu .mz,#pause .pz{border-width:30px;border-image:url(assets/ui2_bacheca.webp) 96 fill/34px stretch;padding:0 6px 4px}
#pause .pz{padding:4px 10px 6px}
#menu .tabs{border-bottom:0;gap:4px}.tb{border:0;border-style:solid;border-width:7px 9px;border-image:url(assets/ui2_scheda.webp) 26 fill/7px 9px stretch;margin:0;color:#d9c49a;text-shadow:0 1px 2px #000}.tb.on{border-image-source:url(assets/ui2_scheda-on.webp);color:#ffe7a6}
.go{background:none;border:0;border-style:solid;border-width:10px 22px;border-image:url(assets/ui2_princ.webp) 30 60 fill/10px 22px stretch;border-radius:0;color:#fff3d6;text-shadow:0 1px 2px #3a1a00,0 0 6px #0008;letter-spacing:.02em}.go:active{border-image-source:url(assets/ui2_princ-on.webp)}
.sec,.sb,.bf{background:none!important;border:0!important;border-style:solid!important;border-width:8px 10px!important;border-image:url(assets/ui2_puls.webp) 26 fill/8px 10px stretch!important;border-radius:0!important;color:#f4e6c8!important;text-shadow:0 1px 2px #000}.bf{color:#ffd76a!important}
.sec:active,.sb:active,.bf:active{border-image-source:url(assets/ui2_puls-on.webp)!important}.sec:disabled,.go:disabled{border-image-source:url(assets/ui2_puls-no.webp)!important;color:#bdb4a4!important;opacity:1}
.ib,.ab{border-image-source:url(assets/ui2_puls.webp);border-image-slice:26 fill}.ib.on,.ab:active,.ab.hi{border-image-source:url(assets/ui2_puls-on.webp)}.ab.no{border-image-source:url(assets/ui2_puls-no.webp)}
.civ,.hc{background:none;border:0;border-style:solid;border-width:9px;border-image:url(assets/ui2_carta.webp) 26 fill/9px stretch;border-radius:0}.civ.sel,.hc.own{border-image-source:url(assets/ui2_carta-on.webp);background:none}.civ{padding:6px 8px}.hc{padding:6px}
.fo{background:none;border:0;border-style:solid;border-width:8px 14px;border-image:url(assets/ui2_gettone.webp) 30 44 fill/8px 14px stretch;border-radius:0;padding:0 6px 0 0}.fo.on{border-image-source:url(assets/ui2_gettone-on.webp);background:none}
select{-webkit-appearance:none;appearance:none;background:none;border:0;border-style:solid;border-width:7px 30px 7px 9px;border-image:url(assets/ui2_tendina.webp) 24 64 24 24 fill/7px 30px 7px 9px stretch;border-radius:0;padding:4px 4px;color:#f4e6c8}select option{background:#2a1d14;color:#f4e6c8}
.forge,.pf,.buybox{background:none;border:0;border-style:solid;border-width:10px;border-image:url(assets/ui2_riquadro.webp) 24 fill/10px stretch;border-radius:0}.buybox{border-width:30px;border-image:url(assets/ui2_bacheca.webp) 96 fill/34px stretch;padding:4px 8px;color:#f4e6c8}
#menu h2,.buybox h2{color:#ffd76a;background:url(assets/ui2_sep.webp) center bottom/100% 7px no-repeat;padding-bottom:9px;letter-spacing:.03em;text-shadow:0 1px 2px #000}
#menu .mzf{border-top:0;background:url(assets/ui2_sep.webp) center top/100% 7px no-repeat;padding-top:12px}
.ov h1,#pause h1{font-family:Georgia,'Times New Roman',serif;color:#f4e6c8;text-shadow:0 2px 0 #3a2410,0 3px 8px #000}
#tip{border:0;border-style:solid;border-width:10px;border-image:url(assets/ui2_riquadro.webp) 24 fill/10px stretch;background:none;border-radius:0}
.pzs span{background:none;border:0;border-style:solid;border-width:6px 8px;border-image:url(assets/ui2_riquadro.webp) 24 fill/6px 8px stretch;border-radius:0}
@media (max-width:600px){#menu .mz{border-width:20px;border-image-width:24px;padding:0 2px 2px}.buybox{border-width:20px;border-image-width:24px}#menu .civ{padding:3px 4px}}
@media (max-height:500px){#menu .mz{border-width:18px;border-image-width:22px}#pause{overflow:auto;align-items:flex-start}#pause .pz{border-width:18px;border-image-width:22px;width:min(560px,94vw);margin:auto}#pause .pz .em{zoom:.6}#pause .pz h1{font-size:26px}#pause .pz .row{margin:4px 0}#pause .pz button{min-height:38px;padding:4px 14px}.pzs{margin:2px 0}}
.ov.ovc{background:radial-gradient(circle at 50% 30%,#3a2716f2,#120c07fa)}
/* crea eroe */
.hnew{cursor:pointer}.hnew .hcb{aspect-ratio:4/3;border-radius:8px;display:grid;place-items:center;background:repeating-linear-gradient(45deg,#3a2716 0 10px,#2c1d10 10px 20px);box-shadow:inset 0 0 30px #000c;margin-bottom:4px}.hnew .hcb span{width:84px;height:84px;border-radius:50%;display:grid;place-items:center;font:800 64px/1 Georgia,serif;color:#3a1a00;background:radial-gradient(circle at 35% 30%,#ffe7a6,#d38a2a 70%,#7a4510);box-shadow:0 3px 10px #000a,inset 0 -3px 6px #0006}.hnew:active .hcb span{transform:scale(.95)}
.mk{width:min(560px,94vw)}.mkf{display:flex;gap:12px;flex-wrap:wrap}.mkp{flex:0 0 140px;display:flex;flex-direction:column;gap:6px;align-items:stretch}.mkp img{width:140px;height:175px;object-fit:cover;border-radius:8px;border:2px solid #c9a24a;background:#1a120b}.mkp label{text-align:center;padding:4px;min-height:40px;display:grid;place-items:center;cursor:pointer}
.mkc{flex:1 1 220px;display:flex;flex-direction:column;gap:6px}.mk label{font-size:13px;color:#e9d9b4;display:flex;flex-direction:column;gap:2px}.mk input:not([type]),.mk textarea{font:inherit;font-size:15px;padding:8px;border-radius:8px;border:1px solid #c9a24a88;background:#1a120b;color:#fff}.mk select{width:100%}
.mks{display:grid;gap:4px;margin:6px 0}.mks label{flex-direction:row;align-items:center;gap:8px}.mks label span{width:72px}.mks b{width:46px;color:#ffd76a;text-align:right}.mks input{flex:1;accent-color:#d38a2a;height:28px}
.mkai{border:1px dashed #c9a24a99;border-radius:8px;padding:8px;margin:8px 0;font-size:13px;color:#e9d9b4}.mkai b{color:#ffd76a}
'''
i=s.rindex('</style>');s=s[:i]+CSS+s[i:]
HTML='''<div class="ov ovc" id="mkBox" hidden><div class="buybox mk"><h2 style="margin-top:0">Crea il tuo eroe</h2>
<div class="mkf"><div class="mkp"><img id="mkImg" alt=""><label class="sec">Carica foto<input type="file" accept="image/*" id="mkFile" hidden></label></div>
<div class="mkc"><label>Nome<input id="mkName" maxlength="28" placeholder="Come si chiama?"></label><label>Paese<select id="mkCiv"></select></label><label>Arma<select id="mkWpn"></select></label><label>Potere<select id="mkPw"></select></label><label>Tratto<select id="mkTr"></select></label></div></div>
<p class="help" id="mkPts" style="margin:8px 0 0"></p>
<div class="mks"><label><span>Vita</span><input type="range" id="mkH" min="0" max="10" step="1"><b id="mkHv"></b></label><label><span>Attacco</span><input type="range" id="mkA" min="0" max="10" step="1"><b id="mkAv"></b></label><label><span>Velocità</span><input type="range" id="mkS" min="0" max="10" step="1"><b id="mkSv"></b></label></div>
<label>Descrizione (chi è, com'è fatto)<textarea id="mkDesc" maxlength="220" rows="3" placeholder="Es. pastore di Vione, barba rossa, mantello di lana"></textarea></label>
<div class="mkai"><b>Ritratto con l'intelligenza artificiale</b> <span class="tag">in arrivo</span><br>Dalla tua foto e dalla descrizione verrà disegnato l'eroe nello stile del gioco. Per ora resta la tua foto così com'è.</div>
<p class="help">Costo: gratis finché è in beta.</p>
<div class="row"><button class="go" id="mkOk">Crea l'eroe</button><button class="sec" id="mkNo">Annulla</button></div></div></div>
'''
a='<div class="ov ovc" id="nameBox" hidden>';rep(a,HTML+a)
JS=r'''
function hxGet(id){try{return JSON.parse(localStorage.getItem(KP+'hx_'+id))||{}}catch(e){return {}}}
let MK={img:null};const MKB=15;
function mkSync(src){const H=$('#mkH'),A=$('#mkA'),S=$('#mkS');let t=+H.value+ +A.value+ +S.value;if(t>MKB&&src){src.value=+src.value-(t-MKB);t=MKB}
 $('#mkHv').textContent=400+8*H.value;$('#mkAv').textContent=15+Math.round(A.value/2);$('#mkSv').textContent=(1.6+.03*S.value).toFixed(2);$('#mkPts').innerHTML='Punti da distribuire: <b style="color:#ffd76a">'+(MKB-t)+'</b> su '+MKB+'. Più vita, più attacco o più velocità: scegli tu.';
 if(!MK.img)$('#mkImg').src='assets/hr_'+HSPR[7+ +$('#mkWpn').value]+'.webp'}
function openMk(){MK={img:null};$('#mkName').value='';$('#mkDesc').value='';$('#mkFile').value='';
 $('#mkCiv').innerHTML=CIVS.map((c,n)=>`<option value="${n}"${n===pick?' selected':''}>${c.name}</option>`).join('');
 $('#mkWpn').innerHTML=WPN.map((w,n)=>`<option value="${n}">${w.n}</option>`).join('');
 $('#mkPw').innerHTML=PWN.map((w,n)=>`<option value="${n}">${w} (${PWD[n]})</option>`).join('');
 $('#mkTr').innerHTML=TRAIT.map((w,n)=>`<option value="${n}">${w.n} (${w.d})</option>`).join('');
 $('#mkH').value=5;$('#mkA').value=5;$('#mkS').value=5;mkSync();$('#mkBox').hidden=false}
for(const id of ['mkH','mkA','mkS'])$('#'+id).addEventListener('input',e=>mkSync(e.target));
$('#mkWpn').onchange=()=>mkSync();
$('#mkFile').onchange=e=>{const f=e.target.files&&e.target.files[0];if(!f)return;const u=URL.createObjectURL(f),im=new Image();im.onload=()=>{const W=256,H=320,c=document.createElement('canvas');c.width=W;c.height=H;const k=Math.max(W/im.width,H/im.height),w=im.width*k,h=im.height*k;c.getContext('2d').drawImage(im,(W-w)/2,(H-h)/2,w,h);let d=c.toDataURL('image/webp',.8);if(!d.startsWith('data:image/webp'))d=c.toDataURL('image/jpeg',.8);MK.img=d;$('#mkImg').src=d;URL.revokeObjectURL(u)};im.onerror=()=>toast('Foto non leggibile');im.src=u};
$('#mkNo').onclick=()=>{$('#mkBox').hidden=true};
$('#mkOk').onclick=()=>{const nm=$('#mkName').value.trim();if(!nm){toast('Dai un nome al tuo eroe');$('#mkName').focus();return}
 const h=cleanHero({id:'h'+Date.now().toString(36)+((Math.random()*1e4)|0),name:nm,civ:+$('#mkCiv').value,rar:0,wpn:+$('#mkWpn').value,pw:+$('#mkPw').value,hp:400+8*$('#mkH').value,atk:15+Math.round($('#mkA').value/2),spd:+(1.6+.03*$('#mkS').value).toFixed(2),tr:[+$('#mkTr').value],lvl:1});
 if(!h){toast('Qualcosa non va: riprova');return}
 try{localStorage.setItem(KP+'hx_'+h.id,JSON.stringify({img:MK.img,desc:$('#mkDesc').value.trim().slice(0,220),mine:1}))}catch(e){toast('Foto troppo grande, salvo senza')}
 PROF.heroes.push(h);if(!PROF.active[h.civ]||(PROF.active[h.civ]==='base'&&!PROF.cards[h.civ]))PROF.active[h.civ]=h.id;saveProf();renderCards();$('#mkBox').hidden=true;
 $('#revCard').innerHTML='<p style="text-align:center;font-weight:800;font-size:22px;color:#ffd76a;margin:0 0 8px">Ecco il tuo eroe!</p>'+heroCardHTML(h,'<button class="go" id="revOk">Prendi</button>');$('#revBox').hidden=false;$('#revOk').onclick=()=>{$('#revBox').hidden=true}};
'''
a='let tradeId=null;';rep(a,JS+a)
# hero card uses photo + description
rep('function heroCardHTML(h,acts){const d=customDef(h),R=RAR[h.rar];','function heroCardHTML(h,acts){const d=customDef(h),R=RAR[h.rar],X=hxGet(h.id);')
rep('<img class="hp" src="assets/hr_${HSPR[7+h.wpn]}.webp" alt="" loading="lazy">','<img class="hp" src="${X.img||\'assets/hr_\'+HSPR[7+h.wpn]+\'.webp\'}" alt="" loading="lazy">')
rep("${h.tr.map(t=>`<div class=\"pw\"><em>${TRAIT[t].n}</em>: ${TRAIT[t].d}</div>`).join('')}${acts?","${h.tr.map(t=>`<div class=\"pw\"><em>${TRAIT[t].n}</em>: ${TRAIT[t].d}</div>`).join('')}${X.desc?`<div class=\"lore\">${esc(X.desc)}</div>`:''}${acts?")
# "+" card first
rep(" $('#cards').innerHTML=HERO.map(","  $('#cards').innerHTML='<div class=\"hc hnew\" id=\"mkCard\"><div class=\"hcb\"><span>+</span></div><div class=\"top\"><div><b>Crea il tuo eroe</b><span class=\"tt\">Carta nuova</span></div></div><div class=\"pw\">Scegli nome, paese, arma, potere e caratteristiche, e metti una tua foto.</div></div>'+HERO.map(")
rep("$('#tabCards').addEventListener('click',e=>{","$('#tabCards').addEventListener('click',e=>{if(e.target.closest('#mkCard')){openMk();return}")
rep("BETA_N=9;","BETA_N=10;")
open(p,'w',encoding='utf-8').write(s)
print('ok')

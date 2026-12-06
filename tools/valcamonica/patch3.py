#!/usr/bin/env python3
# Mappa Valcamonica "composta": toglie il dipinto steso (vbg) e disegna tasselli isometrici con gradoni, pareti e ombre.
# Uso: python3 patch3.py beta/index.html vmont.json   (file già passato da patch2.py)
import sys
p=sys.argv[1];s=open(p,encoding='utf8').read()
if 'VSH' in s: sys.exit('gia applicata')
def rep(a,b,cnt=1):
    global s
    assert s.count(a)==cnt,(s.count(a),a[:70]); s=s.replace(a,b)
# 1) niente dipinto
rep("LIST=['terrain','res','vterr','vres','vbg',","LIST=['terrain','res','vterr','vres','vmont',")
rep("Il terreno è disegnato dal dipinto assets/vbg.webp (32 px per casella) steso in assonometria; se manca si usano i tasselli.","Il terreno è composto da tasselli isometrici; roccia ripida e ghiacciai (invalicabili) sono rialzati a gradoni (LIFT) con pareti, e VSH ombreggia i versanti secondo le quote reali.")
# 2) gradoni e ombre calcolati in genMap
rep("CIVS.forEach((c,n)=>{c.cx=VCIV[n][0];c.cy=VCIV[n][1]})}else{",
"CIVS.forEach((c,n)=>{c.cx=VCIV[n][0];c.cy=VCIV[n][1]});vRelief()}else{")
rep("let TT=null,TCL=null;LIFT=new Float32Array(N);",
"""let TT=null,TCL=null;LIFT=new Float32Array(N);const VSH=new Float32Array(N);/* VMT: elementi di montagna in piedi (atlante assets/vmont.webp): n nomi, s [x,y,w,h,ancoraX,ancoraY], t [indice, 2*x, 2*y, piatto] */const VMT="""+open(sys.argv[2]).read().strip()+""";
function vRelief(){const d=new Uint8Array(N).fill(99),q=[];for(let k=0;k<N;k++){const c=VMAP[k];if(c!=='4'&&c!=='5'){d[k]=0;q.push(k)}}
 for(let h=0;h<q.length;h++){const k=q[h],i=k%MW,j=(k/MW)|0;for(const[a,b]of[[1,0],[-1,0],[0,1],[0,-1]]){const x=i+a,y=j+b;if(x<0||y<0||x>=MW||y>=MH)continue;const n=y*MW+x;if(d[n]>d[k]+1){d[n]=d[k]+1;q.push(n)}}}
 const RS=SEED;SEED=VSEED;for(let k=0;k<N;k++){const i=k%MW,j=(k/MW)|0;LIFT[k]=0;
  const g=vH(Math.min(MW-1,i+1),j)-vH(Math.max(0,i-1),j)+.5*(vH(i,Math.max(0,j-1))-vH(i,Math.min(MH-1,j+1)));VSH[k]=Math.max(-.3,Math.min(.22,g/900))}SEED=RS}""")
# 3) disegno: tasselli sempre, con rialzo, pareti e ombra
a=s.index("const ti=IMG.terrain;if(MAPK==='vc'&&IMG.vbg&&IMG.vbg.ok){");b=s.index("for(const g of decals){",a)
s=s[:a]+"""const ti=IMG.terrain,VCM=MAPK==='vc',jb=VCM?Math.min(MH-1,j1+5):j1,ib=VCM?Math.min(MW-1,i1+5):i1;for(let j=j0;j<=jb;j++)for(let i=i0;i<=ib;i++){const c=iso(i+.5,j+.5),k=j*MW+i,lf=VCM?LIFT[k]:0;if(c[0]<vx0||c[0]>vx1||c[1]<vy0||c[1]-lf>vy1)continue;const r=TT[k],x=c[0],y=c[1];
  if(lf>0){const sn=T[k]===SN,lb=j<MH-1?LIFT[k+MW]:0,rb=i<MW-1?LIFT[k+1]:0;
   if(lb<lf){ctx.fillStyle=sn?'#aebccb':'#6f6a61';ctx.beginPath();ctx.moveTo(x-48.5,y-lf);ctx.lineTo(x,y+24-lf);ctx.lineTo(x,y+25-lb);ctx.lineTo(x-48.5,y+1-lb);ctx.fill();ctx.fillStyle=sn?'rgba(70,95,125,.28)':'rgba(30,26,22,.3)';for(let h=lb+3+(k%3)*2;h<lf-2;h+=7)ctx.fillRect(x-48.5+((k*7+h*3)%20),y-h+((k*7+h*3)%20)/2,16+(k+h)%14,1.5)}
   if(rb<lf){ctx.fillStyle=sn?'#8b9db1':'#514d46';ctx.beginPath();ctx.moveTo(x,y+24-lf);ctx.lineTo(x+48.5,y-lf);ctx.lineTo(x+48.5,y+1-rb);ctx.lineTo(x,y+25-rb);ctx.fill();ctx.fillStyle=sn?'rgba(50,70,100,.3)':'rgba(15,12,10,.32)';for(let h=rb+4+(k%4)*2;h<lf-2;h+=7)ctx.fillRect(x+2+((k*5+h*3)%22),y+22-h-((k*5+h*3)%22)/2,14+(k+h)%14,1.5)}}
  if(r)ctx.drawImage(r[2]?IMG.vterr:ti,r[0],r[1],192,96,x-48.5,y-24.5-lf,97,49);
  if(VCM){const sh=VSH[k];if(sh>.03||sh<-.03){ctx.fillStyle=sh>0?'rgba(255,246,205,'+sh+')':'rgba(8,18,30,'+(-sh)+')';ctx.beginPath();ctx.moveTo(x-48.5,y-lf);ctx.lineTo(x,y-24.5-lf);ctx.lineTo(x+48.5,y-lf);ctx.lineTo(x,y+24.5-lf);ctx.fill()}}}
 """+s[b:]
# 3b) elementi di montagna: piatti a terra, gli altri ordinati con unità e alberi
rep("for(const r of res){const[x,y]=iso(r.x+.5,r.y+.5);if(x<vx0||x>vx1||y<vy0||y>vy1||!vis[r.y*MW+r.x])continue;L.push([r.x+r.y+1,r,x,y])}",
"if(VCM&&IMG.vmont&&IMG.vmont.ok)for(const t of VMT.t){const tx=t[1]/2,ty=t[2]/2,[x,y]=iso(tx,ty),d=VMT.s[t[0]];if(x<vx0-260||x>vx1+260||y<vy0-140||y-d[5]>vy1||!vis[Math.min(MH-1,ty|0)*MW+Math.min(MW-1,tx|0)])continue;if(t[3])ctx.drawImage(IMG.vmont,d[0],d[1],d[2],d[3],x-d[4],y-d[5],d[2],d[3]);else L.push([tx+ty,{kind:'m',d},x,y])}\n for(const r of res){const[x,y]=iso(r.x+.5,r.y+.5);if(x<vx0||x>vx1||y<vy0||y>vy1||!vis[r.y*MW+r.x])continue;L.push([r.x+r.y+1,r,x,y])}")
rep("for(const[,e,x,y]of L){if(e.kind==='r'){","for(const[,e,x,y]of L){if(e.kind==='m'){const d=e.d;ctx.drawImage(IMG.vmont,d[0],d[1],d[2],d[3],x-d[4],y-d[5],d[2],d[3])}else if(e.kind==='r'){")
# 4) decorazioni sui gradoni
rep("continue;drawDecal(g,x,y)}","continue;drawDecal(g,x,y-(MAPK==='vc'?LIFT[(g.y|0)*MW+(g.x|0)]:0))}")
open(p,'w',encoding='utf8',newline='').write(s)
print('ok')

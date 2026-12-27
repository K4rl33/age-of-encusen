/* verso della corrente: per ogni punto d'acqua (4 per casella) quanto si è scesi lungo il fiume (s) e quanto si è lontani dal mezzo (n), misurati sulle linee di tools/fiumi.py.
   Schiuma e increspature vivono in (s,n): scorrono sempre lungo la riva e girano con le anse. c: r = quanto è sicura la misura (meno dove due corsi si incontrano), g = riva interna (sopra 128) o esterna di un'ansa, a = scia dietro i massi in mezzo all'acqua */
const FIU=__FIU__;
function corrente(){const w=W*4,h=H*4,N=w*h,st=new Float32Array(N*2),M=new Float32Array(N).fill(9),M2=new Float32Array(N).fill(9),B=new Float32Array(N),D=new Float32Array(N),I0=new Int16Array(N).fill(-1),TS=new Float32Array(N),TN=new Float32Array(N),TB=new Float32Array(N);
 FIU[KM].forEach(([hw,q],e)=>{const n=q.length/2,X=[],Y=[],A=[],C=[];let l=e*37;for(let i=0;i<n;i++){X.push(q[2*i]/20);Y.push(q[2*i+1]/20)}
  for(let i=0;i<n;i++){const a=Math.max(0,i-1),b=Math.min(n-1,i+1);A.push(Math.atan2(Y[b]-Y[a],X[b]-X[a]))}
  for(let i=0;i<n;i++){let c=0;for(let j=-2;j<2;j++){const a=Math.max(0,Math.min(n-1,i+j)),b=Math.max(0,Math.min(n-1,i+j+1)),d=A[b]-A[a];c+=Math.atan2(Math.sin(d),Math.cos(d))}C.push(c/3.2)}
  const R=hw+2,toc=[];
  for(let i=0;i<n-1;i++){const L=Math.hypot(X[i+1]-X[i],Y[i+1]-Y[i]),da=Math.atan2(Math.sin(A[i+1]-A[i]),Math.cos(A[i+1]-A[i]));
   for(let k=0;k<4;k++){const f=k/4,x=X[i]+(X[i+1]-X[i])*f,y=Y[i]+(Y[i+1]-Y[i])*f,a=A[i]+da*f,tx=Math.cos(a),ty=Math.sin(a),cu=C[i]+(C[i+1]-C[i])*f,s=l+L*f;
    for(let v=Math.max(0,(y-R)*4|0),v1=Math.min(h-1,(y+R)*4|0);v<=v1;v++)for(let u=Math.max(0,(x-R)*4|0),u1=Math.min(w-1,(x+R)*4|0);u<=u1;u++){const dx=(u+.5)/4-x,dy=(v+.5)/4-y,d=dx*dx+dy*dy,p=v*w+u;if(d>R*R)continue;
     if(I0[p]!==e){I0[p]=e;D[p]=99;toc.push(p)}if(d<D[p]){D[p]=d;const m=dy*tx-dx*ty;TS[p]=s+dx*tx+dy*ty;TN[p]=m;TB[p]=cu*Math.sign(m)*Math.min(1,Math.abs(m)*2)}}}l+=L}
  for(const p of toc){const m=Math.sqrt(D[p])-hw;if(m<M[p]){M2[p]=M[p];M[p]=m;st[2*p]=TS[p];st[2*p+1]=TN[p];B[p]=TB[p]}else if(m<M2[p])M2[p]=m}});
 const c=new Uint8Array(N*4);for(let p=0;p<N;p++){const k=Math.max(0,Math.min(1,(M2[p]-M[p])/.8));if(M[p]>8){st[2*p]=(p%w)/4;st[2*p+1]=(p/w|0)/4}else c[4*p]=255*k*k*(3-2*k);c[4*p+1]=128+127*Math.max(-1,Math.min(1,B[p]*2.6))}
 for(const o of O){if(!o.co)continue;const p=(o.y*4|0)*w+(o.x*4|0),s=st[2*p],n=st[2*p+1];if(!c[4*p])continue;
  for(let v=-13;v<=13;v++)for(let u=-13;u<=13;u++){const j=p+v*w+u;if(j<0||j>=N)continue;const a=st[2*j]-s,b=Math.abs(st[2*j+1]-n);if(a<-.25||a>2.4)continue;const g=(1-Math.max(0,a)/2.4)*Math.max(0,1-Math.max(0,b-.06)/(.20+.09*Math.max(0,a)));if(g*255>c[4*j+3])c[4*j+3]=g*255}}
 return{st,c}}

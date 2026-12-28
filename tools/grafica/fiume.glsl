/* fiume: st = quanto si è scesi lungo la corrente e quanto si è lontani dal mezzo (tools/grafica/fiume.js). Il foglio di Astra si legge in queste coordinate, quindi schiuma e increspature
   girano con le anse; rapide e pozze stanno ferme al loro posto e la schiuma nasce e si spegne attraversandole. A riva l'acqua è bassa: ghiaia bagnata, poi il fondo (BD).
   CALMA = velocità della corrente (1 = com'era fino all'alpha 102; Carlo, 28/12/2026: «forse il fiume potrebbe essere meno animato») */
const float CALMA=.5;
vec2 cor(){vec2 q=uv*4.-.5;ivec2 c=ivec2(floor(q)),m=ivec2(MD)*4-1;vec2 f=q-vec2(c),r=vec2(0.),a=texelFetch(ST,clamp(ivec2(uv*4.),ivec2(0),m),0).rg;float s=0.;
 for(int i=0;i<4;i++){ivec2 e=ivec2(i&1,i>>1);vec2 v=texelFetch(ST,clamp(c+e,ivec2(0),m),0).rg;float k=(e.x>0?f.x:1.-f.x)*(e.y>0?f.y:1.-f.y);if(abs(v.x-a.x)+abs(v.y-a.y)<1.6){r+=v*k;s+=k;}}return s>.01?r/s:a;}
vec4 onda(vec2 q,float L,float l,float v,float k){return textureLod(wt,vec2((q.x-tm*CALMA*v)/L+k,(q.y+q.x*.05*sign(l))/l+k*1.7),max(0.,log2(1024./67.9/L/px)-.15));}
vec3 rio(vec3 g,vec3 gr,float f,float n1,vec4 a1,vec4 a2,vec4 a3){
 vec4 fl=texture(FL,uv/MD);vec2 q=cor();float si=fl.r,an=(fl.g*2.-1.)*si,gu=S(texture(C,uv/MD).g+n1*.6);
 vec2 p=48.*vec2(uv.x-uv.y,uv.x+uv.y);
 /* dove corre e dove riposa */
 float z1=texture(NN,q/vec2(5.2,2.6)/256.+.21).r-.5,z2=texture(NN,q/vec2(1.7,.8)/256.+.63).g-.5,z3=texture(NN,vec2((q.x-tm*CALMA*.45)/2.6,q.y/.9)/256.+.4).b-.5;
 float rap=S(z1*4.4+z2*1.5+.22+gu*.3),poz=1.-S(z1*3.4+z2*.6+.80);
 vec4 x=onda(q,4.6,8.4,.552,0.),y=onda(q,3.3,-5.9,.8525,.37);vec4 k=onda(q,1.9,3.1,1.0165,.71);vec3 me=vec3(.245,.243,.232);
 float h=dot(x.rgb-me,vec3(.22))+dot(y.rgb-me,vec3(.17)),fa=clamp((x.a-.4)/.6,0.,1.),fb=clamp((y.a-.4)/.6,0.,1.),fk=clamp((k.a-.4)/.6,0.,1.),kl=dot(k.rgb-me,vec3(.333));
 h*=mix(.55,1.,si);
 float D=max(0.,-f+n1*.20+a1.b*.12+.02);D*=1.-.45*an;D*=1.+.45*poz-.35*rap;D*=mix(1.,.35,gu);D*=.42+.80*D;
 /* fondo: ghiaia bagnata a riva, poi i sassi sotto l'acqua chiara */
 vec3 bd=textureLod(BD,(p+vec2(h*46.,h*20.))/250.,max(0.,log2(512./250./px)-.4)).rgb;
 bd=mix(gr*vec3(.66,.655,.62),bd*vec3(1.02,.98,.96),S(D*2.6-.08+a2.r*.5));
 vec3 tr=exp(-D*vec3(2.7,2.35,2.2)),pr=vec3(.180,.208,.227)*(1.+a1.g*.30);
 vec3 wa=bd*tr+pr*(1.-tr);
 wa*=1.+h*3.1;wa+=vec3(.048,.061,.073)*S(z3*2.4+.42)*S(D*2.2)*(.55+h*3.);
 float br=max(0.,h-.055);wa+=br*vec3(.98,1.03,1.07)*1.15;
 /* schiuma: solo dove corre, dietro i massi e a strappi lungo la riva */
 float so=mix(1.10,.40,rap*mix(.45,1.,S(-f*3.5))),fo=S((max(fa,fb*.92)+.22*fa*fb+a3.g*.10+clamp(kl*.9,-.16,.22)-so)/.42);
 float w=fl.a*si,sc=S(w*1.35-.70+(fk*1.1+kl*1.6+max(fa,fb)*.5)*S(w*2.6)+a3.r*.3);fo=max(fo,sc*.9);
 float ri=S(1.-abs(f+.07+a3.g*.10+h*.25)/.055)*S(z2*2.6+z3*2.2+.05+fk*.7+kl*1.2)*.55;fo=max(fo,ri);
 fo=max(fo*mix(.6,1.,si),(1.-si)*S((fa+fb)*1.1-.35+a2.g*.8)*.8*S(-f*4.));
 float fs=fa+fb*.9+fk*w+.02;vec3 fc=(x.rgb*fa+y.rgb*fb*.9+k.rgb*fk*w+vec3(.56,.60,.62)*.02)/fs;fc=mix(vec3(dot(fc,vec3(.333))),fc,.6)*vec3(1.0,1.02,1.03);fc=(fc-.60)*1.30+.70+kl*.35;
 wa=mix(wa,fc,clamp(fo*.94,0.,.94));
 /* riva: l'orlo è bagnato e scuro, la linea dell'acqua si muove appena */
 float bz=.35+.65*S(a1.r*2.4+a2.b*1.4+.35),ff=f+h*.10+sin(tm*.6+q.x*2.1+z2*9.)*.006;
 wa*=1.-.20*bz*S(1.-abs(ff+.02)/.07);return mix(g,wa,S(.5-ff/.05));}

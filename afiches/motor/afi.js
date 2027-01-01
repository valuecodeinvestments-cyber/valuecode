import * as THREE from 'three';
const S=new THREE.Scene(),K=2,cv=document.createElement('canvas'),R=new THREE.WebGLRenderer({canvas:cv,antialias:true,alpha:true,premultipliedAlpha:true,preserveDrawingBuffer:true});R.setPixelRatio(1);R.outputColorSpace=THREE.LinearSRGBColorSpace;
const U={hot:{value:0},ph:{value:0},off:{value:0},kc:{value:0}};
const frag=`varying vec3 n,p;varying vec2 q;uniform float hot,ph,off,kc;
float b(float x,float c,float w){x=(x-c)/w;return exp(-x*x);}
vec3 pal(float u){u=fract(u);vec3 a=vec3(.10,.27,1.),v=vec3(.46,.20,1.),r=vec3(1.,.30,.38),o=vec3(1.,.47,.10),c=vec3(.28,.55,1.);
 if(hot>.5){a=vec3(1.,.20,.16);v=vec3(1.,.12,.36);r=vec3(1.,.34,.12);o=vec3(1.,.52,.12);c=vec3(.52,.24,1.);}
 float k=u*5.;vec3 s=mix(a,v,smoothstep(0.,1.,k));s=mix(s,r,smoothstep(1.,2.,k));s=mix(s,o,smoothstep(2.,3.,k));s=mix(s,c,smoothstep(3.,4.,k));return mix(s,a,smoothstep(4.,5.,k));}
void main(){vec3 N=normalize(n),V=normalize(-p);if(dot(N,V)<0.)N=-N;float nv=clamp(dot(N,V),0.,1.);vec3 r=reflect(-V,N);float a=atan(r.x,r.z+.25),h=r.y;
 float f=pow(1.-nv,2.6),rim=pow(1.-nv,5.);
 // cajas de luz del estudio: amplias (color) y finas (blanco)
 float w1=b(h,.52+.12*sin(a*2.+ph),.24),w2=b(h,-.50+.10*sin(a*1.5-ph),.20),w3=b(a,1.15,.42)*b(h,.0,.7),w4=b(a,-1.35,.40)*b(h,.05,.8);
 float s1=b(h,.80,.045),s2=b(a,1.75,.10)*b(h,.1,.8),s3=b(h,-.80,.05),s4=b(a,-.72,.07)*b(h,.35,.45);
 float u=q.x*.95+off;
 vec3 c=pal(u)*w1*1.25+pal(u+.40)*w2*1.45+pal(u+.16)*w3*1.2+pal(u+.60)*w4*1.0;
 c+=vec3(.80,.88,1.)*(s1*.85+s2*.75+s3*.45+s4*.70);
 c*=.30+1.15*f+.25*(1.-nv);
 vec3 tf=.5+.5*cos(6.283*(vec3(.0,.33,.60)+nv*1.35+q.x*mix(1.2,1.,kc)));   // película iridiscente
 c+=mix(vec3(.62,.76,1.),tf*1.25,.45)*rim*1.05+pal(u+.1)*f*.28;
 c+=pal(u+.3)*.030;
 float lu=dot(c,vec3(.3,.5,.2));c=max(vec3(0.),mix(vec3(lu),c,1.38));c=1.-exp(-c*2.35);c=pow(c,vec3(.84));float l=max(c.r,max(c.g,c.b));float al=clamp(.50+f*.4+l*.7,0.,1.);
 #ifdef BACK
 c*=.45;al*=.35;
 #endif
 gl_FragColor=vec4(c*al,al);}`;
const vert='varying vec3 n,p;varying vec2 q;void main(){n=normalMatrix*normal;q=uv;vec4 m=modelViewMatrix*vec4(position,1.);p=m.xyz;gl_Position=projectionMatrix*m;}';
const mat=(side,d={})=>new THREE.ShaderMaterial({uniforms:U,vertexShader:vert,fragmentShader:frag,side,transparent:true,defines:d,depthWrite:!d.BACK,premultipliedAlpha:true,blending:THREE.NormalBlending});
const V=(x,y,z=0)=>new THREE.Vector3(x,y,z),s=Math.sin,NV=96;
const arc=(cx,cy,rx,ry,a,b,n)=>Array.from({length:n+1},(_,i)=>{const t=(a+(b-a)*i/n)*Math.PI/180;return[cx+rx*Math.cos(t),cy+ry*Math.sin(t)]});
// trazos en caja 1 x 1.2 (centro 0,0)
const rnd=(P,r)=>{const o=[P[0]];for(let i=1;i<P.length-1;i++){const A=V(...P[i-1]),B=V(...P[i]),C=V(...P[i+1]),p=A.clone().sub(B).normalize(),q=C.clone().sub(B).normalize(),h=Math.acos(p.dot(q))/2,d=r/Math.tan(h),c=B.clone().addScaledVector(p.clone().add(q).normalize(),r/Math.sin(h)),s0=B.clone().addScaledVector(p,d).sub(c),e=B.clone().addScaledVector(q,d).sub(c);let a0=Math.atan2(s0.y,s0.x),da=Math.atan2(e.y,e.x)-a0;while(da>Math.PI)da-=2*Math.PI;while(da<-Math.PI)da+=2*Math.PI;for(let k=0;k<=8;k++)o.push([c.x+r*Math.cos(a0+da*k/8),c.y+r*Math.sin(a0+da*k/8)])}o.push(P.at(-1));return o};
const two=arc(0,.20,.45,.40,165,-32,14),G={2:{p:[...two,...rnd([two.at(-1),[-.86,-.60],[.49,-.60]],.185).slice(1)],sm:7},0:{p:arc(0,0,.47,.60,0,360,28).slice(0,-1),c:1,sm:6},7:{p:rnd([[-.46,.60],[.64,.60],[-.16,-.62]],.195),sm:7}};
function digit(d,x,y,sc,ph,off,z0=0){const f=G[d],N=f.c?560:520,cu=new THREE.CatmullRomCurve3(f.p.map(([a,b])=>V(a*sc,b*sc,0)),!!f.c,'centripetal');let L=Array.from({length:N+1},(_,i)=>cu.getPointAt(i/N));
 for(let k=0;k<3;k++)L=L.map((_,i)=>{const a=V(0,0);let n=0;for(let e=-f.sm;e<=f.sm;e++){let j=i+e;if(f.c)j=((j%N)+N)%N;else if(Math.abs(e)>Math.min(i,N-i))continue;a.add(L[j]);n++}return a.multiplyScalar(1/n)});
 const pos=[],uv=[],ix=[],TW=Math.PI*2;
 for(let i=0;i<=N;i++){const u=i/N;L[i].z=(f.c?.42*s(TW*u+ph):.55*s(u*5.2+ph))*sc*.16;}
 for(let i=0;i<=N;i++){const u=i/N,t=f.c?V(0,0).subVectors(L[(i+3)%N],L[(i-3+N)%N]).normalize():V(0,0).subVectors(L[Math.min(N,i+3)],L[Math.max(0,i-3)]).normalize(),a=V(0,0).crossVectors(t,V(0,0,1)).normalize(),b=V(0,0).crossVectors(a,t).normalize();
  const th=.42*s((f.c?TW*2*u:u*8)+ph*1.7),A=a.clone().multiplyScalar(Math.cos(th)).addScaledVector(b,Math.sin(th)),B=b.clone().multiplyScalar(Math.cos(th)).addScaledVector(a,-Math.sin(th));
  const cap=f.c?1:Math.sqrt(Math.max(0,1-(1-Math.min(1,Math.min(u,1-u)*N/26))**2)),w=sc*(.128+.016*s((f.c?TW*3*u:u*11)+ph))*cap,h=sc*.080*cap;
  for(let j=0;j<=NV;j++){const v=j/NV*TW,X=Math.cos(v)*w,Y=s(v)*h*(.62+.75*Math.cos(v)**2)+.030*sc*cap*s(X/sc*17);pos.push(x+L[i].x+A.x*X+B.x*Y,y+L[i].y+A.y*X+B.y*Y,z0+L[i].z+A.z*X+B.z*Y);uv.push(f.c?Math.abs(u*2-1):u,j/NV);if(i<N&&j<NV){const p=i*(NV+1)+j,q=p+NV+1;ix.push(p,q,p+1,q,q+1,p+1)}}}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));g.setIndex(ix);g.computeVertexNormals();const no=g.attributes.normal;
 const weld=(a,b)=>{const n=V(no.getX(a)+no.getX(b),no.getY(a)+no.getY(b),no.getZ(a)+no.getZ(b)).normalize();no.setXYZ(a,n.x,n.y,n.z);no.setXYZ(b,n.x,n.y,n.z)};
 for(let i=0;i<=N;i++)weld(i*(NV+1),i*(NV+1)+NV);if(f.c)for(let j=0;j<=NV;j++)weld(j,N*(NV+1)+j);
 const un={...U,off:{value:off}};for(const[sd,d2,o]of[[THREE.BackSide,{BACK:1},0],[THREE.FrontSide,{},1]]){const m=mat(sd,d2);m.uniforms=un;const M=new THREE.Mesh(g,m);M.frustumCulled=false;M.renderOrder=o;S.add(M)}}
const c=document.getElementById('c'),g=c.getContext('2d');
const tx=(t,x,y,z,w,o={})=>{g.font=`${o.it?'italic ':''}${w} ${z}px Inter`;g.letterSpacing=(o.ls??-.045)*z+'px';g.textAlign='center';g.globalAlpha=o.a??1;if(o.pl){const q=g.createLinearGradient(0,y-z*.75,0,y+z*.1);q.addColorStop(0,'#fff');q.addColorStop(.55,'#e3e9f6');q.addColorStop(1,'#a9b6d6');g.fillStyle=q}else g.fillStyle='#fff';g.fillText(t,x+(o.ls??-.045)*z/2,y);g.globalAlpha=1};
const SZ={ig:{h:1350,cy:600,sc:3.04,gx:2.12,gy:2.38,logo:98,t:1200,sub:1270},hi:{h:1920,cy:866,sc:3.3,gx:2.28,gy:2.56,logo:310,t:1500,sub:1574}};
window.put=async(f,q,dir)=>{const n=dir.split('/').at(-1),z=SZ[n],H=z.h;await document.fonts.load('750 90px Inter');S.clear();
 const o=(H/2-z.cy)/100,ph=[.4,1.9,3.1,4.6];digit(2,-z.gx,o+z.gy,z.sc,ph[0],.02);digit(0,z.gx,o+z.gy,z.sc,ph[1],.34);digit(2,-z.gx,o-z.gy,z.sc,ph[2],.52);digit(7,z.gx,o-z.gy,z.sc,ph[3],.16);
 R.setSize(1080*K,H*K,false);const vh=H/100,cam=new THREE.PerspectiveCamera(2*Math.atan(vh/2/45)*180/Math.PI,1080/H,.1,200);cam.position.z=45;R.setClearColor(0,0);R.render(S,cam);
 c.width=1080*K;c.height=H*K;g.scale(K,K);g.fillStyle='#000';g.fillRect(0,0,1080,H);
 g.save();g.globalAlpha=.34;g.filter=`blur(${70*K}px)`;g.drawImage(cv,0,0,1080,H);g.restore();g.drawImage(cv,0,0,1080,H);
 tx('ValueCode.',540,z.logo,42,750);tx('Próspero año nuevo',540,z.t,104,750,{pl:1,ls:-.05});tx('Que el 2027 sea un año para entender mejor.',540,z.sub,37,450,{a:.82,ls:-.02});
 const b=await new Promise(r=>c.toBlob(r,'image/png'));await fetch(`/put/${dir}/00000.webp`,{method:'POST',body:b})};window.ready=1;

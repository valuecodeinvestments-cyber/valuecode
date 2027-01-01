import * as THREE from 'three';
const W=2700,H=4800,cv=document.createElement('canvas');cv.width=W;cv.height=H;const R=new THREE.WebGLRenderer({canvas:cv,antialias:true,alpha:true,premultipliedAlpha:true,preserveDrawingBuffer:true});R.setPixelRatio(1);R.setSize(W,H,false);R.outputColorSpace=THREE.LinearSRGBColorSpace;
const S=new THREE.Scene(),cam=new THREE.PerspectiveCamera(24,W/H,.1,200);cam.position.set(0,0,45.2);// alto visible ~19.2, ancho ~10.8 -> 1 unidad = 100 px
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
 float u=q.x*mix(1.45,2.,kc)+off;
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
const NU=1040,NV=120,g=new THREE.BufferGeometry(),pos=new Float32Array((NU+1)*(NV+1)*3),nor=new Float32Array(pos.length),uv=new Float32Array((NU+1)*(NV+1)*2),ix=[];for(let i=0;i<=NU;i++)for(let j=0;j<=NV;j++){const k=i*(NV+1)+j;uv[k*2]=i/NU;uv[k*2+1]=j/NV;if(i<NU&&j<NV){const a=k,b=k+NV+1;ix.push(a,b,a+1,b,b+1,a+1)}}
g.setAttribute('position',new THREE.BufferAttribute(pos,3));g.setAttribute('normal',new THREE.BufferAttribute(nor,3));g.setAttribute('uv',new THREE.BufferAttribute(uv,2));g.setIndex(ix);
const back=new THREE.Mesh(g,mat(THREE.BackSide,{BACK:1})),front=new THREE.Mesh(g,mat(THREE.FrontSide));back.frustumCulled=front.frustumCulled=false;back.renderOrder=0;front.renderOrder=1;S.add(back,front);
const s=Math.sin,V=(x,y,z)=>new THREE.Vector3(x,y,z);
// formas: puntos de control (px relativos al centro, arriba +), ancho, giro
const F={
 A:{c:1,pts:[[760,860,-2],[470,760,0],[130,560,1],[60,330,2],[230,140,1],[250,-40,0],[-60,-120,1.5],[-210,-300,2],[-60,-520,1],[-40,-690,0],[-420,-560,-1],[-760,-420,-2]],w:u=>1.25+.75*s(u*9.5+.6)**2,th:.62,tw:u=>.9+2.6*u+.9*s(u*8)},
 B:{pts:[[-820,-520,-2],[-520,-470,0],[-250,-560,1.5],[-20,-720,1],[210,-700,0],[380,-500,1],[560,-420,1.5],[820,-560,-1]],w:u=>1.15+.75*s(u*7+1)**2,th:.60,tw:u=>.5+2.4*u+1.1*s(u*7+1)},
 D:{pts:[[620,1120,-2],[500,800,0],[340,560,1],[440,300,1.5],[560,60,0],[430,-220,1],[300,-480,1.5],[430,-760,0],[640,-1120,-1]],w:u=>1.05+.60*s(u*10+.4)**2,th:.55,tw:u=>.4+3.0*u+.8*s(u*9)},
 C:{closed:1,pts:Array.from({length:14},(_,i)=>{const a=i/14*Math.PI*2,r=350+62*Math.cos(3*a+.5);return[Math.cos(a)*r*.98,Math.sin(a)*r*1.12,1.9*Math.sin(2*a+.7)]}),w:u=>1.18+.34*s(u*6.283*3+.4),th:.62,tw:u=>6.28318*u+.5*s(u*6.28318*2)},
 V:{pts:[[-60,1240,-1],[90,900,0],[-90,560,1],[70,220,.5],[-70,-120,1],[90,-460,.5],[-70,-820,1],[50,-1240,0]],w:u=>.64+.30*s(u*11+.6)**2,th:.42,tw:u=>.3+4.2*u+.6*s(u*10)},
 E:{pts:[[-820,260,-2],[-430,60,0],[-150,-90,1.5],[60,20,1.5],[260,170,.5],[500,60,0],[820,-240,-2]],w:u=>.62+.34*s(u*8+.6)**2,th:.42,tw:u=>.3+3.2*u+.6*s(u*8)}};
function build(n,ph){const f=F[n],P=f.pts.map((p,i)=>V(p[0]/100+.30*s(ph+i*1.3),p[1]/100+.34*s(ph+i*.9+1),p[2]+.7*s(ph+i*1.7))),cu=new THREE.CatmullRomCurve3(P,!!f.closed,'centripetal');
 let L=Array.from({length:NU+1},(_,i)=>cu.getPoint(i/NU));const m=32;for(let k=0;k<3;k++){L=L.map((_,i)=>{const a=V(0,0,0);let n=0;for(let d=-m;d<=m;d+=2){let j=i+d;if(f.closed)j=((j%NU)+NU)%NU;else{const e=Math.min(m,i,NU-i);if(Math.abs(d)>e)continue}a.add(L[j]);n++}return a.multiplyScalar(1/n)})}
 const Q=[];const Z=V(0,0,1);for(let i=0;i<=NU;i++){const u=i/NU,c=L[i],t=f.closed?V().subVectors(L[(i+6)%NU],L[(i-6+NU)%NU]).normalize():V().subVectors(L[Math.min(NU,i+3)],L[Math.max(0,i-3)]).normalize(),a=V().crossVectors(t,Z).normalize(),b=V().crossVectors(a,t).normalize(),th=f.tw(u)+.38*s(ph+u*(f.closed?6.28318:5)),A=a.clone().multiplyScalar(Math.cos(th)).addScaledVector(b,Math.sin(th)),B=b.clone().multiplyScalar(Math.cos(th)).addScaledVector(a,-Math.sin(th));const e=f.closed?1:Math.min(1,u*9,(1-u)*9);Q.push([c,A,B,f.w(u)*(.35+.65*e)*(1+.07*s(ph+u*(f.closed?12.56636:9))),f.th])}
 for(let i=0;i<=NU;i++){const[c,A,B,w,h]=Q[i];for(let j=0;j<=NV;j++){const v=j/NV*6.28318,x=Math.cos(v)*w,y=Math.sin(v)*h*(.42+.95*Math.cos(v)**2)+.16*w*(x/w)**2*0+.22*s(x*1.6);const k=(i*(NV+1)+j)*3;pos[k]=c.x+A.x*x+B.x*y;pos[k+1]=c.y+A.y*x+B.y*y;pos[k+2]=c.z+A.z*x+B.z*y}}
 g.attributes.position.needsUpdate=true;g.computeVertexNormals();const no=g.attributes.normal;// cerrar costura
 for(let i=0;i<=NU;i++){const a=i*(NV+1),b=a+NV;const x=no.getX(a)+no.getX(b),y=no.getY(a)+no.getY(b),z=no.getZ(a)+no.getZ(b),l=Math.hypot(x,y,z);no.setXYZ(a,x/l,y/l,z/l);no.setXYZ(b,x/l,y/l,z/l)}
 if(f.closed)for(let j=0;j<=NV;j++){const a=j,b=NU*(NV+1)+j;const x=no.getX(a)+no.getX(b),y=no.getY(a)+no.getY(b),z=no.getZ(a)+no.getZ(b),l=Math.hypot(x,y,z)||1;no.setXYZ(a,x/l,y/l,z/l);no.setXYZ(b,x/l,y/l,z/l)}no.needsUpdate=true}
const c2=document.createElement('canvas');c2.width=1080;c2.height=1920;const g2=c2.getContext('2d');g2.imageSmoothingQuality='high';
window.put=async(f,q,dir)=>{const N=300,a=f/N*Math.PI*2;U.hot.value=1;U.kc.value=1;U.ph.value=.55*Math.sin(a);U.off.value=f/N;build('C',28/240*Math.PI*2-AMP*(1-Math.cos(a))+.10*Math.sin(2*a));R.setClearColor(0,0);R.render(S,cam);
 g2.setTransform(1,0,0,1,0,0);g2.fillStyle='#000';g2.fillRect(0,0,1080,1920);g2.translate(505-11*(1-Math.cos(a)),960);g2.rotate((10-1.3*(1-Math.cos(a))+.5*Math.sin(a))*Math.PI/180);const k=1.75*1080/W;g2.scale(k,k);g2.drawImage(cv,-W/2,-H/2);
 const b=await new Promise(r=>c2.toBlob(r,'image/webp',.97));await fetch(`/put/${dir}/${String(f).padStart(5,'0')}.webp`,{method:'POST',body:b})};const AMP=.30;window.ready=1;

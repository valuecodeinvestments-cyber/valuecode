import * as THREE from 'three';
const frag=`varying vec3 n,p;varying vec3 w;varying vec2 q;uniform float hot,ph,off,kc,wob,dimm,al0,fq;
#include <clipping_planes_pars_fragment>

float b(float x,float c,float w){x=(x-c)/w;return exp(-x*x);}
vec3 pal(float u){u=fract(u);vec3 a=vec3(.10,.27,1.),v=vec3(.46,.20,1.),r=vec3(1.,.30,.38),o=vec3(1.,.47,.10),c=vec3(.28,.55,1.);
 if(hot>.5){a=vec3(1.,.20,.16);v=vec3(1.,.12,.36);r=vec3(1.,.34,.12);o=vec3(1.,.52,.12);c=vec3(.52,.24,1.);}
 float k=u*5.;vec3 s=mix(a,v,smoothstep(0.,1.,k));s=mix(s,r,smoothstep(1.,2.,k));s=mix(s,o,smoothstep(2.,3.,k));s=mix(s,c,smoothstep(3.,4.,k));return mix(s,a,smoothstep(4.,5.,k));}
void main(){
#include <clipping_planes_fragment>
vec3 N=normalize(normalize(n)+wob*vec3(sin(fq*(w.y*1.5+w.z*1.1)+ph),sin(fq*(w.x*1.3-w.y*1.0)+ph*1.3),0.)+wob*.5*vec3(sin(fq*(w.y*3.1-w.x*2.3)),sin(fq*(w.z*2.7+w.x*2.1)),0.)),V=normalize(-p);if(dot(N,V)<0.)N=-N;float nv=clamp(dot(N,V),0.,1.);vec3 r=reflect(-V,N);float a=atan(r.x,r.z+.25),h=r.y;
 float f=pow(1.-nv,2.6),rim=pow(1.-nv,5.);
 // cajas de luz del estudio: amplias (color) y finas (blanco)
 float w1=b(h,.52+.12*sin(a*2.+ph),.24),w2=b(h,-.50+.10*sin(a*1.5-ph),.20),w3=b(a,1.15,.42)*b(h,.0,.7),w4=b(a,-1.35,.40)*b(h,.05,.8);
 float s1=b(h,.80,.045),s2=b(a,1.75,.10)*b(h,.1,.8),s3=b(h,-.80,.05),s4=b(a,-.72,.07)*b(h,.35,.45);
 float u=w.x*.055+w.y*.085+w.z*.04+off;
 vec3 c=pal(u)*w1*1.25+pal(u+.40)*w2*1.45+pal(u+.16)*w3*1.2+pal(u+.60)*w4*1.0;
 c+=vec3(.80,.88,1.)*(s1*.85+s2*.75+s3*.45+s4*.70);
 c*=.30+1.15*f+.25*(1.-nv);
 vec3 tf=.5+.5*cos(6.283*(vec3(.0,.33,.60)+nv*1.35+w.y*.1));   // película iridiscente
 c+=mix(vec3(.62,.76,1.),tf*1.25,.45)*rim*1.05+pal(u+.1)*f*.28;
 c+=pal(u+.3)*.030;
 float lu=dot(c,vec3(.3,.5,.2));c=max(vec3(0.),mix(vec3(lu),c,1.38));c=1.-exp(-c*2.35);c=pow(c,vec3(.84));float l=max(c.r,max(c.g,c.b));float al=al0;c+=pal(u+.05)*.16;c*=dimm;
 #ifdef BACK
 c*=.45;al*=.35;
 #endif
 gl_FragColor=vec4(c*al,al);}`;
const vert=`varying vec3 n,p,w;varying vec2 q;
#include <clipping_planes_pars_vertex>
void main(){q=uv;vec4 P=vec4(position,1.);vec3 M=normal;
#ifdef USE_INSTANCING
P=instanceMatrix*P;M=mat3(instanceMatrix)*M;
#endif
n=normalMatrix*M;w=(modelMatrix*P).xyz;vec4 mvPosition=modelViewMatrix*P;p=mvPosition.xyz;gl_Position=projectionMatrix*mvPosition;
#include <clipping_planes_vertex>
}`;
export const ALL=[];
export function cristal(o={}){const u={};for(const[k,v]of Object.entries({hot:0,ph:0,off:.1,kc:0,wob:.22,dimm:1,al0:1,fq:1}))u[k]={value:o[k]??v};const m=new THREE.ShaderMaterial({uniforms:u,vertexShader:vert,fragmentShader:frag,side:o.side??0,transparent:(o.al0??1)<1,clipping:!!o.clippingPlanes,clippingPlanes:o.clippingPlanes||null,premultipliedAlpha:true});ALL.push(m);return m}

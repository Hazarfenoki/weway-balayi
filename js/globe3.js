// Weway Balayı — 3B dünya (three.js). Ana sayfadaki #globe tuvalinde çalışır.
// Klasik betikteki DEST, byId, localTime ve #home/#heroCenter/#heroBottom öğelerini kullanır.
import * as THREE from './three.module.min.js';

const $ = s => document.querySelector(s);
const home = $('#home'), canvas = $('#globe');
const LIST = DEST.filter(d => typeof d.lat === 'number');
const IST = {lat:41.01, lon:28.98};
const mobile = (matchMedia('(pointer:coarse)').matches && Math.min(screen.width, screen.height) < 900);
const Q = mobile ? '2k' : '4k';
const D2R = Math.PI/180;
const ll2v = (lat,lon,r=1)=>{const p=(90-lat)*D2R,t=(lon+180)*D2R;return new THREE.Vector3(-r*Math.sin(p)*Math.cos(t), r*Math.cos(p), r*Math.sin(p)*Math.sin(t));};

// ---------- DOM ekleri ----------
const css = document.createElement('style');
css.textContent = `
#home #stars{display:none}
#globe{touch-action:none;cursor:grab}
#globe.drag{cursor:grabbing}
.g3card{position:absolute;z-index:8;width:230px;border-radius:16px;overflow:hidden;background:rgba(250,246,239,.97);color:#1B2433;box-shadow:0 18px 50px rgba(0,0,0,.45);opacity:0;transform:translate(-50%,calc(-100% - 22px)) scale(.96);transform-origin:50% 100%;transition:opacity .25s,transform .25s;pointer-events:none;text-align:left}
.g3card.on{opacity:1;transform:translate(-50%,calc(-100% - 22px)) scale(1);pointer-events:auto;cursor:pointer}
.g3card img{display:block;width:100%;height:132px;object-fit:cover}
.g3card .ct{padding:11px 14px 13px}
.g3card h3{font-family:var(--serif);font-weight:500;font-size:20px;margin:0 0 2px;color:#1B2433}
.g3card .sub{font-size:12px;color:#6B7280;letter-spacing:.3px}
.g3card .cta{margin-top:8px;font-size:12px;font-weight:600;letter-spacing:1px;text-transform:uppercase;color:#9A7A45}
.g3card::after{content:'';position:absolute;left:50%;bottom:-7px;width:14px;height:14px;background:rgba(250,246,239,.97);transform:translateX(-50%) rotate(45deg)}
.g3lbl{position:absolute;z-index:7;transform:translate(-50%,-160%);font-family:var(--serif);font-style:italic;font-size:15px;color:var(--gold2);text-shadow:0 1px 8px rgba(0,0,0,.8);pointer-events:none;white-space:nowrap;transition:opacity .3s}
.g3lbl.ist{color:#E8EEF6;font-size:13px;font-family:var(--sans);font-style:normal}
.fade.mist{background:radial-gradient(42% 36% at 30% 38%,rgba(255,255,255,.95),rgba(255,255,255,0) 70%),radial-gradient(48% 40% at 72% 60%,rgba(246,249,253,.95),rgba(246,249,253,0) 72%),radial-gradient(80% 70% at 50% 50%,rgba(250,252,255,.97),rgba(226,236,247,.94) 60%,rgba(206,222,240,.92));transition:opacity 1.1s ease}
@keyframes g3intro{from{opacity:0;transform:translate(-50%,14px)}to{opacity:1;transform:translate(-50%,0)}}
.g3credit{position:absolute;right:12px;bottom:8px;z-index:4;font-size:10px;color:rgba(200,210,225,.45);letter-spacing:.3px;pointer-events:none}
@media (max-width:640px){.g3card{width:200px}.g3card img{height:112px}.g3credit{display:none}}
`;
document.head.appendChild(css);
const lblWrap = document.createElement('div'); home.appendChild(lblWrap);
const card = document.createElement('div'); card.className='g3card'; card.innerHTML='<img alt=""><div class="ct"><h3></h3><div class="sub"></div><div class="cta">Keşfet →</div></div>'; home.appendChild(card);
const credit = document.createElement('div'); credit.className='g3credit'; credit.textContent='Dünya görüntüsü: NASA Blue Marble & Black Marble'; home.appendChild(credit);

// ---------- sahne ----------
const renderer = new THREE.WebGLRenderer({canvas, antialias:true, alpha:true, powerPreference:'high-performance'});
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.outputColorSpace = THREE.SRGBColorSpace;
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(32,1,0.1,100);
let camDist=5.8, camTarget=camDist, camBase=camDist;
const globe = new THREE.Group(); globe.rotation.order='XYZ'; scene.add(globe);
const SUN = new THREE.Vector3(-0.55,0.3,0.8).normalize();
const loader = new THREE.TextureLoader();
const tex=(u,srgb=true)=>new Promise((res,rej)=>loader.load(u,t=>{t.anisotropy=renderer.capabilities.getMaxAnisotropy();if(srgb)t.colorSpace=THREE.SRGBColorSpace;res(t)},undefined,rej));

const [dayT,nightT,cloudT,waterT] = await Promise.all([tex('tex/day-4k2.jpg'),tex('tex/night-4k2.jpg'),tex('tex/clouds.jpg',false),tex('tex/water.jpg',false)]);

const earth = new THREE.Mesh(new THREE.SphereGeometry(1,mobile?96:160,mobile?64:120), new THREE.ShaderMaterial({
  uniforms:{dayMap:{value:dayT},nightMap:{value:nightT},waterMap:{value:waterT},sunDir:{value:SUN}},
  vertexShader:`varying vec2 vUv;varying vec3 vN;varying vec3 vP;
    void main(){vUv=uv;vN=normalize(mat3(modelMatrix)*normal);vec4 wp=modelMatrix*vec4(position,1.);vP=wp.xyz;gl_Position=projectionMatrix*viewMatrix*wp;}`,
  fragmentShader:`uniform sampler2D dayMap,nightMap,waterMap;uniform vec3 sunDir;varying vec2 vUv;varying vec3 vN;varying vec3 vP;
    void main(){
      vec3 n=normalize(vN);vec3 v=normalize(cameraPosition-vP);
      float d=dot(n,sunDir);
      float dayK=smoothstep(-0.32,0.28,d);
      vec3 day=texture2D(dayMap,vUv,-0.6).rgb;
      float water=texture2D(waterMap,vUv).r;
      vec3 sea=mix(day,day*vec3(0.75,1.05,1.12)+vec3(0.0,0.03,0.05),water);
      vec3 lit=sea*(0.28+1.05*max(d,0.0));
      vec3 night=texture2D(nightMap,vUv,-0.4).rgb;
      night=pow(night,vec3(1.3))*vec3(1.0,0.82,0.55)*1.8;
      lit=mix(vec3(dot(lit,vec3(0.299,0.587,0.114))),lit,1.12);lit=pow(lit,vec3(1.04));
      vec3 col=mix(night,lit,dayK);
      float term=exp(-pow((d+0.02)/0.06,2.0));
      col+=vec3(1.0,0.62,0.32)*term*0.05;
      vec3 r=reflect(-sunDir,n);float sp=pow(max(dot(r,v),0.0),90.0)*water*dayK;
      col+=vec3(1.0,0.93,0.8)*sp*0.18;
      float fr=pow(1.0-max(dot(n,v),0.0),3.6);
      col=mix(col,vec3(0.40,0.66,1.0)*(0.2+0.9*dayK),fr*0.38);
      gl_FragColor=vec4(col,1.0);
      #include <colorspace_fragment>
    }`
}));
globe.add(earth);
// Hızlı açılış: önce 2k dokular; masaüstünde ilk karelerden sonra 4k dokulara sessizce geçilir

const clouds = new THREE.Mesh(new THREE.SphereGeometry(1.011,mobile?96:140,mobile?64:100), new THREE.ShaderMaterial({
  uniforms:{map:{value:cloudT},sunDir:{value:SUN},op:{value:0.62}}, transparent:true, depthWrite:false,
  vertexShader:`varying vec2 vUv;varying vec3 vN;void main(){vUv=uv;vN=normalize(mat3(modelMatrix)*normal);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
  fragmentShader:`uniform sampler2D map;uniform vec3 sunDir;uniform float op;varying vec2 vUv;varying vec3 vN;
    void main(){float a=texture2D(map,vUv).r;float d=dot(normalize(vN),sunDir);float l=0.06+0.94*smoothstep(-0.12,0.35,d);
      a=smoothstep(0.08,0.85,a);vec3 c=vec3(1.0)*l;gl_FragColor=vec4(c,a*op*(0.15+0.85*l));}`
}));
globe.add(clouds);
scene.add(new THREE.Mesh(new THREE.SphereGeometry(1.075,128,96), new THREE.ShaderMaterial({
  uniforms:{sunDir:{value:SUN}}, side:THREE.BackSide, transparent:true, depthWrite:false, blending:THREE.AdditiveBlending,
  vertexShader:`varying vec3 vNv;varying vec3 vNw;void main(){vNv=normalize(normalMatrix*normal);vNw=normalize(mat3(modelMatrix)*normal);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
  fragmentShader:`uniform vec3 sunDir;varying vec3 vNv;varying vec3 vNw;void main(){float i=pow(max(0.70-dot(vNv,vec3(0.,0.,1.)),0.0),4.2)*1.05;
    float s=0.55+0.45*smoothstep(-0.6,0.6,dot(vNw,sunDir));vec3 c=mix(vec3(0.22,0.45,1.0),vec3(0.5,0.75,1.0),s);gl_FragColor=vec4(c,1.0)*i*1.25*s;}`
})));
{const n=mobile?1200:2600,g=new THREE.BufferGeometry(),p=new Float32Array(n*3),s=new Float32Array(n);
 for(let i=0;i<n;i++){const v=new THREE.Vector3().randomDirection().multiplyScalar(30+Math.random()*30);p.set([v.x,v.y,v.z],i*3);s[i]=Math.random();}
 g.setAttribute('position',new THREE.BufferAttribute(p,3));g.setAttribute('s',new THREE.BufferAttribute(s,1));
 scene.add(new THREE.Points(g,new THREE.ShaderMaterial({transparent:true,depthWrite:false,
  vertexShader:`attribute float s;varying float vS;void main(){vS=s;vec4 mv=modelViewMatrix*vec4(position,1.);gl_PointSize=(0.6+s*1.8)*${renderer.getPixelRatio().toFixed(2)};gl_Position=projectionMatrix*mv;}`,
  fragmentShader:`varying float vS;void main(){float d=length(gl_PointCoord-.5);if(d>.5)discard;gl_FragColor=vec4(vec3(0.85,0.9,1.0),(0.25+0.6*vS)*(1.-d*2.));}`})));}

// ---------- işaretler ----------
function glowTex(){const c=document.createElement('canvas');c.width=c.height=128;const x=c.getContext('2d');const g=x.createRadialGradient(64,64,0,64,64,64);
  g.addColorStop(0,'rgba(255,244,220,1)');g.addColorStop(.18,'rgba(240,206,140,.95)');g.addColorStop(.42,'rgba(201,164,106,.35)');g.addColorStop(1,'rgba(201,164,106,0)');x.fillStyle=g;x.fillRect(0,0,128,128);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;return t;}
const GT = glowTex();
const markers = LIST.map(d=>{
  const pos=ll2v(d.lat,d.lon,1.012);
  const sp=new THREE.Sprite(new THREE.SpriteMaterial({map:GT,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending}));
  sp.position.copy(pos);sp.scale.setScalar(0.06);globe.add(sp);
  const ring=new THREE.Mesh(new THREE.RingGeometry(0.018,0.022,48),new THREE.MeshBasicMaterial({color:0xE4C894,transparent:true,depthWrite:false,side:THREE.DoubleSide}));
  ring.position.copy(ll2v(d.lat,d.lon,1.004));ring.lookAt(ll2v(d.lat,d.lon,2));globe.add(ring);
  return {d,sp,ring,pos,phase:Math.random()*6};
});
const istPos = ll2v(IST.lat,IST.lon,1.01);
const ist = new THREE.Sprite(new THREE.SpriteMaterial({color:0xEAF2FF,map:GT,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending}));
ist.position.copy(istPos); ist.scale.setScalar(0.045); globe.add(ist);

// ---------- İstanbul'dan rotalar ----------
function arcCurve(a,b){const A=ll2v(a.lat,a.lon),B=ll2v(b.lat,b.lon);const ang=A.angleTo(B);const h=0.025+0.14*ang/Math.PI;const s=Math.sin(ang);
  const pts=[];for(let i=0;i<=96;i++){const t=i/96;const w1=Math.sin((1-t)*ang)/s,w2=Math.sin(t*ang)/s;
    const v=new THREE.Vector3(A.x*w1+B.x*w2,A.y*w1+B.y*w2,A.z*w1+B.z*w2).normalize();pts.push(v.multiplyScalar(1.004+h*Math.sin(Math.PI*t)));}
  return new THREE.CatmullRomCurve3(pts);}
const arcs = markers.map(m=>{
  const curve=arcCurve(IST,m.d);const geo=new THREE.TubeGeometry(curve,140,mobile?0.0028:0.0022,6,false);
  const uv=geo.attributes.uv;const tt=new Float32Array(uv.count);for(let i=0;i<uv.count;i++)tt[i]=uv.getX(i);geo.setAttribute('tt',new THREE.BufferAttribute(tt,1));
  const mat=new THREE.ShaderMaterial({uniforms:{time:{value:0},hi:{value:0},off:{value:Math.random()}},transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,
    vertexShader:`attribute float tt;varying float vT;void main(){vT=tt;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
    fragmentShader:`uniform float time,hi,off;varying float vT;void main(){float x=fract(vT*1.6-time*0.22+off);float p=smoothstep(0.0,0.06,x)*smoothstep(0.32,0.06,x);
      float edge=smoothstep(0.0,0.05,vT)*smoothstep(1.0,0.93,vT);float a=(0.10+0.55*hi+(0.55+0.45*hi)*p)*edge;vec3 c=mix(vec3(0.79,0.64,0.42),vec3(1.0,0.86,0.6),p);gl_FragColor=vec4(c,a);}`});
  globe.add(new THREE.Mesh(geo,mat));m.arc={mat,curve};return m.arc;});
const comet = new THREE.Sprite(new THREE.SpriteMaterial({map:GT,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,opacity:0.55}));
comet.scale.setScalar(0.07); comet.visible=false; globe.add(comet);
function planeTex(){const c=document.createElement('canvas');c.width=c.height=256;const x=c.getContext('2d');x.translate(128,128);
  const P=new Path2D('M0,-112 C9,-112 13,-98 13,-84 L13,-30 L104,22 L104,40 L13,14 L13,62 L40,82 L40,96 L0,86 L-40,96 L-40,82 L-13,62 L-13,14 L-104,40 L-104,22 L-13,-30 L-13,-84 C-13,-98 -9,-112 0,-112 Z');
  x.shadowColor='rgba(0,0,0,.55)';x.shadowBlur=14;x.shadowOffsetY=6;x.fillStyle='#FFFFFF';x.fill(P);x.shadowColor='transparent';
  x.strokeStyle='#C9A46A';x.lineWidth=5;x.stroke(P);x.fillStyle='#C9A46A';x.fillRect(-3,-70,6,120);
  const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t;}
const plane = new THREE.Mesh(new THREE.PlaneGeometry(0.11,0.11), new THREE.MeshBasicMaterial({map:planeTex(),transparent:true,depthWrite:false,side:THREE.DoubleSide}));
plane.visible=false; globe.add(plane);
const _f=new THREE.Vector3(),_u=new THREE.Vector3(),_r=new THREE.Vector3(),_m=new THREE.Matrix4();
function placePlane(curve,k){const p=curve.getPointAt(k);const q=curve.getPointAt(Math.min(1,k+0.01));const q0=curve.getPointAt(Math.max(0,k-0.01));
  _u.copy(p).normalize();_f.copy(q).sub(q0);_f.sub(_u.clone().multiplyScalar(_f.dot(_u))).normalize();_r.crossVectors(_f,_u).normalize();
  _m.makeBasis(_r,_f,_u);plane.quaternion.setFromRotationMatrix(_m);plane.position.copy(p).add(_u.clone().multiplyScalar(0.012));
  comet.position.copy(p).sub(_f.clone().multiplyScalar(0.03));const s=Math.sin(Math.PI*Math.min(1,k*1.0));plane.scale.setScalar(0.8+0.5*s);}

// ---------- etiketler ----------
const istLbl=document.createElement('div');istLbl.className='g3lbl ist';lblWrap.appendChild(istLbl);
markers.forEach(m=>{const e=document.createElement('div');e.className='g3lbl';e.textContent=m.d.ad;e.style.opacity=0;lblWrap.appendChild(e);m.lbl=e;});
const istTime=()=>{const t=new Date(Date.now()+3*36e5);return `İstanbul ${String(t.getUTCHours()).padStart(2,'0')}:${String(t.getUTCMinutes()).padStart(2,'0')}`;};

// ---------- durum ----------
let introSpin=0, introWait=false;
let HL=new Set();
let rx=-0.25, ry=-1.9, vx=0, vy=0, auto=true, lastUser=0, anim=null, hoverM=null, focusM=null, flying=false, focusSrc=null, overCard=false;
const pointer={x:-999,y:-999};
function targetFor(lat,lon){const v=ll2v(lat,lon);const ry=Math.atan2(-v.x,v.z);const zp=-v.x*Math.sin(ry)+v.z*Math.cos(ry);return {rx:Math.atan2(v.y,zp),ry};}
function rotateTo(lat,lon,dur=1400,cb){const t=targetFor(lat,lon);let dy=t.ry-ry;dy=Math.atan2(Math.sin(dy),Math.cos(dy));
  const r0={rx,ry},r1={rx:t.rx-0.12,ry:ry+dy};anim={t0:performance.now(),dur,f:k=>{rx=r0.rx+(r1.rx-r0.rx)*k;ry=r0.ry+(r1.ry-r0.ry)*k;},cb};auto=false;}
const ease=k=>k<.5?4*k*k*k:1-Math.pow(-2*k+2,3)/2;

// ---------- etkileşim ----------
let drag=null;
canvas.addEventListener('pointerdown',e=>{if(flying)return;if(e.pointerType==='mouse'){pointer.x=e.clientX;pointer.y=e.clientY;}
  drag={x:e.clientX,y:e.clientY,moved:0,touch:e.pointerType!=='mouse'};canvas.setPointerCapture(e.pointerId);canvas.classList.add('drag');auto=false;anim=null;});
canvas.addEventListener('pointermove',e=>{if(e.pointerType==='mouse'){pointer.x=e.clientX;pointer.y=e.clientY;}if(!drag)return;
  const dx=e.clientX-drag.x,dy=e.clientY-drag.y;drag.x=e.clientX;drag.y=e.clientY;drag.moved+=Math.abs(dx)+Math.abs(dy);
  const k=0.0045*camDist/camBase;vy=dx*k;vx=dy*k;ry+=vy;rx=Math.max(-1.1,Math.min(1.1,rx+vx));lastUser=performance.now();});
function pickAt(x,y,r){let best=null,bd=r;for(const m of markers){if(!m.s||m.s.f<=0.18)continue;const d=Math.hypot(m.s.x-x,m.s.y-y);if(d<bd){bd=d;best=m;}}return best;}
const endDrag=e=>{if(!drag)return;const click=drag.moved<6,touch=drag.touch;const m=click?pickAt(e.clientX,e.clientY,touch?34:22):null;drag=null;canvas.classList.remove('drag');lastUser=performance.now();
  if(touch){pointer.x=-999;pointer.y=-999;hoverM=null;
    if(m){ if(focusM===m) go(m.d.id); else {setFocus(m,'pick');showCard(m);auto=false;} } else if(click){setFocus(null);showCard(null);} return;}
  if(m) go(m.d.id); else if(click && focusSrc==='pick'){setFocus(null);showCard(null);} };
canvas.addEventListener('pointerup',endDrag);canvas.addEventListener('pointercancel',endDrag);
canvas.addEventListener('pointerleave',()=>{pointer.x=-999;});
canvas.addEventListener('wheel',e=>{if(flying)return;e.preventDefault();camTarget=Math.max(camBase*0.55,Math.min(camBase*1.25,camTarget*(1+e.deltaY*0.0012)));},{passive:false});
const touches=new Map();let pinch0=null;
canvas.addEventListener('pointerdown',e=>{touches.set(e.pointerId,e);if(touches.size===2){const [a,b]=[...touches.values()];pinch0={d:Math.hypot(a.clientX-b.clientX,a.clientY-b.clientY),c:camTarget};drag=null;}});
canvas.addEventListener('pointermove',e=>{if(!touches.has(e.pointerId))return;touches.set(e.pointerId,e);if(pinch0&&touches.size===2){const [a,b]=[...touches.values()];const d=Math.hypot(a.clientX-b.clientX,a.clientY-b.clientY);camTarget=Math.max(camBase*0.55,Math.min(camBase*1.25,pinch0.c*pinch0.d/d));}});
['pointerup','pointercancel'].forEach(t=>canvas.addEventListener(t,e=>{touches.delete(e.pointerId);if(touches.size<2)pinch0=null;}));

// ---------- kart ----------
let cardAt=0;
let cardM=null;
function showCard(m){cardM=m;if(!m){card.classList.remove('on');return;}
  card.querySelector('img').src=`thumb/${m.d.id}.jpg`;card.querySelector('h3').textContent=m.d.ad;
  const lt=(typeof localTime==='function')?localTime(m.d.id):null;
  card.querySelector('.sub').textContent=m.d.en+(lt?` · ${lt.hm} (TR ${lt.fark>0?'+':''}${lt.fark} sa)`:'');
  if(m.s){card.style.left=m.s.x+'px';card.style.top=m.s.y+'px';}
  if(!card.classList.contains('on'))cardAt=performance.now();card.classList.add('on');
  card.onclick=()=>{if(performance.now()-cardAt>450)go(m.d.id);};}
card.addEventListener('pointerenter',()=>{overCard=true;});
card.addEventListener('pointerleave',e=>{overCard=false;if(e.relatedTarget!==canvas){pointer.x=-999;pointer.y=-999;}});
function setFocus(m,src){focusM=m;focusSrc=m?(src||'pick'):null;arcs.forEach(a=>a.mat.uniforms.hi.value=0);if(m)m.arc.mat.uniforms.hi.value=1;}
const tmp=new THREE.Vector3();
function screenOf(local){tmp.copy(local).applyMatrix4(globe.matrixWorld);const f=tmp.clone().normalize().dot(camera.position.clone().normalize());tmp.project(camera);
  const r=canvas.getBoundingClientRect();return {x:(tmp.x*.5+.5)*r.width,y:(-tmp.y*.5+.5)*r.height,f};}

// ---------- uçuş ----------
function go(id){ if(typeof flyTo==='function') flyTo(id); else fly(id); }
function fly(id){
  const m=markers.find(x=>x.d.id===id);if(!m||flying)return;flying=true;auto=false;showCard(null);setFocus(m);
  document.activeElement && document.activeElement.blur && document.activeElement.blur();
  $('#sugg')&&$('#sugg').classList.remove('on');
  $('#heroCenter').style.opacity=0;$('#heroBottom').style.opacity=0;$('#heroBottom').style.pointerEvents='none';
  const fl=$('#flyLabel');fl.textContent='İstanbul → '+m.d.ad;fl.style.opacity=1;
  rotateTo(IST.lat,IST.lon,mobile?750:1000,()=>{
    const curve=m.arc.curve;const dur=Math.min(2300+m.pos.angleTo(istPos)*1000,4000)*(mobile?0.7:1);comet.visible=true;plane.visible=true;camTarget=camBase*1.05;
    anim={t0:performance.now(),dur,f:k=>{placePlane(curve,k);const p=curve.getPointAt(k);const n=p.clone().normalize();
        const lat=Math.asin(n.y)/D2R;const lon=Math.atan2(n.z,-n.x)/D2R-180;const t=targetFor(lat,lon);
        let dy=t.ry-ry;dy=Math.atan2(Math.sin(dy),Math.cos(dy));ry+=dy*0.12;rx+=((t.rx-0.12)-rx)*0.12;},
      cb:()=>{comet.visible=false;plane.visible=false;rotateTo(m.d.lat,m.d.lon,700);camTarget=camBase*0.42;
        setTimeout(()=>{const f=$('#fade');f.classList.add('mist');requestAnimationFrame(()=>f.classList.add('on'));},mobile?450:600);
        setTimeout(()=>{location.hash=m.d.id;},mobile?1350:1700);}};
  });
}
function reset(){flying=false;anim=null;comet.visible=false;plane.visible=false;camTarget=camBase;setFocus(null);showCard(null);hoverM=null;auto=true;lastUser=0;}
function preview(id){const m=markers.find(x=>x.d.id===id);if(!m||flying)return;setFocus(m,'pick');showCard(null);rotateTo(m.d.lat,m.d.lon,1100,()=>{if(focusM===m&&!flying)showCard(m);});lastUser=performance.now();}
function pick(id){const m=markers.find(x=>x.d.id===id);if(!m||flying)return;if(focusM===m&&focusSrc==='pick'&&cardM===m&&card.classList.contains('on')){fly(id);return;}preview(id);}
function clearPreview(){if(!flying){setFocus(null);showCard(null);lastUser=performance.now();}}
function highlight(ids){HL=new Set(ids||[]);if(flying||!HL.size)return;const sel=markers.filter(m=>HL.has(m.d.id));if(!sel.length)return;
  const v=new THREE.Vector3();sel.forEach(m=>v.add(ll2v(m.d.lat,m.d.lon)));if(v.length()<1e-3)v.copy(ll2v(sel[0].d.lat,sel[0].d.lon));v.normalize();
  const lat=Math.asin(Math.max(-1,Math.min(1,v.y)))/D2R;let best=sel[0],bd=-2;sel.forEach(m=>{const d=ll2v(m.d.lat,m.d.lon).dot(v);if(d>bd){bd=d;best=m;}});
  setFocus(null);showCard(null);rotateTo(Math.max(-35,Math.min(35,lat)),best.d.lon,1300);lastUser=performance.now();}
window.G3={flyTo:fly,reset,preview,clearPreview,pick,highlight};
if(window.mevsimHazir) window.mevsimHazir();

// ---------- yerleşim: başlık ile arama kutusu arasına sığdır ----------
const TH=Math.tan(16*D2R);
function resize(){
  const r=home.getBoundingClientRect();const w=r.width,h=r.height;if(!w||!h)return;
  renderer.setSize(w,h,false);camera.aspect=w/h;
  const hc=$('#heroCenter').getBoundingClientRect(),hb=$('#heroBottom').getBoundingClientRect();
  const top=hc.bottom-r.top+8, bot=hb.top-r.top-8; const avail=Math.max(bot-top,220);
  const diam=Math.min(avail*0.74, w*0.68); // ekranda kürenin çapı (px)
  const d=1/((diam/h)*TH); // yaklaşık uzaklık
  const k=camTarget/camBase; camBase=d; camTarget=d*k; if(!flying&&!introSpin&&!introWait&&Math.abs(k-1)<1e-6){camDist=d;camTarget=d;}
  const cy=(top+bot)/2; camera.setViewOffset(w,h,0,-(cy-h/2),w,h); camera.updateProjectionMatrix();
}
addEventListener('resize',resize); resize(); setTimeout(resize,400);
/* ana sayfa gizliyken ölçü değişirse dönüşte küre gerilmesin */
if(window.ResizeObserver){ new ResizeObserver(()=>resize()).observe(home); }
window.G3.resize=resize;
if(document.fonts&&document.fonts.ready) document.fonts.ready.then(resize);

// ---------- döngü ----------
const clock=new THREE.Clock();let time=0;
function frame(){
  requestAnimationFrame(frame);
  const dt=Math.min(clock.getDelta(),0.05);
  if(!home.classList.contains('on')||document.hidden)return;
  time+=dt;const now=performance.now();
  if(anim){const k=Math.min((now-anim.t0)/anim.dur,1);anim.f(ease(k));if(k>=1){const cb=anim.cb;anim=null;cb&&cb();}}
  else if(!drag&&!flying){
    if(Math.abs(vy)>1e-4||Math.abs(vx)>1e-4){ry+=vy;rx=Math.max(-1.1,Math.min(1.1,rx+vx));vy*=0.93;vx*=0.93;}
    if(!auto&&now-lastUser>3500&&!focusM&&!hoverM)auto=true;
    if(auto&&!hoverM){ry+=dt*0.06;rx+=(-0.25-rx)*dt*0.4;}
  }
  if(introWait){camDist=camBase*5.2;}
  if(introSpin>0){ry+=dt*1.3*introSpin;introSpin=Math.max(0,introSpin-dt*0.4);}
  globe.rotation.x=rx;globe.rotation.y=ry;clouds.rotation.y+=dt*0.006;
  camDist+=(camTarget-camDist)*Math.min(1,dt*(introSpin>0?0.95:2.4));camera.position.set(0,0,camDist);camera.lookAt(0,0,0);
  globe.updateMatrixWorld();
  let best=null,bd=22;
  for(const m of markers){
    const s=screenOf(m.pos);const vis=s.f>0.18;const pulse=0.5+0.5*Math.sin(time*2.2+m.phase);const hl=HL.has(m.d.id);const on=(m===hoverM||m===focusM);
    m.sp.scale.setScalar((on?0.1:hl?0.085:0.055)+pulse*(hl?0.02:0.012));m.sp.material.opacity=vis?(HL.size&&!hl&&!on?0.35:1):0;
    const ph=(time*0.6+m.phase*0.1)%1;m.ring.scale.setScalar(1+ph*2.2);m.ring.material.opacity=vis?0.55*(1-ph):0;
    m.s=s;if(vis&&!flying){const dd=Math.hypot(s.x-pointer.x,s.y-pointer.y);if(dd<bd){bd=dd;best=m;}}
    m.lbl.style.left=s.x+'px';m.lbl.style.top=s.y+'px';m.lbl.style.opacity=(vis&&!flying&&(on||(hl&&!mobile)||camDist<camBase*0.8))?1:0;
  }
  const si=screenOf(istPos);istLbl.style.left=si.x+'px';istLbl.style.top=si.y+'px';istLbl.style.opacity=(si.f>0.2&&!flying)?0.85:0;
  if((time*10|0)%10===0)istLbl.textContent=istTime();
  if(best!==hoverM&&!overCard){hoverM=best;canvas.style.cursor=best?'pointer':'';
    if(best){setFocus(best,'hover');showCard(best);auto=false;lastUser=now;}
    else if(focusSrc==='hover'){setFocus(null);showCard(null);}}
  const cm=(overCard&&cardM)||hoverM||(!flying&&focusM);
  if(cm&&cm.s&&cm.s.f>0.18){card.style.left=cm.s.x+'px';card.style.top=cm.s.y+'px';if((!card.classList.contains('on')||cardM!==cm)&&!flying)showCard(cm);}else if(!hoverM)card.classList.remove('on');
  arcs.forEach(a=>a.mat.uniforms.time.value=time);
  renderer.render(scene,camera);
}
istLbl.textContent=istTime();
// İlk ziyarette bir defalık giriş: dünya uzaktan yaklaşır, başlık ve arama ardından belirir
(function(){
  const hc=$('#heroCenter'), hb=$('#heroBottom');
  if(location.hash.slice(1) || !home.classList.contains('on')){ hc.style.opacity=''; hb.style.opacity=''; return; }
  // Sayfa tamamen görünür olana kadar dünyayı uzakta ve gizli tut, sonra yaklaşmayı başlat
  introWait=true; camDist=camBase*5.2; canvas.style.opacity=0; canvas.style.transition='opacity .9s ease';
  let started=false;
  const start=()=>{ if(started) return; if(document.visibilityState!=='visible'||innerWidth<200||innerHeight<200){ setTimeout(start,250); return; }
    started=true; introWait=false; resize(); camDist=camBase*5.2; ry-=2.2; introSpin=1; canvas.style.opacity=1;
    setTimeout(()=>{hc.style.opacity='';}, mobile?1500:2200); setTimeout(()=>{hb.style.opacity='';}, mobile?1900:2700); };
  const go2=()=>setTimeout(start,450);
  if(document.readyState==='complete') go2(); else addEventListener('load',go2,{once:true});
})();
requestAnimationFrame(frame);

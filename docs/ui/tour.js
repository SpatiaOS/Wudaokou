/* Independent locations are rendered by Blender. Controls alter only the
   direction of view. A location can also be opened from #a03, #c09 etc. */
(function(){
'use strict';
const $=id=>document.getElementById(id),win=window,doc=document;
const el=(tag,text='')=>{const e=doc.createElement(tag);e.textContent=text;return e;};
const places=PLACES.views;
const names={a:'车站与高架',b:'成府路街区',c:'校园与园区'};
const colors={a:'#ffda70',b:'#93dfdb',c:'#ffb195'};
const zone=point=>names[point.name[0]];
const phase=f=>f<680?'日间':f<890?'午后':f<1092?'夕照':f<1224?'暮色':'蓝调时刻';
const rad=Math.PI/180;
const clamp=(a,l,r)=>Math.max(l,Math.min(r,a));
const wrap=a=>((a%360)+360)%360;
const diff=(a,b)=>wrap(a-b+180)-180;
const pad=(n,w=2)=>String(n).padStart(w,'0');
const world=$('world'),canvas=$('view'),jump=$('jump'),dial=$('dial'),fallback=$('fallback');
const dialogs=Array.from(doc.querySelectorAll('dialog'));
const byName=v=>places.find(x=>x.name===v.toLowerCase());
const hashPoint=()=>byName(location.hash.slice(1).split('/')[0]);
const coarse=matchMedia('(pointer:coarse)').matches;
const reduced=matchMedia('(prefers-reduced-motion:reduce)').matches;
let render=Projection(canvas);
let point=hashPoint()||places[0],pan=0,tilt=0,fov=78;
let yaw=0,pitch=0,angle=78,automatic=false,showPins=false;
let run=0,last=0,loaded=false,version=0,loadTimer=null;
let idleTimer,tipTimer,noticeTimer,once=true,press=new Map(),drag,dragging=false;
let plan;
const axis=['北','东北','东','东南','南','西南','西','西北'];
const isModal=()=>dialogs.some(d=>d.open);
const focusView=()=>{if(!isModal())canvas.focus({preventScroll:true});};
function aperture(){
  const width=world.clientWidth,h=world.clientHeight;
  const ar=width/h,tan=Math.tan(angle*rad*.5);
  const tx=tan*Math.min(1,ar),ty=tan/Math.max(1,ar);
  return {point,width,height:h,tx,ty,yaw:yaw*rad,pitch:pitch*rad};
}
function schedule(){
  if(!run)run=requestAnimationFrame(frame);
}
function frame(now) {
  const dt=Math.max(0,Math.min(now-last,80))||16;last=now;run=0;
  const spin=automatic&&loaded&&!dragging&&!isModal()&&!doc.hidden;
  if(spin)pan=wrap(pan+5.5*dt/1000);
  const blend=dragging||reduced?1:1-Math.exp(-dt/65);
  yaw=wrap(yaw+diff(pan,yaw)*blend);
  pitch+=(tilt-pitch)*blend;angle+=(fov-angle)*blend;
  const moving=dragging||spin||Math.abs(diff(pan,yaw))+Math.abs(tilt-pitch)+Math.abs(angle-fov)>.025;
  if(!moving){yaw=pan;pitch=tilt;angle=fov;}
  const v=aperture();
  if(loaded)render.draw(v,v.width,v.height,moving);
  if(!world.classList.contains('clean')){
    compass(yaw);plan.update();if(showPins)locate(v);
  }
  if(moving&&!dragging)schedule();
}
function compass(deg) {
  const w=dial.clientWidth,h=dial.clientHeight,res=Math.min(devicePixelRatio||1,3);
  if(!w||!h)return;
  if(dial.width!==Math.round(w*res))dial.width=Math.round(w*res);
  if(dial.height!==Math.round(h*res))dial.height=Math.round(h*res);
  const c=dial.getContext('2d');
  c.setTransform(res,0,0,res,0,0);c.clearRect(0,0,w,h);
  const scale=Math.max(w/112,1.6);
  c.textAlign='center';c.textBaseline='top';c.font='500 10px ui-monospace, monospace';
  const cardinal=['N','NE','E','SE','S','SW','W','NW'];
  for(let i=Math.ceil((deg-60)/5)*5;i<deg+60;i+=5){
    const x=w/2+(i-deg)*scale,major=i%45===0,middle=i%15===0;
    const k=major?10:middle?6:3;
    c.fillStyle=major?(i%360===0?'#ffda70':'white'):'#ffffffa0';
    c.fillRect(x-.5,21-k,1,k);if(major)c.fillText(cardinal[wrap(i)/45],x,0);
  }
  const bearing=wrap(Math.round(deg));
  $('bearing').querySelector('em').textContent=pad(bearing,3)+'°';
  $('bearing').querySelector('b').textContent=axis[Math.floor((bearing+22.5)/45)%8];
}
function hint(){
  if(!once)return;
  once=false;
  $('message').querySelector('span').textContent=coarse?'拖动环顾四周，双指缩放':'拖动环顾四周，滚轮调整视角';
  world.classList.add('hint');
  tipTimer=setTimeout(dismiss,3900);
}
function dismiss(){clearTimeout(tipTimer);world.classList.remove('hint');}
function notify(text){
  dismiss();const toast=$('toast');toast.textContent=text;
  clearTimeout(noticeTimer);toast.classList.add('visible');
  noticeTimer=setTimeout(()=>toast.classList.remove('visible'),2350);
}
function active(){
  clearTimeout(idleTimer);
  world.classList.remove('idle');idleTimer=setTimeout(()=>world.classList.add('idle'),2200);
}
function toggleClean(){
  dismiss();active();
  const clean=world.classList.toggle('clean');$('overlay').inert=clean;
  jump.inert=clean;focusView();schedule();
}
function auto(next){
  automatic=next;
  $('orbit').setAttribute('aria-pressed',String(next));schedule();
}
function manual(){auto(false);dismiss();}
function target(){
  const extra=Math.atan(point.shift*36/point.lens)/rad;
  pan=wrap(point.yaw);tilt=clamp(point.pitch+extra,-89.95,89.95);
  fov=clamp(Math.atan(18/point.lens)*2/rad+11,72,93);
}
function reset(){manual();target();schedule();}
function zoom(delta){
  dismiss();fov=clamp(fov+delta,25,112);schedule();
}
function markers(){
  jump.replaceChildren();
  if(!showPins)return;
  const ranks=places.filter(other=>other!==point).map(p=>{
    const x=p.eye[0]-point.eye[0],y=p.eye[1]-point.eye[1],z=p.eye[2]-point.eye[2];
    return {p,x,y,z,d:Math.hypot(x,y)};
  }).sort((a,b)=>a.d-b.d);
  for(const data of ranks.slice(0,16)){
    const {p,d}=data;
    const b=el('button');
    b.info=data;b.id='to-'+p.name;b.hidden=true;
    b.append(el('b',p.name.toUpperCase()),el('span',p.cn),el('small',Math.round(d)+' m'));
    b.onclick=()=>go(p);
    jump.append(b);
  }
}
function locate(v){
  const a=Math.cos(v.yaw),b=Math.sin(v.yaw),c=Math.cos(v.pitch),d=Math.sin(v.pitch);
  const shown=[],short=v.width<650;
  for(const button of jump.children){
    const {x,y,z}=button.info,u=x*a-y*b,g=x*b+y*a,up=c*z-d*g,depth=c*g+d*z;
    const hx=short?77:104,hy=20;
    const px=v.width*.5*(1+u/(depth*v.tx)),py=v.height*.5*(1-up/(depth*v.ty));
    button.hidden=depth<.4||px<hx||px>v.width-hx||py<(short?170:104)||py>v.height-(short?158:208)||
      shown.some(r=>Math.abs(r.x-px)<2*hx&&Math.abs(r.y-py)<2*hy);
    if(button.hidden)continue;
    button.style.left=px+'px';button.style.top=py+'px';shown.push({x:px,y:py});
  }
}
function captions(){
  $('code').textContent=point.name.toUpperCase();$('code').style.background=colors[point.name[0]];
  $('zone').textContent=zone(point);$('phase').textContent=phase(point.f);
  $('title').textContent=point.cn;$('subtitle').textContent=point.en;
  if(point.name==='c16'){$('title').textContent='十字路口俯瞰';$('subtitle').textContent='Crossroads from above';}
  $('count').querySelector('b').textContent=pad(point.id);
  $('fnumber').textContent='F '+pad(point.f,4);
  $('height').textContent='Z +'+point.eye[2].toFixed(2)+' m';
  $('metatitle').textContent=point.name.toUpperCase()+'　'+point.cn+'　·　'+phase(point.f);
  $('metapos').textContent=point.eye.map((a,i)=>'XYZ'[i]+' '+a.toFixed(2)).join('　')+' m';
  $('metaview').textContent='F '+pad(point.f,4)+'　/　'+Number(point.lens.toFixed(2))+' mm　/　'+(point.name==='c16'?'全景定格，原机位长曝':'4K 球面定格');
  canvas.setAttribute('aria-label',point.cn+'全景，拖动环顾四周，滚轮调整视角');
  doc.title=point.cn+' · 五道口取景图册';
  for(const card of cards)card.setAttribute('aria-current',String(card.spot===point));
}
function fail(message){
  clearTimeout(loadTimer);world.classList.add('error');world.classList.remove('ready');loaded=false;
  $('wait').querySelector('b').textContent=message;
}
function go(next,remember=true){
  if(!next)return;
  dismiss();auto(false);
  if(next===point&&loaded){reset();return;}
  dialogs.forEach(d=>{if(d.open)d.close();});
  const launch=++version;
  point=next;loaded=false;delete world.dataset.ready;
  world.classList.remove('ready','error');$('wait').querySelector('b').textContent='正在读取全景';
  fallback.src='views/'+point.name+'.jpg';fallback.alt=point.cn;
  target();yaw=pan;pitch=tilt;angle=fov;markers();captions();schedule();
  if(remember&&hashPoint()!==point){
    try{history.pushState(null,'','#'+point.name);}
    catch(_){location.hash=point.name;}
  }
  clearTimeout(loadTimer);
  loadTimer=setTimeout(()=>{if(launch===version&&!loaded)fail('加载超时，请重试');},30000);
  win.WDKphoto(point.name,'media/'+point.name+'.webp');
}
win.WDKphoto=function(name,url) {
  if(!point||point.name!==name)return;
  const now=version;
  const img=new Image();img.decoding='async';
  img.onload=()=>{
    if(now!==version)return;
    try{
      render.load(img);
      loaded=true;clearTimeout(loadTimer);
      world.classList.remove('error');
      world.dataset.ready=name;world.dataset.backend=render.backend;
      world.dataset.size=img.naturalWidth+'x'+img.naturalHeight;
      const v=aperture();render.draw(v,v.width,v.height,false);
      world.classList.add('ready');hint();schedule();
    }catch(err){
      fail('显存不足，请关闭其他图形应用后重试');console.error(err);
    }
  };
  img.onerror=()=>{if(now===version)fail('全景图像无法解码');};
  img.src=url;
};
canvas.addEventListener('webglcontextlost',ev=>{ev.preventDefault();fail('正在重新连接图形设备');});
canvas.addEventListener('webglcontextrestored',()=>{render=Projection(canvas);go(point,false);});
function step(n){go(places[(point.id-1+n+places.length)%places.length]);}
function gesture(){
  const pts=Array.from(press.values());
  if(!pts.length)return;
  const a=pts[0],b=pts[1]||a;
  const v=aperture();
  drag={x:(a.x+b.x)/2,y:(a.y+b.y)/2,d:Math.hypot(a.x-b.x,a.y-b.y),yaw,pitch,angle,focal:v.width/(2*v.tx)};
}
canvas.onpointerdown=ev=>{
  if(ev.button!==0)return;
  manual();focusView();active();
  press.set(ev.pointerId,{x:ev.clientX,y:ev.clientY});
  canvas.setPointerCapture(ev.pointerId);canvas.classList.add('drag');dragging=true;gesture();
};
canvas.onpointermove=ev=>{
  if(!press.has(ev.pointerId)||!drag)return;
  press.set(ev.pointerId,{x:ev.clientX,y:ev.clientY});
  const pts=Array.from(press.values()),a=pts[0],b=pts[1]||a;
  const x=(a.x+b.x)*.5-drag.x,y=(a.y+b.y)*.5-drag.y;
  pan=wrap(drag.yaw-x/(rad*drag.focal*Math.max(.42,Math.cos(drag.pitch*rad))));
  tilt=clamp(drag.pitch+y/(rad*drag.focal),-89.95,89.95);
  if(pts.length>1&&drag.d>2)fov=clamp(drag.angle*drag.d/Math.max(Math.hypot(a.x-b.x,a.y-b.y),10),25,112);
  schedule();
};
canvas.onpointerup=canvas.onpointercancel=canvas.onlostpointercapture=ev=>{
  if(!press.delete(ev.pointerId))return;
  if(press.size){gesture();return;}
  canvas.classList.remove('drag');dragging=false;drag=null;schedule();
};
canvas.ondblclick=ev=>{
  manual();
  if(angle<=52){reset();return;}
  const rect=canvas.getBoundingClientRect(),v=aperture();
  const x=(2*(ev.clientX-rect.left)/v.width-1)*v.tx,y=(1-2*(ev.clientY-rect.top)/v.height)*v.ty;
  const f=Math.cos(v.pitch)-y*Math.sin(v.pitch);
  pan=wrap(yaw+Math.atan2(x,f)/rad);
  tilt=clamp(Math.atan2(Math.sin(v.pitch)+y*Math.cos(v.pitch),Math.hypot(x,f))/rad,-89.95,89.95);
  fov=43;schedule();
};
canvas.addEventListener('wheel',ev=>{
  ev.preventDefault();zoom(clamp(ev.deltaY*(ev.deltaMode===1?2.7:ev.ctrlKey ? .57 : .079),-16,16));
},{passive:false});
const cards=places.map(spot=>{
  const b=el('button'),picture=new Image();
  b.className='card';b.dataset.area=spot.name[0];b.spot=spot;
  const label=el('div');label.className='label';
  picture.src='views/'+spot.name+'.jpg';picture.loading='lazy';picture.alt='';
  label.append(el('b',spot.name.toUpperCase()),el('span',spot.cn));
  b.append(picture,label);
  b.title=spot.en+'   /   '+phase(spot.f)+'   /   F '+spot.f;
  b.onclick=()=>{$('gallery').close();go(spot);};
  $('gallerybody').append(b);return b;
});
const nothing=el('p','没有找到机位。可以试试「原点」「车站」或「C09」。');
$('gallerybody').append(nothing);
let section='';
const aliases={a:'地铁 车站 13号线 十三号线',b:'成府路',c:'清华 科技园'};
const extra={a07:'列车 南行',a14:'列车 车厢',b02:'书店 pageone',b03:'ucenter 优盛 商场',b04:'ucenter 购物',c04:'ai原点社区',c05:'ai原点社区 胜算之门',c14:'ai原点社区',c09:'东门',c18:'东南门',c16:'蓝调 俯瞰'};
function filter(){
  const normal=s=>s.toLowerCase().replace(/[\s·\-/]/g,'');
  const term=normal($('find').value);
  let count=0;
  for(const card of cards){
    const p=card.spot;
    card.hidden=Boolean(section&&section!==p.name[0]||term&&!normal([p.cn,p.name,p.en,zone(p),phase(p.f),aliases[p.name[0]],extra[p.name]||''].join(' ')).includes(term));
    if(!card.hidden)count++;
  }
  nothing.hidden=!!count;
  doc.querySelector('#gallery h2 small').textContent=String(count);
  $('gallerybody').scrollTop=0;
  for(const btn of $('sections').children)btn.setAttribute('aria-pressed',String(btn.section===section));
}
for(const code of ['','a','b','c']){
  const b=el('button',names[code]||'全部');b.section=code;
  b.onclick=()=>{section=code;filter();};$('sections').append(b);
}
$('find').oninput=filter;
function gallery(){
  dismiss();$('find').value='';section='';filter();
  $('gallery').showModal();
  const selected=cards[point.id-1];selected.scrollIntoView({block:'center',behavior:'instant'});
}
function full(){
  const p=doc.fullscreenElement?doc.exitFullscreen():doc.documentElement.requestFullscreen();
  if(p&&p.catch)p.catch(()=>notify('当前浏览器不支持全屏'));
}
function fullState(){
  const btn=$('full'),flag=!!doc.fullscreenElement;
  btn.querySelector('use').setAttribute('href',flag?'#i-restore':'#i-open');
  btn.title=(flag?'退出全屏':'全屏')+'  F';
  btn.setAttribute('aria-label',flag?'退出全屏':'全屏');
}
dialogs.forEach(d=>{
  d.querySelector('[data-close]').onclick=()=>d.close();
  d.addEventListener('close',()=>{focusView();schedule();});
  d.addEventListener('click',ev=>{
    if(ev.target!==d)return;
    const box=d.getBoundingClientRect();
    if(ev.clientX<box.left||ev.clientX>box.right||ev.clientY<box.top||ev.clientY>box.bottom)d.close();
  });
});
plan=Plan(aperture,go);
Cinema(()=>point,go,dismiss);
$('brand').onclick=()=>go(places[0]);$('catalogue').onclick=$('count').onclick=gallery;
$('help').onclick=()=>{dismiss();$('info').showModal();};
$('clean').onclick=$('show').onclick=toggleClean;
$('prev').onclick=()=>step(-1);$('next').onclick=()=>step(1);
$('bearing').onclick=()=>{manual();pan=0;tilt=0;schedule();};
$('reset').onclick=reset;$('zoomout').onclick=()=>zoom(9);$('zoomin').onclick=()=>zoom(-9);
$('orbit').onclick=()=>{dismiss();auto(!automatic);focusView();};
$('pins').onclick=()=>{
  showPins=!showPins;markers();$('pins').setAttribute('aria-pressed',String(showPins));
  notify(showPins?'标记表示附近机位的方向，可能隔着建筑':'已隐藏附近机位');schedule();
};
if(!doc.fullscreenEnabled)$('full').hidden=true;
else{$('full').onclick=full;doc.addEventListener('fullscreenchange',fullState);}
win.addEventListener('pointermove',active,{passive:true});
win.addEventListener('resize',schedule);
win.addEventListener('visibilitychange',schedule);
win.addEventListener('hashchange',()=>{const p=hashPoint()||places[0];if(p!==point)go(p,false);});
win.addEventListener('keydown',ev=>{
  if(ev.metaKey||ev.altKey||ev.ctrlKey||ev.isComposing)return;
  const key=ev.key.toLowerCase();
  if(isModal()){
    if(ev.target.tagName==='INPUT')return;
    if(key==='m'&&$('plan').open)$('plan').close();
    if(key==='g'&&$('gallery').open)$('gallery').close();
    return;
  }
  if(ev.target.tagName==='BUTTON'&&key===' ')return;
  const vel=(ev.shiftKey?14:4.35)*fov/75;
  if(key.startsWith('arrow')){
    manual();
    pan=wrap(pan+(key==='arrowleft'?-vel:key==='arrowright'?vel:0));
    tilt=clamp(tilt+(key==='arrowdown'?-vel:key==='arrowup'?vel:0),-89.95,89.95);
  }else if(['=','+'].includes(key))zoom(-5);
  else if(['-','_'].includes(key))zoom(5);
  else if(key==='['||key==='pageup')step(-1);
  else if(key===']'||key==='pagedown')step(1);
  else if(!ev.repeat){
    const control={v:'movie',s:'plate',m:'mapopen',g:'catalogue',p:'pins',h:'clean',f:'full','?':'help',r:'reset',' ':'orbit'};
    if(key==='escape'&&world.classList.contains('clean'))toggleClean();
    else if(key==='escape'&&automatic)auto(false);
    else if(control[key]&&!$(control[key]).hidden)$(control[key]).click();
    else return;
  }else return;
  ev.preventDefault();active();schedule();
});
go(point,false);
})();

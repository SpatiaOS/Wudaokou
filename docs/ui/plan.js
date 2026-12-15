/* True north-up orthographic map. Pixels and labels share the XY coordinates
   of the Blender model. Derived positions are never written to cameras. */
(function(){
'use strict';
const $=id=>document.getElementById(id), data=window.PLACES;
const [w,s,e,n]=data.grid.bounds_m, pi=Math.PI;
const clamp=(a,l,r)=>Math.max(l,Math.min(r,a));
const colors={a:'#ffda70',b:'#93dfdb',c:'#ffb195'};
const raster=new Image();
const crops=new WeakMap();
function setup(canvas){
  const width=canvas.clientWidth,height=canvas.clientHeight;
  const dpr=Math.min(devicePixelRatio||1,2.25);
  if(!width||!height)return;
  const tw=Math.ceil(dpr*width),th=Math.ceil(dpr*height);
  if(canvas.width!==tw)canvas.width=tw;
  if(canvas.height!==th)canvas.height=th;
  const ctx=canvas.getContext('2d',{alpha:false});
  ctx.setTransform(tw/width,0,0,th/height,0,0);
  return {ctx,width,height,dpr};
}
function transform(x,y,k,width,height){
  return {
    x,y,k,width,height,
    xy:(east,north)=>[(east-x)*k+width/2,(y-north)*k+height/2],
    world:(u,v)=>[x+(u-width/2)/k,y-(v-height/2)/k]
  };
}
function drawBase(ctx,geom,small=false){
  const {width,height,k,xy,world}=geom;
  ctx.fillStyle='#14212c';ctx.fillRect(0,0,width,height);
  const [l,t]=xy(w,n),r=l+(e-w)*k,b=t+(n-s)*k;
  if(raster.complete&&raster.naturalWidth) {
    const left=Math.max(l,0),top=Math.max(t,0),right=Math.min(r,width),bottom=Math.min(b,height);
    const m=raster.naturalWidth/(r-l);
    if(right>left&&bottom>top){
      ctx.imageSmoothingQuality=small?'high':'medium';
      ctx.drawImage(raster,(left-l)*m,(top-t)*m,(right-left)*m,(bottom-top)*m,left,top,right-left,bottom-top);
      ctx.fillStyle=small?'#06111f62':'#08101a52';ctx.fillRect(left,top,right-left,bottom-top);
    }
  }else{
    ctx.fillStyle='#212f3a';ctx.fillRect(l,t,r-l,b-t);
  }
  ctx.save();ctx.beginPath();ctx.rect(l,t,r-l,b-t);ctx.clip();
  function road(points,color,lineWidth){
    ctx.beginPath();
    for(let i=0;i<points.length;i++){
      const p=xy(...points[i]);if(i===0)ctx.moveTo(...p);else ctx.lineTo(...p);
    }
    ctx.strokeStyle=color;ctx.lineWidth=lineWidth;ctx.stroke();
  }
  if((small&&k<2)||!small&&k<2.3||!raster.naturalWidth){
    data.roads.forEach(r=>road(r.points,small?'#ffffff40':'#fffbeb46',Math.min(3,k*4)));
  }
  road(data.rail,small?'#ffd560a3':'#ffcf60aa',small?1.7:clamp(2*k,1.6,3));
  if(!small){
    const labels=[
      ['成 府 路',-712,-82,-.05],['成 府 路',414,-32,-.034],['中 关 村 东 路',-345,-445,-1.532],
      ['双 清 路',-130,467,-.795],['王 庄 路',260,210,-1.52],['财 经 东 路',40,-415,-1.52],
      ['地铁 13 号线',57,391,-1.57],['荷 清 路',23,313,-1.60],['清华大学',-604,504,0],
      ['清华科技园',-650,143,0],['华清嘉园',-240,-304,0],['五道口购物中心',185,-144,0],
      ['五道口站',55,-37,0],['原点大厦',-284,15,0],['成 府 路',-191,-58,-.045]
    ];
    ctx.lineJoin='round';ctx.textAlign='center';ctx.textBaseline='middle';
    labels.forEach(([text,ax,ay,ang],index)=>{
      if(k<.8&&[5,7,12,13,14].includes(index)||k<.5&&[6,10,11].includes(index))return;
      const [u,v]=xy(ax,ay);if(u<0||u>width||v<0||v>height)return;
      ctx.save();ctx.translate(u,v);ctx.rotate(ang);
      ctx.font=(index>7?'550 ':'450 ')+clamp((index>7?13:11)+k,11,16)+'px system-ui, sans-serif';
      ctx.strokeStyle='#0c1724c9';ctx.lineWidth=3.7;ctx.strokeText(text,0,0);
      ctx.fillStyle=index===6?'#ffdc75':index>7?'#ffffffeb':'#f7f8fae3';
      ctx.fillText(text,0,0);ctx.restore();
    });
  }
  ctx.restore();
}
function dot(c,x,y,r,fill,border='#142331',lw=1.6){
  c.beginPath();c.arc(x,y,r,0,2*pi);c.fillStyle=fill;c.fill();
  if(border){c.lineWidth=lw;c.strokeStyle=border;c.stroke();}
}
function cone(ctx,x,y,angle,half,r,center=true){
  const d=angle-pi/2;
  const gradient=ctx.createRadialGradient(x,y,0,x,y,r);
  gradient.addColorStop(0,'#ffe783ea');gradient.addColorStop(.75,'#ffdf6e89');gradient.addColorStop(1,'#ffd25b14');
  ctx.beginPath();ctx.moveTo(x,y);ctx.arc(x,y,r,d-half,d+half);ctx.closePath();
  ctx.fillStyle=gradient;ctx.fill();ctx.strokeStyle='#ffdc6bce';ctx.lineWidth=1.2;ctx.stroke();
  if(center){dot(ctx,x,y,7,'#fff','#102335',1);dot(ctx,x,y,5,'#ffd658','#263041',1.5);}
}
function mini(canvas,point,yaw,tx,path=null){
  const conf=setup(canvas);if(!conf)return;
  const {ctx,width,height}=conf;
  const alt=point.eye[2],span=path?Math.max(365,alt*3.9):clamp(290+alt*2.65,288,680);
  const k=width/span,[x,y]=point.eye;
  const geom=transform(clamp(x,w+span/2,e-span/2),clamp(y,s+height/(2*k),n-height/(2*k)),k,width,height);
  const key=[x,y,canvas.width,canvas.height,raster.naturalWidth,!!path].join('_');
  let entry=crops.get(canvas);
  if(!entry||entry.key!==key){
    const bg=document.createElement('canvas');bg.width=canvas.width;bg.height=canvas.height;
    const c=bg.getContext('2d',{alpha:false});c.setTransform(bg.width/width,0,0,bg.height/height,0,0);
    drawBase(c,geom,true);
    if(!path)for(const v of data.views){
      if(v===point)continue;
      const [ax,ay]=geom.xy(...v.eye);
      if(ax<0||ax>width||ay<0||ay>height)continue;
      dot(c,ax,ay,width<144?1.55:2.25,'#e8edf2b5','#0a1a27b2',.85);
    }
    entry={key,bg};crops.set(canvas,entry);
  }
  ctx.drawImage(entry.bg,0,0,width,height);
  if(path&&path.length>1){
    ctx.beginPath();
    for(let i=0;i<path.length;i++){const pt=geom.xy(...path[i]);if(i)ctx.lineTo(...pt);else ctx.moveTo(...pt);}
    ctx.lineWidth=4;ctx.strokeStyle='#020c19b2';ctx.stroke();ctx.lineWidth=2.5;ctx.strokeStyle='#faf9ea';ctx.stroke();
  }
  cone(ctx,...geom.xy(x,y),yaw,Math.atan(tx),height*.455);
}
window.drawLocator=mini;
window.Plan=function(get,go){
  const panel=$('plan'),canvas=$('bigMap'),small=$('smallMap'),pick=$('pick'),here=$('maphere');
  let cx=-190,cy=55,k=1,geom,hover=null,hit=[],pending=0,virgin=true,dragged=false;
  function fitZoom(){
    return Math.min((canvas.clientWidth-35)/(e-w),(canvas.clientHeight-30)/(n-s));
  }
  function fit(){
    cx=(w+e)/2;cy=(n+s)/2;k=fitZoom();clear();schedule();
  }
  function allSpots(){
    const pts=data.views.map(p=>({p,x:geom.xy(...p.eye)[0],y:geom.xy(...p.eye)[1]}));
    let groups=pts.map(q=>({x:q.x,y:q.y,pts:[q.p]}));
    const dist=matchMedia('(pointer:coarse)').matches?31:26;
    /* Combine close groups by their weighted centre. All points can be
       separated in plan, including those above one another on the viaduct. */
    while(groups.length>1){
      let best=dist,ij=null;
      for(let i=0;i<groups.length-1;i++)for(let j=i+1;j<groups.length;j++){
        const a=groups[i],b=groups[j],d=Math.hypot(a.x-b.x,a.y-b.y);
        if(d<best){best=d;ij=[i,j];}
      }
      if(!ij)break;
      const [i,j]=ij,a=groups[i],b=groups[j],m=a.pts.length,l=b.pts.length;
      a.x=(m*a.x+l*b.x)/(m+l);a.y=(m*a.y+l*b.y)/(m+l);
      a.pts.push(...b.pts);groups.splice(j,1);
    }
    return groups.filter(v=>v.x>=-19&&v.x<=geom.width+19&&v.y>=-19&&v.y<=geom.height+19);
  }
  function schedule(){if(!pending)pending=requestAnimationFrame(draw);}
  function draw(){
    pending=0;if(!panel.open)return;
    const conf=setup(canvas);if(!conf)return;
    const {width,height,ctx}=conf;
    k=clamp(k,fitZoom(),12);
    const mx=Math.min((e-w)/2,width*.35/k),my=Math.min((n-s)/2,height*.35/k);
    cx=clamp(cx,w+mx,e-mx);cy=clamp(cy,s+my,n-my);
    geom=transform(cx,cy,k,width,height);
    drawBase(ctx,geom);
    const v=get();
    const [u,vv]=geom.xy(...v.point.eye);
    cone(ctx,u,vv,v.yaw,Math.atan(v.tx),clamp(k*95,55,155),false);
    hit=allSpots();
    ctx.textAlign='center';ctx.textBaseline='middle';
    for(const obj of hit){
      const {x,y,pts}=obj;
      const code=pts[0].name,selected=pts.includes(v.point),hot=hover===code;
      const cnt=pts.length,big=cnt>1;
      const r=(big?13:clamp(k*1.1+6.3,6.5,9))+(hot?2:0);
      if(selected||hot)dot(ctx,x,y,r+4,'#161b2472',selected?'#ffdd7a':'#fff',2);
      if(big){
        dot(ctx,x,y,r,selected?'#ffdc74':'#112535','#fcfcfa',1.75);
        ctx.font='bold 12px ui-monospace, monospace';ctx.fillStyle=selected?'#142331':'#fff';
        ctx.fillText(String(cnt),x,y+.5);
      }else{
        dot(ctx,x,y,r,colors[code[0]],'#0b1825',1.8);
        if(selected)dot(ctx,x,y,2.9,'#1a2635',null);
      }
    }
    const scale=[1,2,5,10,20,25,50,100,200,250,500,1000].filter(t=>t*k<width*.22&&t*k<130).pop()||1;
    $('measure').querySelector('span').textContent=scale+' m';$('measure').querySelector('i').style.width=scale*k+'px';
    $('mapplus').disabled=k>=11.999;
    $('mapminus').disabled=k<=fitZoom()+.00001;
    coords(cx,cy);
  }
  function coords(x,y){$('xy').textContent='X '+x.toFixed(1)+' m   ·   Y '+y.toFixed(1)+' m';}
  function placate(){
    const p=get().point;cx=p.eye[0];cy=p.eye[1];
    k=clamp(Math.min(canvas.clientWidth,canvas.clientHeight)/162,2.65,7.75);clear();schedule();
  }
  function zoom(f,u=canvas.clientWidth/2,v=canvas.clientHeight/2){
    if(!geom)return;
    const [x,y]=geom.world(u,v);k=clamp(k*f,fitZoom(),12);
    cx=x-(u-geom.width/2)/k;cy=y+(v-geom.height/2)/k;
    clear();schedule();
  }
  function locate(x,y){
    let found=null,d=matchMedia('(pointer:coarse)').matches?21:16;
    for(const h of hit){const q=Math.hypot(x-h.x,y-h.y);if(q<d){d=q;found=h;}}
    return found;
  }
  function clear(){
    if(hover){hover=null;pick.replaceChildren();schedule();}
    canvas.style.cursor='';
  }
  function show(h){
    if(!h)return clear();
    const p=h.pts[0];if(hover===p.name)return;
    hover=p.name;canvas.style.cursor='pointer';pick.replaceChildren();
    const line=document.createElement('span');
    if(h.pts.length>1){
      line.textContent='放大查看 '+h.pts.length+' 个机位';
    }else{
      const img=new Image();img.src='views/'+p.name+'.jpg';img.alt='';
      const id=document.createElement('b');id.textContent=p.name.toUpperCase();
      pick.append(img);line.append(id,p.cn);
    }
    pick.append(line);
    const edge=pick.offsetWidth/2+7;
    pick.style.left=clamp(h.x,edge,geom.width-edge)+'px';
    pick.style.top=(h.y>pick.offsetHeight+28?h.y-22:h.y+23+pick.offsetHeight)+'px';
    schedule();
  }
  function tap(x,y){
    const h=locate(x,y);clear();
    if(!h)return;
    if(h.pts.length===1){panel.close();go(h.pts[0]);return;}
    [cx,cy]=geom.world(h.x,h.y);
    const av=Math.max(...h.pts.map(p=>Math.hypot(p.eye[0]-cx,p.eye[1]-cy)),1);
    k=clamp(Math.min(geom.width,geom.height)*.315/av,k*1.65,12);
    schedule();
  }
  function open(local){
    if(panel.open)return;
    panel.showModal();clear();
    if(local)placate();
    else if(virgin){
      const b=Math.min(canvas.clientWidth/1200,canvas.clientHeight/1200);
      cx=-189;cy=50;k=b;schedule();
    }else schedule();
    virgin=false;
  }
  const touches=new Map();
  let start;
  function track(){
    const pts=Array.from(touches.values());
    if(!pts.length||!geom)return;
    const a=pts[0],b=pts[1]||a;
    const u=(a[0]+b[0])/2,v=(a[1]+b[1])/2;
    const [gx,gy]=geom.world(u,v);
    start={u,v,gx,gy,k,dist:Math.hypot(a[0]-b[0],a[1]-b[1])};
  }
  function mouse(ev){const r=canvas.getBoundingClientRect();return [ev.clientX-r.left,ev.clientY-r.top];}
  canvas.onpointerdown=ev=>{
    if(ev.button!==0||!geom)return;
    clear();canvas.setPointerCapture(ev.pointerId);
    canvas.classList.add('drag');touches.set(ev.pointerId,mouse(ev));dragged=touches.size>1;track();
  };
  canvas.onpointermove=ev=>{
    if(!geom)return;
    const p=mouse(ev);
    if(!touches.has(ev.pointerId)){
      if(ev.pointerType!=='touch'){show(locate(...p));coords(...geom.world(...p));}
      return;
    }
    touches.set(ev.pointerId,p);
    const q=Array.from(touches.values()),a=q[0],b=q[1]||a;
    const u=(a[0]+b[0])/2,v=(a[1]+b[1])/2;
    if(Math.abs(u-start.u)+Math.abs(v-start.v)>4)dragged=true;
    if(!dragged)return;
    if(q.length>1&&start.dist>2)k=clamp(start.k*Math.hypot(a[0]-b[0],a[1]-b[1])/start.dist,fitZoom(),12);
    cx=start.gx-(u-geom.width/2)/k;cy=start.gy+(v-geom.height/2)/k;schedule();
  };
  canvas.onpointerup=canvas.onpointercancel=ev=>{
    if(!touches.delete(ev.pointerId))return;
    if(touches.size){track();return;}
    canvas.classList.remove('drag');
    if(!dragged&&ev.type==='pointerup')tap(...mouse(ev));
  };
  canvas.onpointerleave=clear;
  canvas.addEventListener('wheel',ev=>{ev.preventDefault();zoom(Math.exp(clamp(-ev.deltaY*.003,-.62,.62)),...mouse(ev));},{passive:false});
  canvas.ondblclick=ev=>{if(!locate(...mouse(ev)))zoom(2,...mouse(ev));};
  panel.onkeydown=ev=>{
    if(ev.key==='='||ev.key==='+')zoom(1.65);
    if(ev.key==='-')zoom(1/1.65);
    if(ev.key==='0')fit();
    if(ev.key==='ArrowUp')cy+=80/k;else if(ev.key==='ArrowDown')cy-=80/k;
    else if(ev.key==='ArrowLeft')cx-=80/k;else if(ev.key==='ArrowRight')cx+=80/k;
    else return;
    ev.preventDefault();clear();schedule();
  };
  $('mapplus').onclick=()=>zoom(1.65);$('mapminus').onclick=()=>zoom(1/1.65);
  here.onclick=placate;$('mapfit').onclick=fit;
  $('mapopen').onclick=()=>open(false);$('mini').onclick=()=>open(true);
  window.addEventListener('resize',schedule);
  function update(){
    const v=get();
    mini(small,v.point,v.yaw,v.tx);
    schedule();
  }
  raster.onload=update;
  raster.src='media/plan.webp';
  return {open,update};
};
})();

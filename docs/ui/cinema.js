/* The movie and rectilinear photos are parallel exports of the Blender file.
   Each video time maps back to one of the 1,440 sampled native camera poses. */
(function(){
'use strict';
const $=id=>document.getElementById(id);
const pad=(n,k=2)=>String(n).padStart(k,'0');
const el=(tag,text='')=>{const item=document.createElement(tag);item.textContent=text;return item;};
window.Cinema=function(current,go,dismiss){
  const feature=$('feature'),panel=$('cinema'),reel=$('reel'),station=$('nearby');
  let movie=window.FEATURE,clips=movie.cuts,route=false,cards=[];
  const path=window.FLIGHT.path;
  // Reduce the line on the locator to about 2 m intervals for fast drawing.
  // The moving camera cone and travel counter still read every native frame.
  const centreline=path.filter((_,i)=>i%3===0||i===path.length-1);
  const fixed=$('native');
  let frame=1,cut=0,callback=null,pending=0;
  const near=[
    ['a01','a09','a08'],['a06','a10','a07'],['a03','a02','b05'],['b03','b04','b02'],
    ['b08','b10','b15'],['c01','c02','c03'],['c10','c08','c11'],['c09','c18','c10'],
    ['b14','b07','b11'],['a08','a14','a11'],['c04','c05','c17'],['c12','c15','c16']
  ];
  function chapters(){
    reel.replaceChildren();reel.scrollLeft=0;
    cards=clips.map(clip=>{
    const b=el('button'),img=new Image();
    img.src='views/'+(route?'route':'film')+pad(clip.id)+'.jpg';img.alt='';
    b.append(img,el('b',pad(clip.id)),el('span',clip.cn));
    b.setAttribute('aria-label','跳转至'+clip.cn);
    b.title=clip.cn+'　F '+clip.start+' – '+clip.end;
    b.onclick=()=>{
      const time=(clip.start-1+.05)/movie.fps;
      if(feature.readyState>=1)feature.currentTime=time;
      else{pending=time;feature.currentTime=time;}
      update(time);feature.play().catch(()=>{});
    };
    reel.append(b);return b;
  });
  }
  chapters();
  function around(clip){
    cut=clip.id;
    for(const b of cards)b.setAttribute('aria-current',String(b===cards[cut-1]));
    if(reel.scrollWidth>reel.clientWidth){
      const selected=cards[cut-1];
      reel.scrollLeft=selected.offsetLeft-reel.offsetLeft-(reel.clientWidth-selected.offsetWidth)*.5;
    }
    $('cut-title').textContent=clip.cn;
    station.replaceChildren();
    for(const code of clip.near||near[cut-1]){
      const loc=PLACES.views.find(p=>p.name===code);
      const button=el('button');
      button.append(el('b',code.toUpperCase()),el('span',loc.cn),el('i','›'));
      button.onclick=()=>{feature.pause();panel.close();go(loc);};
      station.append(button);
    }
  }
  function update(t,force=false){
    if(!panel.open)return;
    const next=Math.max(1,Math.min(1440,Math.floor((t||0)*movie.fps+1e-5)+1));
    if(cut&&frame===next&&!force)return;
    frame=next;
    const clip=clips.find(c=>c.start<=frame&&c.end>=frame);
    if(clip.id!==cut)around(clip);
    const rec=route?path[frame-1]:clip.path[frame-clip.start];
    const lens=route?rec[5]:clip.lens;
    $('lens').textContent=Number(lens.toFixed(1))+' mm';
    if(route)$('travel').textContent=Math.round(rec[6])+' / '+Math.round(movie.length)+' m';
    const [x,y,z,azimuth]=rec;
    const loc={eye:[x,y,z]};
    drawLocator($('clipMap'),loc,azimuth*Math.PI/180,clip.sensor/(2*lens),route?centreline:clip.path);
    $('liveZ').textContent='Z +'+z.toFixed(1)+' m';
    $('timecode').textContent='F '+pad(frame,4);
  }
  function looping(){
    if(!panel.open||feature.paused||callback!==null)return;
    if(feature.requestVideoFrameCallback){
      callback=feature.requestVideoFrameCallback((time,meta)=>{
        callback=null;update(meta.mediaTime);looping();
      });
    }else{
      callback=requestAnimationFrame(()=>{callback=null;update(feature.currentTime);looping();});
    }
  }
  function endLoop(){
    if(callback===null)return;
    if(feature.cancelVideoFrameCallback)feature.cancelVideoFrameCallback(callback);
    else cancelAnimationFrame(callback);
    callback=null;
  }
  feature.onplay=looping;
  feature.onpause=()=>{endLoop();update(feature.currentTime,true);};
  feature.onended=()=>update(60,true);
  feature.onseeked=()=>update(feature.currentTime,true);
  feature.onloadedmetadata=()=>{
    if(pending>0)feature.currentTime=pending;
    pending=0;
    const format=feature.videoWidth===3840?'4K':feature.videoHeight+'p';
    $('format').textContent=format+' · 24 fps';
    update(feature.currentTime,true);
  };
  function change(next){
    if(next===route)return;
    const play=!feature.paused||feature.ended;
    const clock=feature.ended?0:(pending||feature.currentTime||0);
    endLoop();feature.pause();
    route=next;movie=route?window.FLIGHT:window.FEATURE;clips=movie.cuts;
    $('showRoute').setAttribute('aria-pressed',String(route));
    $('showFeature').setAttribute('aria-pressed',String(!route));
    $('travel').hidden=!route;
    $('movieError').hidden=true;
    $('format').textContent='24 fps';
    feature.setAttribute('aria-label',route?'从优盛广场到清华东南门，连续航线':'五道口，一分钟城市漫游');
    chapters();
    cut=0;
    feature.poster='views/'+(route?'route':'film')+'01.jpg';
    // A paused HTMLVideoElement with preload=none will not fetch its new
    // frame. Load explicitly on this user gesture without starting playback.
    feature.preload='auto';
    feature.src=route?feature.dataset.route:feature.dataset.src;
    feature.load();
    pending=clock;
    feature.currentTime=clock;
    update(clock,true);
    if(play)feature.play().catch(()=>{});
  }
  $('showRoute').onclick=()=>change(true);
  $('showFeature').onclick=()=>change(false);
  feature.onerror=()=>{$('movieError').hidden=false;};
  panel.onclose=()=>{feature.pause();endLoop();};
  panel.onkeydown=ev=>{
    if(ev.key.toLowerCase()==='v')panel.close();
    if(ev.key.toLowerCase()==='b'&&!ev.ctrlKey&&!ev.metaKey&&!ev.repeat)change(!route);
  };
  window.addEventListener('resize',()=>update(feature.currentTime,true));
  $('movie').onclick=()=>{
    dismiss();panel.showModal();cut=0;
    if(!feature.getAttribute('src'))feature.src=feature.dataset.src;
    if(feature.ended)feature.currentTime=0;
    update(feature.currentTime,true);
    feature.play().catch(()=>{});
  };
  $('plate').onclick=()=>{
    dismiss();
    const p=current();
    $('still-title').textContent=p.cn;
    $('still-number').textContent=p.name.toUpperCase()+'　/　1600 × 900';
    $('stillInfo').textContent='F '+pad(p.f,4)+'　·　'+Number(p.lens.toFixed(2))+' mm　·　'+(p.shutter?p.shutter/24+' s':'1/52 s');
    $('still-detail').textContent=p.en;
    $('picture').alt=p.cn+'　摄影机原始构图';
    $('file').href=$('picture').src='stills/'+p.name+'.webp';
    fixed.showModal();
  };
  fixed.onkeydown=ev=>{if(ev.key.toLowerCase()==='s')fixed.close();};
  // Resume at the requested presentation frame from the launch page. Keep
  // the film paused and retain the nearest spherical location underneath.
  function fromScreen(){
    const q=location.hash.match(/^#([abc][0-9]{2})\/(feature|route)\/([0-9]{1,4})$/);
    if(!q||Number(q[3])<1||Number(q[3])>1440)return;
    const t=(Number(q[3])-1+.05)/24;
    if(!panel.open){dismiss();panel.showModal()}
    feature.pause();
    if(feature.ended)feature.currentTime=0;
    if((q[2]==='route')!==route)change(q[2]==='route');
    if(!feature.getAttribute('src')){
      feature.preload='auto';feature.src=feature.dataset.src;feature.load();
    }
    pending=feature.readyState<1?t:0;feature.currentTime=t;cut=0;update(t,true);
    try{history.replaceState(null,'','#'+q[1])}catch(_){}
  }
  if(location.hash.includes('/'))queueMicrotask(fromScreen);
  // A same-document navigation first closes the previous spot's dialogs.
  window.addEventListener('hashchange',()=>setTimeout(fromScreen,0));
};
})();

/* Maps a rectilinear view into a rendered equirectangular photo.
   Input is the camera orientation in radians, north=0, clockwise positive.
   The half tangents tx and ty specify the visible horizontal and vertical cone. */
(function(){
'use strict';
const PI=Math.PI,TAU=PI*2;
const vertex='attribute vec2 corner; varying vec2 point; void main(){point=corner;gl_Position=vec4(corner,0.,1.);}';
const fragment=[
  'precision highp float;',
  'uniform sampler2D sphere;',
  'uniform vec4 camera;',
  'uniform float yaw;',
  'varying vec2 point;',
  'void main(){',
  ' vec2 p=point*camera.xy;',
  ' float front=camera.z-p.y*camera.w;',
  ' float up=camera.w+p.y*camera.z;',
  ' vec2 uv=vec2(.5+(yaw+atan(p.x,front))*.159154943092,',
  '              .5-atan(up,length(vec2(p.x,front)))*.318309886184);',
  ' gl_FragColor=vec4(texture2D(sphere,uv).rgb,1.);',
  '}'].join('\n');
function scaled(image,limit){
  if(image.width<=limit)return image;
  const tmp=document.createElement('canvas');
  tmp.width=limit;tmp.height=limit/2;
  const ctx=tmp.getContext('2d',{alpha:false});
  ctx.imageSmoothingQuality='high';
  ctx.drawImage(image,0,0,tmp.width,tmp.height);
  return tmp;
}
function gpu(canvas,gl){
  const program=gl.createProgram();
  function attach(type,code){
    const shader=gl.createShader(type);
    gl.shaderSource(shader,code);gl.compileShader(shader);
    if(!gl.getShaderParameter(shader,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(shader));
    gl.attachShader(program,shader);gl.deleteShader(shader);
  }
  attach(gl.VERTEX_SHADER,vertex);attach(gl.FRAGMENT_SHADER,fragment);
  gl.linkProgram(program);
  if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program));
  gl.useProgram(program);
  gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);
  const v=gl.getAttribLocation(program,'corner');
  gl.enableVertexAttribArray(v);gl.vertexAttribPointer(v,2,gl.FLOAT,false,0,0);
  const a=gl.getUniformLocation(program,'camera'), b=gl.getUniformLocation(program,'yaw');
  gl.uniform1i(gl.getUniformLocation(program,'sphere'),0);
  gl.activeTexture(gl.TEXTURE0);
  const tex=gl.TEXTURE_2D;
  gl.bindTexture(tex,gl.createTexture());
  gl.texParameteri(tex,gl.TEXTURE_WRAP_S,gl.REPEAT);
  gl.texParameteri(tex,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
  gl.texParameteri(tex,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
  gl.texParameteri(tex,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
  const aniso=gl.getExtension('EXT_texture_filter_anisotropic')||gl.getExtension('WEBKIT_EXT_texture_filter_anisotropic');
  if(aniso)gl.texParameterf(tex,aniso.TEXTURE_MAX_ANISOTROPY_EXT,Math.min(4,gl.getParameter(aniso.MAX_TEXTURE_MAX_ANISOTROPY_EXT)));
  const max=gl.getParameter(gl.MAX_TEXTURE_SIZE);
  let loaded=false;
  return {
    backend:'WebGL',
    load(image) {
      loaded=false;
      const limit=Math.min(max,(navigator.deviceMemory||8)<4?4096:8192,2**Math.floor(Math.log2(image.width)));
      for(let size=limit;size>=1024;size>>=1){
        const source=scaled(image,size);
        gl.texImage2D(tex,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,source);
        gl.generateMipmap(tex);
        const ok=gl.getError()===gl.NO_ERROR;
        if(source!==image)source.width=1;
        if(ok){loaded=true;break;}
      }
      if(!loaded)throw Error('显存不足');
    },
    draw(view,w,h) {
      if(!loaded)return;
      const ratio=Math.min(devicePixelRatio||1,Math.sqrt(10485760/(w*h)),max/w,max/h);
      sizeCanvas(canvas,Math.ceil(w*ratio),Math.ceil(h*ratio));
      gl.viewport(0,0,canvas.width,canvas.height);
      gl.uniform4f(a,view.tx,view.ty,Math.cos(view.pitch),Math.sin(view.pitch));
      gl.uniform1f(b,view.yaw);
      gl.drawArrays(gl.TRIANGLES,0,3);
    }
  };
}
function sizeCanvas(canvas,w,h){
  if(canvas.width!==w)canvas.width=w;
  if(canvas.height!==h)canvas.height=h;
}
/* Canvas fallback for local file viewers with WebGL disabled. Stop redrawing
   on idle. Use a smaller buffer while dragging, bilinear at rest. */
function cpu(canvas){
  const ctx=canvas.getContext('2d',{alpha:false});
  let src,sw,sh,out;
  return {
    backend:'Canvas',
    load(image){
      const photo=scaled(image,4096);
      sw=photo.width;sh=photo.height;
      if(!photo.getContext){
        const c=document.createElement('canvas');c.width=sw;c.height=sh;
        const two=c.getContext('2d',{alpha:false,willReadFrequently:true});
        two.drawImage(photo,0,0);
        src=two.getImageData(0,0,sw,sh).data;c.width=1;
      } else {
        src=photo.getContext('2d').getImageData(0,0,sw,sh).data;photo.width=1;
      }
    },
    draw(view,width,height,moving){
      if(!src)return;
      const scale=Math.min(1,Math.sqrt((moving?236000:1728000)/(width*height)));
      const w=Math.max(1,Math.floor(width*scale)),h=Math.max(1,Math.floor(height*scale));
      sizeCanvas(canvas,w,h);
      if(!out||out.width!==w||out.height!==h)out=ctx.createImageData(w,h);
      const pix=out.data,sp=Math.sin(view.pitch),cp=Math.cos(view.pitch);
      let p=0;
      for(let j=0;j<h;j++){
        const y=(1-(j+.5)*2/h)*view.ty,f=cp-y*sp,z=sp+y*cp;
        for(let i=0;i<w;i++){
          const x=((i+.5)*2/w-1)*view.tx;
          const u=sw*(.5+(view.yaw+Math.atan2(x,f))/TAU)-.5;
          const v=Math.max(0,Math.min(sh-1,sh*(.5-Math.atan2(z,Math.sqrt(x*x+f*f))/PI)-.5));
          const u0=Math.floor(u),v0=Math.floor(v);
          const a=((u0+2*sw)%sw+v0*sw)*4;
          if(moving){
            pix[p++]=src[a];pix[p++]=src[a+1];pix[p++]=src[a+2];
          }else{
            const b=(((u0+1+2*sw)%sw)+v0*sw)*4;
            const dy=v0<sh-1?4*sw:0,fu=u-u0,fv=v-v0;
            for(let q=0;q<3;q++)pix[p++]=(src[a+q]*(1-fu)+src[b+q]*fu)*(1-fv)+(src[a+q+dy]*(1-fu)+src[b+q+dy]*fu)*fv;
          }
          pix[p++]=255;
        }
      }
      ctx.putImageData(out,0,0);
    }
  };
}
window.Projection=function(canvas) {
  const gl=canvas.getContext('webgl',{alpha:false,depth:false,stencil:false,antialias:false,preserveDrawingBuffer:false});
  return gl?gpu(canvas,gl):cpu(canvas);
};
})();

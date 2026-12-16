"""التصدير: HTML مستقل ← EXE (pywebview + PyInstaller) ← مشروع Android (Capacitor + GitHub Actions)."""
import base64
import html as _h
import json
import mimetypes
import os
import re
import shutil
import sys
from pathlib import Path
from .model import GUI_OBJECTS, TEXT_CLASSES, IMAGE_CLASSES, CLICKABLE

CSS = """
*{box-sizing:border-box;margin:0;padding:0;-webkit-tap-highlight-color:transparent}
html,body{width:100%;height:100%;overflow:hidden;background:__BG__;font-family:'Segoe UI',system-ui,-apple-system,'Noto Sans',Arial,sans-serif}
#stage{position:fixed;inset:0;overflow:hidden}
.screen{position:absolute;left:0;top:0;transform-origin:0 0;overflow:hidden;display:none;user-select:none}
.screen.active{display:block}
.screen *{user-select:none}
.hidden{display:none!important}
*{scrollbar-width:thin;scrollbar-color:var(--scrollbar-thumb,rgba(150,160,180,.55)) var(--scrollbar-track,transparent)}
::-webkit-scrollbar{width:var(--scrollbar-thickness,7px);height:var(--scrollbar-thickness,7px)}::-webkit-scrollbar-thumb{background:var(--scrollbar-thumb,rgba(150,160,180,.55));border-radius:4px}::-webkit-scrollbar-track{background:var(--scrollbar-track,transparent)}
.o{position:absolute}
.t{position:absolute;inset:0;display:flex;align-items:center;padding:2px 8px;white-space:pre-wrap;overflow:hidden;pointer-events:none;line-height:1.2}
.btn{cursor:pointer;transition:filter .12s,transform .08s}
.btn:hover{filter:brightness(1.08)}
.btn:active{transform:scale(.97);filter:brightness(.92)}
.in{position:absolute}
textarea.f{resize:none;padding:10px 12px;line-height:1.45;overflow:auto;user-select:text}
iframe.web{position:absolute;inset:0;width:100%;height:100%;border:0;background:#fff}
.ap{position:absolute;inset:0;display:flex;align-items:center;gap:12px;padding:0 14px}
.ap-play{width:42px;height:42px;border-radius:50%;border:0;cursor:pointer;flex:none;position:relative}
.ap-play::before{content:"";position:absolute;left:16px;top:12px;border-style:solid;border-width:9px 0 9px 15px;border-color:transparent transparent transparent #fff}
.ap-play.on::before{left:13px;top:13px;width:16px;height:16px;border:0;border-left:5px solid #fff;border-right:5px solid #fff}
.ap-mid{flex:1;min-width:0}
.ap-title{font-weight:700;font-size:14px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;margin-bottom:4px}
.ap-seek{width:100%;height:14px;-webkit-appearance:none;appearance:none;background:transparent;cursor:pointer}
.ap-seek::-webkit-slider-runnable-track{height:5px;border-radius:3px;background:linear-gradient(to right,var(--c) var(--p,0%),rgba(255,255,255,.22) var(--p,0%))}
.ap-seek::-webkit-slider-thumb{-webkit-appearance:none;width:12px;height:12px;border-radius:50%;background:#fff;margin-top:-3.5px}
.ap-time{font-size:11px;opacity:.7;white-space:nowrap;flex:none}
input.f,select.f,textarea.f{position:absolute;inset:0;width:100%;height:100%;border:0;outline:0;background:transparent;font:inherit;color:inherit;padding:0 12px;user-select:text}
input.f::placeholder,textarea.f::placeholder{color:inherit;opacity:.5}
select.f{appearance:none;-webkit-appearance:none;cursor:pointer;padding-right:34px;
 background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='8'%3E%3Cpath d='M1 1l5 5 5-5' fill='none' stroke='%23888' stroke-width='2' stroke-linecap='round'/%3E%3C/svg%3E");
 background-repeat:no-repeat;background-position:right 14px center}
select.f option{color:#111}
.tog{cursor:pointer;display:flex;align-items:center;gap:10px}
.tog.r{flex-direction:row-reverse;justify-content:space-between}
.tog .box{width:22px;height:22px;border-radius:6px;border:1.5px solid #94A3B8;flex:none;display:flex;align-items:center;justify-content:center;transition:.12s}
.tog.on .box{background:#0D99FF;border-color:#0D99FF}
.tog.on .box::after{content:"";width:5px;height:10px;border:solid #fff;border-width:0 2.4px 2.4px 0;transform:rotate(45deg) translate(-1px,-1px)}
.tog span.lbl{flex:1;overflow:hidden}
input[type=range].f{padding:0 4px;-webkit-appearance:none;appearance:none;height:100%;cursor:pointer}
input[type=range].f::-webkit-slider-runnable-track{height:6px;border-radius:3px;background:linear-gradient(to right,var(--c) var(--p),#CBD5E1 var(--p))}
input[type=range].f::-webkit-slider-thumb{-webkit-appearance:none;width:18px;height:18px;border-radius:50%;background:#fff;border:2px solid var(--c);margin-top:-6px}
.pb i{position:absolute;left:0;top:0;bottom:0;transition:width .2s}
.secure-widget{position:absolute;inset:0;overflow:hidden;background:transparent;padding:0}
.secure-widget video{width:100%;height:100%;object-fit:contain;background:#020617;border-radius:inherit}
.secure-badge{position:absolute;right:10px;top:10px;padding:4px 8px;border-radius:999px;background:#334155;color:#E2E8F0;font-size:11px;z-index:4}
.secure-badge.active{background:#15803D;color:#ECFDF5}.secure-widget button{border:0;border-radius:8px;padding:7px 12px;background:#2563EB;color:white;cursor:pointer}
#modal{position:absolute;inset:0;background:rgba(0,0,0,.45);display:none;align-items:center;justify-content:center;z-index:99999}
#modal.show{display:flex}
#modal div{background:#fff;color:#111;border-radius:18px;padding:22px 24px;min-width:240px;max-width:86%;text-align:center;box-shadow:0 20px 60px #0006}
#modal p{margin-bottom:16px;font-size:16px;white-space:pre-wrap}
#modal button{background:#0D99FF;color:#fff;border:0;border-radius:10px;padding:9px 26px;font-size:15px;cursor:pointer}
"""

JS = r"""
(function(){
const SCREENS=[...document.querySelectorAll('.screen')];
let current=SCREENS[0];
const mem={};const PFX=(document.title||'app')+':';
const store={
  get(k,d){try{const v=localStorage.getItem(PFX+k);return v===null?d:JSON.parse(v)}catch(e){return k in mem?mem[k]:d}},
  set(k,v){try{localStorage.setItem(PFX+k,JSON.stringify(v))}catch(e){mem[k]=v}}
};
const pad=n=>String(n).padStart(2,'0');
const fmt=s=>{s=Math.max(0,Math.floor(s||0));const h=Math.floor(s/3600),m=Math.floor(s%3600/60),x=s%60;return h?h+':'+pad(m)+':'+pad(x):m+':'+pad(x)};
function fit(){
  if(!current)return;
  const W=+current.dataset.w,H=+current.dataset.h,vw=innerWidth,vh=innerHeight;
  const s=Math.min(vw/W,vh/H);
  current.style.width=W+'px';current.style.height=H+'px';
  current.style.transform='translate('+((vw-W*s)/2)+'px,'+((vh-H*s)/2)+'px) scale('+s+')';
  document.body.style.background=current.style.background||'#000';
}
function goto(name){
  const t=SCREENS.find(s=>s.dataset.screen===name);
  if(!t){console.error('Screen not found: '+name);return}
  SCREENS.forEach(s=>s.classList.remove('active'));
  t.classList.add('active');current=t;fit();
}
const find=name=>document.querySelector('[data-name="'+CSS.escape(name)+'"]');
const findIn=(root,name)=>root.querySelector('[data-name="'+CSS.escape(name)+'"]')||root.querySelector('[data-name^="'+CSS.escape(name)+'_c"]');
function alertBox(msg){const m=document.getElementById('modal');m.querySelector('p').textContent=msg;m.classList.add('show')}
document.querySelector('#modal button').onclick=()=>document.getElementById('modal').classList.remove('show');
const mediaOf=el=>el.matches('video,audio')?el:el.querySelector('video,audio');
let cloneId=0;
function cloneEl(src){
  const c=src.cloneNode(true),id=++cloneId,strip=n=>n.replace(/_c\d+$/,'');
  c.dataset.name=strip(src.dataset.name)+'_c'+id;c.removeAttribute('id');
  c.querySelectorAll('[data-name]').forEach(x=>{x.dataset.name=strip(x.dataset.name)+'_c'+id;x.removeAttribute('id')});
  c.classList.remove('hidden');src.parentNode.appendChild(c);return wrap(c);
}
function pickFile(accept,cb,multiple){
  const i=document.createElement('input');i.type='file';i.accept=accept||'*/*';i.multiple=!!multiple;
  i.onchange=()=>{const fs=[...i.files];if(!fs.length)return;
    const mk=f=>({name:f.name,url:URL.createObjectURL(f),file:f});cb(multiple?fs.map(mk):mk(fs[0]))};
  i.click();
}
function copy(text){
  try{if(navigator.clipboard&&navigator.clipboard.writeText)return navigator.clipboard.writeText(text)}catch(e){}
  const t=document.createElement('textarea');t.value=text;document.body.appendChild(t);t.select();
  try{document.execCommand('copy')}catch(e){}t.remove();
}
function wrap(el){
  if(!el)return null;
  const input=el.querySelector(':scope > input.f, :scope > select.f, :scope > textarea.f');
  const lbl=el.querySelector(':scope > .t, :scope > .lbl');
  const m=mediaOf(el),fr=el.querySelector('iframe');
  const hist=()=>fr._h||(fr._h={list:[fr.getAttribute('src')||''],i:0});
  const nav=u=>{const h=hist();h.list=h.list.slice(0,h.i+1);h.list.push(u);h.i=h.list.length-1;fr.src=u};
  const ev=(t,e,fn)=>t&&t.addEventListener(e,fn);
  return new Proxy({el:el},{
    get(t,k){
      switch(k){
        case 'el':return el;
        case 'Name':return el.dataset.name;
        case 'Text':return input?input.value:(lbl?lbl.textContent:el.textContent);
        case 'Value':return input?+input.value:(el.querySelector('i')?parseFloat(el.querySelector('i').style.width):0);
        case 'Checked':return el.classList.contains('on');
        case 'Visible':return !el.classList.contains('hidden');
        case 'Url':return fr?hist().list[hist().i]:'';
        case 'CanBack':return fr?hist().i>0:false;
        case 'CanForward':return fr?hist().i<hist().list.length-1:false;
        case 'CurrentTime':return m?m.currentTime:0;
        case 'Duration':return m&&isFinite(m.duration)?m.duration:0;
        case 'Paused':return m?m.paused:true;
        case 'Volume':return m?m.volume:0;
        case 'Rate':return m?m.playbackRate:1;
        case 'Muted':return m?m.muted:false;
        case 'Looped':return m?m.loop:false;
        case 'onClick':return fn=>{el.classList.add('btn');el.addEventListener('click',fn)};
        case 'onChange':return fn=>ev(input||el,input?(input.tagName==='SELECT'?'change':'input'):'click',fn);
        case 'onInput':return fn=>ev(input||el,'input',fn);
        case 'onEnter':return fn=>ev(input||el,'keydown',e=>{if(e.key==='Enter')fn(e)});
        case 'onEnded':return fn=>ev(m,'ended',fn);
        case 'onTime':return fn=>ev(m,'timeupdate',fn);
        case 'onPlay':return fn=>ev(m,'play',fn);
        case 'onPause':return fn=>ev(m,'pause',fn);
        case 'onLoaded':return fn=>{ev(m,'loadedmetadata',fn);ev(fr,'load',fn)};
        case 'play':return()=>m&&m.play().catch(()=>{});
        case 'pause':return()=>m&&m.pause();
        case 'toggle':return()=>m&&(m.paused?m.play().catch(()=>{}):m.pause());
        case 'back':return()=>{if(fr){const h=hist();if(h.i>0){h.i--;fr.src=h.list[h.i]}}};
        case 'forward':return()=>{if(fr){const h=hist();if(h.i<h.list.length-1){h.i++;fr.src=h.list[h.i]}}};
        case 'reload':return()=>{if(fr){const u=hist().list[hist().i];fr.src='about:blank';setTimeout(()=>{fr.src=u},30)}};
        case 'focus':return()=>(input||el).focus();
        case 'clear':return()=>{if(input)input.value='';else if(lbl)lbl.textContent=''};
        case 'show':return()=>el.classList.remove('hidden');
        case 'hide':return()=>el.classList.add('hidden');
        case 'find':return n=>wrap(findIn(el,n));
        case 'clone':return()=>cloneEl(el);
        case 'remove':return()=>el.remove();
        case 'fullscreen':return()=>{const x=m||el;x.requestFullscreen&&x.requestFullscreen()};
        case 'startSharing':return()=>{const v=el.querySelector(':scope > video');if(!navigator.mediaDevices||!navigator.mediaDevices.getDisplayMedia)return Promise.reject(new Error('Screen sharing is unavailable'));return navigator.mediaDevices.getDisplayMedia({video:true,audio:el.dataset.captureAudio==='1'}).then(stream=>{if(v){v.srcObject=stream;v.play().catch(()=>{})}el.dataset.active='1';stream.getVideoTracks().forEach(t=>t.addEventListener('ended',()=>{el.dataset.active='0'}));return true})};
        case 'stopSharing':return()=>{const v=el.querySelector(':scope > video');if(v&&v.srcObject){v.srcObject.getTracks().forEach(t=>t.stop());v.srcObject=null}el.dataset.active='0';return true};
        case 'requestControl':return()=>{el.dataset.controlRequested='1';const dc=el._novaControl;return dc?new Promise(r=>{dc.send(JSON.stringify({type:'control-request'}));r(true)}):false};
        case 'releaseControl':return()=>{el.dataset.controlRequested='0';return true};
        case 'connectRemote':return()=>{const url=el.dataset.signalUrl,room=el.dataset.roomId;if(!url||!room)return Promise.reject(new Error('RemoteDesktop needs SignalUrl and RoomId'));if(!window.RTCPeerConnection||!window.WebSocket)return Promise.reject(new Error('WebRTC/WebSocket unavailable'));el.dataset.session='requesting';let ice=[];try{ice=JSON.parse(el.dataset.iceServers||'[]')}catch(e){}const pc=new RTCPeerConnection({iceServers:ice});const ws=new WebSocket(url);el._novaPeer=pc;el._novaSignal=ws;ws.onopen=()=>ws.send(JSON.stringify({type:'join',room,role:'viewer'}));ws.onmessage=async ev=>{let m;try{m=JSON.parse(ev.data)}catch(e){return}if(m.type==='offer'){await pc.setRemoteDescription(m);const ans=await pc.createAnswer();await pc.setLocalDescription(ans);ws.send(JSON.stringify({type:'answer',room,sdp:ans.sdp}))}if(m.type==='candidate'&&m.candidate)await pc.addIceCandidate(m.candidate);if(m.type==='control-channel'&&m.channel){}if(m.type==='control-approved')el._novaControl=pc.createDataChannel('control')};pc.onicecandidate=e=>{if(e.candidate&&ws.readyState===1)ws.send(JSON.stringify({type:'candidate',room,candidate:e.candidate}))};pc.ontrack=e=>{const v=el.querySelector(':scope > video')||document.createElement('video');if(!v.parentNode){v.autoplay=true;v.playsInline=true;el.appendChild(v)}v.srcObject=e.streams[0];el.dataset.session='connected'};return true};
        case 'disconnectRemote':return()=>{if(el._novaSignal)el._novaSignal.close();if(el._novaPeer)el._novaPeer.close();el._novaSignal=null;el._novaPeer=null;el._novaControl=null;el.dataset.session='disconnected';return true};
        case 'setOptions':return arr=>{if(input&&input.tagName==='SELECT'){input.innerHTML='';arr.forEach(o=>{const op=document.createElement('option');op.textContent=o;input.appendChild(op)})}};
      }
    },
    set(t,k,v){
      switch(k){
        case 'Text':if(input)input.value=v;else if(lbl)lbl.textContent=v;else el.textContent=v;break;
        case 'Title':{const x=el.querySelector('.ap-title')||lbl;if(x)x.textContent=v;break}
        case 'Value':{const i=el.querySelector('i');if(i)i.style.width=v+'%';if(input){input.value=v;input.style.setProperty('--p',(v/(input.max||100)*100)+'%')}break}
        case 'Checked':el.classList.toggle('on',!!v);break;
        case 'Visible':el.classList.toggle('hidden',!v);break;
        case 'BackgroundColor3':el.style.background=v;break;
        case 'TextColor3':el.style.color=v;break;
        case 'Opacity':el.style.opacity=v;break;
        case 'Url':if(fr)nav(v);break;
        case 'Source':if(m){m.src=v;m.load()}else if(fr)nav(v);break;
        case 'CurrentTime':if(m)m.currentTime=v;break;
        case 'Volume':if(m)m.volume=Math.max(0,Math.min(1,v));break;
        case 'Rate':if(m)m.playbackRate=v;break;
        case 'Muted':if(m)m.muted=!!v;break;
        case 'Looped':if(m)m.loop=!!v;break;
      }
      return true;
    }
  });
}
function initMedia(m){
  const s=+m.dataset.start||0,e=+m.dataset.end||0,loop=m.dataset.loop==='1';
  if(m.dataset.vol!==undefined&&m.dataset.vol!=='')m.volume=Math.max(0,Math.min(1,+m.dataset.vol));
  m.addEventListener('loadedmetadata',()=>{if(s>0&&m.currentTime<s)m.currentTime=s});
  m.addEventListener('timeupdate',()=>{if(e>0&&m.currentTime>=e){if(loop){m.currentTime=s;m.play().catch(()=>{})}else{m.pause();m.currentTime=s}}});
  if(m.dataset.auto==='1'){
    const wantSound=!m.muted;
    const go=()=>{const pr=m.play();if(pr&&pr.catch)pr.catch(()=>{
      if(m.tagName==='VIDEO'){m.muted=true;m.play().catch(()=>{})}   // المتصفح منع الصوت التلقائي: الصورة تشتغل الحين
      const unlock=()=>{if(m.tagName==='VIDEO'&&wantSound)m.muted=false;m.play().catch(()=>{});
        ['pointerdown','keydown','touchstart'].forEach(e=>removeEventListener(e,unlock,true))};
      ['pointerdown','keydown','touchstart'].forEach(e=>addEventListener(e,unlock,true));   // أول لمسة = يفتح الصوت
    })};
    if(m.readyState>=1)go();else m.addEventListener('loadedmetadata',go,{once:true})}
}
function initPlayerUI(box){
  const m=box.querySelector('audio'),btn=box.querySelector('.ap-play'),seek=box.querySelector('.ap-seek'),time=box.querySelector('.ap-time');
  if(!m)return;
  const st=()=>+m.dataset.start||0,en=()=>+m.dataset.end||0,dur=()=>(en()>0?en():(isFinite(m.duration)?m.duration:0))-st();
  const paint=()=>{const d=dur(),t=Math.max(0,m.currentTime-st());
    if(seek&&d>0){seek.value=String(Math.min(1000,t/d*1000));seek.style.setProperty('--p',Math.min(100,t/d*100)+'%')}
    if(time)time.textContent=fmt(t)+' / '+fmt(d>0?d:0);if(btn)btn.classList.toggle('on',!m.paused)};
  if(btn)btn.onclick=()=>{m.paused?m.play().catch(()=>{}):m.pause()};
  if(seek)seek.oninput=()=>{m.currentTime=st()+(+seek.value/1000)*dur()};
  ['timeupdate','play','pause','loadedmetadata','durationchange','ended'].forEach(e=>m.addEventListener(e,paint));
  paint();
}
window.gui={
  find:n=>wrap(find(n)),goto,alert:alertBox,screens:()=>SCREENS.map(s=>s.dataset.screen),
  clone:n=>{const e=typeof n==='string'?find(n):n&&n.el;return e?cloneEl(e):null},
  remove:n=>{const e=typeof n==='string'?find(n):n&&n.el;e&&e.remove()},
  save:store.set,load:store.get,format:fmt,pickFile,copy,
  close:()=>{const b=window.desktopBridge||window.__nativeObj;if(b&&b.closeApp)b.closeApp()},
  minimize:()=>{const b=window.desktopBridge||window.__nativeObj;if(b&&b.minimizeApp)b.minimizeApp()},
  // The EXE exposes two QWebChannel objects: desktopBridge owns window
  // controls, while native owns URL/Edge/Discord operations. Do not let the
  // existence of desktopBridge hide methods that only native provides.
  _bridge:n=>{const d=window.desktopBridge,native=window.__nativeObj;
    return d&&typeof d[n]==='function'?d:native&&typeof native[n]==='function'?native:null},
  openEdge:u=>{const b=gui._bridge('openEdge');return b?b.openEdge(u):false},
  openDiscord:()=>{const b=gui._bridge('openDiscord');return b?b.openDiscord():false},
  every:(ms,fn)=>setInterval(fn,ms),stop:id=>clearInterval(id),after:(ms,fn)=>setTimeout(fn,ms),
  open:u=>{const b=gui._bridge('openUrl');return b?b.openUrl(u):window.open(u,'_blank')},now:()=>Date.now()
};
const MUSIC={audio:new Audio(),tracks:[],index:0,folder:'',
  loadFolder(folder,done){const b=gui._bridge('scanMedia');if(!b){done&&done(0);return}b.scanMedia(folder,raw=>{let a=[];try{a=JSON.parse(raw||'[]')}catch(e){}this.tracks=a;this.folder=folder;this.index=0;if(a[0])this.audio.src=a[0].url;done&&done(a.length)})},
  prepareFolder(folder){if(!this.tracks.length||this.folder!==folder)this.loadFolder(folder)},
  playFolder(folder){if(this.tracks.length&&this.folder===folder){this.audio.play().catch(()=>{});return}this.loadFolder(folder,n=>{if(n)this.audio.play().catch(()=>{})})},
  pause(){this.audio.pause()},seek(seconds){if(this.audio.src)this.audio.currentTime=Math.max(0,Math.min(this.audio.duration||Infinity,this.audio.currentTime+seconds))},
  next(){if(this.index+1<this.tracks.length){this.index++;this.audio.src=this.tracks[this.index].url;this.audio.play().catch(()=>{})}},
  previous(){if(this.index>0){this.index--;this.audio.src=this.tracks[this.index].url;this.audio.play().catch(()=>{})}},
  current(){return this.tracks[this.index]||null}
};
MUSIC.audio.addEventListener('ended',()=>{if(MUSIC.index+1<MUSIC.tracks.length){MUSIC.index++;MUSIC.audio.src=MUSIC.tracks[MUSIC.index].url;MUSIC.audio.play().catch(()=>{})}});
window.gui.music=MUSIC;
const NAT={ready:false,q:[],cbs:{},n:0};
function bindNative(){const o=window.__nativeObj;if(!o||NAT.ready)return;NAT.o=o;
  o.analyzed.connect((id,j)=>{const f=NAT.cbs['a'+id];if(f){delete NAT.cbs['a'+id];let r;try{r=JSON.parse(j)}catch(e){r={ok:false,error:String(e)}}f(r)}});
  o.progress.connect((id,r,t,sp)=>{const f=NAT.cbs['p'+id];f&&f({received:r,total:t,speed:sp,percent:t>0?r/t*100:0})});
  o.finished.connect((id,ok,info)=>{const f=NAT.cbs['f'+id];delete NAT.cbs['p'+id];delete NAT.cbs['f'+id];f&&f(ok,info)});
  NAT.ready=true;NAT.q.splice(0).forEach(f=>f())}
window.addEventListener('guinative',bindNative);bindNative();
  window.gui.native={
  get available(){return NAT.ready},
  onReady:fn=>NAT.ready?fn():NAT.q.push(fn),
  defaultFolder:cb=>NAT.ready&&NAT.o.defaultFolder(cb),
  pickFolder:cb=>NAT.ready&&NAT.o.pickFolder(cb),
  reveal:p=>NAT.ready&&NAT.o.reveal(p),
  analyze:(url,cb)=>{if(!NAT.ready)return cb({ok:false,error:'native-unavailable'});const id='j'+(++NAT.n);NAT.cbs['a'+id]=cb;NAT.o.analyze(id,url)},
  memory:cb=>{if(typeof cb!=='function')return;if(!NAT.ready)return cb({ok:false,error:'native-unavailable'});const id='m'+(++NAT.n);NAT.cbs['a'+id]=cb;NAT.o.memoryInfo(id)},
  cpu:cb=>{if(typeof cb!=='function')return;if(!NAT.ready)return cb({ok:false,error:'native-unavailable'});const id='c'+(++NAT.n);NAT.cbs['a'+id]=cb;NAT.o.cpuInfo(id)},
  download:(url,opt,onP,onDone)=>{if(!NAT.ready){onDone&&onDone(false,'native-unavailable');return null}opt=opt||{};const id='j'+(++NAT.n);NAT.cbs['p'+id]=onP;NAT.cbs['f'+id]=onDone;NAT.o.download(id,url,opt.folder||'',opt.name||'');return id},
  cancel:id=>NAT.ready&&NAT.o.cancel(id)
};
window.print=(...a)=>console.log(...a);
document.addEventListener('click',e=>{
  const tog=e.target.closest('.tog');
  if(tog&&!e.target.closest('[data-action]'))tog.classList.toggle('on');
  const el=e.target.closest('[data-action]');if(!el)return;
  const a=el.dataset.action,v=el.dataset.value||'';
  if(a==='Show message')alertBox(v||(el.querySelector('.t')||el).textContent);
  else if(a==='Change own text'){const t=el.querySelector('.t');if(t)t.textContent=v||'Clicked!'}
  else if(a==='Open website'&&v)window.open(v,'_blank');
  else if(a==='Open browser'&&v){const q=v.split('|'),t=find(q.shift().trim());if(t){t.classList.remove('hidden');const fr=t.querySelector('iframe');if(fr)fr.src=q.join('|').trim()||'https://www.tiktok.com/';}}
  else if(a==='Go to screen')goto(v);
  else if(a==='Toggle visibility'){const t=find(v);t&&t.classList.toggle('hidden')}
  else if(a==='Show element'){const t=find(v);t&&t.classList.remove('hidden')}
  else if(a==='Hide element'){const t=find(v);t&&t.classList.add('hidden')}
  else if(a==='Play sound'||a==='Stop sound'||a==='Toggle sound'){const t=find(v),m=t&&mediaOf(t);
    if(m){if(a==='Stop sound'){m.pause();m.currentTime=+m.dataset.start||0}
      else if(a==='Play sound'){if(m.duration&&m.currentTime>=m.duration-0.05)m.currentTime=+m.dataset.start||0;m.play().catch(()=>{})}
      else m.paused?m.play().catch(()=>{}):m.pause()}}
  else if(a==='Close app')gui.close();
  else if(a==='Minimize app')gui.minimize();
});
const rng=r=>r.style.setProperty('--p',(+r.value/(+r.max||100)*100)+'%');
document.addEventListener('input',e=>{if(e.target.type==='range')rng(e.target)});
addEventListener('resize',fit);
document.querySelectorAll('input[type=range]').forEach(rng);
document.querySelectorAll('video.media,audio.media').forEach(initMedia);
document.querySelectorAll('.ap').forEach(initPlayerUI);
if(SCREENS[0])SCREENS[0].classList.add('active');
fit();
addEventListener('error',e=>console.error('Script error: '+e.message));
    document.querySelectorAll('script[type="text/gui-script"]').forEach(sc=>{
      try{
        const host=wrap(find(sc.dataset.parent||''));
        const run=()=>{
          gui.parent=host;
          new Function('gui','parent','scriptHost',sc.textContent)(gui,host,host);
        };
        // Script Host inside a button is an event script by default. Scripts that
        // explicitly register their own event remain startup scripts for backwards compatibility.
        const interactive=host&&host.el&&host.el.classList.contains('btn');
        const manualBinding=/\.(onClick|onChange|onInput|onEnter)\s*\(/.test(sc.textContent);
        if(interactive&&!manualBinding) host.onClick(run); else run();
      }catch(err){console.error('['+sc.dataset.name+'] '+err.message)}
    });
    window.__setNativeScreenFrame=(src)=>document.querySelectorAll('[data-secure]').forEach(el=>{
      let img=el.querySelector(':scope > .native-screen-frame');
      if(!img){img=document.createElement('img');img.className='native-screen-frame';img.alt='';img.style.cssText='position:absolute;inset:0;width:100%;height:100%;object-fit:cover;background:#020617;border-radius:inherit;';el.appendChild(img)}
      img.src=src;
      const v=el.querySelector(':scope > video');if(v)v.style.display='none';
    });
    window.__startAllScreenSharing=()=>document.querySelectorAll('[data-secure="screen-sharing"]').forEach(el=>{try{wrap(el).startSharing()}catch(err){console.error('ScreenSharing: '+err.message)}});
})();
"""


def _c(scale, off):
    return f"calc({round(scale * 100, 3)}% + {round(off, 2)}px)"


def _rgba(hexstr, transparency):
    h = (hexstr or "#FFFFFF").lstrip("#")
    if len(h) != 6:
        h = "FFFFFF"
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgba({r},{g},{b},{round(1 - float(transparency), 3)})"


_CTX = {"dir": None, "tc": False}
LAST_WARNINGS = []
_NEEDS_TC_V = {".mp4", ".mov", ".m4v", ".mkv", ".avi"}
_NEEDS_TC_A = {".m4a", ".aac"}


def _transcode(src, dst, video):
    """يحوّل لصيغة يشغّلها Chromium داخل EXE (WebM/Opus) باستخدام ffmpeg إن وُجد."""
    import shutil, subprocess
    ff = shutil.which("ffmpeg")
    if not ff:
        return False
    cmd = [ff, "-y", "-loglevel", "error", "-i", src]
    cmd += (["-c:v", "libvpx-vp9", "-b:v", "0", "-crf", "33", "-deadline", "realtime", "-cpu-used", "6", "-row-mt", "1", "-c:a", "libopus"] if video else ["-c:a", "libopus", "-b:a", "128k", "-vn"])
    try:
        pr = subprocess.Popen(cmd + [dst])
        try:
            from PySide6.QtWidgets import QApplication
        except Exception:
            QApplication = None
        while pr.poll() is None:
            if QApplication and QApplication.instance():
                QApplication.processEvents()
            import time; time.sleep(0.05)
        return pr.returncode == 0 and os.path.exists(dst)
    except Exception:
        return False


def media_total_size(project):
    tot = 0
    for n in project.all_nodes():
        for k in ("Image", "Video", "Audio"):
            v = n.props.get(k)
            if v and os.path.isfile(str(v)):
                tot += os.path.getsize(v)
    return tot


def _media_url(path):
    """ملف محلي → data: (مدمج) أو assets/… (مجلد)؛ رابط ويب → كما هو."""
    path = str(path or "")
    if not path:
        return ""
    if not os.path.isfile(path):
        return _esc(path) if "://" in path else ""
    if _CTX["dir"] is not None:
        import hashlib, shutil
        d = Path(_CTX["dir"]); d.mkdir(parents=True, exist_ok=True)
        base = re.sub(r"[^A-Za-z0-9._-]+", "_", os.path.basename(path))
        name = hashlib.sha1(os.path.abspath(path).encode()).hexdigest()[:8] + "_" + base
        ext = os.path.splitext(path)[1].lower()
        if _CTX.get("tc"):
            from . import webmedia
            if webmedia.needs_transcode(path):
                out, err = webmedia.to_web(path, d)
                if out:
                    return "assets/" + os.path.basename(out)
                LAST_WARNINGS.append(f"{os.path.basename(path)}: {err}")
        if not (d / name).exists():
            shutil.copy2(path, d / name)
        return "assets/" + name
    mime = mimetypes.guess_type(path)[0] or "application/octet-stream"
    return f"data:{mime};base64," + base64.b64encode(Path(path).read_bytes()).decode()


def _img_data(path):
    return _media_url(path) if path and os.path.isfile(str(path)) else ""


def _esc(s):
    return _h.escape(str(s), quote=True)


def _node_html(n, in_list):
    p, c = n.props, n.cls
    if c == "AudioPlayer" and not p.get("ShowControls"):
        # صوت نظيف: لا يوجد أي عنصر مرئي إطلاقاً — فقط <audio> مخفي يشتغل تلقائياً أو بزر/سكربت
        src = _media_url(p.get("Audio"))
        at = [f'data-name="{_esc(n.name)}"', f'id="n{n.uid}"', 'class="media"', 'preload="auto"', f'data-start="{p["StartTime"]}"',
              f'data-end="{p["EndTime"]}"', f'data-loop="{1 if p["Looped"] else 0}"', f'data-auto="{1 if p["AutoPlay"] else 0}"',
              f'data-vol="{p["Volume"]}"'] + ([f'src="{src}"'] if src else [])
        if p["Looped"] and not float(p["EndTime"]):
            at.append("loop")
        return f'<audio {" ".join(at)} style="display:none"></audio>'
    lst = n.modifier("UIListLayout")
    corner = n.modifier("UICorner")
    stroke = n.modifier("UIStroke")
    grad = n.modifier("UIGradient")
    pad = n.modifier("UIPadding")
    radius = float(corner.props["CornerRadius"]) if corner else 0
    st = []
    pos, size, anc = p["Position"], p["Size"], p["AnchorPoint"]
    if in_list:
        st.append("position:relative;flex:none")
        tr = f"rotate({p['Rotation']}deg)" if p["Rotation"] else ""
    else:
        st.append("position:absolute")
        st.append(f"left:{_c(pos[0], pos[1])};top:{_c(pos[2], pos[3])}")
        tr = ""
        if anc[0] or anc[1]:
            tr += f"translate({-anc[0] * 100}%,{-anc[1] * 100}%) "
        if p["Rotation"]:
            tr += f"rotate({p['Rotation']}deg)"
    if tr:
        st.append(f"transform:{tr.strip()}")
    st.append(f"width:{_c(size[0], size[1])};height:{_c(size[2], size[3])}")
    st.append(f"z-index:{int(p['ZIndex'])}")
    if p.get("Sticky", False):
        # Sticky children stay pinned to the top edge of a ScrollingFrame in
        # browser/EXE/APK output.  top:0 intentionally overrides the design
        # position once the element reaches the scroll viewport.
        st.append("position:sticky;top:0;z-index:1000")
    bt = float(p["BackgroundTransparency"])
    if c not in ("Slider",):
        if grad:
            st.append(f"background:linear-gradient({grad.props['Rotation']}deg,"
                      f"{_rgba(grad.props['Color0'], bt)},{_rgba(grad.props['Color1'], bt)})")
        elif bt < 1:
            st.append(f"background:{_rgba(p['BackgroundColor3'], bt)}")
    r = radius or (999 if c == "ProgressBar" else 0)
    if r:
        st.append(f"border-radius:{r}px")
    if c == "TextButton" and p.get("Image"):
        image_data = _img_data(p.get("Image"))
        if image_data:
            fit = {"Fit": "contain", "Crop": "cover", "Stretch": "100% 100%"}.get(p.get("ScaleType"), "contain")
            st.append(f"background-image:url('{image_data}');background-size:{fit};background-position:center;background-repeat:no-repeat")
    if c == "ScrollingFrame":
        st.append(f"--scrollbar-thumb:{p.get('ScrollBarColor', '#94A3B8')};--scrollbar-track:{p.get('ScrollBarTrackColor', '#334155')};")
        st.append(f"--scrollbar-thickness:{max(2, min(32, int(p.get('ScrollBarThickness', 10))))}px;scrollbar-width:auto;overflow:auto")
    stroke_overlay = ""
    if stroke and float(stroke.props["Thickness"]) > 0:
        sh = f"inset 0 0 0 {stroke.props['Thickness']}px {_rgba(stroke.props['Color'], stroke.props['Transparency'])}"
        stroke_gradient = stroke.modifier("UIGradient")
        if stroke_gradient:
            rot = float(stroke_gradient.props.get("Rotation", 90))
            c0 = _rgba(stroke_gradient.props.get("Color0", "#00F2EA"), stroke.props.get("Transparency", 0))
            c1 = _rgba(stroke_gradient.props.get("Color1", "#FF0050"), stroke.props.get("Transparency", 0))
            # Mask the overlay so only the border ring remains visible.
            gradient = (f"linear-gradient({rot}deg,{c0},{c1})")
            t = float(stroke.props["Thickness"])
            stroke_overlay = (f'<div style="position:absolute;inset:0;border-radius:inherit;pointer-events:none;z-index:2147483000;'
                              f'padding:{t}px;background:{gradient};-webkit-mask:linear-gradient(#fff 0 0) content-box,linear-gradient(#fff 0 0);'
                              f'-webkit-mask-composite:xor;mask-composite:exclude"></div>')
        elif c == "ScrollingFrame":
            st.append(f"box-shadow:{sh}")
        else:   # طبقة فوق المحتوى حتى تظهر الحدود فوق الفيديو والصور
            stroke_overlay = f'<div style="position:absolute;inset:0;border-radius:inherit;pointer-events:none;z-index:2147483000;box-shadow:{sh}"></div>'
    if c in TEXT_CLASSES:
        st.append(f"color:{p['TextColor3']};font-size:{int(p['TextSize'])}px;"
                  f"font-family:'{p['Font']}',system-ui,sans-serif;font-weight:{700 if p['Bold'] else 400}")
    if (p.get("ClipsDescendants") or c == "ScrollingFrame") and not (pad or lst):
        st.append("overflow:" + ("auto" if c == "ScrollingFrame" else "hidden"))
    if r and c != "ScrollingFrame" and (p.get("ClipsDescendants") or c in ("ScrollingFrame", "VideoFrame", "ImageLabel", "ImageButton", "WebView", "ProgressBar")):
        st.append("overflow:hidden")
    cls_attr = ["o"]
    attrs = [f'data-name="{_esc(n.name)}"', f'id="n{n.uid}"']
    if radius:
        attrs.append(f'data-gui-radius="{radius}"')
    if stroke and float(stroke.props["Thickness"]) > 0:
        attrs.append(f'data-gui-stroke-width="{float(stroke.props["Thickness"])}"')
        attrs.append(f'data-gui-stroke-color="{_esc(stroke.props["Color"])}"')
    if not p["Visible"]:
        cls_attr.append("hidden")
    if c in CLICKABLE and p.get("Action", "None") != "None":
        cls_attr.append("btn")
        attrs += [f'data-action="{_esc(p["Action"])}"', f'data-value="{_esc(p.get("ActionValue", ""))}"']
    elif c in CLICKABLE:
        cls_attr.append("btn")

    inner = ""
    align = {"Left": "flex-start", "Center": "center", "Right": "flex-end"}.get(p.get("TextXAlignment"), "center")
    if c == "ScreenSharing":
        inner = '<video playsinline muted></video>'
        cls_attr.append("secure-widget")
        attrs.append('data-secure="screen-sharing"')
        attrs.append(f'data-capture-audio="{1 if p.get("CaptureAudio") else 0}"')
    elif c == "RemoteDesktop":
        inner = '<div class="secure-icon"></div>'
        cls_attr.append("secure-widget")
        attrs.append('data-secure="remote-desktop"')
        attrs += [f'data-signal-url="{_esc(p.get("SignalUrl", ""))}"', f'data-room-id="{_esc(p.get("RoomId", ""))}"',
                  f'data-ice-servers="{_esc(p.get("IceServers", "[]"))}"', f'data-remote-mode="{_esc(p.get("RemoteMode", "WebRTC"))}"']
    elif c in ("TextLabel", "TextButton"):
        ws = "" if p.get("TextWrapped", True) else ";white-space:pre"
        inner = f'<span class="t" dir="auto" style="justify-content:{align}{ws}">{_esc(p["Text"])}</span>'
    elif c == "TextBox":
        if p.get("MultiLine"):
            inner = (f'<textarea class="f" dir="auto" placeholder="{_esc(p["PlaceholderText"])}" '
                     f'style="text-align:{p["TextXAlignment"].lower()}">{_esc(p["Text"])}</textarea>')
        else:
            inner = (f'<input class="f" dir="auto" placeholder="{_esc(p["PlaceholderText"])}" value="{_esc(p["Text"])}" '
                     f'style="text-align:{p["TextXAlignment"].lower()}">')
    elif c in IMAGE_CLASSES:
        fit = {"Fit": "contain", "Crop": "cover", "Stretch": "fill"}[p["ScaleType"]]
        src = _img_data(p["Image"])
        if src:
            inner = (f'<img src="{src}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:{fit};'
                     f'opacity:{1 - float(p["ImageTransparency"])};border-radius:{radius}px;pointer-events:none">')
    elif c == "VideoFrame":
        src = _media_url(p.get("Video"))
        if True:
            fit = {"Fit": "contain", "Crop": "cover", "Stretch": "fill"}.get(p.get("ScaleType", "Fit"), "contain")
            at = ['class="media vid"'] + ([f'src="{src}"'] if src else []) + ["playsinline", 'preload="metadata"', f'data-start="{p["StartTime"]}"',
                  f'data-end="{p["EndTime"]}"', f'data-loop="{1 if p["Looped"] else 0}"',
                  f'data-auto="{1 if p["Playing"] else 0}"', f'data-vol="{p["Volume"]}"']
            if p["Controls"]: at.append("controls")
            if p["Muted"]: at.append("muted")
            if p["Looped"] and not float(p["EndTime"]): at.append("loop")
            inner = (f'<video {" ".join(at)} style="position:absolute;inset:0;width:100%;height:100%;'
                     f'object-fit:{fit};background:#000"></video>')
        else:
            st.append("background:#05070B")
    elif c == "AudioPlayer":
        src = _media_url(p.get("Audio"))
        title = _esc(p.get("Title") or (os.path.basename(str(p.get("Audio"))) if p.get("Audio") else ""))
        at = ['class="media"', f'src="{src}"', 'preload="metadata"', f'data-start="{p["StartTime"]}"', f'data-end="{p["EndTime"]}"',
              f'data-loop="{1 if p["Looped"] else 0}"', f'data-auto="{1 if p["AutoPlay"] else 0}"', f'data-vol="{p["Volume"]}"']
        if p["Looped"] and not float(p["EndTime"]): at.append("loop")
        ui = ""
        if p["ShowControls"]:
            ui = (f'<div class="ap" style="color:{p["TextColor3"]};--c:{p["AccentColor3"]}"><button class="ap-play" '
                  f'style="background:{p["AccentColor3"]}"></button><div class="ap-mid"><div class="ap-title" dir="auto">{title}</div>'
                  f'<input class="ap-seek" type="range" min="0" max="1000" value="0"></div><span class="ap-time">0:00 / 0:00</span></div>')
        inner = f'<audio {" ".join(at)}></audio>{ui}'
        st.append("overflow:hidden")
    elif c == "WebView":
        inner = (f'<iframe class="web" src="{_esc(p.get("Url", ""))}" referrerpolicy="no-referrer" allow="fullscreen" '
                 f'sandbox="allow-scripts allow-same-origin allow-forms allow-popups allow-downloads"></iframe>')
        st.append("overflow:hidden")
    elif c == "Toggle":
        cls_attr += ["tog"] + (["on"] if p.get("Checked") else []) + (["r"] if p["TextXAlignment"] == "Right" else [])
        st.append("padding:0 2px")
        inner = (f'<span class="box"></span><span class="lbl" dir="auto" '
                 f'style="text-align:{"right" if p["TextXAlignment"] == "Right" else "left"}">{_esc(p["Text"])}</span>')
    elif c == "Slider":
        inner = (f'<input class="f" type="range" min="0" max="100" value="{p["Value"]}" '
                 f'style="--c:{p["BackgroundColor3"]}">')
    elif c == "ProgressBar":
        cls_attr.append("pb")
        st.append("overflow:hidden")
        inner = f'<i style="width:{p["Value"]}%;background:{p["FillColor3"]}"></i>'
    elif c == "Dropdown":
        opts = "".join(f"<option>{_esc(o.strip())}</option>" for o in str(p["Text"]).split(",") if o.strip())
        inner = f'<select class="f" dir="auto">{opts}</select>'

    kids = [k for k in n.children if k.cls in GUI_OBJECTS]
    if lst:
        kids.sort(key=lambda k: k.props.get("LayoutOrder", 0))
    kid_html = "".join(_node_html(k, bool(lst)) for k in kids)
    canvas_h = p.get("CanvasHeight")
    if c == "ScrollingFrame" and canvas_h is None:
        canvas_h = (p.get("CanvasSize") or [0, 0, 0, 0])[3]
    if c == "ScrollingFrame" and float(canvas_h or 0) > 0:
        kid_html += f'<div style="position:absolute;left:0;top:0;width:1px;height:{float(canvas_h)}px;pointer-events:none"></div>'
    if pad or lst:
        l, t, rr, b = (pad.props[k] for k in ("Left", "Top", "Right", "Bottom")) if pad else (0, 0, 0, 0)
        ist = f"left:{l}px;top:{t}px;right:{rr}px;bottom:{b}px"
        if lst:
            vert = lst.props["FillDirection"] == "Vertical"
            al = {"Start": "flex-start", "Center": "center", "End": "flex-end"}[lst.props["Alignment"]]
            ist += (f";display:flex;flex-direction:{'column' if vert else 'row'};gap:{lst.props['Padding']}px;"
                    f"align-items:{al}")
        if c == "ScrollingFrame":
            ist += ";overflow:auto"
        elif p.get("ClipsDescendants"):
            ist += ";overflow:hidden"
        kid_html = f'<div class="in" style="{ist}">{kid_html}</div>'
    return f'<div class="{" ".join(cls_attr)}" {" ".join(attrs)} style="{";".join(st)}">{inner}{kid_html}{stroke_overlay}</div>'


def build_html(project, title=None, start=None, assets_dir=None, transcode=False):
    _CTX["dir"], _CTX["tc"] = assets_dir, transcode
    LAST_WARNINGS.clear()
    try:
        return _build_html(project, title, start)
    finally:
        _CTX["dir"], _CTX["tc"] = None, False


def _stage_imported_runtime(source, assets_dir, screen_name):
    """Copy a selected local web app's complete relative-resource folder into output assets."""
    source = Path(source)
    if not source.is_file():
        return ""
    if not assets_dir:
        return source.resolve().as_uri()
    base = source.parent.resolve()
    destination = Path(assets_dir) / "imported_runtime" / safe_name(screen_name)
    if destination.exists():
        shutil.rmtree(destination, ignore_errors=True)
    destination.mkdir(parents=True, exist_ok=True)
    skip_dirs = {"node_modules", ".git", "__pycache__", ".next", ".nuxt", ".cache", "venv", ".venv"}
    sensitive = {".env", ".npmrc", ".pypirc", "credentials.json", "secrets.json", "id_rsa", "id_ed25519"}
    sensitive_ext = {".pem", ".key", ".p12", ".pfx", ".jks", ".keystore"}
    total, count = 0, 0
    try:
        for current, dirs, files in os.walk(base):
            dirs[:] = sorted(d for d in dirs if d not in skip_dirs and not d.startswith("."))
            rel = Path(current).relative_to(base)
            for filename in sorted(files):
                src = Path(current) / filename
                if filename.lower() in sensitive or src.suffix.lower() in sensitive_ext or filename.lower().startswith(".env."):
                    continue
                try:
                    if src.is_symlink() or not src.is_file():
                        continue
                    size = src.stat().st_size
                    if size > 100 * 1024 * 1024 or total + size > 250 * 1024 * 1024 or count >= 10000:
                        continue
                    dst = destination / rel / filename
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(src, dst)
                    if src.suffix.lower() in (".html", ".htm", ".css", ".js", ".mjs") and size <= 20 * 1024 * 1024:
                        _rewrite_imported_asset_urls(dst)
                    total += size
                    count += 1
                except OSError:
                    continue
        staged_page = destination / source.name
        if not staged_page.is_file():
            return ""
        return "assets/imported_runtime/" + safe_name(screen_name) + "/" + source.name
    except OSError:
        return ""


def _rewrite_imported_asset_urls(path):
    """Make common root-relative static references stay inside the staged application folder."""
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return
    text = re.sub(r"(<base\b[^>]*\bhref\s*=\s*['\"])/(['\"])", r"\1./\2", text, flags=re.I)
    text = re.sub(r"(\b(?:src|href|poster)\s*=\s*['\"])/(?!/)", r"\1./", text, flags=re.I)
    text = re.sub(r"(url\(\s*['\"]?)/(?!/)", r"\1./", text, flags=re.I)
    static_dirs = r"(?:assets|static|images|img|fonts|media|scripts|styles|css|js)/"
    text = re.sub(r"(['\"])/(" + static_dirs + r")", r"\1./\2", text, flags=re.I)
    try:
        path.write_text(text, encoding="utf-8")
    except OSError:
        pass


def _build_html(project, title=None, start=None):
    screens = []
    scripts = []
    order = list(project.screens)
    if start:
        order.sort(key=lambda s: s.name != start)
    for s in order:
        w, h = int(s.props["Width"]), int(s.props["Height"])
        kids = "".join(_node_html(k, False) for k in s.children if k.cls in GUI_OBJECTS)
        runtime_url = ""
        if s.props.get("PlayImportedRuntime", False):
            runtime_path = s.props.get("ImportedRuntimePath", "")
            if runtime_path:
                runtime_url = _stage_imported_runtime(runtime_path, _CTX.get("dir"), s.name)
                if not runtime_url:
                    LAST_WARNINGS.append(f"لم أتمكن من تجهيز ملفات تطبيق الويب المحلي للشاشة {s.name}.")
            else:
                runtime_url = s.props.get("ImportedRuntimeUrl", "")
        if runtime_url:
            kids += (f'<iframe class="imported-runtime" title="Imported application" src="{_esc(runtime_url)}" '
                     'sandbox="allow-scripts allow-same-origin allow-forms allow-popups allow-downloads" '
                     'referrerpolicy="no-referrer" style="position:absolute;inset:0;width:100%;height:100%;'
                     'border:0;z-index:2147483500;background:#fff"></iframe>')
        screens.append(f'<div class="screen" data-screen="{_esc(s.name)}" data-w="{w}" data-h="{h}" '
                       f'style="background:{s.props["BackgroundColor3"]}">{kids}</div>')
        for n in s.walk():
            if n.cls == "LocalScript" and n.props.get("Enabled", True) and n.props.get("Language", "JavaScript") == "JavaScript":
                src = str(n.props.get("Source", "")).replace("</script", "<\\/script")
                parent_name = n.parent.name if n.parent and n.parent.cls in GUI_OBJECTS else ""
                scripts.append(f'<script type="text/gui-script" data-name="{_esc(n.name)}" data-parent="{_esc(parent_name)}">{src}</script>')
    bg = order[0].props["BackgroundColor3"] if order else "#000"
    t = _esc(title or project.settings.get("AppTitle", "App"))
    return ("<!doctype html><html><head><meta charset=\"utf-8\">"
            "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no,viewport-fit=cover\">"
            f"<title>{t}</title><style>{CSS.replace('__BG__', bg)}</style></head><body>"
            f"<div id=\"stage\">{''.join(screens)}<div id=\"modal\"><div><p></p><button>OK</button></div></div></div>"
            f"{''.join(scripts)}<script>{JS}</script></body></html>")


# ------------------------- EXE -------------------------
def safe_name(s):
    """Make a usable output name while preserving Unicode letters, including Arabic."""
    clean = re.sub(r"[^\w.-]+", "_", str(s), flags=re.UNICODE).strip("._-")
    return clean or "MyApp"


def convert_app_icon(source, ico_path=None, png_path=None):
    """Convert a user-selected image to Windows multi-size ICO and/or square PNG."""
    from PIL import Image, ImageOps
    with Image.open(source) as original:
        image = ImageOps.contain(original.convert("RGBA"), (1024, 1024), Image.Resampling.LANCZOS)
        canvas = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
        canvas.alpha_composite(image, ((1024-image.width)//2, (1024-image.height)//2))
        if ico_path:
            canvas.save(ico_path, format="ICO", sizes=[(16,16),(24,24),(32,32),(48,48),(64,64),(128,128),(256,256)])
        if png_path:
            Path(png_path).parent.mkdir(parents=True, exist_ok=True)
            canvas.save(png_path, format="PNG", optimize=True)
    return True


def write_exe_project(project, outdir, icon_path=None, app_name=None):
    # Windows export: transparent frameless window with app-controlled buttons.
    out = Path(outdir)
    title = str(app_name or project.settings.get("AppTitle", "App")).strip() or "App"
    (out / "www").mkdir(parents=True, exist_ok=True)
    page = build_html(project, title=title, assets_dir=out / "www" / "assets", transcode=True)
    page = page.replace("</style>", "html,body,#stage,.screen{background:transparent!important;background-color:transparent!important;}\n</style>", 1)
    page = re.sub(r'style=\"background:#[0-9A-Fa-f]{6}\"', 'style=\"background:transparent\"', page)
    from .native import qwebchannel_js
    page = page.replace("</head>", "<script>" + qwebchannel_js() + "</script></head>", 1)
    desktop_script = r'''<script>
(function(){
  function setup(){
    if(typeof QWebChannel==='undefined'||!window.qt||!qt.webChannelTransport)return;
    new QWebChannel(qt.webChannelTransport,function(ch){window.desktopBridge=ch.objects.desktopBridge;window.__nativeObj=ch.objects.native;window.dispatchEvent(new Event('guinative'));});
  }
  setup();
  document.addEventListener('click',function(e){
    let el=e.target.closest('[data-name="X"],[data-name="TextButton2"]');
    if(!el){
      const candidate=e.target.closest('.o.btn');
      const label=candidate&&candidate.querySelector('.t');
      // A user button may also be labelled "-". Do not turn it into a
      // window-minimize control when it has a GUI Studio LocalScript.
      const hasUserScript=candidate&&[...document.querySelectorAll('script[type="text/gui-script"]')]
        .some(sc=>sc.dataset.parent===candidate.dataset.name);
      if(label&&['-','−','–'].includes(label.textContent.trim())&&!hasUserScript) el=candidate;
    }
    if(!el||!window.desktopBridge)return;
    e.preventDefault();e.stopImmediatePropagation();
    if(el.dataset.name==='X')window.desktopBridge.closeApp();
    else window.desktopBridge.minimizeApp();
  },true);
  document.addEventListener('mousedown',function(e){
    if(e.button!==0||!window.desktopBridge)return;
    const t=e.target;
    if(t.closest('button,input,select,textarea,a,.btn,.tog,[data-action],video'))return;
    const blank=t.closest('.o')||t.classList.contains('screen')||t.id==='stage';
    if(blank){e.preventDefault();window.desktopBridge.startWindowDrag();}
  },true);
  // TikTok's full website cannot be embedded in an iframe. In the EXE,
  // replace only full TikTok pages with a native top-level QWebEngineView
  // positioned over the same GUI Studio WebView rectangle. Official player
  // URLs remain regular iframe embeds.
  const nativeTikTok = new Map();
  function isFullTikTok(u){
    try{
      const x=new URL(u,location.href), host=x.hostname.toLowerCase();
      return (host==='tiktok.com'||host.endsWith('.tiktok.com')) &&
        !x.pathname.startsWith('/player/v1/') &&
        !x.pathname.startsWith('/static/profile-video');
    }catch(_){return false}
  }
  function syncNativeTikTok(){
    if(!window.desktopBridge)return;
    const live=new Set();
    document.querySelectorAll('.o').forEach(el=>{
      const fr=el.querySelector(':scope > iframe');
      if(!fr)return;
      if(!isFullTikTok(fr.src)){fr.style.visibility='visible';return;}
      const name=el.dataset.name||''; if(!name)return;
      const r=fr.getBoundingClientRect(),owner=el.dataset.guiRadius||el.dataset.guiStrokeWidth?el:(el.parentElement&&((el.parentElement.dataset.guiRadius||el.parentElement.dataset.guiStrokeWidth)?el.parentElement:el));
      const cs=getComputedStyle(owner),scale=r.width/Math.max(1,owner.offsetWidth||r.width);
      const radius=(parseFloat(owner.dataset.guiRadius)||parseFloat(cs.borderTopLeftRadius)||0)*scale;
      const strokeWidth=(parseFloat(owner.dataset.guiStrokeWidth)||parseFloat(cs.borderTopWidth)||0)*scale;
      const strokeColor=owner.dataset.guiStrokeColor||cs.borderTopColor||'transparent';
      if(r.width<2||r.height<2)return;
      live.add(name); fr.style.visibility='hidden';
      window.desktopBridge.showEmbeddedWebView(name,fr.src,r.left,r.top,r.width,r.height,radius,strokeWidth,strokeColor);
    });
    nativeTikTok.forEach((_,name)=>{if(!live.has(name)){window.desktopBridge.hideEmbeddedWebView(name);nativeTikTok.delete(name)}});
    live.forEach(name=>nativeTikTok.set(name,true));
  }
  window.addEventListener('resize',syncNativeTikTok);
  window.addEventListener('scroll',syncNativeTikTok,true);
  new MutationObserver(syncNativeTikTok).observe(document.body,{subtree:true,attributes:true,attributeFilter:['src','style','class']});
  setInterval(syncNativeTikTok,500);
  setTimeout(syncNativeTikTok,300);
  const grips=[
    ['n','top:0;left:12px;right:12px;height:7px;cursor:ns-resize'],
    ['s','bottom:0;left:12px;right:12px;height:7px;cursor:ns-resize'],
    ['e','right:0;top:12px;bottom:12px;width:7px;cursor:ew-resize'],
    ['w','left:0;top:12px;bottom:12px;width:7px;cursor:ew-resize'],
    ['ne','top:0;right:0;width:14px;height:14px;cursor:nesw-resize'],
    ['nw','top:0;left:0;width:14px;height:14px;cursor:nwse-resize'],
    ['se','bottom:0;right:0;width:14px;height:14px;cursor:nwse-resize'],
    ['sw','bottom:0;left:0;width:14px;height:14px;cursor:nesw-resize']
  ];
  grips.forEach(function(g){
    const el=document.createElement('div');
    el.style.cssText='position:fixed;z-index:1000000;background:transparent;'+g[1];
    el.addEventListener('mousedown',function(e){
      if(e.button!==0||!window.desktopBridge)return;
      e.preventDefault();e.stopPropagation();window.desktopBridge.startWindowResize(g[0]);
    });
    document.body.appendChild(el);
  });
})();
</script>'''
    page = page.replace("</body>", desktop_script + "</body>")
    (out / "www" / "index.html").write_text(page, encoding="utf-8")
    if icon_path and Path(icon_path).is_file():
        # The caller may already have created the icon inside ``out``.
        # Copying a file onto itself raises WinError 32 on Windows because
        # the temporary ICO can still be held by the image/packaging stack.
        icon_src = Path(icon_path).resolve()
        icon_dst = (out / "app_icon.ico").resolve()
        if icon_src != icon_dst:
            shutil.copy2(icon_src, icon_dst)

    s0 = project.screens[0]
    w, h = int(s0.props["Width"]), int(s0.props["Height"])
    w, h = max(420, min(w, 1600)), max(320, min(h, 1100))
    app_py = r'''import os, sys, ctypes
from PySide6.QtCore import QObject, Slot, Qt, QUrl, QRectF
from PySide6.QtGui import QIcon, QPainterPath, QRegion
from PySide6.QtWidgets import QApplication, QMainWindow
from PySide6.QtWebChannel import QWebChannel
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWebEngineCore import QWebEngineSettings
from native_bridge import NativeBridge
from local_server import AppServer

DESKTOP_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36 GUIStudio"
MOBILE_UA = "Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Mobile Safari/537.36"

def resource_path(path):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, path)

def set_windows_app_id(app_id):
    if sys.platform == "win32":
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(app_id)
        except Exception:
            pass

class DesktopBridge(QObject):
    def __init__(self, window):
        super().__init__()
        self.window = window
        self.embedded_views = {}

    @Slot()
    def closeApp(self):
        self.window.close()

    @Slot()
    def minimizeApp(self):
        self.window.showMinimized()

    @Slot()
    def startWindowDrag(self):
        handle = self.window.windowHandle()
        if handle:
            handle.startSystemMove()

    @Slot(str)
    def startWindowResize(self, direction):
        handle = self.window.windowHandle()
        if not handle:
            return
        edges = {
            "n": Qt.Edge.TopEdge, "s": Qt.Edge.BottomEdge,
            "e": Qt.Edge.RightEdge, "w": Qt.Edge.LeftEdge,
            "ne": Qt.Edge.TopEdge | Qt.Edge.RightEdge,
            "nw": Qt.Edge.TopEdge | Qt.Edge.LeftEdge,
            "se": Qt.Edge.BottomEdge | Qt.Edge.RightEdge,
            "sw": Qt.Edge.BottomEdge | Qt.Edge.LeftEdge,
        }.get(direction)
        if edges:
            handle.startSystemResize(edges)

    @Slot(str, str, float, float, float, float, float, float, str)
    def showEmbeddedWebView(self, key, url, x, y, width, height, radius=0, stroke_width=0, stroke_color="transparent"):
        """Show a real top-level web page over a GUI Studio WebView slot.

        This is used for sites such as TikTok that intentionally refuse to
        render their full website in an iframe. The generated HTML still owns
        the slot and reports its rectangle; Qt owns the navigable page.
        """
        if not isinstance(url, str) or not url.lower().startswith(("http://", "https://")):
            return
        view = self.embedded_views.get(key)
        if view is None:
            view = QWebEngineView(self.window.view)
            view.settings().setAttribute(QWebEngineSettings.WebAttribute.PlaybackRequiresUserGesture, False)
            view.settings().setAttribute(QWebEngineSettings.WebAttribute.FullScreenSupportEnabled, True)
            view.page().setAudioMuted(False)
            self.embedded_views[key] = view
        view.setGeometry(max(0, int(x)), max(0, int(y)), max(2, int(width)), max(2, int(height)))
        radius = max(0, int(radius))
        stroke_width = max(0, int(stroke_width))
        view.page().profile().setHttpUserAgent(MOBILE_UA if width <= 500 else DESKTOP_UA)
        view.setStyleSheet(
            f"QWebEngineView{{border:{stroke_width}px solid {stroke_color};"
            f"border-radius:{radius}px;background:#000;}}"
        )
        mask_path = QPainterPath()
        mask_path.addRoundedRect(QRectF(view.rect()), float(radius), float(radius))
        view.setMask(QRegion(mask_path.toFillPolygon().toPolygon()))
        if view.property("embeddedUrl") != url:
            view.setProperty("embeddedUrl", url)
            view.load(QUrl(url))
        view.raise_()
        view.show()

    @Slot(str)
    def hideEmbeddedWebView(self, key):
        view = self.embedded_views.pop(key, None)
        if view is not None:
            view.deleteLater()

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(__TITLE__)
        icon = resource_path("app_icon.ico")
        if os.path.isfile(icon):
            self.setWindowIcon(QIcon(icon))
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Window)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setStyleSheet("QMainWindow{background:transparent;border:0;}")
        self.resize(__WIDTH__, __HEIGHT__)
        self.setMinimumSize(320, 240)
        self.view = QWebEngineView(self)
        self.view.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.view.setStyleSheet("QWebEngineView{background:transparent;border:0;} QWidget{background:transparent;}")
        self.view.page().setBackgroundColor(Qt.GlobalColor.transparent)
        self.view.settings().setAttribute(QWebEngineSettings.WebAttribute.ShowScrollBars, False)
        self.setCentralWidget(self.view)
        self.channel = QWebChannel(self.view.page())
        self.bridge = DesktopBridge(self)
        self.channel.registerObject("desktopBridge", self.bridge)
        self.native = NativeBridge(self)
        self.channel.registerObject("native", self.native)
        self.view.settings().setAttribute(QWebEngineSettings.WebAttribute.PlaybackRequiresUserGesture, False)
        self.view.settings().setAttribute(QWebEngineSettings.WebAttribute.FullScreenSupportEnabled, True)
        self.view.page().setAudioMuted(False)
        self.view.page().setWebChannel(self.channel)
        self.server = AppServer(resource_path("www"), __TITLE__)
        self.view.load(QUrl(self.server.url()))

    def closeEvent(self, event):
        for view in list(self.bridge.embedded_views.values()):
            view.deleteLater()
        self.bridge.embedded_views.clear()
        try:
            self.server.stop()
        except Exception:
            pass
        super().closeEvent(event)

if __name__ == "__main__":
    os.environ.setdefault("QTWEBENGINE_DISABLE_SANDBOX", "1")
    app = QApplication(sys.argv)
    app.setApplicationName(__TITLE__)
    app.setWindowIcon(QIcon(resource_path("app_icon.ico")))
    set_windows_app_id("GUIStudio." + __PACKAGE_ID__)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
'''
    package_id = safe_name(project.settings.get("PackageId", title))
    # Keep every user/project value a valid Python literal in the generated
    # launcher.  An unquoted default such as com.example.myapp is parsed as
    # a chain of Python names and causes ``NameError: name 'com' is not defined``.
    app_py = (app_py.replace("__TITLE__", json.dumps(title, ensure_ascii=False)).replace("__WIDTH__", str(w))
              .replace("__HEIGHT__", str(h)).replace("__PACKAGE_ID__", json.dumps(package_id, ensure_ascii=False)))
    (out / "app.py").write_text(app_py, encoding="utf-8")
    import shutil as _sh
    _sh.copyfile(Path(__file__).with_name("native.py"), out / "native_bridge.py")
    _sh.copyfile(Path(__file__).with_name("local_server.py"), out / "local_server.py")
    _sh.copyfile(Path(__file__).with_name("webmedia.py"), out / "webmedia.py")
    (out / "requirements.txt").write_text("PySide6>=6.7\nPyInstaller>=6.0\nimageio-ffmpeg>=0.5\n", encoding="utf-8")
    name = safe_name(title)
    build_cmd = (
        "@echo off\r\nsetlocal\r\ncd /d \"%~dp0\"\r\n"
        "py -m pip install --upgrade pip\r\nif errorlevel 1 goto failed\r\n"
        "py -m pip install -r requirements.txt\r\nif errorlevel 1 goto failed\r\n"
        f"py -m PyInstaller --noconfirm --clean --windowed --onedir --name {name} "
        "--collect-all PySide6 --collect-all shiboken6 --hidden-import webmedia --add-data \"www;www\" "
        + ("--add-data \"app_icon.ico;.\" " if icon_path else "") + "app.py\r\n"
        "if errorlevel 1 goto failed\r\n"
        f"echo Done: dist\\{name}\\{name}.exe\r\npause\r\nexit /b 0\r\n"
        ":failed\r\necho Build failed. Copy the error log and send it for troubleshooting.\r\npause\r\nexit /b 1\r\n"
    )
    (out / "build_exe.bat").write_text(build_cmd, encoding="utf-8")
    return name


def exe_attempts(outdir, name, onefile=True, icon_path=None):
    """محاولتان لبناء ملف EXE واحد: الأولى خفيفة (أسرع وأصغر)، والثانية احتياطية بتجميع كامل PySide6."""
    py = sys.executable if not getattr(sys, "frozen", False) else "python"
    sep = ";" if os.name == "nt" else ":"
    mode = "--onefile" if onefile else "--onedir"
    base = ["-m", "PyInstaller", "--noconfirm", "--clean", "--windowed", mode, "--name", name,
            "--add-data", f"www{sep}www", "--hidden-import", "PySide6.QtWebEngineCore", "--hidden-import", "PySide6.QtWebEngineWidgets",
            "--hidden-import", "PySide6.QtWebChannel", "--hidden-import", "PySide6.QtNetwork", "--hidden-import", "webmedia"]
    if icon_path:
        base += ["--icon", str(icon_path)]
        base += ["--add-data", f"{icon_path}{sep}."]
    install = (py, ["-m", "pip", "install", "PySide6>=6.7", "pyinstaller", "imageio-ffmpeg>=0.5"])
    return [[install, (py, base + ["app.py"])],
            [(py, base + ["--collect-all", "PySide6", "--collect-all", "shiboken6", "app.py"])]]


def exe_commands(outdir, name, onefile=False, icon_path=None):
    py = sys.executable if not getattr(sys, "frozen", False) else "python"
    sep = ";" if os.name == "nt" else ":"
    cmd = [
        (py, ["-m", "pip", "install", "PySide6>=6.7", "pyinstaller", "imageio-ffmpeg>=0.5"]),
        (py, ["-m", "PyInstaller", "--noconfirm", "--clean", "--windowed", "--onefile" if onefile else "--onedir", "--name", name,
              "--collect-all", "PySide6", "--collect-all", "shiboken6", "--hidden-import", "webmedia", "--add-data", f"www{sep}www", "app.py"]),
    ]
    if icon_path:
        cmd[1][1][2:2] = ["--icon", str(icon_path)]
        cmd[1][1] += ["--add-data", f"{icon_path}{sep}."]
    return cmd


# ------------------------- Android -------------------------
WORKFLOW = """name: Build APK
on: [push, workflow_dispatch]
jobs:
  apk:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with: { node-version: 20 }
      - uses: actions/setup-java@v4
        with: { distribution: temurin, java-version: 17 }
      - uses: actions/setup-python@v5
        with: { python-version: '3.x' }
      - run: python -m pip install Pillow
      - run: npm install
      - run: npx cap add android
      - run: python apply_icon.py
      - run: npx cap sync android
      - run: cd android && chmod +x gradlew && ./gradlew assembleDebug
      - uses: actions/upload-artifact@v4
        with:
          name: app-debug-apk
          path: android/app/build/outputs/apk/debug/app-debug.apk
"""


def write_android_project(project, outdir, icon_path=None):
    out = Path(outdir)
    (out / "www").mkdir(parents=True, exist_ok=True)
    (out / ".github" / "workflows").mkdir(parents=True, exist_ok=True)
    (out / "www" / "index.html").write_text(build_html(project, assets_dir=out / "www" / "assets"), encoding="utf-8")
    if icon_path:
        convert_app_icon(icon_path, png_path=out / "assets" / "app-icon.png")
        (out / "apply_icon.py").write_text('''from pathlib import Path\nfrom PIL import Image\nroot=Path("android/app/src/main/res")\nsizes={"mipmap-mdpi":48,"mipmap-hdpi":72,"mipmap-xhdpi":96,"mipmap-xxhdpi":144,"mipmap-xxxhdpi":192}\nsource=Image.open("assets/app-icon.png").convert("RGBA")\nfor folder,size in sizes.items():\n d=root/folder\n if d.exists():\n  image=source.resize((size,size),Image.Resampling.LANCZOS)\n  for name in ("ic_launcher.png","ic_launcher_round.png","ic_launcher_foreground.png"):\n   if (d/name).exists(): image.save(d/name)\n''', encoding="utf-8")
    else:
        (out / "apply_icon.py").write_text('print("Using the default Android launcher icon.")\n', encoding="utf-8")
    st = project.settings
    pkg = st.get("PackageId", "com.example.myapp")
    (out / "package.json").write_text(json.dumps({
        "name": safe_name(st.get("AppTitle", "app")).lower(), "version": st.get("Version", "1.0.0"),
        "private": True,
        "dependencies": {"@capacitor/core": "^6.0.0", "@capacitor/android": "^6.0.0"},
        "devDependencies": {"@capacitor/cli": "^6.0.0"}}, indent=2), encoding="utf-8")
    (out / "capacitor.config.json").write_text(json.dumps({
        "appId": pkg, "appName": st.get("AppTitle", "App"), "webDir": "www",
        "android": {"allowMixedContent": False}}, indent=2), encoding="utf-8")
    (out / ".github" / "workflows" / "build-apk.yml").write_text(WORKFLOW, encoding="utf-8")
    icon_step = "python apply_icon.py\r\n" if icon_path else ""
    (out / "build_apk.bat").write_text(
        "@echo off\r\ncall npm install\r\ncall npx cap add android\r\n" + icon_step + "call npx cap sync android\r\n"
        "cd android\r\ncall gradlew.bat assembleDebug\r\n"
        "echo.\r\necho APK: android\\app\\build\\outputs\\apk\\debug\\app-debug.apk\r\npause\r\n", encoding="utf-8")
    icon_step_sh = "python3 apply_icon.py && " if icon_path else ""
    (out / "build_apk.sh").write_text(
        "#!/bin/sh\nnpm install && npx cap add android && " + icon_step_sh + "npx cap sync android && "
        "cd android && ./gradlew assembleDebug\necho APK: android/app/build/outputs/apk/debug/app-debug.apk\n",
        encoding="utf-8")
    (out / "README_APK.md").write_text(f"""# بناء APK — {st.get('AppTitle')}

## الطريقة 1: على جهازك (تحتاج Node.js + JDK 17 + Android SDK)
شغّل `build_apk.bat` (ويندوز) أو `./build_apk.sh`.
الناتج: `android/app/build/outputs/apk/debug/app-debug.apk`

## الطريقة 2: بدون تثبيت أي شيء (GitHub Actions — مجاني)
1. ارفع هذا المجلد كاملاً إلى مستودع GitHub جديد.
2. افتح تبويب **Actions** ← **Build APK** ← **Run workflow**.
3. بعد دقائق نزّل `app-debug-apk` من قسم Artifacts.

> APK التجريبي (debug) يُثبَّت مباشرة على الجوال. للنشر في Google Play تحتاج توقيع Release.
""", encoding="utf-8")

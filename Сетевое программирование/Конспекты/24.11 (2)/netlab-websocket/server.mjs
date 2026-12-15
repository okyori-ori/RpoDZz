import http from 'node:http';
import {readFile} from 'node:fs/promises';
import {WebSocketServer,WebSocket} from 'ws';
const page=await readFile(new URL('./index.html',import.meta.url));
const server=http.createServer((req,res)=>{
  if(req.method!=='GET'||!['/','/index.html'].includes(req.url)) return res.writeHead(404).end();
  res.writeHead(200,{'Content-Type':'text/html; charset=utf-8'}).end(page);
});
const wss=new WebSocketServer({server,path:'/ws',maxPayload:2048});
const clients=new Map();
let count=0;
function send(ws,data){
  if(ws.readyState===WebSocket.OPEN) ws.send(JSON.stringify(data));
}
function broadcast(data){
  for(const [ws,c] of clients) if(c.name) send(ws,data);
}
function online(type='online'){
  const users=[...clients.values()].filter(c=>c.name);
  return {type,users:users.map(c=>c.name),times:users.map(c=>c.time),count};
}
wss.on('connection',ws=>{
  ws.on('error',e=>console.error('[WS ERROR]',e.message));
  if(clients.size>=20) return ws.close(1013,'Server busy');
  const state={name:null,time:new Date().toLocaleTimeString('ru-RU'),recent:[]};
  clients.set(ws,state);
  const error=(code,message)=>send(ws,{type:'error',code,message});
  send(ws,{type:'info',text:'Подключение установлено'});
  ws.on('message',(data,binary)=>{
    if(binary) return error('TEXT_ONLY','Нужен текст');
    let packet;
    try{packet=JSON.parse(data.toString());}catch{return error('INVALID_JSON','Неверный JSON');}
    if(!packet||typeof packet!=='object'||Array.isArray(packet)) return error('INVALID_PACKET','Нужен объект');
    if(packet.type==='join'){
      if(state.name) return error('ALREADY_JOINED','Имя уже задано');
      const name=typeof packet.name==='string'?packet.name.trim():'';
      if(!name||name.length>20) return error('INVALID_NAME','Имя от 1 до 20 символов');
      if(online().users.includes(name)) return error('NAME_TAKEN','Имя занято');
      state.name=name;
      send(ws,{type:'WELCOME',text:'Добро пожаловать, '+name+'!',name,count});
      broadcast({type:'system',text:name+' в чате'});
      broadcast(online());
      console.log('[JOIN]',name);
      return;
    }
    if(!state.name) return error('JOIN_REQUIRED','Сначала укажите имя');
    if(packet.type!=='chat') return error('UNKNOWN_TYPE','Неизвестная команда');
    const text=typeof packet.text==='string'?packet.text.trim():'';
    if(!text||text.length>200) return error('INVALID_TEXT','Нужно 1–200 символов');
    // До пяти команд chat за любые десять секунд одного подключения.
    const now=Date.now();
    state.recent=state.recent.filter(t=>now-t<10000);
    if(state.recent.length>=5) return error('RATE_LIMIT','Пять сообщений за 10 секунд. Подождите.');
    state.recent.push(now);
    if(text==='/who') return send(ws,online('who'));
    const msg={type:'chat',name:state.name,text,time:new Date().toLocaleTimeString('ru-RU')};
    if(text.startsWith('/msg ')){
      const [to,...parts]=text.slice(5).split(':');
      const recipient=[...clients].find(([s,c])=>c.name===to.trim()&&s.readyState===WebSocket.OPEN);
      if(!recipient) return error('USER_NOT_FOUND','Пользователь не найден');
      const body=parts.join(':').trim();
      if(!body) return error('INVALID_TEXT','Формат /msg Имя: текст');
      const direct={...msg,type:'private',to:to.trim(),text:body};
      for(const s of new Set([ws,recipient[0]])) send(s,direct);
    }else broadcast(msg);
    broadcast({type:'count',count:++count});
    console.log('[MESSAGE]',state.name,count);
  });
  ws.on('close',code=>{
    clients.delete(ws);
    console.log('[CLOSE]',state.name,code);
    if(state.name){
      broadcast({type:'system',text:state.name+' вышел из чата'});
      broadcast(online());
    }
  });
});
wss.on('error',e=>console.error('[WSS ERROR]',e.message));
server.on('error',e=>console.error('[HTTP ERROR]',e.message));
server.listen(3060,'127.0.0.1',()=>console.log('NetLab Chat: http://127.0.0.1:3060'));

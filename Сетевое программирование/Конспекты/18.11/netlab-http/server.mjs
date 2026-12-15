import http from 'node:http';
const events = [];
let nextId=1, requests=0;
async function readBody(req) {
  let total=0;
  const chunks=[];
  for await (const chunk of req) {
    total+=chunk.length;
    if(total<=4096) chunks.push(chunk);
  }
  if(total>4096) throw new RangeError();
  return JSON.parse(Buffer.concat(chunks).toString());
}
const server=http.createServer(async(req,res)=>{
  requests++;
  res.setHeader('Cache-Control','no-store');
  function json(status,data){
    res.writeHead(status,{'Content-Type':'application/json; charset=utf-8'});
    res.end(JSON.stringify(data));
  }
  let url;
  try {url=new URL(req.url,'http://127.0.0.1:3041');}
  catch {return json(400,{error:'INVALID_URL'});}
  const path=url.pathname;
  const match=path.match(/^\/api\/events\/(\d+)$/);
  const links={'/api/status':'Статус','/api/about':'О сервисе','/api/stations':'Станции',
    '/api/events':'Все события','/api/slow?ms=3000':'Задержка 3 с','/api/error':'Пример 503'};
  const methods=match?['GET','DELETE']:path==='/api/events'?['GET','POST']:
    path==='/'||path==='/api/slow'||Object.hasOwn(links,path)?['GET']:[];
  if(!methods.length) return json(404,{error:'NOT_FOUND'});
  if(!methods.includes(req.method)){
    res.setHeader('Allow',methods.join(', '));
    return json(405,{error:'METHOD_NOT_ALLOWED'});
  }
  if(match){
    const i=events.findIndex(e=>e.id===Number(match[1]));
    if(i<0) return json(404,{error:'NOT_FOUND'});
    if(req.method==='GET') return json(200,events[i]);
    events.splice(i,1);
    res.writeHead(204);
    return res.end();
  }
  if(path==='/'){
    for(const e of events) links['/api/events/'+e.id]='Событие № '+e.id;
    res.writeHead(200,{'Content-Type':'text/html; charset=utf-8'});
    return res.end('<!doctype html><html lang="ru"><meta charset="utf-8"><title>NetLab</title>'+
      '<style>body{font:18px/1.6 system-ui;margin:6% auto;max-width:640px;padding:20px;background:#eef5f7;color:#15304a}a{color:#006663}</style>'+
      '<h1>NetLab · HTTP</h1>'+Object.entries(links).map(([href,title])=>'<p><a href="'+href+'">'+title+'</a> · '+href+'</p>').join('')+
      '<p>Поиск события</p><form onsubmit="location.href=\'/api/events/\'+this.elements.num.value;return false"><input name="num" type="number" min="1" required placeholder="ID"><button>Открыть</button></form></html>');
  }
  if(path==='/api/about') return json(200,{name:'NetLab',version:'1.0.0'});
  if(path==='/api/stations') return json(200,['PC-01','PC-02','PC-03']);
  if(path==='/api/status') return json(200,{service:'NetLab',status:'online',eventsCount:events.length,requests,time:new Date().toISOString()});
  if(path==='/api/error') return json(503,{error:'SERVICE_UNAVAILABLE'});
  if(path==='/api/slow'){
    const ms=Number(url.searchParams.get('ms')??3000);
    const delayedMs=Number.isFinite(ms)?Math.min(5000,Math.max(0,ms)):3000;
    return setTimeout(()=>json(200,{delayedMs}),delayedMs);
  }
  if(req.method==='GET') return json(200,events);
  if(req.headers['content-type']?.split(';')[0].trim().toLowerCase()!=='application/json')
    return json(415,{error:'JSON_REQUIRED'});
  let body;
  try {body=await readBody(req);}
  catch(e){return e instanceof RangeError?json(413,{error:'BODY_TOO_LARGE'}):json(400,{error:'INVALID_JSON'});}
  const valid=(v,n)=>typeof v==='string' && v.trim().length>0 && v.trim().length<=n;
  if(!valid(body?.station,40)||!valid(body?.message,120)) return json(400,{error:'INVALID_EVENT'});
  const event={id:nextId++,station:body.station.trim(),message:body.message.trim(),createdAt:new Date().toISOString()};
  events.push(event);
  json(201,event);
});
server.on('error',e=>console.error(e.code));
server.listen(3041,'127.0.0.1',()=>console.log('NetLab HTTP: http://127.0.0.1:3041'));

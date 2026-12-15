import {setTimeout as wait} from 'node:timers/promises';
const BASE_URL='http://127.0.0.1:3041';
async function request(path,{method='GET',body,timeout=1500,headers={}}={}){
  const start=performance.now();
  const elapsed=()=>Math.round(performance.now()-start)+' мс';
  console.log('\n'+method,path);
  try{
    const response=await fetch(BASE_URL+path,{
      method,signal:AbortSignal.timeout(timeout),
      headers:body===undefined?headers:{'Content-Type':'application/json',...headers},
      body:JSON.stringify(body)
    });
    const raw=await response.text();
    let data;
    try{data=JSON.parse(raw);}catch{data=raw;}
    console.log('HTTP',response.status,'response.ok:',response.ok,elapsed());
    for(const key of ['Content-Type','Cache-Control']) console.log(key,response.headers.get(key));
    console.log(data);
    return {status:response.status,ok:response.ok,data};
  }catch(e){
    const code=e.cause?.code||e.name;
    console.log(code,elapsed(),code==='ECONNREFUSED'?'Сервер недоступен. Запустите server.mjs из работы № 7.':
      code==='TimeoutError'?'Время ожидания истекло':e.message);
    return {networkError:true};
  }
}
async function getStatus(){
  let result=await request('/api/status');
  if(result.networkError){
    console.log('Повтор GET через 500 мс');
    await wait(500);
    result=await request('/api/status');
  }
  return result.data;
}
async function getEvents(){return (await request('/api/events')).data;}
async function createEvent(station,message){
  return (await request('/api/events',{method:'POST',body:{station,message}})).data;
}
const [cmd='demo',station='PC-07',...words]=process.argv.slice(2);
switch(cmd){
  case 'status': await getStatus();break;
  case 'events': await getEvents();break;
  case 'send': await createEvent(station,words.join(' ')||'REQUEST_HELP');break;
  case 'demo':
    if(!await getStatus()) break;
    await getEvents();
    await createEvent('PC-07','REQUEST_HELP');
    await getEvents();
    await request('/missing');
    await request('/api/error');
    await request('/api/slow?ms=3000',{timeout:1000});
    await request('/api/slow?ms=3000',{timeout:4000});
    await createEvent('PC-07','');
    await request('/api/events',{method:'PUT'});
    break;
  default: console.log('node client.mjs [demo | status | events | send PC-07 текст]');
}

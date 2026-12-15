import dgram from 'node:dgram';
import readline from 'node:readline';
const socket = dgram.createSocket({type:'udp4',reuseAddr:true});
const groups = ['239.255.10.10','239.255.10.11'];
const choice = process.argv[2] || '1';
const input = readline.createInterface({input:process.stdin});
function stop(){input.close();process.stdin.destroy();socket.close();}
input.on('line',line=>{if(line.trim()==='STOP') stop();});
socket.on('error',e=>{console.error(e.message);stop();});
socket.on('message',(data,r)=>console.log(new Date().toISOString(),r.address+':'+r.port,data.toString()));
socket.bind(3030,'0.0.0.0',()=>{
  console.log('UDP 3030 • STOP для выхода');
  for(const [i,group] of groups.entries()){
    if(choice!=='both' && choice!==String(i+1)) continue;
    try {
      socket.addMembership(group,process.env.MULTICAST_IFACE);
      console.log('Подписка на группу',group);
    } catch(e){console.error('Нет подписки',group,e.message);}
  }
});


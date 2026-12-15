import dgram from 'node:dgram';
import {isIPv4} from 'node:net';
const [mode='unicast',...args] = process.argv.slice(2);
let target;
if(mode==='unicast') target=isIPv4(args[0]||'')?args.shift():'127.0.0.1';
if(mode==='broadcast') target=args.shift();
if(mode==='multicast') target=['239.255.10.10','239.255.10.11'].includes(args[0])?args.shift():'239.255.10.10';
if(!isIPv4(target||'')) {
  console.error('node sender.mjs unicast [IP] | broadcast <IP> | multicast [группа] [текст]');
  process.exit(1);
}
const socket=dgram.createSocket('udp4');
const port=Number(process.env.UDP_PORT||3030);
socket.on('error',e=>{console.error(e.message);socket.close();});
socket.bind(0,()=>{
  try {
    if(mode==='broadcast') socket.setBroadcast(true);
    if(mode==='multicast'){
      socket.setMulticastTTL(1);
      socket.setMulticastLoopback(true);
      if(process.env.MULTICAST_IFACE) socket.setMulticastInterface(process.env.MULTICAST_IFACE);
    }
    socket.send(args.join(' ')||'Объявление NetLab',port,target,e=>{
      if(e) console.error(e.message);
      else console.log('Датаграмма передана ОС',mode,target+':'+port);
      socket.close();
    });
  } catch(e){console.error(e.message);socket.close();}
});

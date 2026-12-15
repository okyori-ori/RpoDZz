import net from 'node:net';
const MAX_CLIENTS = process.env.NETLAB_LIMIT === '3' ? 3 : 5;
const IDLE_MS = 20000, MAX_LINE_BYTES = 1024;
const clients = new Map();
let nextId = 1;
function broadcast(line, except) {
  for (const s of clients.keys()) if (s !== except && s.writable) s.write(line+'\n');
}
const server = net.createServer(s => {
  s.on('error', e => console.error('[SOCKET ERROR]', e.code));
  if (clients.size >= MAX_CLIENTS) return s.end('ERROR SERVER_FULL\n');
  const id = 'user-'+nextId++;
  const state = {id, port:s.remotePort, commands:0, pending:''};
  clients.set(s,state);
  const send = line => { if (s.writable) s.write(line+'\n'); };
  console.log(new Date().toISOString(),'[CONNECT]',id,s.remoteAddress,state.port);
  send('WELCOME '+id);
  broadcast('[SYSTEM] '+id+' joined',s);
  // Исходящие рассылки не должны продлевать срок ожидания ввода.
  let warning, deadline;
  function reset() {
    clearTimeout(warning);
    clearTimeout(deadline);
    warning = setTimeout(()=>send('WARNING IDLE'), IDLE_MS-5000);
    deadline = setTimeout(()=>s.emit('timeout'), IDLE_MS);
  }
  s.setTimeout(IDLE_MS);
  reset();
  s.on('timeout',()=>{if(s.writable){console.log('[TIMEOUT]',id);s.end('ERROR IDLE_TIMEOUT\n');}});
  s.setEncoding('utf8');
  s.on('data', chunk => {
    if (!s.writable) return;
    reset();
    state.pending += chunk;
    let pos;
    while ((pos=state.pending.indexOf('\n')) >= 0) {
      const raw = state.pending.slice(0,pos).replace(/\r$/,'');
      state.pending = state.pending.slice(pos+1);
      if (Buffer.byteLength(raw)>MAX_LINE_BYTES) return s.end('ERROR LINE_TOO_LONG\n');
      const line = raw.trim();
      if (!line) continue;
      state.commands++;
      if (line==='PING') send('PONG');
      else if (line==='HELP') send('HELP PING STATS SAY <текст> WHO IDLE HELP QUIT');
      else if (line==='IDLE') send('IDLE '+IDLE_MS/1000+' s');
      else if (line==='WHO') send('WHO '+[...clients.values()].map(c=>c.id+':'+c.port).join(', '));
      else if (line==='STATS') send('STATS clients='+clients.size+' commands='+state.commands);
      else if (line==='QUIT') return s.end('BYE\n');
      else if (line==='SAY') send('ERROR EMPTY_MESSAGE');
      else if (line.startsWith('SAY ')) {
        broadcast('['+id+'] '+line.slice(4).trim(),s);
        send('SENT');
      } else send('ERROR UNKNOWN_COMMAND');
    }
    if (Buffer.byteLength(state.pending)>MAX_LINE_BYTES) s.end('ERROR LINE_TOO_LONG\n');
  });
  s.on('close',()=>{
    clearTimeout(warning);
    clearTimeout(deadline);
    clients.delete(s);
    console.log(new Date().toISOString(),'[CLOSE]',id);
    broadcast('[SYSTEM] '+id+' left',s);
  });
});
server.on('error',e=>{console.error('[SERVER ERROR]',e.code);process.exitCode=1;});
server.listen(3020,'127.0.0.1',()=>console.log('NetLab TCP 127.0.0.1:3020, лимит',MAX_CLIENTS));



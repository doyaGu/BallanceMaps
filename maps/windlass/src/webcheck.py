from pathlib import Path
from build import out
import sys
mode=sys.argv[1] if len(sys.argv)>1 else 'all'
assert mode in ('all','third','store','follow')
test="""
function check(p,msg){if(!p)throw new Error(msg)}
const bs=el('rooms').children;
check(bs.length===8,'rooms');
check(rewards.length===50,'rewards');
for(let i=0;i<8;i++){
 bs[i].click();
 check(section===i&&t===sections[i],'jump');
 el('closeup').click();
 check(section===i&&t===shots[i][0],'shot');
 check(v.camera.target.every(Number.isFinite),'position');
 el('follow').click();display(t+5);check(position.every((p,j)=>p===v.camera.target[j]),'tracking');
 check(actors.filter(a=>a.player&&a.batches.length&&!a.batches[0].hidden).length===1,'ball model');
}
for(let i=3;i>=-1;i--){
 el('overlay').value=i;overlay();
 check(i===-1?v.pathCount===0:v.pathCount===paths[i].length,'overlay');
}
display(3653);
const bridge=actors.filter(a=>a.body&&a.body.startsWith('P_Modul_29_Platte'));
check(bridge.length===9&&bridge.every(a=>a.batches.length&&a.batches[0].spin.every(Number.isFinite)),'bridge');
const y=bridge[7].batches[0].dest[1];
display(3699);
check(Math.abs(y-bridge[7].batches[0].dest[1])>1,'physical bridge');
seek.value=end;seek.oninput();
check(el('count').textContent.includes('44/44')&&el('count').textContent.includes('6/6'),'pickups');
el('go').click();check(playing&&t===start,'restart');el('go').click();check(!playing,'stop');
el('hint').click();check(!el('note').hidden,'hint');el('hint').click();
el('all').click();
if('MODE'==='third'){bs[2].click();el('closeup').click();display(3669)}
if('MODE'==='store'){bs[6].click();el('top').click();Object.assign(v.camera,{target:[250,-33,302],pitch:75,dist:211});el('overlay').value='1';overlay()}
if('MODE'==='follow'){bs[3].click();el('follow').click();display(4817)}
v._draw();
check(v.gl.getError()===0,'webgl');
console.log('WIND_OK '+meta.triangles+' triangles, '+actors.length+' actors');
""".replace('MODE',mode)
(out/'Windlass-check.html').write_text((out/'Windlass.html').read_text().replace('/*test*/',test))

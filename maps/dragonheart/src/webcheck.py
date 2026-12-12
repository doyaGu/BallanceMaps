from build import out
from puzzles import PUZZLES
from pathlib import Path
import json
src=(out/'Dragonheart.html').read_text()
verify="""boot().then(()=>{
 const solutions="""+json.dumps([p.path for p in PUZZLES.values()])+""";
 const fail=msg=>{throw Error('Dragonheart '+msg)};
 for(let i=1;i<=4;i++){
  nav.children[i].click();
  if(focus!==i||sector!==i)fail('navigation '+i);
 }
 $('#top').click();$('#trail').click();$('#play').click();$('#play').click();
 for(const tick of [740,1320,5040,8500,last]){
  seek.value=tick;seek.dispatchEvent(new Event('input'));
  if(t!=tick)fail('timeline');
 }
 $('#hub').click();
 if(focus!==-1||document.querySelectorAll('.on').length!==4)fail('dragon view');
 $('#practice').click();
 for(let j=0;j<4;j++){
  if(practice!==j)fail('trial tabs');
  $('#pads').children[0].click();$('#undo').click();$('#hint').click();
  if(!$('#notice').textContent.includes('下一步'))fail('hint');
  for(const k of solutions[j])$('#pads').children[k].click();
  if(histories[j].at(-1)!==boards[j].goal)fail('solution '+j);
  $('#restart').click();
  if(j<3)$('#next').click();
 }
 if(!meta.batches.some(b=>b.screen&&b.screen[0]===3&&b.screen[1]===7&&!b.collected))fail('visibility');
 $('#plan').click();
 if(!planning || trip)fail('route planner');
 for (const ch of 'PCDL')nav.children[letters.indexOf(ch)].click();
 if(!trip||trip.points!==35||seek.max<8000)fail('crosscut');
 seek.value=seek.max;seek.dispatchEvent(new Event('input'));
 if(document.querySelectorAll('.on').length!==4)fail('planner states');
 nav.children[6].click();
 if(!trip||trip.points!==37)fail('complete run');
 for(const key of Object.keys(data.trips)){
   planRoute(key);
   seek.value=seek.max;seek.dispatchEvent(new Event('input'));
   if(document.querySelectorAll('.on').length!==4 || !pos.every(Number.isFinite))fail('trip '+key);
 }
 $('#plan').click();
 if(planning||trip||+seek.max!==last)fail('return');
 console.log('DRAGON_OK');
}).catch(err=>{"""
(out/'Dragonheart-check.html').write_text(src.replace('boot().catch(err=>{',verify))

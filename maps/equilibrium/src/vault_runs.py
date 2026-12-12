"""Drive native respawns and wrong-order attempts in the fourth sector."""
from concurrent.futures import ThreadPoolExecutor
import csv,sys
from trial import simulate,normal_game,Layout,course,out
from recover import replay_keys
from vault import halt,loop,release,around,inside

def cases():
    l=Layout(course())
    p=l.points
    entry=p[l.sector_starts[3]['point']:l.vault_hub+1]
    done=p[l.vault_hub+1+len(loop()+release()+around()):]
    gate=[halt(-350,-70),halt(-300,-70)]
    south=[halt(-350,-70),halt(-350,40)]
    approach=entry+loop()+release()
    return dict(
        chord=(approach+inside()+done,16000,None),
        exit=(p[l.sector_starts[4]['point']:],5500,None),
        closed=(entry+gate,4200,None),
        backed=(entry+[halt(-490,40),halt(-524,40,95),halt(-490,40),halt(-490,-70)]+
                loop()+release()+around()+done,21000,None),
        early=(entry+release()+[halt(-490,-70,320)],4600,None),
        other=(entry+loop()[:1]+loop()[4:1:-1]+loop()[3:]+release()+around()+done,22500,None),
        stranded=(approach+[halt(-330,40),[-330,110],[-285,110]],9000,
                  entry+south+around()+done),
        freed=(approach+around()+[[-270,-70],[-270,-30]],15000,entry+gate+done))

def oblique(offset):
    """Hold the approach off axis. A slow key can be freed with ordinary inputs."""
    p,n,_=cases()['chord']
    j=p.index(halt(-300,-110))
    p[j]=halt(-300+offset,-110,36)
    p[j+1]=halt(-300+offset,-55,160)
    tag='shoulder'+str(offset)
    result=simulate(p,tag,n,start=4,record=True)
    if result['finish']:return
    # Back out of contact, move away from the nearer guide, then push
    # along the groove. Replay the original approach up to the handoff.
    with (out/tag/'steer.csv').open() as log:
        rows=list(csv.DictReader(log))
    assert not result['falls'] and float(rows[-1]['z'])>-90
    frame=n-500
    side='Up' if offset>0 else 'Down'
    inputs=replay_keys(tag,frame)+[f'Left@{frame+1}-{frame+44}',
        f'{side}@{frame+9}-{frame+18}',f'Right@{frame+45}-{frame+209}']
    path=cases()['chord'][0]
    simulate(path,tag+'_centered',frame+5600,start=4,keys=inputs,handoff=frame+211)


def run(label):
    path,limit,back=cases()[label]
    tag='vault_'+label
    first=simulate(path,tag,limit,record=label in ('backed','early','chord','other'),start=5 if label=='exit' else 4)
    if back:
        assert len(first['falls'])==1,(label,first['last'])
        fall=first['falls'][0]
        simulate(back,tag+'_retry',24500,start=4,keys=replay_keys(tag,fall),handoff=fall+125)

if __name__=='__main__':
    normal_game(4)
    if sys.argv[1:]==['chord_view']:
        path,limit,_=cases()['chord']
        simulate(path,'chord_view',limit,start=4,shots=[8010,8320,8550,8820,9100,9300,10140,10500])
        sys.exit(0)
    normal_game(5)
    with ThreadPoolExecutor(4) as pool:
        if sys.argv[1:]!=['offsets']:
            list(pool.map(run,sys.argv[1:] or cases()))
        if len(sys.argv)==1 or sys.argv[1:]==['offsets']:
            list(pool.map(oblique,(-.8,.8,-.4,.4,-.2,.2)))

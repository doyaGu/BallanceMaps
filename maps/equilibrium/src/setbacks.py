"""Wrong way, re-entry and actual life-loss probes on the second sector."""
from concurrent.futures import ThreadPoolExecutor
from course import course, Layout
from trial import simulate
from recover import replay_keys
from east import direct, east_first

def trial_cases():
    l=Layout(course())
    p=l.points
    start=l.sector_starts[1]['point']
    w=l.wharf_index
    c=l.console_index
    r=l.return_index
    turn=[[-440,-126],[-423,-128],[-423,-150],[-460,-150]]
    station=p[start:w+1]
    east=direct(l)
    # Reach the stone transformer via the intact gallery after a fall.
    one=east.index([610,286,-12,15])
    two=east.index([610,214,-12,15])
    change=east.index([560,328])
    ramp=east.index([610,0,-12,16])
    tail=east_first(l)[start:]
    route=tail[tail.index([540,0,-12,15])+1:]
    retry=east[:7]+east[ramp:change-1:-1]
    return {
        'cast_fall':(east[:one+1]+[[639,286],[663,286]],3750,
                     retry+east[change+1:one-1]+east[one+1:ramp+2]+route),
        'drum_fall':(east[:two+1]+[[610,185],[640,185],[665,185]],4560,
                     retry+east[change+1:one-1]+east[two+1:ramp+2]+route),
        'sealed':(station+turn+p[r+13:r+16],3800,None),
        'no_crank':(p[start:w+6]+[[-456,-137.5],[-442,-137.5]],4300,None),
        'vacant':(p[start:w+4]+[[-505,-120],[-525,-120],[-544,-120]],3800,None),
        'low_fall':(p[start:w+8]+[[-546,-120],[-546,-145],[-546,-190]],4550,
                    station+p[w+1:w+4]+p[w+6:]),
        'loop_fall':(p[start:c+2]+[[-665,-120],[-665,-158],[-665,-184]],4900,
                     station+p[w+1:w+3]+p[r+2:]),
        'shipping_fall':(p[start:r+4]+[[-445,-137.5,-12,6],[-505,-137.5],[-531,-137.5],[-555,-137.5]],7700,
                        station+turn[:3]+p[r+8:]),
        'outbound_fall':(p[start:r+13]+[[-445,-152],[-445,-186],[-445,-213]],8550,
                         station+turn+p[r+14:]),
    }

def exercise(label):
    p,frames,recovery=trial_cases()[label]
    # After the outer-loop respawn the courier reaches the dock later.
    # Keep the practice driver on the first disc until the shutter falls.
    if label=='loop_fall':
        recovery=recovery.copy()
        i=recovery.index([170,-588,-130,500])
        recovery[i]=[170,-588,-130,1520]
    stats=simulate(p,label,frames,start=2)
    if recovery and stats['falls']:
        fall=stats['falls'][0]
        keys=replay_keys(label,fall)
        handoff=fall+125
        if label in ('cast_fall','drum_fall'):
            # Stone respawns in the stock bowl. Rock back once to clear the lip.
            handoff=fall+320
            keys.append(f'Down@{fall+248}-{handoff-1}')
        simulate(recovery,label+'_retry',frames+60000,start=2,keys=keys,handoff=handoff)

def run(names):
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(exercise,names))

if __name__=='__main__':
    import sys
    run(sys.argv[1:] or list(trial_cases()))

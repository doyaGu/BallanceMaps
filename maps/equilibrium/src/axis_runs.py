"""Drive the packed level beyond CP2. Replays supply arrow edges only."""
from concurrent.futures import ThreadPoolExecutor
import os,sys
from course import course,Layout
from tide import pause,district
from tide_runs import routes
from trial import simulate
from recover import replay_keys


def cases():
    l=Layout(course())
    p=l.points
    legs=routes()
    first=p[l.sector_starts[1]['point']:l.fork+1]
    start=p[l.sector_starts[2]['point']:l.fork+1]
    second=legs['north'][0]
    hub=second.index(p[l.fork])
    finish=p[l.deep_entry:]
    stop=finish[:2]
    # Leave the basket raised while doing both freight districts. On return
    # from the tower the original basket should still be waiting at the dock.
    south=legs['south'][0]
    first_arm=south[:south.index(pause(400,0))]+[pause(*p[l.compass_index])]
    weight=district(l)[3]
    delivery=p.index(weight[0],l.fork)
    staged=first_arm+p[l.compass_index+1:delivery]+weight[:2]+p[delivery+len(weight):]
    # Both short routes go straight at the locked south exit. After a lone
    # delivery, the first CP2 crossing must not open either route to CP3.
    return dict(
        staged=(staged,63000,None),
        freight_only=(first+stop,22400,None),
        wind_only=(second[:hub+1]+stop,15300,None),
        # A fall on the service ramp must resurrect at CP2, retaining NS.
        gallery_loss=(second[:hub+1]+[[-268,150],[-268,118],[-268,92]],13900,
                      start+second[hub+1:]),
        # Wait on the empty unloading apron. No approach from the wrong side
        # should count as a captured load.
        no_charge=(second[:-len(finish)]+finish[:2]+[pause(-150,210,1700)],32600,None),
        # The player can drop off the rim walk after moving the weight.
        # The second crossing goes directly across, without another push.
        clutch_loss=(second[:-len(finish)]+finish[:8]+[[-75,263],[-75,292]],33300,
                     start+[pause(-150,210)]+finish[10:]))


def run(name):
    path,limit,back=cases()[name]
    tag='axis_'+name
    data=simulate(path,tag,limit,start=2)
    if back:
        if not data['falls']:raise AssertionError((name,data['last']))
        frame=data['falls'][0]
        simulate(back,tag+'_retry',58300,start=2,keys=replay_keys(tag,frame),handoff=frame+125)


def test():
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(run,sys.argv[1:] or cases()))

if __name__=='__main__':
    test()

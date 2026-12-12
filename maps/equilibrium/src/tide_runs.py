"""Drive both transport directions from CP1. No teleportation or camera controls."""
from concurrent.futures import ThreadPoolExecutor
import os,sys
from tide import *
from course import Layout,course
from trial import simulate

def routes(retries=False):
    from axis import west
    l=Layout(course())
    start=l.sector_starts[1]['point']
    cp,north,south,weight,exit_route=district(l)
    p=l.points
    from axis import north as gallery
    inner=p[l.sector_starts[2]['point']:l.fork+1]+gallery(1)+p[l.fork+1+len(gallery()):]
    west_leg=west()+p[l.wharf_index:l.fork+1]
    approach=p[l.k_entry:l.fork+1]
    exit_route+=approach+west_leg+p[l.deep_entry:]
    arm=weight[:-1]+[pause(-110,520,60),pause(-90,520),[-45,520]]
    if retries:
        # Step off the open side of each landing. Come back from CP1 by
        # the opposite road, without repeating the completed operation.
        return dict(
            north_loss=(cp+north[:north.index(pause(70,-496))+1]+[[52,-496],[35,-496]],
                        5320,cp+south+weight+exit_route),
            south_loss=(cp+south+arm[:-2]+[[-110,500],[-110,480]],
                        5020,cp+north+[[-45,520],pause(-90,520)]+exit_route))
    # Give the courier a head start or skip it altogether. A third control
    # holds the player on the loaded basket until the end of the run.
    last=north.index(pause(164,-510,32))
    late=north[:last+1]+[pause(205,-510,620)]+north[last+2:]
    idle=north[:last]+north[last+2:]
    return dict(late=(cp+late,6200),idle=(cp+idle,5600),
                aboard=(cp+south+weight[:3]+[pause(-151,600,2600)],5650),
                north=(cp+north+weight+exit_route,55500),south=(cp+south+arm+south[::-1]+north+
                [[-45,520],pause(-90,520)]+exit_route,59500),transfer=(l.points[start:],59000),
                sealed=(p[l.sector_starts[2]['point']:l.fork+1]+p[l.deep_entry:],2900),
                cp2=(p[l.sector_starts[2]['point']:l.fork+1]+west_leg+p[l.fork+1:],59000),
                inside=(p[start:l.sector_starts[2]['point']]+inner,58500),
                cp3=(p[l.sector_starts[3]['point']:],19500),
                showcase=(l.points[:start]+cp+north+weight+exit_route,64000),
                empty=(cp+south+weight+exit_route,7800))

def resume(tag):
    from recover import replay_keys
    failed,limit,back=routes(retries=True)[tag]
    label='tide_'+tag
    evidence=simulate(failed,label,limit,start=2)
    if evidence['falls']:
        fall=evidence['falls'][0]
        simulate(back,label+'_retry',57500,start=2,
                 keys=replay_keys(label,fall),handoff=fall+125)


def run(tag):
    if tag in ('north_loss','south_loss'):
        return resume(tag)
    path,limit=routes()[tag]
    return simulate(path,'tide_'+tag,limit,start=4 if tag=='cp3' else 3 if tag in ('cp2','sealed') else 1 if tag=='showcase' else 2,
        record=tag in ('north','south','showcase'),shots=[int(f) for f in os.getenv('SHOTS','').split(',') if f])

if __name__=='__main__':
    from boot import normal_game
    normal_game(2)
    normal_game(3)
    if "cp3" in sys.argv[1:]:normal_game(4)
    with ThreadPoolExecutor(4) as pool:list(pool.map(run,sys.argv[1:]))

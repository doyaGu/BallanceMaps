"""Play attainable wrong moves, recover, and attempt an unopened door."""
import json,os
from puzzles import PUZZLES
from trial import run,route,Layout,out

def scripts():
    baselines={k:p.path[:] for k,p in PUZZLES.items()}
    for name,game in PUZZLES.items():
        first={'Drum':[1,0,1,2],'Lamp':[3,2],'Carp':[3,1,2],'Prism':[2,3]}[name]
        cur=game.initial
        for pad in first:cur=game.edges[cur][pad]
        game.path=first+game.solve(cur)
    recovery=Layout(route).points
    (out/'retry_pads.json').write_text(json.dumps({k:p.path for k,p in PUZZLES.items()}))
    for k,p in PUZZLES.items():p.path=baselines[k]
    PUZZLES['Drum'].path=[2,0]
    wrong=Layout(route).points
    PUZZLES['Drum'].path=baselines['Drum']
    route['sectors'][1][1]['branches'][0]['take']=False
    short=Layout(route).points
    route['sectors'][1][1]['branches'][0]['take']=True
    return dict(recover=recovery,wrong=wrong,shortcut=short)

if __name__=='__main__':
    import sys
    options=scripts()
    for k in sys.argv[1:] or options:
        os.environ['FRAMES']='2250' if k=='wrong' else '17100'
        run(k,options[k])

"""Alternative orders, deliberate wrong plays, causeway tests."""
import json,os
import mechanics
from puzzles import PUZZLES
from trial import run,route,Layout,out

def plan(*order):
    previous=mechanics.ORDER
    try:
        mechanics.ORDER=order
        return Layout(route).points
    finally:mechanics.ORDER=previous

def scripts():
    baselines={k:p.path[:] for k,p in PUZZLES.items()}
    for name,game in PUZZLES.items():
        first={'Drum':[1,0,1,2],'Lamp':[3,2],'Carp':[3,1,2],'Prism':[2,3]}[name]
        cur=game.initial
        for pad in first:cur=game.edges[cur][pad]
        game.path=first+game.solve(cur)
    recovery=plan('Lamp','Prism','Carp','Drum')
    (out/'retry_pads.json').write_text(json.dumps({k:p.path for k,p in PUZZLES.items()}))
    for k,p in PUZZLES.items():p.path=baselines[k]
    return dict(recover=recovery,shortcut=plan('Prism','Carp','Drum','Lamp'),
                reverse=plan('Prism','Carp','Lamp','Drum'),long=plan('Drum','Lamp','Carp','Prism'),
                remote=plan('Carp','Drum','Prism','Lamp'),skip=plan('Drum','Lamp','Carp'))

if __name__=='__main__':
    import sys
    options=scripts()
    for k in sys.argv[1:] or options:
        os.environ['FRAMES']='20400' if k=='skip' else '20500'
        run(k,options[k])

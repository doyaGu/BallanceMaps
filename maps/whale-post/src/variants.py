import sys,os
from trial import run,route
import mechanics
from ballance.route.layout import Layout
from ballance.core.geometry import at
def alternate(kind):
    mechanics.SIDE=-1 if kind in ('dawn','flight') else 1
    mechanics.SKIP={'miss':'Wind','late':'Launch'}.get(kind,'')
    if kind=='wrong':os.environ['WRONG']='1'
    if kind=='rush':os.environ['RUSH']='1'
    scene=Layout(route)
    pts=scene.points
    if kind in ('direct','flight'):
        _,p,d,h=scene.ports['Launch']
        _,p2,d2,h2=scene.ports['Quay']
        a=pts.index(list(at(p,d,12.5))+[h-20,40])
        b=pts.index(list(at(p2,d2,25)))
        pts[a+2:b]=[list(at(p,d,25)),list(at(p2,d2,12.5,12.5)),list(at(p2,d2,12.5))]
    os.environ['FRAMES']=str(dict(miss=2190,late=8850,wrong=10420).get(kind,11900))
    run(kind,pts)
if __name__=='__main__':alternate(sys.argv[1])

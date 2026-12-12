"""Play both district orders on the issued route using only the stock checkpoint."""
from concurrent.futures import ThreadPoolExecutor
import os,sys
from east import direct,east_first,outside
from trial import simulate
from course import Layout,course
from west import low_pass

def run(name):
    l=Layout(course())
    start=l.sector_starts[1]['point']
    short=direct(l)
    full=l.points[start:]
    first=east_first(l)[start:]
    # At the closed gate without a shipment, turn around, cross back over
    # the rebuilt bridge and collect the cargo without spending a life.
    hold=short.index([480,348])
    ramp=short.index([480,0,-12,18])
    backhaul=(short[:hold]+[[480,343,-12,190],short[hold-1]]+
              short[hold-3:ramp-1:-1]+first[first.index([540,0,-12,15])+2:])
    options={'backhaul':(backhaul,65500),'east':(short,8300),'outer':(outside(short),8500),'transfer':(full,58000),
             'circuit':(outside(first),59000),'quick':(outside(low_pass(l,True)[start:]),58000)}
    path,limit=options[name]
    return simulate(path,name,limit,shots=[int(f) for f in os.getenv('SHOTS','').split(',') if f],
                    start=2,record=os.getenv('MOTION')=='1')

if __name__=='__main__':
    with ThreadPoolExecutor(4) as pool:list(pool.map(run,sys.argv[1:]))

"""Run the actual packed map from CP1 or from the beginning."""
from concurrent.futures import ThreadPoolExecutor
import os,sys
from course import course, Layout
from west import low_pass
from trial import simulate

def sample(tag, limit):
    l=Layout(course())
    start=1 if tag.startswith('whole') else 2
    points=low_pass(l,'short' in tag) if 'quay' in tag else l.points
    return simulate(points[l.sector_starts[start-1]['point']:],tag,limit,start=start,
                    record=bool(os.getenv('MOTION')),
                    shots=[int(f) for f in os.getenv('SHOTS','').split(',') if f])

if __name__=='__main__':
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(lambda name:sample(name,int(sys.argv[-1])),sys.argv[1:-1]))

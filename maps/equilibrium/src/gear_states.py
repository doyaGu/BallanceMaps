"""Geared roads. Even detents span both banks. Only the keyed end is gold."""
from itertools import product
from collections import deque,defaultdict

START=(3,2,1,0)
GOAL=(0,0,0,1)
ISLES=[(-140,-70),(-32,-70),(-32,-178),(76,-178)]
DIALS={'A+':(0,0,13),'A-':(0,0,-13),'B+':(1,13,0),'B-':(1,0,13),'C':(2,0,-13)}
def next_state(q,command):
    a,b,c,locked=q
    s=1 if command.endswith('+') else -1
    if command[0]=='A':return ((a+s)%4,(b-s)%4,c,locked)
    if command[0]=='B':return (a,(b+s)%4,(c if locked else (c-s)%4),locked)
    return (a,b,c,1-locked)

def actions(q,i):
    for j in (i-1,i):
        if 0<=j<3 and q[j]%2==0:
            yield 'walk', (q,2*j+1-i)
    if q!=GOAL:
        for control,(island,*_) in DIALS.items():
            if i==island: yield control,(next_state(q,control),i)

def solve():
    # No death edges in the solution. Every reachable orientation and restart has
    # to admit a route to the outlet by ordinary controls.
    edges=defaultdict(list)
    rows=[]
    for q in product(range(4),range(4),range(4),range(2)):
        rows.append(dict(state=q,crossings=[k for k,x in zip('ABC',q) if x%2==0],
                         drives={k:next_state(q,k) for k in DIALS} if q!=GOAL else {}))
        for i in range(4):
            for key,n in actions(q,i):edges[n].append(((q,i),key))
    work=deque([(GOAL,3)])
    paths={work[0]:[]}
    while work:
        dest=work.popleft()
        for src,step in edges[dest]:
            if src not in paths:
                paths[src]=[step]+paths[dest]
                work.append(src)
    seen=set()
    work=deque([(START,0)])
    while work:
        u=work.popleft()
        if u in seen:continue
        seen.add(u)
        work.extend(v for k,v in actions(*u))
        work.append((u[0],0))
    assert seen<=paths.keys(),sorted(seen-paths.keys())[:5]
    for row in rows:
        q=row['state']
        row['reachable_islands']=[i for i in range(4) if (q,i) in seen]
        row['after_fall']=paths.get((q,0))
        if row['reachable_islands']:assert row['after_fall'] is not None
    return dict(reachable=len(seen),max_actions=max(len(paths[s]) for s in seen),
                solution=paths[START,0],table=rows)

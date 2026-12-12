"""Four deterministic, reversible temple games. All coordinates are entrance-relative."""
from collections import deque

# Pad index increases left to right, viewed from the entrance.
NOTES=(2,1,2,0)
def drum(state,key):
    word=NOTES[:state]+(key,)
    return next(i for i in range(len(word),-1,-1) if not i or word[-i:]==NOTES[:i])

WIRES=(11,7,14,13)  # The two outside lamps are now adjacent.
def lamp(state,key):
    return state ^ WIRES[key]

WALLS={2,5,6,9}
STEPS=((-1,0),(0,1),(0,-1),(1,0))
def carp(state,key):
    dx,dy=STEPS[key]
    x,y=state%4+dx,state//4+dy
    to=x+4*y
    return to if 0<=x<4 and 0<=y<4 and to not in WALLS else state

MIRRORS=[(1,1),(3,1),(3,3),(1,3)]
def ray(state):
    x,y,dx,dy=1,-1,0,1
    hits=[(x,y)]
    for _ in range(48):
        x,y=x+dx,y+dy
        if not (0<=x<5 and 0<=y<5):
            hits.append((x,y))
            return hits
        if (x,y) in MIRRORS:
            hits.append((x,y))
            sign=-1 if state&(1<<MIRRORS.index((x,y))) else 1
            dx,dy=sign*dy,sign*dx
    raise ValueError('Cyclic beam')

def glass(state,key):
    return state ^ (1<<key)

class Puzzle:
    def __init__(self,name,ball,states,initial,goal,transition,n=4):
        self.name,self.ball,self.initial,self.goal=name,ball,initial,goal
        self.offsets=[-13,0,13] if n==3 else [-18,-6,6,18]
        self.edges={s:[transition(s,k) for k in range(n)] for s in states if s!=goal}
        self.states=list(self.edges)+[goal]
        # Every legal play must still admit a solution, including mistakes.
        for state in self.states:
            self.solve(state)
        self.path=self.solve(initial)
    def solve(self,state):
        fringe=deque([(state,[])])
        seen=set()
        while fringe:
            s,path=fringe.popleft()
            if s==self.goal:return path
            if s in seen:continue
            seen.add(s)
            for k,t in enumerate(self.edges[s]):fringe.append((t,path+[k]))
        raise ValueError((self.name,state))

assert [i for i in range(16) if ray(i)[-1]==(1,5)]==[12]
PUZZLES={p.name:p for p in [
    Puzzle('Drum','Wood',range(5),0,4,drum,3),
    Puzzle('Lamp','Stone',range(16),1,15,lamp),
    Puzzle('Carp','Paper',[i for i in range(16) if i not in WALLS],0,3,carp),
    Puzzle('Prism','Wood',range(16),1,12,glass)]}

def positions(puzzle,path):
    # Always return to the inactive strip before moving sideways.
    points=[(6,0)]
    for i,k in enumerate(path):
        r=puzzle.offsets[k]
        if points[-1]!=(6,r):points.append((6,r))
        points.append((17,r))
        if i<len(path)-1:points.append((6,r))
    points.extend([(28,points[-1][1]),(37,0),(50,0)])
    return points

if __name__=='__main__':
    for p in PUZZLES.values():print(p.name,p.path)

import sys, os, csv
from build import out
from collections import defaultdict
def motions(name):
    src=out/(name+'_motion.csv')
    result=defaultdict(list)
    with open(src)as f:
        it=csv.reader(f);next(it)
        for r in it:
            if r[2].startswith(('P_','Ball_')) or r[2].endswith('Deck'):
                result[r[2]].append((int(r[0]),*[float(v) for v in r[15:18]]))
    return result
if __name__=='__main__':
    for k,v in motions(sys.argv[1] if len(sys.argv)>1 else 'main').items():
        if k.startswith(('P_Box','P_Ball'))or k.endswith('Deck'):
            print(k,len(v))
            last=None
            for t,*q in v:
                if not last or (sum((i-j)**2 for i,j in zip(last,q))>7 and t>prev+7):
                    print(t,*map(lambda x:round(x,2),q))
                    prev=t;last=q
                if t>v[0][0]+2500:break

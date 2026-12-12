"""Exercise actual game scripts on every permutation of the four temples."""
import os, json, hashlib, re, itertools, concurrent.futures, sys
from challenges import plan,run,out,PUZZLES
from trial import release
sha=hashlib.sha256(release.read_bytes()).hexdigest()
os.environ['FRAMES']='17700'
keys=list(PUZZLES)
choices={'order_'+''.join(a[0] for a in order):order for order in itertools.permutations(keys)}
def test(pair):
    name,points=pair
    doc=out/(name+'.json')
    if not doc.exists() or json.loads(doc.read_text())['map_sha256']!=sha:
        run(name,points)
    meta=json.loads(doc.read_text())
    sig=(out/(name+'_signals.log')).read_text()
    hits=re.findall(r'Gong_(\w+)_Clear"',sig)
    ok=tuple(hits)==choices[name] and meta['finished'] and not(meta['falls'] or meta['departure_falls'])
    return dict(order=choices[name],cleared=hits,time=meta['time'],passed=ok,
                points=meta['reward_events'].get('Extrapoint_Hit'),falls=meta['falls'],
                last=meta['path']['points'][-1])

if __name__=='__main__':
    cases=[(k,plan(*o)) for k,o in choices.items()]
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        runs=list(pool.map(test,cases))
    (out/'orders.json').write_text(json.dumps(dict(map_sha256=sha,runs=runs),indent=2))
    print(sum(r['passed'] for r in runs),'of',len(runs),'passed')
    for r in runs:
        if not r['passed']:print(r)

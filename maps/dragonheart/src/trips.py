"""Build a compact independent first-sector replay for each order."""
import json,re
from pathlib import Path

def trips(out,sha,boards):
    manifest=json.loads((out/'orders.json').read_text())
    assert manifest['map_sha256']==sha
    result={}
    for item in manifest['runs']:
        assert item['passed']
        key=''.join(k[0] for k in item['order'])
        src=json.loads((out/f'order_{key}.json').read_text())
        assert sha==src['map_sha256']
        signals=(out/f'order_{key}_signals.log').read_text()
        events=[[[int(a),int(b)] for a,b in re.findall(r'\[(\d+)\].*sends "Gong_'+g['key']+r'_State(\d+)"',signals)] for g in boards]
        trace=src['path']['points'][:src['path']['sectors'].index(2):3]
        result[key]=dict(events=events,time=item['time'],points=item['points'],trace=trace)
    assert len(result)==24
    return result

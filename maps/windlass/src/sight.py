"""Additional sight-line sampling at real positions, with native surfaces at rest."""
from models import populate,out
import csv,json,math
from ballance.verify.camera_occlusion import analyze_camera_occlusion
from collections import Counter
scene,_=populate(False)
sample=[]
frames=[]
for r in csv.DictReader((out/'project/steer.csv').open()):
    p=[float(r['x']),float(r['y'])-2,float(r['z'])]
    if not sample or math.dist(sample[-1],p)>1.5:
        frames.append(int(r['frame']))
        sample.append(p)
g=analyze_camera_occlusion(scene,sample_points=sample,strict=True)
for finding in g['findings']:
    finding['frame']=frames[finding['sample_index']]
print(g['status'],len(sample),g['occluded_samples'],g['blind_spots'])
print([(f['frame'],f['position'])for f in g['findings'] if not f['clear_directions']][:14])
print(Counter(v['primary_occluder'] for f in g['findings'] for v in f['details'].values()).most_common(15))
(out/'sight.json').write_text(json.dumps(g,indent=2))

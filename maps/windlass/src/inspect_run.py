import json,os
v=json.load(open(os.environ['OUT']+'/verification.json'))['checks']
g=v['camera_occlusion'];print('camera',g['occluded_samples'],g['blind_spots'],[(k['position'],[d.get('primary_occluder') for d in k.get('details',{}).values()])for k in g['findings']][:14])
g=v['mechanisms'];print(g['findings'][:1]);print(len(g['findings']))
z=v['mechanism_motion'];print([(k,str(v)[:118])for k,v in z.items()if k not in ['bodies','observed_states']][:12])

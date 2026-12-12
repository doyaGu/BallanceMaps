"""Export the actual packed file and build-specific arrow-only recordings."""
import hashlib, json
from workspace import SOURCE, LEVEL
from build import release, out
from recover import replay_keys

def issue():
    bundle=SOURCE
    digest=hashlib.sha256(release.read_bytes()).hexdigest()
    recording={'map_sha256':digest,'seed':1,'delta_ms':16.667}
    for engine,tag in [('viewer','screens'),('checkpoints','complete'),('alternate','downshaft_view'),('wind','tide_showcase'),('vault','chord_view')]:
        data=json.loads((out/tag/'result.json').read_text())
        assert data['map_sha256']==digest and data['finish'] and not data['falls']
        recording[engine]=dict(finish=data['finish'],keys=replay_keys(tag,data['finish']),
                               events=[event for event in data['signals'] if event[1]!='Life_Up'])
    (bundle/'Inputs.json').write_text(json.dumps(recording,indent=2)+'\n')
    assert LEVEL.read_bytes()==release.read_bytes()
    print(digest)


if __name__=='__main__':
    issue()

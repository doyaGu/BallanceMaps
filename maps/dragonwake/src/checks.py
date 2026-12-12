"""Strict project and gameplay verification in the complete game harness."""
from build import nmo, project, game, out
from ballance.verify.report import verify
import json

if __name__ == '__main__':
    result = verify(project, nmo, strict=True, game=game, frames=15700)
    (out/'verification.json').write_text(json.dumps(result, ensure_ascii=False, indent=2))
    print({name:gate['status'] for name,gate in result['checks'].items()})
    if result['status'] != 'passed':
        raise SystemExit('Review verification.json')

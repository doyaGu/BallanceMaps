"""Test rig for normal lives. A separate test-only CMO, never shipped in the NMO."""
from ballance.runtime import harness
from build import out,nmo

def normal_game(sector=1,ball='Wood'):
    file=out/f'normal-{harness.cache_fingerprint(nmo)}-{sector}-{ball}.cmo'
    if not file.is_file():
        settings=harness.ARRAYS['GameSettings']
        i=[v['name'] for v in settings['columns']].index('Godmode?')
        row=settings['rows'][0]
        previous=row[i]
        try:
            row[i]=False
            harness.write(file,nmo,sector,ball)
        finally:
            row[i]=previous
    return file

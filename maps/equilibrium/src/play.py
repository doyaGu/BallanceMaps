"""Launch the issued file in libnmo with unmodified game inputs, or replay only arrow keys."""
import argparse
import hashlib
import os
import json
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory

from workspace import SOURCE, WORK, LEVEL, configure


def arrow_script(trace,folder):
    """Schedule each key edge once. The Lua hook runs after the previous frame."""
    edges={}
    for interval in trace['keys']:
        key,first,last=re.fullmatch(r'(Up|Down|Left|Right)@(\d+)-(\d+)',interval).groups()
        first,last=int(first),int(last)
        if first<1 or last<first or last>trace['finish']:
            raise ValueError(interval)
        edges.setdefault(first-1,[]).append((key,'true'))
        edges.setdefault(last,[]).append((key,'false'))
    path=folder/'arrows.lua'
    with path.open('w') as stream:
        print('local edits = {',file=stream)
        for frame,changes in sorted(edges.items()):
            pairs=','.join('{"'+k+'",'+v+'}' for k,v in changes)
            print(f'  [{frame}]={{{pairs}}},',file=stream)
        print("""}
function on_frame(run)
    local keys = edits[run.frame]
    if keys then
        for _,edge in ipairs(keys) do run:key(edge[1],edge[2]) end
    end
end""",file=stream)
    return str(path)


def launch():
    parser = argparse.ArgumentParser()
    edition=parser.add_mutually_exclusive_group()
    edition.add_argument('--shuttle',action='store_true',help='use the west gallery with the lower catch road')
    edition.add_argument('--origin',action='store_true',help='explore the prototype workshop below CP3')
    edition.add_argument('--home',action='store_true',help='return via CP7 to balance the original street')
    edition.add_argument('--skyline',action='store_true',help='play the cloud circuit through CP6')
    edition.add_argument('--calibre',action='store_true',help='play the three coupled gears through CP5')
    edition.add_argument('--relay',action='store_true',help='play the three-district revision')
    edition.add_argument('--exchange',action='store_true',help='load the borrowed-bridge edit')
    parser.add_argument('--replay', action='store_true')
    start = parser.add_mutually_exclusive_group()
    start.add_argument('--cp1','--west', dest='sector', action='store_const', const=2,
                       help='practise the four districts from the stock CP1 reset point')
    start.add_argument('--cp2', dest='sector', action='store_const', const=3,
                       help='start at the lower junction with both deliveries outstanding')
    start.add_argument('--cp3', dest='sector', action='store_const', const=4,
                       help='practise the vault from the stock CP3 reset point')
    start.add_argument('--cp4', dest='sector', action='store_const', const=5,
                       help='practise the climb from CP4')
    start.add_argument('--cp5',dest='sector',action='store_const',const=6)
    start.add_argument('--cp6',dest='sector',action='store_const',const=7)
    start.add_argument('--cp7',dest='sector',action='store_const',const=8)
    parser.set_defaults(sector=1)
    parser.add_argument('--verify', action='store_true', help='deterministic non-interactive playback check')
    parser.add_argument('--smoke', action='store_true', help='run a short local viewer check')
    parser.add_argument('--trace', default='viewer', choices=['viewer', 'checkpoints', 'alternate', 'wind', 'vault'])
    args = parser.parse_args()
    if args.shuttle:args.origin=True
    configure(view=args.trace != "checkpoints")
    if args.sector==6 and not (args.calibre or args.skyline or args.home or args.origin):parser.error('CP5 requires --calibre, --skyline or --home')
    if args.sector==7 and not (args.skyline or args.home or args.origin):parser.error('CP6 requires --skyline or --home')
    if args.sector==8 and not (args.home or args.origin):parser.error('CP7 requires --home')
    variant='Shuttle' if args.shuttle else 'Origin' if args.origin else 'Homecoming' if args.home else 'Skyline' if args.skyline else 'Calibre' if args.calibre else 'Relay' if args.relay else 'Exchange' if args.exchange else None
    root=WORK.parent/variant if variant else WORK
    level=root/'Equilibrium.nmo' if variant else LEVEL
    inputs=root/'Inputs.json' if variant else SOURCE/'Inputs.json'
    if variant:
        os.environ['OUT']=str(root)
        if args.replay or args.verify:
            args.trace='vault' if args.exchange else 'viewer'
    from ballance.runtime import FRAME_MS
    from boot import normal_game
    from build import nmo, game
    if args.sector != 1 and (args.replay or args.verify):
        parser.error('Use --cp1, --cp2, --cp3, --cp4, --cp5, --cp6 or --cp7 only for manual practice.')
    if args.trace=='vault' and (args.replay or args.verify):
        args.sector=4
    if args.calibre and (args.replay or args.verify):args.sector=5
    if args.skyline and (args.replay or args.verify):args.sector=6
    if args.home and (args.replay or args.verify):args.sector=7
    if args.origin and (args.replay or args.verify):args.sector=4
    base = normal_game(args.sector)
    with TemporaryDirectory(prefix='equilibrium-') as name:
        local = Path(name) / 'Level_01.NMO'
        shutil.copyfile(level, local)
        cmd = [nmo.executable, 'behavior', 'run', '--physics', 'ivp', '--write', name,
               '--path', str(game)]
        if args.verify:
            if args.trace != 'checkpoints':
                cmd += ['--headless', '--shot', f'{name}/start.png@430']
        else:
            cmd.append('--window')
        if variant and not args.verify:
            renderer=os.getenv('EQ_RENDERER','gpu' if (args.skyline or args.home or args.origin) and os.sys.platform=='darwin' else 'soft')
            if renderer=='soft':
                os.environ.setdefault('SDL_RENDER_DRIVER','software')
            cmd += ['--renderer',renderer]
        if args.smoke:
            shot=('window','west-window','cp2-window','cp3-window','cp4-window','cp5-window','cp6-window','cp7-window')[args.sector-1]
            cmd += ['--mute', '--shot', f'{root}/{shot}.png@{430 if args.sector<4 else 1080}', '-n', '480' if args.sector<4 else '1140']
        if args.replay or args.verify:
            recording = json.loads(inputs.read_text())
            if hashlib.sha256(local.read_bytes()).hexdigest() != recording['map_sha256']:
                raise SystemExit('回放与关卡的版本不同。')
            trace = recording[args.trace]
            cmd.extend(['--delta', FRAME_MS, '--seed', '1', '--lua', arrow_script(trace,Path(name)),
                        '-n', str(trace['finish'] + 180)])
        if not args.verify:
            return subprocess.run(cmd + [str(base)], cwd=game, stdout=subprocess.DEVNULL).returncode
        run = subprocess.run(cmd + [str(base)], cwd=game, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=True)
        events = [(int(f), n.decode()) for f, n in re.findall(
            rb'\[ *(\d+)\][^\n]*?sends "(EQ_\w+|Checkpoint reached|Ball Off|Level_Finish)"', run.stdout)]
        # Gameplay broadcasts checkpoint and finish to two recipients.
        # Keep every lock emission so a duplicate script activation fails.
        clean = []
        for event in events:
            if event[1].startswith('EQ_') or event not in clean:
                clean.append(event)
        events = clean
        expected = [tuple(e) for e in trace['events']]
        print(args.trace, events)
        if events != expected or not events or events[-1][1] != 'Level_Finish':
            raise SystemExit('回放事件与原始记录不一致。')
        if args.trace != 'checkpoints' and not (Path(name)/'start.png').is_file():
            raise SystemExit('libnmo 没有输出开场画面。')
        (root/('keys-'+recording['map_sha256']+'-'+args.trace+'.json')).write_text(json.dumps(dict(
            map_sha256=recording['map_sha256'], engine=nmo.executable, signals=events,
            inputs_sha256=hashlib.sha256(inputs.read_bytes()).hexdigest()),indent=2)+'\n')
        return 0


if __name__ == '__main__':
    raise SystemExit(launch())

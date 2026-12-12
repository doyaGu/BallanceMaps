"""IVP acceptance checks for the playable opening. Use --run to refresh recordings."""
import csv
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from math import acos, atan2, degrees, dist
import os
from pathlib import Path
import subprocess
import sys

from build import out, project, release, nmo
from workspace import SOURCE, LEVEL
from course import Layout, course
from trial import simulate, normal_game
from cases import probes
from recover import recover, retry_with_paper
from issue import issue
from gauge import sweep
from scale_test import SEQUENCE, run_sweep
from setbacks import run as setback_run, trial_cases
from west import low_pass
from seam_check import check_seams
from finish_check import inspect, check_flap
from east_runs import run as east_run
from tide_runs import run as tide_run, routes as tide_routes

EAST = tuple('EQ_East_'+s for s in 'Berthed Witness C B A Released Docked Open'.split())
NORTH=tuple('EQ_North_'+s for s in ('Delivered','A','B','C'))
SOUTH=tuple('EQ_South_'+s for s in ('Loaded','Raised','Armed'))
WIND_EXIT=('EQ_Wind_Moored','EQ_Wind_Open')
VAULT=tuple('EQ_Vault_'+n for n in 'Crank Borrowed Unloaded Withdrawn Collected Open'.split())
DEEP=('EQ_Axis_Open','EQ_Axis_Caught','EQ_Axis_Level','Checkpoint reached',*VAULT,'Checkpoint reached','Level_Finish')
RETURN=('Checkpoint reached',*NORTH,*SOUTH,*WIND_EXIT,*DEEP)
CORE = ('EQ_Street_Engaged','EQ_Street_Locked','EQ_Winch_Engaged','EQ_Winch_Locked',
        'Checkpoint reached',*SEQUENCE,*EAST,*RETURN)
ALT = (*CORE[:5], *EAST[1:3], 'EQ_East_Outer', EAST[4], *SEQUENCE, EAST[0], *EAST[-3:], *RETURN)
MOOR=(*WIND_EXIT,'Checkpoint reached',*SEQUENCE,*EAST,*DEEP)
WIND=(*CORE[:5],*NORTH,*SOUTH,*MOOR)
WIND_SHOTS=','.join(map(str,range(9700,62000,130)))
FAILURES = {'unlatched':0, 'latched':2, 'high':4, 'berth':5}
FRAMES = dict(latched=2400,miss=3000,early=1150,high=7780,berth=10500,retrace=70000,downshaft=70000,quay=70000)
SHOTS = '430,716,875,970,1075,1208,1315,1490,1680,1795,1886,2205,2405,2500,2770,2895,3230,4010,4250,4720,4910,5330,6360,6750,6765,6830,6840,6940,7007,7310,7870,8390,8700,9090,9470,9750,9915,10110,11240,11950,12200,12410,12700,12900,13870,14900,15300,15500,15700,15830,16000,16200,16300,16600,16910,17330,17950,18200,19100,19900,20300,20600,20800,21000,21200,21450,21600,21750,21900,22150,22250,22350,22450,22550,22650,22750,22800,22900,23000,23100,23200,23300,23500,23700,23900,24100,24400,24700,24900,25100,25300,25500,25700,25900,26100,26200,26300,26400,26500,26600,26800,27000,27300,27600,27900,28100'

def get(file):
    return json.loads(file.read_text())

def refresh():
    assert release.read_bytes()==LEVEL.read_bytes(), 'Rebuild with tools/maps.py build equilibrium first'
    viewer = os.environ['NMO_VIEW']
    env = dict(os.environ, NMO=viewer, FRAMES='70000', SHOTS=SHOTS, MOTION='1')
    normal_game()
    def test(label):
        if label=='complete':
            simulate(get(project/'route_points.json'),label,70000,record=True)
        elif label=='downshaft_view':
            subprocess.run([sys.executable,'cases.py',label],env=env,check=True)
        elif label=='screens':
            subprocess.run([sys.executable,'trial.py',label],env=env,check=True)
        else:
            simulate(probes()[label],label,FRAMES.get(label,1930))
            if label in FAILURES:
                recover(label,71000)
            if label=='miss':
                retry_with_paper()
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(test, ('complete','screens','berth','high','unlatched','latched','miss','early','retrace','downshaft','downshaft_view','quay')))
    normal_game(2)
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(east_run, ('east','outer','transfer','circuit','backhaul','quick')))
    normal_game(3)
    normal_game(4)
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(tide_run, ('north','south','transfer','cp2','cp3','sealed','inside','empty','late','idle','aboard','north_loss','south_loss')))
    subprocess.run([sys.executable,'tide_runs.py','showcase'],env=dict(env,SHOTS=WIND_SHOTS),check=True)
    from axis_runs import cases as shaft_cases, run as shaft_test
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(shaft_test,shaft_cases()))
    subprocess.run([sys.executable,'vault_runs.py'],check=True)
    subprocess.run([sys.executable,'vault_runs.py','chord_view'],env=env,check=True)
    setback_run(list(trial_cases()))
    run_sweep()
    sweep()
    sweep(through=True)
    issue()
    for label,settings in [('viewer',env),('checkpoints',os.environ),('alternate',env),('wind',env),('vault',env)]:
        subprocess.run([sys.executable,'play.py','--verify','--trace',label],env=settings,check=True)


def steering(tag):
    with (out/tag/'steer.csv').open() as stream:
        return {int(r['frame']):(float(r['x']),float(r['y']),float(r['z']),r['object_name']) for r in csv.DictReader(stream)}

def mechanics(events,layout):
    names = ['P_Modul_30_Wippe','P_Modul_37_Bridge','P_Ball_Wood_MF']
    weights={}
    bodies = {name:{} for name in names}
    with (out/'complete/motion.csv').open() as log:
        for row in csv.reader(log):
            if row[2] in bodies:
                bodies[row[2]][int(row[0])] = list(map(float,row[3:]))
            elif row[2].startswith('P_Ball_Stone_MF') and row[0] in ('4600','5000'):
                weights.setdefault(row[1],{})[int(row[0])]=list(map(float,row[3:]))
    plank,hinge,timber = [bodies[n] for n in names]
    # Identify the upper siding by its position before the push.
    weight, = (m for m in weights.values() if 4600 in m and abs(m[4600][14]+47.5)<2)
    trace = steering('complete')
    engage,lock = events[:2]
    angle = lambda m:degrees(atan2(m[1],m[0]))
    swing = angle(plank[850])-min(angle(plank[f]) for f in range(890,951))
    assert swing>3 and trace[850][3]=='Ball_Wood'
    assert trace[1120][1]<-12 and trace[1120][3]=='Ball_Wood'
    x,z = layout.slot
    socket = (x, layout.span[1]-14.8+2,z)
    positions = [timber[f][12:15] for f in (360,engage,lock)]
    assert dist(socket,positions[0])>20 and dist(socket,positions[1])<3.3
    assert dist(socket,trace[engage][:3])>6 and dist(socket,positions[2])<2
    # Check the physical landmarks within the leg, allowing slight timing drift.
    paper=[q for f,q in trace.items() if lock<f<3200 and q[3]=='Ball_Paper']
    lift=max(q[1] for q in paper if 26<q[2]<36)-min(q[1] for q in paper if 40<q[2]<62)
    assert lift>14 and any(5<x<30 and y>0 and abs(z)<2 for x,y,z,_ in paper)
    # Relative rotation from two world matrices, independent of the bridge's base yaw.
    cosine=(sum(hinge[4600][j]*hinge[5200][j] for j in (0,1,2,4,5,6,8,9,10))-1)/2
    rotation=degrees(acos(max(-1,min(1,cosine))))
    travel=dist(weight[4600][12:15],weight[5000][12:15])
    assert rotation>75 and travel>35 and trace[4950][3]=='Ball_Stone'
    assert any(x < -70 and y>6 and abs(z+110)<2 for f,(x,y,z,_) in trace.items() if 6300<f<6650)
    return dict(lever_swing_deg=round(swing,2),wood_load_xyz=positions,
                socket_xyz=socket,player_distance_at_engage=round(dist(socket,trace[engage][:3]),2),
                paper_rise=round(lift,2),stone_travel=round(travel,2),bridge_rotation_deg=round(rotation,2))

def check_scale(read,layout,results):
    # Three negative controls check the actual edge stops. Walking up to the
    # receiver or trying to press past the first pawl mustn't issue a load.
    for name,prefix in [('sealed',0),('vacant',0),('no_crank',2)]:
        d=read(name)
        assert not d['finish'] and not d['falls']
        assert [n for f,n in d['signals'] if n.startswith('EQ_West_')]==list(SEQUENCE[:prefix])
    assert -165<steering('sealed')[3799][2]<-162
    assert -510<steering('vacant')[3799][0]<-507
    assert -480<steering('no_crank')[4299][0]<-474
    recoveries={}
    for tag,count in [('low_fall',2),('loop_fall',4),('shipping_fall',7),('outbound_fall',10)]:
        failed=read(tag)
        d=read(tag+'_retry')
        assert d['finish'] and d['ball']=='Wood'
        assert d['falls']==failed['falls'] and len(d['falls'])==1
        seq=[n for _,n in d['signals'] if n!='Life_Up']
        expected=['Checkpoint reached',*SEQUENCE,*EAST,*RETURN]
        expected.insert(count+1,'Ball Off')
        assert seq==expected,(tag,seq)
        fall=d['falls'][0]
        ret=steering(tag+'_retry')
        if tag=='shipping_fall':
            # The new vault lowers the death volume. The player has already
            # left the ledge at reception, before Ball Off is broadcast.
            sent,received=(next(f for f,n in d['signals'] if n==s) for s in SEQUENCE[5:7])
            drop=steering(tag)
            assert sent<received<fall and drop[sent][1]>0 and drop[received][1]<-50
        first=min(f for f,(x,h,z,_) in ret.items() if f>fall and -500<x<-413 and abs(z+120)<41)
        recoveries[tag]=round((first-fall)*.016667,2)
        assert recoveries[tag]<90
    # Both approaches and both legal returns were actually driven.
    for name,is_low,loop in [('complete',False,True),('quay',True,True),('downshaft_view',True,False)]:
        track=steering(name)
        # The exit bend past CP2 now crosses the same X range as the quay.
        events=results[name]['signals']
        start=next(f for f,n in events if n=='Checkpoint reached')
        depot=next(f for f,n in events if n==SEQUENCE[0])
        approach=[q[2] for f,q in track.items() if start<f<depot and -390<q[0]<220]
        assert (max(approach)>195)==is_low
        crank=next(f for f,n in events if n==SEQUENCE[2])
        returned=next(f for f,n in events if n==SEQUENCE[4])
        assert (min(q[0] for f,q in track.items() if crank<=f<=returned)<-780)==loop
    # Use dynamic IVP body positions before each catch, excluding the last
    # few units of travel where the pawl seats and freezes the object.
    events={n:f for f,n in results['complete']['signals']}
    pos={'Poise':{},'Carriage':{}}
    with (out/'complete/motion.csv').open() as stream:
        for line in stream:
            if '"Poise"' not in line and '"Carriage"' not in line:
                continue
            v=line.split(',')
            pos[v[2].strip('"')][int(v[0])]=tuple(float(x) for x in v[15:18])
    def at(name,event):
        f=events['EQ_West_'+event]
        data=pos[name]
        t=max(i for i in data if i<=f)
        assert f-t<4
        return data[t]
    arms=[at('Poise',e) for e in ('Near','Far','Middle')]
    levers=[round(x-layout.hall[0],2) for x,y,z in arms]
    assert 34<levers[0]<39 and 67<levers[1]<73 and 49<levers[2]<56
    roll={f:v for f,v in pos['Carriage'].items() if f<=events['EQ_West_Received']}
    first,last=min(roll),max(roll)
    assert abs(first-events['EQ_West_Dispatched'])<4 and abs(last-events['EQ_West_Received'])<4
    assert roll[last][0]-roll[first][0]>75 and roll[first][1]-roll[last][1]>15
    assert max(abs(v[2]-layout.hall[2]) for v in roll.values())<3
    assert all(roll[i+1][0]-roll[i][0]<1 for i in range(first,last))
    return dict(arm_positions_before_lock=levers,carriage_drop=round(roll[first][1]-roll[last][1],2),
                carriage_advance=round(roll[last][0]-roll[first][0],2),
                travel_seconds=round((last-first)*.016667,2),seconds_to_depot_after_loss=recoveries)


def check_foundry(read,results):
    west_outer=tuple('EQ_East_Outer' if n==EAST[3] else n for n in CORE)
    for tag,order in [('transfer',CORE),('circuit',ALT),('quick',west_outer)]:
        d=read(tag)
        assert d['finish'] and not d['falls'] and d['ball']=='Wood'
        assert tuple(n for f,n in d['signals'] if n!='Life_Up')==order[4:]
    # Approaching the lever without shipping from the west must leave the shutter closed.
    for tag,middle in [('east',EAST[3]),('outer','EQ_East_Outer')]:
        d=read(tag)
        assert not d['finish'] and not d['falls']
        assert [n for f,n in d['signals'] if n.startswith('EQ_')]==[*EAST[1:3],middle,EAST[4]]
        track=steering(tag)
        assert any(abs(x-469)<1 and abs(z-328)<1 for x,y,z,b in track.values())
        assert 343<track[max(track)][2]<345
    trip=read('backhaul')
    assert trip['finish'] and not trip['falls'] and trip['ball']=='Wood'
    assert [n for f,n in trip['signals'] if n!='Life_Up']==[
        'Checkpoint reached',*EAST[1:5],*SEQUENCE,EAST[0],*EAST[5:],*RETURN]
    depot=next(f for f,n in trip['signals'] if n==SEQUENCE[0])
    assert any(f<depot and abs(x-480)<1 and z>342 for f,(x,h,z,b) in steering('backhaul').items())
    stats={}
    for tag,x in [('transfer',480),('quick',452),('backhaul',480),('circuit',452)]:
        events={n:f for f,n in results[tag]['signals']}
        between=[u for f,(u,h,z,b) in steering(tag).items()
                 if events[EAST[0]]<f<events[EAST[5]] and abs(z-214)<1 and h<3 and b=='Ball_Wood']
        assert between and all(abs(u-x)<2 for u in between)
        stats[tag]=dict(first='east' if events[EAST[1]]<events[SEQUENCE[0]] else 'west',lower_lane_x=x)
    for tag,position in [('cast_fall',3),('drum_fall',4)]:
        failed=read(tag)
        retry=read(tag+'_retry')
        assert retry['finish'] and retry['ball']=='Wood'
        assert retry['falls']==failed['falls'] and len(retry['falls'])==1
        order=['Checkpoint reached',*EAST[1:5],*SEQUENCE,EAST[0],*EAST[5:],*RETURN]
        order.insert(position,'Ball Off')
        assert [n for _,n in retry['signals'] if n!='Life_Up']==order
        recovery=steering(tag+'_retry')
        assert recovery[min(recovery)][3]=='Ball_Stone'
        back=min(f for f,(x,y,z,b) in recovery.items() if abs(x-610)<4 and z>140)
        seconds=(back-retry['falls'][0])*.016667
        assert seconds<90
        stats[tag]=dict(seconds_to_gallery=round(seconds,2))
    for tag in ('complete','screens','downshaft_view'):
        track=steering(tag)
        events={n:f for f,n in results[tag]['signals']}
        outer=tag=='downshaft_view'
        middle='EQ_East_Outer' if outer else EAST[3]
        for name in (EAST[2],middle,EAST[4]):
            assert track[events[name]][3]=='Ball_Stone'
        sent=events[EAST[5]]
        end=events[EAST[6]]
        assert track[sent][3]=='Ball_Wood'
        lane=452 if outer else 480
        assert any(abs(x-lane)<2 and y<3 and abs(z-214)<1 for f,(x,y,z,b) in track.items()
                   if events[EAST[4]]<f<sent and b=='Ball_Wood')
        drums={'InsideRoll':[],'OutsideRoll':[]}
        roll={}
        with (out/tag/'motion.csv').open() as stream:
            for line in stream:
                if 'Roll"' not in line and '"Carriage"' not in line:
                    continue
                v=line.split(',')
                name=v[2].strip('"')
                f=int(v[0])
                if name in drums and f<=events[middle]:
                    drums[name].append(float(v[15]))
                if name=='Carriage' and sent<=f<=end:
                    roll[f]=tuple(map(float,v[15:18]))
        inner,other=(a[-1]-a[0] for a in drums.values())
        assert (other>8 and abs(inner)<1) if outer else (inner<-8 and abs(other)<1)
        first,last=min(roll),max(roll)
        assert first-sent<4 and end-last<4
        advance=roll[last][0]-roll[first][0]
        drop=roll[first][1]-roll[last][1]
        assert advance>70 and drop>15 and max(abs(v[2]-328) for v in roll.values())<2
        assert all(abs(roll[i+1][0]-roll[i][0])<1 for i in range(first,last))
        stats[tag]=dict(lower_lane_x=lane,roller_travel=round(other if outer else -inner,2),
                        carriage_advance=round(advance,2),carriage_drop=round(drop,2),
                        travel_seconds=round((last-first)*.016667,2))
    return stats


def check_tide(read):
    stats={}
    for name,order in [('north',WIND[4:]),('south',('Checkpoint reached',*SOUTH,*NORTH,*MOOR)),
                       ('showcase',WIND)]:
        tag='tide_'+name
        d=read(tag)
        assert d['finish'] and not d['falls'] and d['ball']=='Wood',tag
        assert tuple(n for f,n in d['signals'] if n!='Life_Up')==order,(tag,d['signals'])
        log=steering(tag)
        when={n:f for f,n in d['signals']}
        # Check the moving bodies in IVP, before the final short seating move.
        delivered=when[NORTH[0]]
        loaded,raised,armed=(when[n] for n in SOUTH)
        roller=[]
        letter=[]
        with (out/tag/'motion.csv').open() as data:
            for row in csv.reader(data):
                if row[2]=='Courier' and int(row[0])<=delivered:
                    letter.append(tuple(map(float,row[15:18])))
                if row[2]=='AnchorRoll' and int(row[0])<loaded:
                    roller.append(tuple(map(float,row[15:18])))
        x,y,z=zip(*letter)
        assert min(x)<131 and max(x)>189 and min(z)<-569 and y[0]-y[-1]>27
        assert dist(letter[-1],(147,-62.7,-510))<5
        assert roller[0][0]-roller[-1][0]>39
        assert all(abs(a[2]-600)<1.5 for a in roller)
        for i,sig in enumerate(NORTH[1:]):
            _,h,_,b=log[when[sig]]
            assert b=='Ball_Paper' and abs(h-(-34.7+13.5*(i+1)))<1
        assert log[loaded][3]==log[armed][3]=='Ball_Wood'
        assert any(dist(log[f][:3],(-90,-34.7,600))<5.5 for f in range(loaded,raised-165))
        assert when[MOOR[0]]>=max(armed,when[NORTH[-1]])+140
        a,h,c,b=log[when[MOOR[1]]]
        assert b=='Ball_Paper' and dist((a,h,c),(-160,-34.7,520))<4.5
        checkpoints=[f for f,e in d['signals'] if e=='Checkpoint reached']
        assert len(checkpoints)==4
        for f,center in zip(checkpoints[1:],((-80,-58,150),(-580,-153,210),(-220,-178,-70))):
            assert dist(log[f][:3],center)<8,(name,f,center)
        stats[name]=dict(courier_drop=round(y[0]-y[-1],2),roller_advance=round(roller[0][0]-roller[-1][0],2),
                         seconds_to_moor=round((when[MOOR[0]]-max(armed,when[NORTH[-1]]))*.016667,2))
    for tag,order in [('empty',SOUTH),('idle',()),('aboard',SOUTH[:1]),('late',NORTH)]:
        d=read('tide_'+tag)
        assert not d['finish'] and not d['falls']
        assert tuple(n for _,n in d['signals'] if n.startswith('EQ_'))==order,(tag,d['signals'])
        if tag=='late':
            times={n:f for f,n in d['signals']}
            assert times[NORTH[1]]-times[NORTH[0]]>180
    assert -134<steering('tide_empty')[7700][0]<-132
    assert 149<steering('tide_idle')[5500][0]<151
    assert -153<steering('tide_aboard')[5500][0]<-149
    for name,first,second in [('north_loss',NORTH,SOUTH),('south_loss',SOUTH,NORTH)]:
        label='tide_'+name
        failed=read(label)
        retry=read(label+'_retry')
        assert retry['finish'] and retry['ball']=='Wood'
        assert len(retry['falls'])==1 and retry['falls']==failed['falls']
        expected=('Checkpoint reached',*first,'Ball Off',*second,*MOOR)
        assert tuple(n for _,n in retry['signals'] if n!='Life_Up')==expected
        lost=retry['falls'][0]
        elapsed=next(f for f,n in retry['signals'] if n==second[0])-lost
        stats[name]=dict(seconds_to_next_operation=round(elapsed*.016667,2))
    restart=read('tide_cp2')
    assert restart['finish'] and not restart['falls'] and restart['ball']=='Wood'
    assert [n for f,n in restart['signals'] if n.startswith('EQ_')]==[n for n in CORE[5:] if n.startswith('EQ_')]
    final=read('tide_cp3')
    assert final['finish'] and not final['falls'] and final['ball']=='Wood'
    assert tuple(n for _,n in final['signals'] if n!='Life_Up')==('Checkpoint reached',)*2+DEEP[3:]
    return stats


def check_axis(read,results):
    '''Inspect both paths at the drum and check the physical clutch before capture.'''
    for tag in ('tide_sealed','axis_freight_only','axis_wind_only'):
        d=read(tag)
        assert not d['finish'] and not d['falls'],tag
        assert not any(n.startswith('EQ_Axis_') for f,n in d['signals'])
        x,y,z=d['last'][1]
        assert abs(x+150)<1 and 169<z<171 and abs(y+58.7)<.5
    for tag,expected in [('axis_freight_only',(*SEQUENCE,*EAST)),
                         ('axis_wind_only',(*NORTH,*SOUTH,*WIND_EXIT)),
                         ('axis_no_charge',(*NORTH,*SOUTH,*WIND_EXIT,*SEQUENCE,*EAST,DEEP[0]))]:
        d=read(tag)
        assert not d['finish'] and not d['falls']
        assert tuple(n for _,n in d['signals'] if n.startswith('EQ_'))==expected
    staged=read('axis_staged')
    assert staged['finish'] and not staged['falls'] and staged['ball']=='Wood'
    cp='Checkpoint reached'
    assert tuple(n for _,n in staged['signals'] if n!='Life_Up')==(
        cp,*SOUTH,*SEQUENCE,*EAST,cp,*NORTH,*WIND_EXIT,*DEEP)
    lanes={}
    for tag,side in [('tide_inside',1),('tide_transfer',-1)]:
        d=read(tag)
        assert d['finish'] and not d['falls'] and d['ball']=='Wood'
        assert tuple(n for _,n in d['signals'] if n!='Life_Up')==CORE[4:]
        cp=[f for f,n in d['signals'] if n=='Checkpoint reached']
        points=[q for f,q in steering(tag).items() if cp[1]<f<cp[2] and abs(q[2]+65)<1 and q[1]<-65 and -230<q[0]<-95]
        assert points and (max(q[0] for q in points)<-210 if side<0 else min(q[0] for q in points)>-111)
        lanes[tag]=[round(v,2) for v in points[0][:3]]
    for name,after in [('gallery_loss','EQ_Wind_Open'),('clutch_loss','EQ_Axis_Level')]:
        label='axis_'+name
        failed=read(label)
        d=read(label+'_retry')
        assert d['falls']==failed['falls'] and len(d['falls'])==1
        assert d['finish'] and d['ball']=='Wood'
        assert tuple(n for f,n in d['signals'] if n not in ('Life_Up','Ball Off'))==WIND[4:]
        fall=d['falls'][0]
        assert next(f for f,n in d['signals'] if n==after)<fall
        assert any(f>fall and n=='Life_Up' for f,n in d['signals'])
        assert any(fall<f<fall+420 and abs(x+80)<8 and abs(z-150)<2
                   for f,(x,y,z,_) in steering(label+'_retry').items())
    stats={}
    for tag in ('complete','tide_showcase'):
        t=steering(tag)
        when={n:f for f,n in results[tag]['signals']}
        unlocked,caught,level=[when[n] for n in DEEP[:3]]
        assert unlocked>max(when['EQ_Wind_Open'],when['EQ_East_Open'])
        assert t[unlocked][3]=='Ball_Wood' and level-caught>=150
        with (out/tag/'motion.csv').open() as stream:
            ball={int(r[0]):tuple(map(float,r[15:18])) for r in csv.reader(stream)
                  if r[2]=='ClutchBall' and int(r[0])<caught}
        first,last=min(ball),max(ball)
        assert caught-last<4 and first>=unlocked
        assert max(y for x,y,z in ball.values())-ball[first][1]>.42
        assert ball[first][0]-ball[last][0]>31 and ball[first][1]-ball[last][1]>5
        separation=dist(t[last][:3],ball[last])
        assert separation>19
        across=[q for f,q in t.items() if f>level and -248<q[0]<-160 and abs(q[2]-210)<2]
        assert across and max(abs(q[1]+58.7) for q in across)<.45
        stats[tag]=dict(charge_distance=round(ball[first][0]-ball[last][0],2),
                        player_distance_at_capture=round(separation,2),frames_to_level=level-caught)
    return dict(drum_crossings=lanes,clutch=stats)


def check_vault(read):
    """Require actual IVP travel into both catches before scripted seating."""
    cp='Checkpoint reached'
    run=(cp,)*3+(*VAULT,cp,'Level_Finish')
    def events(d):return tuple(n for f,n in d['signals'] if n!='Life_Up')
    for tag,x in [('vault_closed',-319),('vault_early',-525)]:
        blocked=read(tag)
        assert events(blocked)==(cp,)*3 and not blocked['finish'] and not blocked['falls']
        assert abs(blocked['last'][1][0]-x)<1
    exit_run=read('vault_exit')
    assert events(exit_run)==(cp,)*4+('Level_Finish',) and exit_run['finish']
    for name,past in [('stranded',4),('freed',6)]:
        label='vault_'+name
        first,retry=read(label),read(label+'_retry')
        assert retry['falls']==first['falls'] and len(first['falls'])==1
        assert events(retry)==run[:3+past]+('Ball Off',)+run[3+past:]
        assert retry['finish'] and retry['ball']=='Wood'
        log=steering(label+'_retry')
        fall=retry['falls'][0]
        assert any(fall<f<fall+440 and abs(x+580)<9 and abs(z-210)<2
                   for f,(x,y,z,_) in log.items())
        if name=='stranded':
            assert any(f>fall and abs(x+350)<1 and abs(z)<1 and abs(y+178.7)<.5
                       for f,(x,y,z,_) in log.items())
    stats={}
    for tag in ('vault_other','vault_chord','vault_backed'):
        d=read(tag)
        assert d['finish'] and not d['falls'] and events(d)==run,tag
        t=steering(tag)
        crank,borrow,unload,withdraw,capture,opened=[f for f,n in d['signals'] if n in VAULT]
        assert borrow-crank>=280 and withdraw-unload>=285 and opened-capture>=190
        # Sample the same marked span at its two landings.
        def over(x,z,start,end):
            return any(start<f<end and abs(u-x)<1 and abs(v-z)<1 and abs(y+178.7)<.45
                       for f,(u,y,v,_) in t.items())
        assert over(-410,40,unload,capture)
        assert over(-410,-170,0,crank)==(tag!='vault_other')
        assert (max(x for f,(x,y,z,b) in t.items() if withdraw<f<capture)<0)==(tag=='vault_chord')
        records={'PropDrum':[],'AxleKey':[]}
        with (out/tag/'motion.csv').open() as log:
            for r in csv.reader(log):
                if r[2] in records:records[r[2]].append((int(r[0]),*map(float,r[15:18])))
        drum,key=records.values()
        assert 0<=unload-drum[-1][0]<4 and 0<=capture-key[-1][0]<4
        prior=min(x for f,x,y,z in drum if f<crank)
        if tag=='vault_backed':assert -530<prior<-527
        travel=drum[0][1]-drum[-1][1]
        advance=key[-1][3]-key[0][3]
        assert 27<travel<32 and advance>35 and key[0][2]-key[-1][2]>3.5
        assert all(abs(x+300)<1.8 for f,x,y,z in key)
        stats[tag]=dict(drum_travel=round(travel,2),key_travel=round(advance,2),
                        key_descent=round(key[0][2]-key[-1][2],2),finish=d['finish'])
    direct=[]
    corrected=[]
    for q in (-.8,.8,-.4,.4,-.2,.2):
        tag='shoulder'+str(q)
        d=read(tag)
        if d['finish']:
            direct.append(q)
        else:
            assert not d['falls'] and events(d)==run[:7]
            d=read(tag+'_centered')
            corrected.append(q)
        assert d['finish'] and not d['falls'] and events(d)==run,tag
    stats['key_offsets']=dict(direct=direct,centered=corrected)
    assert stats['vault_chord']['finish']<read('tide_cp3')['finish']-1800
    return stats


def check():
    assert __debug__, 'Run without -O'
    bundle=out.parent
    digest=sha256(release.read_bytes()).hexdigest()
    assert digest==sha256(LEVEL.read_bytes()).hexdigest()
    assert get(project/'build_warnings.json')==[]
    source=get(out/'inputs/route.json')
    allowed={'Lintel','Drawbar','Pin','Truss','Girders','Barrier','BarrierBands'}
    allowed.update('Underwheel'+str(i) for i in range(4))
    allowed.update(('Dial0','Dial1','WestRatchet0','WestRatchet1','WestRatchet2'))
    allowed.update(('BalanceBeam','BalanceRibs','Poise','Carriage','SidingLeaf','LoopShutter',
                    'NearPawl','FarPawl','MiddlePawl','UpperShutter','BridgeBolt'))
    sensors={'NearSocket','FarSocket','MiddleSocket','SidingCrank','ReceiverSocket',
             'Backstop','WeighChannel'}
    allowed.update(('InsideRoll','OutsideRoll','MillGate','CableYoke'))
    allowed.update(part+leaf for part in ('Cast','Lace','Clamp') for leaf in 'ABC')
    sensors.update(('LandingEye','FarWitness','HaulLever','CapstanEye','OuterDie','DieA','DieB','DieC'))
    allowed.update('SlatA SlatB SlatC Courier LoadLift EmptyLift QuayBolt LockEast AnchorRoll Board LoadEye LoadStop Trolley'.split())
    sensors.update('PilotA PilotB PilotC WindEye Inbox CapstanBrake Cleat'.split())
    allowed.update('FreightLeaf BreezeLeaf FreightLeafTrim BreezeLeafTrim SpindleBolt ClutchBall WestFlag NorthFlag'.split())
    sensors.update('ClutchCup AirSocket CargoSocket KeyPlate'.split())
    allowed.update('LoanSpan LoanBands PropWalk Notch PropDrum ReturnWalk BoreWest BoreEast GuideWest GuideEast RopeLatch AxleKey FreeWheel'.split())
    sensors.update('LoanCrank PropCatch KeyBin'.split())
    targets=set()
    for s in source['scripts']:
        assert s['kind'] in ('interlock','rotate','weigh_house')
        if s['kind']=='weigh_house':
            assert set(s['origins'])<=allowed|sensors
            targets.update(s['origins'].keys()-sensors)
            targets.update(s['decks'])
            targets.update(('FreightLeafTrim','BreezeLeafTrim','WestFlag','NorthFlag','BalanceRibs','Board','LoadEye','Trolley'))
        targets.update([s['target'],*s.get('moves',{})])
    assert targets<=allowed,targets-allowed
    layout=Layout(course())
    p=layout.points[:layout.sector_starts[1]['point']+1]
    results={}
    def read(tag):
        d=get(out/tag/'result.json')
        assert d['map_sha256']==digest and not d['departure_falls'],tag
        results[tag]={k:d[k] for k in ('finish','falls','signals','ball')}
        return d
    for tag in ['complete','screens','retrace','paper_retry','downshaft','downshaft_view','quay',*(f+'_retry' for f in FAILURES)]:
        data=read(tag)
        assert data['finish'] and data['ball']=='Wood',tag
        seq=[name for _,name in data['signals'] if name!='Life_Up']
        expected=list(ALT if tag=='downshaft_view' else CORE)
        base=tag.removesuffix('_retry')
        if base in FAILURES:
            expected.insert(FAILURES[base],'Ball Off')
            assert data['falls']==read(base)['falls'] and len(data['falls'])==1
            assert any(f>data['falls'][0] and n=='Life_Up' for f,n in data['signals'])
        else:
            assert not data['falls']
        assert seq==expected,(tag,seq)
        assert data['finish']==data['signals'][-1][0]
    for tag in ('miss','early'):
        d=read(tag)
        assert not d['finish'] and not d['falls'] and [n for f,n in d['signals']]==['Life_Up']
    assert -10<steering('early')[1149][2]<-8
    assert steering('miss')[2840][1]<-12 and steering('paper_retry')[3219][3]=='Ball_Paper'
    for tag in ('downshaft','downshaft_view'):
        reverse=steering(tag)
        assert reverse[958][1]<-10 and reverse[1258][2]>120
        assert reverse[2109][3]=='Ball_Paper' and reverse[2109][1]<-12
    back=steering('retrace')
    # The additional load changes the flap crossing time. Locate the actual
    # return to the service plaza, then the departure over the raised bridge.
    locked=next(f for f,n in results['retrace']['signals'] if n=='EQ_Winch_Locked')
    near=next(f for f,(x,y,z,_) in back.items() if f>locked and abs(x+200.11)<3 and abs(z)<2)
    far=next(f for f,(x,y,z,_) in back.items() if f>near and abs(x+200.11)<3 and z<-80)
    assert far-near<360 and near-locked<600
    regain={}
    for tag,label,x,z in [('unlatched','load',7,11),('latched','span',12,0),
                          ('high','winch',-200,-110),('berth','checkpoint',240,0)]:
        retry=tag+'_retry'
        fall=results[retry]['falls'][0]
        next_try=min(f for f,(u,y,v,m) in steering(retry).items() if f>fall and abs(x-u)<4 and abs(z-v)<4)
        regain[label]=round((next_try-fall)*.016667,2)
        assert regain[label]<90
    traces=dict(viewer=CORE,checkpoints=CORE,alternate=ALT,wind=WIND,
                vault=('Checkpoint reached',)*2+DEEP[3:])
    for engine,expected in traces.items():
        d=get(out/f'keys-{digest}-{engine}.json')
        assert d['map_sha256']==digest and tuple(n for f,n in d['signals'])==expected
        assert d['inputs_sha256']==sha256((SOURCE/'Inputs.json').read_bytes()).hexdigest()
        results['arrows_'+engine]=dict(engine=d['engine'], signals=d['signals'])
    sweep_stats={}
    for kind in ('socket','return','scale'):
        sample=get(out/(kind+'.json'))
        assert sample['map_sha256']==digest
        cases=sample['cases']
        assert len(cases)==len({(q['offset'],q['settle']) for q in cases})==50
        sweep_stats[kind]=dict(passed=sum(q['passed'] for q in cases),total=len(cases),
                              failed_seeds=[q['seed'] for q in cases if not q['passed']])
    frames=[f for f,n in results['complete']['signals'] if n in CORE]
    west=check_scale(read,layout,results)
    east=check_foundry(read,results)
    tide=check_tide(read)
    shaft=check_axis(read,results)
    vault=check_vault(read)
    def length(path):
        return round(sum(dist(a[:2],b[:2]) for a,b in zip(path,path[1:])),2)
    zones=get(project/'death_zones.json')['boxes']
    finish=inspect(project)
    finish.update(fall_volumes=len(zones),bottom_depth=zones[-1][3]-zones[-1][2])
    finish.update(check_seams(project,LEVEL,nmo))
    flap={tag:check_flap(out/tag) for tag in ('complete','screens')}
    report=dict(finishing=finish,flaps=flap,scope='天衡 · 秤心长街、四方转运、轴下检修廊、倒城解轴，CP4 后临时登艇', backend='libnmo IVP',godmode=False,
                map_sha256=digest,plan_length_to_cp1=length(p),west=west,east=east,tide=tide,shaft=shaft,vault=vault,
                plan_lengths=dict(wind=length(tide_routes()['showcase'][0]),viaduct=length(layout.points),quay=length(low_pass(layout)),
                                  quay_direct=length(low_pass(layout,True)),east_first=length(probes()["both"])),
                delta_ms=16.667,controls_start_frame=360,script_targets=sorted(targets),
                physics=mechanics(frames,layout),seconds_from_ball_off_to_landmark=regain,
                sweeps=sweep_stats,runs=results)
    (bundle/'Verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    assert all(s['passed']==50 for s in sweep_stats.values())
    print('Passed',len(results),'runs',sweep_stats,regain,report['physics'])

if __name__=='__main__':
    if '--run' in sys.argv:
        refresh()
    check()

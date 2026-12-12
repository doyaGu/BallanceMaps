"""Check the full contact line of every custom deck in its playable positions."""
from collections import defaultdict
import json
from ballance.extract.scene import load

EPS=.0001

def check_seams(project,level,nmo):
    route=json.loads((project.parent/'inputs/route.json').read_text())
    moves={key:value[1] for script in route['scripts'] for key,value in script.get('moves',{}).items()}
    # Read world-space vertices back from the packed NMO, including float32 rounding.
    scene={o.name:o for o in load(level,nmo,hidden=True)}
    objects=json.loads((project/'manifest.json').read_text())['scenes'][0]['objects']
    edges=defaultdict(list)
    def collect(label,name,target=None):
        body=scene[name]
        offset=tuple(b-a for a,b in zip(body.at,target)) if target is not None else (0,0,0)
        for face in body.triangles:
            mat,t=face.material,face.points
            if not (mat.startswith(('Floor_Top','Floor_Trafo')) or mat=='Floor_Wood'):continue
            a,b,c=t
            if (b[0]-a[0])*(c[2]-a[2]) >= (b[2]-a[2])*(c[0]-a[0]):continue
            for a,b in zip(t,t[1:]+t[:1]):
                for axis,j in ((0,2),(2,0)):
                    if abs(a[axis]-b[axis])>EPS or abs(a[j]-b[j])<EPS:continue
                    u=a[axis]+offset[axis]
                    lo,hi=sorted(((a[j]+offset[j],a[1]+offset[1]),(b[j]+offset[j],b[1]+offset[1])))
                    edges[label,axis,round(u,4)].append((lo,hi))
                    if label in ('ServiceGalleries','VaultFloor','RimFloor','SkyFloor','HomeFloor','CourtFloor','MillDeck'):
                        # Every upward-facing face has the same winding. Opposite
                        # edge directions prove that both adjoining slabs exist.
                        side='+' if b[j]>a[j] else '-'
                        edges[label+side,axis,round(u,4)].append((lo,hi))
    for obj in objects:
        if obj.get('mesh',{}).get('obj','').startswith('sector'):
            collect('grid',obj['name'])
    for name in ('WorksFloor','BalanceBeam','SidingLeaf','Drawbar','Lintel','CastA','CastB','CastC'):
        pos=moves.get(name,scene[name].at)
        if name=='SidingLeaf':pos=(pos[0],pos[1]+18,pos[2])
        collect(name,name,pos)
        if name.startswith('Cast'):
            collect(name+'Low',name,(480,-.7,pos[2]))
            if name=='CastB':collect('Outer',name,(452,-.7,pos[2]))

    for name in ('LowerCross','WharfWalk','Underwind','PostRoad','LoadLift'):
        collect(name,name)
    collect('Moored','EmptyLift',(-160,-36.7,520))
    for name in ('ServiceGalleries','SpindleRamp'):
        collect(name,name)
    for name,x in [('FreightLeaf',-182),('BreezeLeaf',-226)]:
        collect(name,name,(x,-60.7,210))
    collect('VaultFloor','VaultFloor')
    collect('LoanSpan','LoanSpan')
    collect('Borrowed','LoanSpan',(-410,-180.7,40))
    exchange='ReedSpan' in scene
    if exchange:
        collect('ReedSpan','ReedSpan')
        collect('NarrowBorrowed','ReedSpan',(-410,-180.7,40))
        collect('LowerProp','PropWalk',(-490,-194.2,13))
    collect('PropWalk','PropWalk')
    collect('ReturnWalk','ReturnWalk',(-350,-180.7,-15))
    issues=[]
    count=0
    def joint(axis,at,mid,width,h,left,right):
        nonlocal count
        count+=1
        for label in (left,right):
            # Union of collinear, level segments. Endpoints suffice on each
            # linear edge, including when a long beam meets many small tiles.
            cursor=mid-width/2
            for (lo,y),(hi,z) in sorted(edges[label,axis,round(at,4)]):
                if lo>cursor+EPS:break
                if abs(y-h)<EPS and abs(z-h)<EPS:cursor=max(cursor,hi)
            if cursor<mid+width/2-EPS:
                issues.append(f"{left}/{right} {'xz'[axis//2]}={at} across {mid}: {label} stops at {cursor:g}")
    for x in (-7.81,37.19):joint(0,x,0,5,-.7,'grid','Lintel')
    for z,h in ((-12.5,-.7),(-97.5,5.3)):joint(2,z,-200.11,6.4,h,'grid','Drawbar')
    for x in (-510,-590):joint(0,x,-120,10,-.7,'grid','BalanceBeam')
    for x,w in ((-650,8.4),(-692.5,5)):joint(0,x,-120,w,-.7,'grid','SidingLeaf')
    for x,z,w in ((302.42,0,9),(500,0,30),(580,0,10),(460,328,10)):
        joint(0,x,z,w,-.7,'grid','WorksFloor')
    for z,w,h in ((5,5,-.7),(100,5,15.3),(313,10,15.3)):
        joint(2,z,610,w,h,'grid','WorksFloor')
    for key,z in zip('ABC',(142,214,286)):
        for end in (z-22,z+22):
            joint(2,end,540,8 if key=='B' else 10,15.3,
                  'grid' if end in (120,308) else 'WorksFloor','Cast'+key)
            joint(2,end,480,8 if key=='B' else 10,-.7,
                  'grid' if end==308 else 'WorksFloor','Cast'+key+'Low')
            if key=='B':joint(2,end,452,8,-.7,'WorksFloor','Outer')
    for z,x,bank in [(-4.5,400,'PostRoad'),(4.5,340,'WharfWalk')]:
        joint(2,z,x,12,-.7,'WorksFloor',bank)
    joint(0,295,455.5,5,-.7,'grid','LowerCross')
    joint(0,-45.08,150,5,-60.7,'LowerCross','grid')
    joint(2,510,70,13,-36.7,'Underwind','WharfWalk')
    joint(2,360,-220,12,-60.7,'WharfWalk','LowerCross')
    joint(0,-142,600,6,-36.7,'WharfWalk','LoadLift')
    for x in (-142,-178):
        joint(0,x,520,12,-36.7,'WharfWalk','Moored')
    joint(0,-119.92,150,5,-60.7,'grid','ServiceGalleries')
    joint(2,-75,-430,10,-.7,'grid','ServiceGalleries')
    joint(2,-504,280,12,-36.7,'PostRoad','ServiceGalleries')
    joint(0,-160,210,10,-60.7,'ServiceGalleries','FreightLeaf')
    joint(0,-204,210,10,-60.7,'FreightLeaf','BreezeLeaf')
    joint(0,-248,210,10,-60.7,'BreezeLeaf','ServiceGalleries')
    joint(0,-270,210,12,-60.7,'ServiceGalleries','SpindleRamp')
    joint(0,-545.08,210,5,-155.7,'SpindleRamp','grid')
    def internal(axis,at,mid,width,h=-60.7):
        joint(axis,at,mid,width,h,'ServiceGalleries+','ServiceGalleries-')
    # Hub, west slope and the two routes around the spindle.
    internal(0,-135,150,5)
    internal(0,-165,150,12)
    if 'ShuttleWheel0' in scene:
        from shuttle_way import CATCH,BED,FIN,END,START
        for x,w,y in [(-195,12,-60.7),(-221,10,-60.7),(-369,12,FIN),(-395,12,FIN)]:
            internal(0,x,150,w,y)
        for x,y in [(START,-60.7),(END,FIN)]:
            for z in (137,110):internal(2,z,x,11,y)
        for x,y in [(-221,-60.7),(-270,BED),(-296,BED),(-369,FIN)]:
            internal(0,x,97,12,y)
        internal(2,137,-283,12,CATCH)
        internal(2,110,-283,12,BED)
    internal(0,-420,150,12,-42.7)
    internal(2,140,-430,10,-42.7)
    internal(2,135,-150,12)
    for z,h in ((35,-75.7),(-165,-93.7)):
        internal(2,z,-158,12,h)
        internal(2,z,-142,8,h)
    for z,x,h in ((55,-150,-75.7),(-185,-150,-93.7),(-270,-150,-102.7),(-290,280,-85.7)):
        internal(2,z,x,12,h)
    internal(0,-140,-280,12,-102.7)
    internal(0,270,-280,12,-85.7)
    if 'Pacer' in scene:
        from pacer import H,B,OUT
        internal(0,-120,-280,12,H)
        internal(2,-290,-110,20,H)
        internal(0,-100,-280,10,H)
        for x,dy in ((-80,0),(-76,.52),(-72,.52),(-68,0),(146,-24)):
            internal(0,x,-280,10,H+dy)
        for x,y,w in ((-100,H,10),(70,B,10),(90,B,6),(220,OUT,6)):
            internal(0,x,-300,w,y)
        for x,y in ((80,B),(230,OUT)):
            for z in (-310,-320):internal(2,z,x,12,y)
        for x,y in ((90,B),(220,OUT)):internal(0,x,-330,12,y)
        internal(2,-290,230,20,OUT)
        internal(0,240,-280,12,OUT)
    # The locked approach, rim walk and wooden trough.
    for z in (165,200):internal(2,z,-150,12)
    for x in (-150,-75):
        for z in (220,225):internal(2,z,x,10)
    for x in (-140,-85):internal(0,x,235,9)
    for x,h in ((-85,0),(-104,0),(-107,.55),(-110,.55),(-113,0),(-129,-6)):
        internal(0,x,210,10,-60.7+h)
    # At CP3 the clock's tangent runs due west. The reset gangway and
    # the prop walk are never active at the same time.
    h=-180.7
    if 'MillDeck' in scene:
        import mill
        label='MillDeck'
        collect(label,label)
        joint(0,-604.92,210,5,mill.T,'grid',label)
        joint(0,-634.92,210,14,mill.T,label,'VaultFloor')
        for x,z,w in [(-587,-64,10),(-526,-64,11),(-614,-76,12)]:
            joint(2,z,x,w,h,label,'VaultFloor')
        joint(0,-80,600,6,-36.7,label,'WharfWalk')
        joint(2,245,-75,7,-60.7,label,'ServiceGalleries')
        def wood(axis,u,v,w,y=mill.L):
            joint(axis,u,v,w,y,label+'+',label+'-')
        wood(0,-60,600,6,-32.7)
        wood(2,273,-75,7,-65.7)
        for pair in mill.LINKS:
            d=2 if mill.ROOMS[pair[0]][0]==mill.ROOMS[pair[1]][0] else 0
            for q in mill.aisle(pair)[::10]:
                wood(d,q[d],q[2-d],6.5 if pair in ('KH','IL','AB','HE') else 10,q[1])
        for x,z,w,y in [(-600,-1,10,-211.7),(-600,64,10,mill.L),(-600,274,10,mill.L),
                          (-460,274,11,mill.L),(-670,414,10,mill.L),(-670,438,10,mill.L),
                          (-670,484,10,mill.L),(-810,484,10,mill.L),(-810,578,13,mill.L)]:
            wood(2,z,x,w,y)
        wood(0,-682,426,10)
        for name,x,y,z,d,r in [('MillRamp',mill.X,mill.T,250,2,20),
                              ('MillDoor',-810,mill.L,531,2,23),
                              ('MillYard',-740,mill.L,496,0,58),
                              ('MillLink',-635,mill.L,426,0,23)]:
            collect(name,name,(x,y,z))
            for sign in (-1,1):
                joint(d,(z if d else x)+sign*r,x if d else z,10,y,label,name)
    else:joint(0,-634.92,210,5,h+25,'grid','VaultFloor')
    joint(0,-254.92,-70,5,h,'VaultFloor','grid')
    for x in (-450,-370):
        for label,z in (('LoanSpan',-170),('Borrowed',40)):
            joint(0,x,z,12 if exchange else 11,h,'VaultFloor',label)
        if exchange:
            joint(0,x,-226,6,h,'VaultFloor','ReedSpan')
            joint(0,x,40,6,h,'VaultFloor','NarrowBorrowed')
    for z in (-60,30):
        joint(2,z,-490,12,h,'VaultFloor','PropWalk')
        joint(2,z,-350,10,h,'VaultFloor','ReturnWalk')
    def vault(axis,at,mid,width,y=h):
        joint(axis,at,mid,width,y,'VaultFloor+','VaultFloor-')
    vault(0,-634.92,-70,12)
    for x in (-500,-480,-360,-340,-310,-290):vault(0,x,-70,12)
    for z in (-80,-160):vault(2,z,-490,12)
    if exchange:
        for z in (-105,-125):vault(2,z,-490,12)
        for x in (-490,-330):
            for z in (-180,-216):vault(2,z,x,10)
        for z,w in ((-170,12),(-226,6)):
            vault(0,-480,z,w)
            vault(0,-340,z,12)
        for x in (-320,-280):vault(0,x,-170,11)
        for z in (-160,-120):vault(2,z,-270,11)
    else:
        for x in (-630,-500,-480,-340):vault(0,x,-170,12)
        for x in (-640,-330):
            vault(2,-180,x,12)
            vault(2,-370,x,12,h+21)
        for x in (-630,-340):vault(0,x,-380,10,h+21)
    for x in (-480,-360):vault(0,x,40,12)
    for x,dy in ((-500,0),(-512,-.55),(-518,-.55),(-550,1.45)):
        vault(0,x,40,10,h+dy)
    for z,dy in ((-100,0),(-80,0),(-60,0),(-56,0),(-45,-6)):
        vault(2,z,-300,12,h+dy)
    for x in (-290,-280):vault(0,x,-110,12)
    if exchange:
        # Each wooden shoulder meets part of an oblique full-width edge.
        # Check the end points of both actual edges in the packed mesh.
        from loan import CUTS,clock_point
        from math import dist
        def matches(t,u,v,wood):
            a,b=clock_point(t,u),clock_point(t,v)
            for face in scene['VaultFloor'].triangles:
                if (face.material=='Floor_Wood' if wood else face.material.startswith('Floor_Top')):
                    if all(min(dist(p,q) for q in face.points)<EPS for p in (a,b)):
                        return True
            return False
        for start,length,side,_ in CUTS:
            for t in (start,start+length):
                count+=1
                if not matches(t,-11,11,False) or not matches(t,side*2,side*11,True):
                    issues.append(f'Dial shoulder at tick {t}')
        lower=h-13.5
        vault(2,50,-330,12)
        vault(2,119,-330,12,h-9)
        vault(0,-340,129,12,h-9)
        vault(0,-480,129,12,lower)
        vault(2,119,-490,12,lower)
        for z in (-32,58):joint(2,z,-490,12,lower,'VaultFloor','LowerProp')
        vault(0,-480,-115,12,h)
        vault(0,-444,-115,12,lower)
        for z in (-125,-160,-180,-216):vault(2,z,-434,12,lower)
        for z in (-170,-226):
            for x in (-424,-398):vault(0,x,z,12,lower)
    else:
        for axis,at,mid,w,dy in [(2,50,-330,14,0),(2,330,-330,14,-34),
                (0,-300,340,10,-34),(0,175,340,10,-34),(2,330,185,13,-34),
                (2,-225,185,13,7),(0,175,-235,11,7),(0,-260,-235,11,7),
                (2,-225,-270,12,7),(2,-120,-270,12,0),(2,330,-310,7,-34),
                (2,-100,-85,7,-28),(0,-95,-110,8,-28),(0,-260,-110,8,0)]:
            vault(axis,at,mid,w,h+dy)
    if 'EngineFloor' in scene:
        from calibre import CENTERS,H
        collect('EngineFloor','EngineFloor')
        collect('RimFloor','RimFloor')
        collect('AscentKey','AscentKey',(125,H,-178))
        joint(0,-165.08,-70,5,H,'grid','EngineFloor')
        joint(0,95,-178,10,H,'EngineFloor','AscentKey')
        joint(0,155,-178,5,H,'AscentKey','grid')
        for i,(x,z) in enumerate(CENTERS):
            name='CogDeck'+str(i)
            collect(name,name)
            for k in (-35,35):
                if i==1:joint(2,z+k,x,12,H,'EngineFloor',name)
                else:joint(0,x+k,z,12,H,'EngineFloor',name)
        for x,y,sign in [(690,11.3,-1),(574.92,36.3,1)]:
            joint(0,x-sign*10,-450,5,y,'RimFloor','grid')
            for z in (-460,-470):joint(2,z,x,12,y,'RimFloor+','RimFloor-')
            joint(0,x+10*sign,-450,5.2,y,'RimFloor+','RimFloor-')
            joint(0,x+12*sign,-482,14,y,'RimFloor+','RimFloor-')
    if 'SkyFloor' in scene:
        from skyway import STATIONS,PORT,END,DROP,point,ident
        collect('SkyFloor','SkyFloor')
        for x,y,z in (PORT,END):joint(0,x,z,5,y,'grid','SkyFloor')
        joint(0,128.08,-150,5,174.3,'SkyFloor+','SkyFloor-')
        for i,sign in [(1,1),(2,-1)]:
            spur=ident(i-1,'Spur')
            collect(spur,spur,(139.08,174.3,-150+26*sign))
            for delta in (11,41):
                joint(2,-150+delta*sign,139.08,10,174.3,'SkyFloor',spur)
            x,h,z,d,_=STATIONS[i]
            joint(2,z+28*sign,x+20*d,10,h,'SkyFloor+','SkyFloor-')
        for i,(x,h,z,d,goal) in enumerate(STATIONS):
            for u,w,y in [(0,12 if not i else 11 if i==1 else 14,h),
                          (224,11 if not i else 14,h-DROP)]:
                if i==2 and u==224:continue
                joint(0,x+d*u,z,w,y,'SkyFloor+','SkyFloor-')
            for u,y in [(40,h),(182,h-DROP)]:
                for k in (-1,1):
                    for v,w in [(20,8 if (-k if u==40 and i==2 else k)==goal else 12),(6,10)]:
                        joint(0,x+d*u,z+k*v,w,y,'SkyFloor+','SkyFloor-')
        prev='SkyFloor'
        for j in range(3):
            name=ident(2,'Leaf'+str(j))
            collect(name,name,point(2,236.5+25*j,0,-DROP))
            joint(0,x+d*(224+25*j),z,10,h-DROP,prev,name)
            prev=name
        joint(0,x+d*299,z,5,h-DROP,prev,'SkyFloor')
    if 'CourtFloor' in scene:
        from court import ENTRY,EXIT,BED,CROWN,X
        collect('HomeFloor','HomeFloor')
        collect('CourtFloor','CourtFloor')
        collect('KeyWalk','KeyWalk',(72.19,BED,60))
        collect('FinalStreet','Lintel',(X,CROWN-.5,0))
        for x,y,z in (ENTRY,EXIT):
            joint(0,x,z,5,y,'grid','HomeFloor')
        def cut(axis,pos,center,w,h,label='CourtFloor'):
            joint(axis,pos,center,w,h,label+'+',label+'-')
        for x,w,z,h in [(160,11,-450,120.3),(-484,6,36,109.3),(-484,13,66,109.3),
                (-256,6,36,94.3),(-256,13,66,94.3),(-224,12,36,94.3)]:
            cut(0,x,z,w,h,'HomeFloor')
        cut(2,20,-500,11,109.3,'HomeFloor')
        joint(0,240.08,-85,5,-.7,'grid','CourtFloor')
        cut(0,222,-85,5,-.7)
        cut(2,-73,210,12,-.7)
        cut(2,48,210,12,BED)
        for x in (198,126,94):cut(0,x,60,10 if x==94 else 12,BED)
        joint(0,57.19,60,10,BED,'grid','KeyWalk')
        joint(0,87.19,60,10,BED,'CourtFloor','KeyWalk')
        cut(2,76,110,12,BED)
        cut(0,137.19,0,12,CROWN)
        for x in (-7.81,37.19):joint(0,x,0,9,CROWN,'CourtFloor','FinalStreet')
        joint(0,-32.81,0,5,CROWN,'CourtFloor','grid')
    assert not issues, f'{len(issues)} mismatched edges at {count} joints\n'+'\n'.join(issues)
    return dict(joints=count,tolerance=EPS)

if __name__=='__main__':
    from build import project,release,nmo
    print(check_seams(project,release,nmo))

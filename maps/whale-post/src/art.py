from math import *
from pathlib import Path
from ballance.kit.sculpt import SculptMesh
from ballance.core.geometry import at
import os
HERE=Path(__file__).parent
def paint(name,hexcode):
    rgb=[v/255 for v in bytes.fromhex(hexcode)]
    def tint(f):return [round(x*f,4) for x in rgb]+[1.]
    return dict(name=name,diffuse=tint(.83),ambient=tint(.32),emissive=tint(.84 if name in ('Lit','SeaGlass')else .38),
                specular=tint(.34 if name in ('Brass','Deep','Navy') else .05),specular_power=19.,two_sided=True)
COLORS=dict(Deep='162f43',Navy='224866',Jacket='236474',Ocean='2e8d90',Teal='34b2a8',
    Brass='da9850',Gilt='ffd684',Scarlet='d3452c',Wine='802d22',Pearl='fff0ca',
    China='fff6df',Ink='151e26',Chestnut='84432a',Lit='ffd479',SeaGlass='49ffd4')
def xyz(p,d,h,a,b=0,y=0):
    x,z=at(p,d,a,b)
    return [x,h+y,z]

def decorate(route,l):
    route.update(script_dispatcher='WhalePost',prop_defs={},props=[],scripts=[],materials=[paint(k,v) for k,v in COLORS.items()])
    def put(name,m,pos,yaw=0,collision='none',visible=True,contact=False):
        if isinstance(m,str):key=m
        else:
            key=name
            m.write(HERE/(key+'.obj'))
            route['prop_defs'][key]={'obj':key+'.obj'}
        route['props'].append({'name':name,'def':key,'position':list(pos),'turn':yaw,'visible':visible,
            'collision':collision,'shadow':name.endswith(('_Deck','_Trim','_Receipt')) or
            name in ('LetterSlot','AirDrop','ReplyMark','QuayWalls','SortArrows','Diverter','SortingDesk') or
            (name.endswith('_Seal') and name!='Crate_Seal'),'clearance':'allow' if contact or collision!='none' else 'check'})
    _,p,d,top=l.ports['Wind']
    m=SculptMesh()
    for k in (-1,1):
        m.box('Floor_Side',(k*3.2,1.25,0),(.8,1.25,14))
        m.box('Floor_Side',(0,1.4,k*25),(5,1.4,1))
    put('Sorting',m,xyz(p,d,top,20),collision='stopper')
    if 'Stamp' in l.ports:
        _,p,d,top=l.ports['Stamp']
        m=SculptMesh()
        def fill(x,y,z,sx,sy,sz,mat):
            m.box(mat,(x,y,z),(sx*.5,sy*.5,sz*.5))
        # A bottomless drop clears missed deliveries and allows the level to reset.

        for sign in (-1,1):
            fill(35+sign*4.37,-5.55,0,1.26,11.1,10,'Floor_Top_Flat')
            fill(35,-5.55,sign*4.4,7.48,11.1,1.2,'Floor_Side')
        put('LetterSlot',m,xyz(p,d,top,0),180,collision='floor')
        m=SculptMesh()
        for sign in (-1,1):
            fill(30,2.5,sign*8.83,56,5,12.28,'Floor_Side')
        put('LetterWalls',m,xyz(p,d,top,0),180,collision='floor')
        x,_,z=xyz(p,d,top,35)
        l.spans.append((3,'Crate',(x,top,z),d,7.48))
    from trim import fittings,saddle,cap,stamp,district
    from cetacean import whale
    fittings(put,l,xyz)
    district(put,l,xyz,route)
    for sector,name,(x,h,z),(dx,dz),gap in l.spans:
        if name=='Spray':
            item='P_Ball_Wood_MF'; radius=5.8
            targets=[[x,h-1.4,z+gap/2+29.95]]
        elif name in ('Dawn','Dusk','Azure','Saffron'):
            _,p,d,top=l.ports['Wind']
            targets=[xyz(p,d,top,20,-20 if name in ('Dawn','Azure') else 20,2)]
            item='P_Ball_Paper_MF';radius=3.7
        elif name=='Stone':
            _,p,d,top=l.ports['Quay']
            item='P_Ball_Stone_MF';radius=5.45
            targets=[xyz(p,d,top,12.5,11,2)]
        elif name=='Crate':
            item='P_Box_MF'
            targets=[[x,h-5.35,z]];radius=2.82
        else:continue
        for j,pos in enumerate(targets):
            m=SculptMesh();m.ring_prism('Brass',-.04,.04,3.02,3.25,28)
            put(name+'_Port'+str(j),m,pos,contact=True,visible=False)
        light=SculptMesh()
        if name in ('Azure','Saffron'):
            # The lamp at the correct fan is visible long before the ascent.
            for j in [-1,1]:
                cap(light,-8,-14.5,j*4.75,1.27,'SeaGlass')
            light.ring_prism('SeaGlass',-14.4,-14.26,3.81,4.11,28,center=(-7.5,0))
        elif name=='Crate':
            for j in [-1,1]:light.box('SeaGlass',(0,5.22,j*3.68),(3.6,.065,.25))
        else:
            for j in [-1,1]:light.box('SeaGlass',(-4,.086,j*1.82),(3,.05,.088))
        # A second postmark at the return platform appears only after
        # the corresponding mail has actually been delivered.
        if name in ('Azure','Saffron'):
            from trim import arrow
            _,p,d,top=l.ports['Reply']
            r=1 if name=='Azure' else -1
            mark=SculptMesh()
            for i in (2.6,4.25):
                arrow(mark,'SeaGlass',8,r*i,0,r,.13,.83)
            mark.ring_prism('SeaGlass',.08,.154,3.55,3.94,32,center=(8,r*15))
            put(name+'_Receipt',mark,xyz(p,d,top,0),contact=True,visible=False)
        yaw=0 if dx else 90
        put(name+'_Seal',light,[x-dx*gap/2,h,z-dz*gap/2],yaw,visible=False,contact=True)
        m=SculptMesh()
        sx,sz=((gap-.02)/2,4.9) if dx else (4.9,(gap-.02)/2)
        if name=='Crate':sz=2.61
        m.box('Floor_Wood',(0,0,0),(sx,.5,sz))
        start=[x,h-34,z];end=[x,h-.5,z]
        if name=='Crate':start=[x,h-.5,z-11]
        put(name+'_Deck',m,start,contact=True)
        moves={'_Deck':[start,end]}
        offset=0 if name=='Crate' else .69 if name in ('Stone','Spray') else 0
        if offset:
            # The V to flat transitions leave the deck at the road edge height.
            end[1]+=offset
        seat=[[v[0],v[1]+.5,v[2]] for v in moves['_Deck']]
        moves['_Trim']=seat
        trim,rail=saddle(gap,name)
        put(name+'_Trim',trim,seat[0],yaw,contact=True)
        if rail:
            put(name+'_Rails',rail,seat[0],yaw,contact=True)
            moves['_Rails']=seat
        if name in ['Dawn','Dusk','Spray','Stone']:
            r={'Spray':9.4,'Dawn':11.2,'Dusk':11.2,'Stone':21.8}[name]
            a={'Spray':90,'Dawn':0,'Dusk':180,'Stone':-90}[name]
            coat,lining=('Wine','Scarlet') if name=='Dusk' else ('Jacket','Ocean')
            fin=[[v[0],v[1]-r*.849-1.32,v[2]] for v in seat]
            put(name+'_Whale',whale(r,coat,lining),fin[0],a,contact=True)
            moves['_Whale']=fin
        route['scripts'].append(dict(kind='airmail',target=name+'_Deck',id=name,item=item,radius=radius,count=len(targets),
                                     sector=2 if name in ('Azure','Saffron')else sector,time=91 if name=="Crate" else 1200,moves=moves))

    # A trans-oceanic flagship on the upper route and its calf at the last berth.
    for n,loc,yaw,size in [('Flagship',[202,18,113],53,34),('Calf',[121,3,141],66,10.25),
                            ('Nightshift',[252.8,-98.2,147],0,24)]:
        put(n,whale(size,'Jacket','Ocean',n=='Flagship'),loc,yaw,contact=n=='Nightshift')
        route['scripts'].append(dict(id=n+'Tide',kind='bob',target=n,center=loc,
                                      axis=[0,1,0],period_ms=11200+size*71,amplitude=1.1 if n=='Nightshift'else 4.2,segments=10))

"""Windlass layout, pickup routes and gameplay contracts."""
import mechanics

from ballance.route.layout import Layout


def point(s, r=0):
    return {'kind': 'P_Extra_Point', 'at': [s, r]}


def life(s, r=0):
    return {'kind': 'P_Extra_Life', 'at': [s, r]}


def road(length, *items, rails=None, drop=0):
    p = {'road': length}
    if rails:
        p['railings'] = rails
    if drop:
        p['drop'] = drop
    if items:
        p['elements'] = list(items)
    return p


def quay(length, width, *items, exit='straight', **other):
    return {'area': [length, width], 'exit': exit, 'railings': True,
            'elements': list(items), **other}


def arc(r, angle, rise=0):
    return {'arc': {'radius': r, 'angle': angle, 'rise': rise}}


def curve(*segments, bank=0, ribs=12):
    route = {'segments': list(segments), 'step': 1.8, 'tolerance': .025}
    if ribs:
        route['ribs'] = {'spacing': ribs, 'depth': 1.8, 'keel': True}
    if bank:
        route['bank'] = [[0,0], [.24,bank], [.76,bank], [1,0]]
    return {'rail_path': route}

def M(num,**kw):
    return dict(module=f'P_Modul_{num:02}',**kw)

def turn(s):
    return {'turn':s, 'railing':True}
def T(kind):
    return {'trafo':kind}
def rail(n,**kwargs):
    return dict(rail=n,**kwargs)
def bend(r,angle,drop=0):
    return curve(arc(r,angle,-drop),bank=-4 if angle>0 else 4,ribs=0)
def wind(s):
    return quay(25,20,{'kind':'P_Modul_18','at':[17.5,s*5]},rise=14.8)

def spur(material,n=12.5,**kw):
    return dict(side=kw.pop('side','left'),visit=True,route=[road(n),T(material),
       road(10,point(5)),quay(15,15)],**kw)

def station(length=15):
    return road(length,point(length/2),rails='both')

# The paper shrine is accessible by tipping a drawbridge as wood, then
# travelling in the opposite direction across it as paper.
intake=[
    station(22.5),rail(30,hump=2),road(12.5),
    quay(20,20,id='Antechamber',branches=[
      {'side':'right','visit':True,'id':'Return',
       'route':[station(15),M(25,id='Paddle'),road(12.5),T('paper'),road(10),
                quay(15,15,life(7.5))]}]),
    road(10),M(41,count=4),station(),
    wind(1),road(15,point(7)),bend(35,-90),station()]
gallery=[station(),rail(22.5),road(7.5),wind(1),road(12.5),wind(-1),road(20,point(8)),
         bend(40,-90),road(10),T('wood'),station()]
well=[road(15,point(7)),M(29,id='Trapdoor'),road(20,point(9)),T('stone'),road(10),
      quay(15,15,life(7.5),id='Gauge'),
      quay(40,55,id='Basin'),road(17.5,point(9),rails='both')]
# A second ball has a separate line down to the far side of this gap.
# The operator can inspect the lower bridge first, or trace its track uphill.
hopper={'id':'Siding','side':'right','visit':True,'route':[
    road(12.5),rail(45,hump=1),station(15),turn('left'),
    road(15),{'plank':True},road(20,life(11)),turn('left'),road(10),
    quay(15,15,id='Millrace',exit='left',branches=[{'side':'straight','push':True,
            'id':'Feed','to':'Knee','route':[rail(35,drop=6.5)]}])]}
locks=[station(17.5),quay(20,20,id='Railhead',branches=[hopper]),
    road(40,point(12),drop=8),M(37,id='Knee',name='Knee',side='right'),
    road(12.5,point(5)),bend(34,90,8),station()]
# A wood ball on a lower catwalk and a centre-pivot lever compete for room.
gears=[station(),M(17,id='Sweep'),road(12.5),T('wood'),station(),
       M(30,id='Balance'),road(12.5),bend(34,90,6),road(10),M(3,id='Cage'),station()]
flumes=[station(),M(8,id='Ferry'),station(),bend(45,90,6),road(10,point(5)),
        rail(25,drop=4),{'fall':9,'split':True},{'trough':100},{'trough':100,'hop':'left'},
        {'fall':9},quay(35,25),station(22.5)]
locker={'id':'VanedGate','side':'straight','rise':0,'visit':True,
        'route':[road(12.5),M(19,id='Flaps'),road(12.5,point(7)),
                 T('paper'),road(10),quay(15,15,life(7.5))]}
items=[dict(kind='P_Modul_18',at=[55,45]),life(*mechanics.tile(5,0)),life(*mechanics.tile(2,6))]
items+=[point(*mechanics.tile(*cell)) for cell in [(0,1),(2,2),(4,1),(6,2),(6,5),(3,4)]]
items+=[dict(kind='P_Ball_Wood',at=[60,0])]
store=[station(25),quay(110,110,*items,id='Store',rise=14.8,exit='right',branches=[locker]),
       dict(road(12.5),id='Lintel'),bend(48,-90),station(),M(41,count=6),
       station(17.5),wind(-1),road(15),T('wood'),station()]
dive=[station(),bend(42,90,10),station(),{'jump':True},road(17.5,point(8)),
      bend(49,90,20),station(20),
      curve({'wave':{'length':145,'amplitude':13,'cycles':1,'rise':-13}},ribs=16),
      station(),rail(17),{'beam':45,'hump':1.8,'point':True},rail(15),
      road(17.5,point(8)),{'walkway':True},road(15,point(6)),
      curve(arc(45,45,-4),arc(45,-90,-8),arc(45,45,-4),bank=2,ribs=0),
      road(30,point(6),point(15),life(23),rails='both')]
sectors=[intake,gallery,well,locks,gears,flumes,store,dive]
route={
 'schema_version':1,'name':'Windlass','description':'回风井',
 'sector_names':['卷扬门','双层引风渠','坠井','分流闸','绞盘间','换槽','风仓迷阵','归航'][:len(sectors)],
 'start':{'x':-12.39,'z':0,'heading':'+x'},'sectors':sectors,
 'death_zones':{'tile':165,'clearance':32,'quantum':20,'depth':100,'margin':185}}
well[0]['id']='UpperPier'
well[2]['id']='LowerPier'
gears[4]['id']='Heel'
gears[6]['id']='Toe'
from evidence import contracts,bearings
route['mechanisms']=bearings()
route['gameplay']=contracts()
if __name__=='__main__':
    l=Layout(route)
    print(l.warnings,l.balloon)
    for s in l.main_segments:
        print(s['sector'],s['index'],s['what'],*[round(v,2) for v in s['end_pos']],s['end_heading'])

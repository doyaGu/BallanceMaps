"""Dragonheart layout, pickup routes and gameplay contracts."""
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


def span(name,rise=0):
    def approach(a,b):
        return {'id':name+'_'+a+'_lip','floor_path':{'width':5,'section':a,'end_section':b,
                              'segments':[{'line':[10,0,0]}]}}
    return [approach('v','flat'),{'id':name,'crossing':{'rise':rise}},approach('flat','v')]


def hall(name):
    return [quay(52.5,55,id=name),dict(road(25,point(18),rails='both'),id=name+'Pass')]

def wind(side):
    return quay(25,20,{'kind':'P_Modul_18','at':[17.5,side*5]},rise=14.8)

def silk():
    return {'floor_path':{'segments':[{'bezier':[[17,0,0],[21,10,-3],[38,10,-3]]},
                        {'bezier':[[55,10,-3],[59,0,-7],[76,0,-7]]}],
              'section':'v','width':[[0,5],[.31,9],[.68,9],[1,5]],'step':2,'tolerance':.03},
              'elements':[point(16),point(39),point(61)]}

def bend(r,dir=-1,drop=4):
    return curve(arc(r,90*dir,-drop),bank=-dir*5)


def leave(name,length):
    return dict(road(length,point(6),rails='both'),id=name+'Leave')
def home(name,length):
    return dict(road(length,point(length-6),rails='both'),id=name+'Home')
def loop(name,*pieces):
    return {'side':'left' if name in ['Drum','Lamp'] else 'right',
           'to':'Canal' if name=='Prism' else 'Return'+name,'id':name+'Loop','route':list(pieces)}

# The compact wooden drum court returns via a single long semicircle.
drum=loop('Drum',leave('Drum',12.5),*hall('Drum'),road(7.5),{'plank':True},road(10),
          curve(arc(52.5,-180,-6),bank=5),road(15,life(8)),{'rail':22.5},
          {'beam':50,'hump':2.25,'point':True},{'rail':22.5},road(15),bend(30,-1,-6),
          home('Drum',47.5))
# A stone switchback climbing through the foundry.
lamp=loop('Lamp',leave('Lamp',12.5),{'trafo':'stone'},road(35,point(15),drop=-4),
          bend(32.5,1,-3),road(17.5),*hall('Lamp'),road(7.5),bend(30,1,3),
          road(12.5,point(6)),{'trafo':'wood'},road(40,point(14),drop=4),
          bend(25,1,0),road(10),{'plank':True},home('Lamp',82.5))
# Crossroads at (47.5,-190) links the mirror sanctuary to the wind tower.
carp=loop('Carp',leave('Carp',15),{'rail':22.5},{'beam':40,'hump':1.75,'point':True},{'rail':25},road(20),
          quay(15,15,id='Choices',name='Canal'),road(10),{'trafo':'paper'},road(10),wind(-1),
          road(10,point(5)),bend(40,1,0),road(15),*hall('Carp'),road(12.5),bend(32.5,1,0),
          road(10),{'module':'P_Modul_41','count':4},road(10),{'trafo':'wood'},road(12.5),
          curve(arc(40.658639918,45,-2.5),arc(40.658639918,-90,-5),arc(40.658639918,45,-2.5),bank=3),road(10),bend(35,1,4.8),
          home('Carp',115))
prism=loop('Prism',leave('Prism',10),*hall('Prism'),road(10),bend(32.5,1,0),home('Prism',25))
bridge=[span('Dragon',0)[0],*[{'id':k+'Link','crossing':{'rise':0}} for k in mechanics.PORTS],
        span('Dragon',0)[-1]]
sectors=[
    [road(20,life(10),rails='both'),dict(area=[120,120],id='Heart',branches=[drum,lamp,carp,prism]),
     dict(road(12.5,point(7),rails='both'),id='Causeway'),*bridge,road(15,life(7),rails='both')],
    [road(10),*span('Cloud',14),road(15,point(7)),{'jump':True},road(15,point(8)),
     bend(43,1,17),road(25,point(13),drop=10),bend(43,1,17),road(15,point(7),rails='both')],
    [road(10,point(5)),{'trafo':'stone'},road(12.5),quay(15,15,exit='left',branches=[{'side':'straight','push':True,'to':'Lock','route':[{'rail':20,'drop':6.5}]}]),
     road(10),{'turn':'right'},road(45,point(22),drop=8),{'turn':'right'},road(7.5),
     {'module':'P_Modul_37','name':'Lock','side':'right'},road(10),{'trafo':'wood'},road(10,point(6)),silk(),road(15,point(7),rails='both')],
    [road(15,point(7)),bend(34,-1,4),road(10),curve(arc(33,-45,-4),arc(33,90,-6),arc(33,-45,-4),bank=2),
     road(10),{'walkway':True},road(15,point(8)),silk(),road(15),curve(arc(48,90,-15),bank=-5),road(25,point(8),point(16),rails='both')]
]
route={
 'schema_version':1,'name':'Dragonheart',
 'description':'千灯龙心 · 四境任选，拼合飞桥，潜入龙渊。',
 'sector_names':['四境自由行','跃入龙渊','千斤水闸','寻珠归舟'],
 'start':{'x':-12.39,'z':0,'heading':'+x'},'sectors':sectors,
 'death_zones':{'tile':20,'clearance':22,'quantum':5,'depth':45,'margin':100},
 'script_dispatcher':'Dragonheart','scripts':[],'elevators':[],
 'gameplay':{'contracts':[dict(id=k+'Check',at='route/id/Heart/branches/id/'+k+'Loop/id/'+k+'Pass',ball=v.ball)
                    for k,v in mechanics.PUZZLES.items()]+[dict(id='Arrival',event='Level_Finish',sector=len(sectors),
                     after=[k+'Check' for k in mechanics.PUZZLES])]}}
if __name__=='__main__':
    l=Layout(route)
    print(l.warnings,l.balloon,l.temples)
    for b in l.branch_records:print(b['branch_id'],b['exit_pos'],b['pieces'][-1]['entity_id'])
    for seg in l.main_segments:
        if seg['index']==1 or seg['what'] in ['rail_path','area','jump','crossing']:
            print(seg['sector'],seg['what'],[round(v,1) for v in seg['start_pos']],[round(v,1) for v in seg['end_pos']])

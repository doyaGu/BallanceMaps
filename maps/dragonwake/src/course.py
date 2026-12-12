"""Dragonwake layout, pickup routes and gameplay contracts."""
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

def pocket():
    return {'side':'right','to':'Pier','take':True,
            'route':[road(10),{'rail':10},{'rail_turn':'left'},{'rail':5},
                     road(20,point(3),life(10),point(17)),{'rail':5},{'rail_turn':'left'},{'rail':10},road(10)]}

sectors=[
 [road(17.5,point(9),rails='both'),silk(),road(10),*hall('Drum')],
 [road(10),quay(15,15,branches=[pocket()]),road(7.5),{'plank':True},road(7.5),
  quay(15,15,name='Pier'),road(15,point(7),rails='both'),{'jump':True},road(12.5,point(6)),
  bend(40),road(15,point(8),rails='both')],
 [road(10),*span('Cloud',16),road(12.5,point(6)),{'walkway':True},road(15,point(8)),
  curve(arc(29,45,-2),arc(29,-45,-2),bank=3),road(10),{'trafo':'stone'},road(15,point(8),rails='both')],
 [road(15,point(7),rails='both'),*hall('Lamp'),{'rail':16},{'beam':26,'hump':1.75,'point':True},
  {'rail':16},road(17.5,point(9),rails='both')],
 [road(10,point(5)),quay(15,15,exit='left',branches=[{'side':'straight','push':True,'to':'Lock','route':[{'rail':20,'drop':6.5,'hump':.75}]}]),
  road(10),{'turn':'right'},road(45,point(22),drop=8),{'turn':'right'},road(7.5),
  {'module':'P_Modul_37','name':'Lock','side':'right'},road(15,point(8)),bend(44),road(10,point(6))],
 [road(10),{'trafo':'paper'},road(12.5,point(7)),wind(-1),road(12.5,point(7)),bend(42),
  road(10),wind(1),road(15,point(7),rails='both'),{'module':'P_Modul_41','count':6},road(17.5,point(8),rails='both')],
 [road(15,point(7)),*hall('Carp'),curve(arc(33,45,-4),arc(33,-90,-6),arc(33,45,-4),bank=2),
  road(20,point(6),point(14),rails='both')],
 [road(12.5),wind(-1),road(15,point(7)),{'trafo':'wood'},road(10),{'rail_path':{'segments':[arc(24.3,-45,-1),arc(24.3,90,-3),arc(24.3,-45,-1)],
   'bank':[[0,0],[.15,10],[.35,-8],[.6,-8],[.86,10],[1,0]],'ribs':{'spacing':8,'depth':2,'keel':True}}},road(15,point(8)),
  bend(46),road(15,life(7),rails='both')],
 [road(7.5),*span('Lantern',15),road(15,point(7)),silk(),road(10),
  curve(arc(42,45,-3),arc(42,-45,-3),bank=3),road(17.5,point(8),rails='both')],
 [road(12.5,point(6)),*hall('Prism'),bend(43),road(12.5,point(6),rails='both')],
 [road(10),{'trafo':'paper'},road(10),wind(1),road(12.5,point(6)),wind(-1),
  road(12.5,point(6)),{'trafo':'wood'},road(12.5,point(6)),{'jump':True},road(15,life(8),rails='both')],
 [road(15,point(8)),curve(arc(65,-270,-49),bank=6),road(15,point(8)),silk(),
  road(20,point(7),point(15),rails='both')]
]
# Keep the eight sector slots used by the stock level initialization script.
# Long interludes join with a rest straight between the two districts.
sectors=[part for i in range(0,12,3) for part in
         [sectors[i],sectors[i+1]+[road(20,point(10),rails='both')]+sectors[i+2]]]
route={
 'schema_version':1,'name':'Dragonwake',
 'description':'龙醒千灯城 · 四殿解封，循龙脊穿越云海。',
 'sector_names':['叩鼓入城','飞檐云廊','连灯夜市','千斤水闸','锦鲤迷津','木龙翻身','镜引流光','穿云归舟'],
 'start':{'x':-12.39,'z':0,'heading':'+x'},'sectors':sectors,
 'death_zones':{'tile':20,'clearance':22,'quantum':5,'depth':45,'margin':100},
 'script_dispatcher':'Dragonwake','scripts':[],'elevators':[],
 'gameplay':{'contracts':[dict(id=k+'Check',at='route/id/'+k+'Pass',ball=v.ball)
                    for k,v in mechanics.PUZZLES.items()]+[dict(id='Arrival',event='Level_Finish',sector=len(sectors),
                     after=[k+'Check' for k in mechanics.PUZZLES])]}}
if __name__=='__main__':
    l=Layout(route)
    print(l.warnings,l.balloon,l.temples)
    for seg in l.main_segments:
        if seg['index']==1 or seg['what'] in ['rail_path','area','jump','crossing']:
            print(seg['sector'],seg['what'],[round(v,1) for v in seg['start_pos']],[round(v,1) for v in seg['end_pos']])

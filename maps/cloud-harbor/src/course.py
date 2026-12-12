"""Generate Cloud Harbor's route.json with BallanceToolkit. Units are Virtools units."""
import json
from pathlib import Path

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


def floor(segments, width, *items):
    return {'floor_path': {'segments': segments, 'section':'v',
                            'width': [[0,5],[.28,width],[.72,width],[1,5]],
                            'step': 2, 'tolerance': .035},
            'elements': list(items)}


# The outer wharf joins the main route again after the little timber bridge.
detour = {'side':'right', 'to':'Mooring',
          'route':[road(10), {'rail':10}, {'rail_turn':'left'}, {'rail':5},
                   road(20,point(3),life(10),point(17)), {'rail':5},
                   {'rail_turn':'left'}, {'rail':10}, road(10)]}

sectors = [
    [
        road(20, point(12), rails='both', drop=4),
        floor([{'bezier': [[12,0,0],[16,-10,-2],[30,-10,-2]]},
               {'bezier': [[44,-10,-2],[48,0,-2],[60,0,-2]]}],
              9, point(21), point(42)), road(7.5),
        quay(15, 15, point(7.5,4.5), branches=[detour]),
        road(7.5), {'plank':True}, road(7.5),
        quay(15, 15, point(7.5,4.5), name='Mooring'), road(12.5, rails='both'),
    ],
    [
        road(10), curve(arc(37,-90,-3),bank=6),
        road(10, point(5)), {'trafo':'paper'}, road(10,rails='both'),
        {'module':'P_Modul_41','count':5}, road(17.5, point(9),rails='both'),
    ],
    [
        road(10), quay(25, 20, {'kind':'P_Modul_18', 'at':[17.5,5]}, point(10,-5), rise=14.8), road(12.5,point(6),rails='both'),
        curve(arc(31,-90),bank=4), road(10), quay(25, 20, {'kind':'P_Modul_18', 'at':[17.5,-5]}, point(10,5), rise=14.8),
        dict(road(15,point(7.5)),id='gangway_in'),
        {'module':'P_Modul_29','id':'gangway'},
        dict(road(15,point(9),rails='both'),id='gangway_out'),
    ],
    [
        road(10), {'trafo':'stone'}, road(15, point(8),rails='both'),
        {'module':'P_Modul_19'}, road(12.5), {'module':'P_Modul_25'},
        road(15,point(9)), quay(20,20,life(15,5),point(10,0),exit='left',
            branches=[{'side':'straight','route':[
                road(10), {'rail':25,'hump':1.65}, road(10), quay(15,15,life(7.5))]}]),
        road(15,rails='both'),
    ],
    [
        road(10), {'trafo':'wood'}, road(10, point(5),rails='both'),
        curve(arc(30,-90,-4),bank=6), road(17.5, point(10),rails='both'),
        {'jump':True},
        road(15,point(7.5),rails='both'),
    ],
    [
        dict(road(10, rails='both'),id='balance_in'),
        {'module':'P_Modul_30','id':'balance'},
        dict(road(10,drop=3),id='balance_out'),
        curve({'bezier': [[22,0,0],[32,40,-13],[54,40,-13]]}),
        road(12.5,point(6)), {'rail':14}, {'beam':18.4,'hump':1.8,'point':True}, {'rail':14}, road(15,point(8),rails='both'),
    ],
    [
        road(15, rails='both'), curve(arc(37,270,-17),bank=-6),
        road(10,point(6)), curve({'bezier': [[27,0,0],[48,23,-4],[75,23,-4]]}),
        road(12.5,point(7.5)), {'rail':20,'drop':2}, {'fall':6,'split':True},
        quay(25,25,point(14),life(18,7.5),exit='left'),
        road(10), quay(20,20,{'kind':'P_Box','at':[6,-5],'pile':2},
                       {'kind':'P_Box','at':[14,5]}, point(6,5),point(14,-5)), road(7.5),
        floor([{'bezier': [[20,0,0],[28,13,4],[48,13,4]]}], 10,
              point(11), point(39)),
        road(20, point(10),rails='both'),
    ]
]

def joint(owner, module, end, phases, purpose):
    return {'mechanism': f'route/id/{owner}/mechanism/P_Modul_{module}/0',
            'target': f'route/id/{owner}_{end}', 'contacts':['route solid'],
            'phases':phases, 'reason':purpose}


route = {
    '$schema':'./.ballance/route.schema.json', 'schema_version':1,
    'name':'Cloud_Harbor', 'description':'云帆港 · 沿浮港的吊桥、风道和船底栈道，追上出港的热气球。',
    'start':{'x':0, 'z':0, 'heading':'+x'},
    'sector_names':['潮汐码头','折纸栈桥','双风眼','压舱石','越浪','龙骨栈道','回旋泊位'],
    'death_zones':{'tile':25, 'clearance':18, 'quantum':5, 'depth':35, 'margin':80},
    'mechanisms': {'interactions': [
        joint('gangway',29,'in',['moving','split'],'吊桥首片的摆动范围抵达入口路沿，纸球由此进入。'),
        joint('gangway',29,'out',['moving','split'],'吊桥尾端与出口路沿衔接，供纸球离桥。'),
        joint('balance',30,'in',['moving'],'跷跷板转动时，近端搭在入口唇边。'),
        joint('balance',30,'out',['ready','moving'],'跷跷板远端抵住下坡路口，木球压下板端后驶出。')
    ]},
    'sectors':sectors,
}

if __name__ == '__main__':
    layout = Layout(route)
    from harbor import add_port
    add_port(route, layout)
    print(layout.plan(), layout.balloon, layout.warnings)
    Path(__file__).with_name('route.json').write_text(
        json.dumps(route, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')

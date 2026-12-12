"""Starlock Orrery layout, pickup routes and gameplay contracts."""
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

def key(*pieces,side='right'):
    return quay(20,20,branches=[{'side':side,'visit':True,'route':list(pieces)}])

sectors = [
    [road(17.5,point(9),rails='both'),
     key(road(20,point(5),life(15),rails='both')),
     road(7.5),*span('Dawn'),road(15,point(9),rails='both')],
    [road(7.5),*span('Sol',12),road(10,point(5)),
     curve(arc(34,-90,-3),bank=5),road(10),{'trafo':'stone'},road(12.5,point(7),rails='both')],
    [road(10,point(5)),key(road(7.5),{'rail':12.5,'hump':.82},road(15,life(10),rails='both')),
     road(7.5),*span('Tide'),road(12.5,point(6)),{'rail':7.5},{'beam':22.5,'hump':1.0,'point':True},{'rail':7.5},
     road(12.5,point(7),rails='both')],
    [road(7.5),*span('Luna',14),road(10,point(6)),
     curve(arc(32,-90,-3),bank=6),road(10),{'trafo':'paper'},road(7.5),
     {'module':'P_Modul_41','count':4},road(12.5,point(7),rails='both')],
    [road(10,point(5)),key(road(10,point(4)),{'plank':True},road(17.5,life(12),rails='both')),
     road(7.5),*span('Dusk'), road(10,point(5)),
     quay(25,20,{'kind':'P_Modul_18','at':[17.5,5]},rise=14.8),road(15,point(9),rails='both')],
    [road(7.5),*span('Vesper',10),road(10),{'trafo':'wood'},road(10,point(6)),
     curve(arc(30,-90,-5),bank=6),road(12.5,point(6),rails='both')],
    [road(12.5,point(7)),curve(arc(35,-45,-4),arc(35,45,-4),bank=4),road(15,point(7)),
     curve(arc(50,-90,-5),bank=5),road(15,point(7),rails='both'),
     curve(arc(20,45,-1),arc(20,-90,-2),arc(20,45,-1),bank=2),road(32.5,point(7),point(24)),curve(arc(70,-270,-18),bank=6),road(22.5,point(8),point(16),rails='both')]
]
route = {
    'schema_version':1,'name':'Starlock_Orrery',
    'description':'星钥天仪 · 取三颗星，接通悬桥，沿行星轨道飞向天顶。',
    'start':{'x':-12.39,'z':0,'heading':'+x'},
    'sector_names':['日钥','晨星升台','潮钥','月影升台','暮钥','长庚升台','天极回环'],
    'death_zones':{'tile':15,'clearance':23,'quantum':5,'depth':35,'margin':80},
    'sectors':sectors,'script_dispatcher':'Starlock_Master',
    'scripts':[],'elevators':[]
}
contracts=[]
for i,(key_id,lift,material) in enumerate([('Dawn','Sol','Wood'),('Tide','Luna','Stone'),('Dusk','Vesper','Paper')]):
    contracts.extend([
        dict(id='Get'+key_id,event='Life_Up',sector=2*i+1),
        dict(id='Cross'+key_id,at='route/id/'+key_id,ball=material,after=['Get'+key_id]),
        dict(id='Ascend'+lift,at='route/id/'+lift,ball=material,after=['Cross'+key_id])])
contracts.append(dict(id='Return',event='Level_Finish',sector=7,after=['AscendVesper']))
route['gameplay']={'contracts':contracts}
if __name__=='__main__':
    layout=Layout(route)
    print(layout.spans,layout.balloon,layout.warnings)
    for seg in layout.main_segments:
        print(seg['sector'],seg['what'],[round(x,2) for x in seg['end_pos']])

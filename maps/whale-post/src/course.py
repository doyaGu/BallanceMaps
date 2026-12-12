"""Whale Post. World units, an address is always the local cargo position."""
import mechanics
from ballance.route.layout import Layout
def el(kind,a,c=0):
    return dict(kind='P_'+kind,at=[a,c])
def P(a,c=0):return el('Extra_Point',a,c)
def L(a,c=0):return el('Extra_Life',a,c)
def road(s,*e,drop=0,guard=False,**kw):
    return {'road':s,**({'elements':list(e)} if e else {}),**({'drop':drop}if drop else {}),
            **({'railings':'both'} if guard else {}),**kw}
def tray(x,w,*e,**kw):return dict(area=[x,w],railings=True,elements=list(e),**kw)
def T(s):return dict(trafo=s)
def rail(s,**kw):return dict(rail=s,**kw)
def M(n,**kw):return dict(module='P_Modul_%02d'%n,**kw)
def arc(r,a,dy=0):return dict(arc=dict(radius=r,angle=a,rise=dy))
def bend(r,a,dy=0):
    u=-3 if a>0 else 3
    return dict(rail_path={'segments':[arc(r,a,dy)],'step':1.65,'tolerance':.03,'bank':[[0,0],[.18,u],[.82,u],[1,0]]})
def bay(key,gap):
    def ramp(a,b):
        return {'id':key+'_'+a+'_lip','floor_path':dict(segments=[{'line':[10,0,0]}],width=5,section=a,end_section=b)}
    return [ramp('v','flat'),dict(crossing=dict(rise=0,width=gap),id=key),ramp('flat','v')]
def port(n=17.5):return road(n,P(n/2),guard=True)
# First passage. Let the parcel enter the cradle ahead of you.
first=[port(22.5),rail(37.5),{'cradle':True,'id':'Basket'},road(12.5,P(6)),
       *bay('Spray',24.1),road(20,L(11),guard=True),bend(39,-90,-6),port()]
# A letter with two possible addresses. Send it north or south.
wind=[road(15),tray(40,60,el('Ball_Paper',20),id='Wind'),
      tray(25,60,P(12.5),id='Gale'),road(15),T('paper'),port(15),bend(46,-90,-3),
      road(12.5),rail(32.5),dict(tower=True),port(20),T('wood'),port()]
sorting=[port(15),T('stone'),road(10),
        tray(60,30,el('Box',25),P(49),id='Stamp'),road(10),T('wood'),road(7.5),bend(37,90,-6),port(25)]
fold=[road(15),{'twist':True},port(15),rail(30,drop=5),{'fall':9,'split':True},
      dict(log=100),dict(log=100,turn='right',drop=14),dict(fall=10),
      tray(35,25,P(17.5)),port(20)]
dispatch=[port(),T('stone'),road(15),
          tray(25,25,id='Launch',exit='left',branches=[dict(side='straight',to='In',id='Airmail',route=[rail(110,drop=24)])]),
          road(12.5),T('wood'),port(15),M(8,id='Hammock'),road(12.5,L(7)),
          bend(67.5,180,-24),road(12.5),rail(62.5,hump=5),road(15,P(5)),
          tray(25,25,id='Quay',name='In'),road(12.5),T('wood'),port(15),
          *bay('Stone',53.1),port(15)]
home=[road(15),bend(46,90,-6),port(15),rail(20),dict(beam=45,hump=2.6,point=True),
      rail(22.5),road(10),dict(walkway=True),road(20,P(12)),bend(38,90,-5),port(20)]
letter=[road(12.5),bend(34,90,3),port(15),T('paper'),road(12.5),
        tray(25,55,el('Modul_18',17.5,-15),el('Modul_18',17.5,15),P(8),id='Reply'),
        tray(25,55,L(12.5),id='Delivered'),road(12.5),T('wood'),
        road(25,P(7),P(17),guard=True)]
sectors=[first,wind,sorting,fold,dispatch,home,letter]
route={'schema_version':1,'name':'WhalePost','description':'鲸邮局',
       'sector_names':['初次投递','两封风信','盖戳机','折页','特快专递','归航','远方回信'][:len(sectors)],
       'start':{'x':-12.39,'z':0,'heading':'+x'},'sectors':sectors,
       'death_zones':{'tile':90,'clearance':30,'quantum':10,'depth':80,'margin':175}}
route['gameplay']={'contracts':[
    dict(id='WoodMail',at='route/id/Basket',ball='Wood'),
    dict(id='SortMail',at='route/id/Gale',ball='Wood'),
    dict(id='HeavyStamp',at='route/id/Stamp',ball='Stone'),
    dict(id='Freight',at='route/id/Launch',ball='Stone'),
    dict(id='Flight',at='route/id/Delivered',ball='Paper'),
    dict(id='Home',event='Level_Finish',sector=7,after=['WoodMail','SortMail','HeavyStamp','Freight','Flight'])]}
if __name__=='__main__':
    l=Layout(route)
    print(l.warnings,l.balloon,l.ports,l.spans)
    print([o for o in l.elements if 'Ball' in o[0]],l.module_floors[:2])
    for s in l.main_segments:
        print(s['sector'],s['index'],s['what'],*[round(v,2)for v in s['end_pos']],s['end_heading'])

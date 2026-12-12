from course import course,road,arc,curve,gold

def track(*segments,bank=0):
    p=curve(*segments,bank=bank)
    p['rail_path']['ribs']=dict(spacing=22,depth=2.3,keel=True)
    return p

def route():
    r=course()
    street,depot,service,vault,_=r['sectors']
    service[1]['backstage']='race'
    vault[1]['vault']='exchange'
    r['sector_names'][:4]=['回身拨桥','秤下折返','追珠廊','借桥还风']
    # Preserve the two ports of the lower yard, 127.30 apart.
    street[12:13]=[curve(arc(31.985,-90),bank=2),
        road(15),dict(module='P_Modul_17',id='Lever'),road(15),
        curve(arc(31.985,-90),bank=2)]
    # An intermediate lift occupies the old wave's rise and run.
    i=next(i for i,v in enumerate(depot) if v.get('rail_path',{}).get('segments',[{}])[0].get('wave',{}).get('length')==202.5)
    depot[i:i+1]=[road(15,guard=True),dict(module='P_Modul_03',id='Hoist'),road(15),
        track(dict(wave=dict(length=115.69,amplitude=11,cycles=1,rise=-1.644)))]
    i=depot.index(dict(weighing='siding'))+2
    j=depot.index(dict(weighing='upper'))
    depot[i:j]=[track(arc(53.75,180,11),bank=-3),road(20),
       dict(module='P_Modul_29',id='Scales'),road(17.5,gold(10)),
       track(dict(wave=dict(length=109.67,amplitude=8,cycles=1,rise=-6))),
       road(12.5),track(arc(50,90,-5),bank=-2),road(12.5,guard=True)]
    return r

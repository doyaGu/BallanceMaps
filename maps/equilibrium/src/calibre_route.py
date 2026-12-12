from course import arc,road,life,gold
from revision import route as previous,track
import calibre,ratchet

def route():
    r=previous()
    r['sector_names'][4:]=['机芯对齿','天轨入口']
    r['sectors'][4:]=[[road(45,life(14),guard=True),dict(calibre='three'),road(25,guard=True),
        track(dict(wave=dict(length=220,amplitude=17,cycles=1,rise=50)),bank=-2),
        road(20,guard=True),dict(module='P_Modul_26',count=2,id='Pendulums'),road(20,guard=True),
        track(dict(wave=dict(length=220,amplitude=-16,cycles=1,rise=50)),bank=2),
        road(25,gold(10),guard=True,drop=-5),track(arc(136,180,87),bank=4),
        road(25,life(10),guard=True),dict(ratchet='rim'),
        road(25,gold(12),guard=True,drop=-5),track(arc(150,90,66),arc(150,-90,67),bank=0),
        road(25,guard=True)],[road(95,life(12),guard=True)]]
    return r

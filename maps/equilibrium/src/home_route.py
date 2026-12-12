from course import road,life,arc,gold
from revision import track
from skyline_route import route as previous
import court

def route():
    r=previous()
    r['description']='天衡 · 最后一枚砝码'
    r['sector_names'][6:]=['重返长街','最后一枚砝码']
    r['sectors'][6:]=[[road(45,life(14),guard=True),dict(homeward=True),road(25,guard=True)],
        [road(25,life(12),guard=True),dict(zero=True),road(15,guard=True),dict(trafo='wood'),road(15),
         track(dict(wave=dict(length=175,amplitude=11,cycles=1,rise=9)),bank=1),
         road(25,gold(12),guard=True),track(arc(138,-180,35),bank=3),
         road(25,guard=True),dict(rail=177.5,hump=4),road(55,guard=True)]]
    return r

from course import road,life
from calibre_route import route as previous
import skyway

def route():
    r=previous()
    r['sector_names'][5:]=['天轨分载','返程入口']
    r['sectors'][5:]=[[road(45,life(14),guard=True),dict(skyway=True),road(25,guard=True)],
                      [road(95,life(12),guard=True)]]
    return r

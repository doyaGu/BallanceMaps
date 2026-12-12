"""The slot, the hammer, and the crown form the three elevations of the high street."""
def crown(road,plaza,curve,arc,gold,life):
    # Down a different aisle the loose stone reaches the plank from the side.
    spur=dict(id='Hammer',side='right',visit=True,route=[
        road(55,guard=True),dict(turn='left',railing=True),
        road(17.5),dict(rail=60,hump=2),road(17.5,gold(9)),
        plaza(25,25,id='Magazine',branches=[dict(id='Slug',side='left',
              push=True,to='Cotter',route=[dict(rail=35,drop=6.5)])])])
    return [
        curve(arc(55,180,14),bank=-3),road(15),dict(trafo='stone'),road(15),
        plaza(25,25,id='Fork',branches=[spur]),
        road(87.5,drop=8,guard=True),dict(module='P_Modul_37',side='right',name='Cotter',id='Catch'),
        road(15),dict(trafo='wood'),road(15,gold(6)),
        dict(module='P_Modul_19',id='Shuttle'),road(12.5),
        dict(rail=18.15),road(10),plaza(20,25,life(10),id='Far'),road(10),
        curve(arc(98.75,180,26),bank=-3.5),road(17.5,guard=True),
        dict(module='P_Modul_08',id='Sling'),road(17.5,gold(8)),
        curve(dict(wave=dict(length=121,amplitude=8,cycles=1,rise=-9))),
        road(10),dict(trafo='paper'),road(7.5),dict(module='P_Modul_41',count=4,id='Fingers'),
        road(7.5),dict(trafo='wood'),road(10),
        curve(arc(43.75,90,-11.5),arc(43.75,-90,-11.5),bank=0),road(12.5),dict(rail=41.69,hump=1.2),road(17.5,guard=True)]

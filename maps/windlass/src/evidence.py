def contracts():
    tasks=[]
    def pass_at(label,place,ball):
        tasks.append(dict(id=label,at='route/id/'+place,ball=ball))
    def tilt(label,place,kind,body,angle):
        tasks.append(dict(id=label,action=dict(mechanism=f'route/id/{place}/mechanism/P_Modul_{kind}/0',
                   hold=5,rotation=dict(body=body,min_degrees=angle))))
    def through(label,place,num):
        # Material at the same surface changes on the second visit. Verify
        # sustained occupancy here and both ordered identities in trace.py.
        tasks.append(dict(id=label,action=dict(mechanism='route/id/'+place+'/mechanism/P_Modul_'+num+'/0',
                          ball_region=[-8,8,-3,6,-7,7],hold=6)))
    through('OpenGate','Antechamber/branches/id/Return/id/Paddle','25')
    pass_at('ReturnLight','Antechamber','Paper')
    through('CrossWhole','Trapdoor','29')
    pass_at('FallHeavy','Basin','Stone')
    tilt('TipSwitch','Knee','37','P_Modul_37_Bridge',65)
    pass_at('TakeSwitch','Knee','Stone')
    tilt('TurnLever','Sweep','17','Modul17_Dreharme',24)
    tilt('LowerBridge','Sweep','25','P_Modul_25_Bridge',55)
    pass_at('Ride','Cage','Wood')
    pass_at('FerryCrossed','Ferry','Wood')
    through('IntoMill','Store/branches/id/VanedGate/id/Flaps','19')
    tasks.append(dict(id='Draft',action=dict(mechanism='route/id/Store/mechanism/P_Modul_18/0',
        ball_region=[-7,7,13,21,-7,7],rise={'from':[-7,7,-1,6,-7,7],'min_height':9,'within':240},hold=2)))
    pass_at('OverMaze','Lintel','Paper')
    tasks.append(dict(id='Mooring',event='Level_Finish',sector=8,after=[item['id'] for item in tasks]))
    return {'contracts':tasks}


def bearings():
    # The abutments are the two supports of the nine linked planks and
    # the rests on which each seesaw tip lands. No other contact is intended.
    pairs=[]
    for kind,owner,tgt,phases in [('29','Trapdoor','UpperPier',['moving','split']),
                                  ('29','Trapdoor','LowerPier',['moving','split']),
                                  ('30','Balance','Heel',['moving']),
                                  ('30','Balance','Toe',['ready','moving'])]:
        pairs.append(dict(mechanism='route/id/'+owner+'/mechanism/P_Modul_'+kind+'/0',
           target='route/id/'+tgt,contacts=['route solid'],phases=phases,
           reason=('端板与吊桥桥台铰接，断开后两片桥面仍分别挂在两端。' if kind=='29' else
                   '跷跷板两端由进出道路边沿承托。')))
    return {'interactions':pairs}

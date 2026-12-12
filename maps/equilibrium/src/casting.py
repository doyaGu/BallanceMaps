"""Sliding trusses and fixed stone aprons. The visible steel is separate from the solid deck."""
from ballance.kit.sculpt import SculptMesh as Mesh
from ornament import arrow,rose,yoke,segment,wheel

def cast(route,l,put):
    spec=next(s for s in route['scripts'] if s['id']=='West')
    start=spec['origins']
    def fixture(name,m,pos,solid=False):
        start[name]=list(pos)
        if solid:spec['decks'].append(name)
        put(name,m,pos)

    apron=Mesh()
    ribs=Mesh()
    def slab(x,z,w,d,h=-.7,mat='Floor_Top_Boderless'):
        apron.box(mat,(x,h-1,z),(w/2,1,d/2))
        for k in (-1,1):
            if d>w:ribs.box('Brass',(x+k*(w/2-.26),h+.028,z),(.1,.025,d/2-.18))
            else:ribs.box('Brass',(x,h+.028,z+k*(d/2-.26)),(w/2-.18,.025,.1))
    def column(x,h,z,rad):
        ribs.cylinder('Iron',(x,h-1,z),(x,h-65,z),rad,rad*.68,12)
        for a in (3,7,22,54,62):
            ribs.cylinder('Brass',(x,h-a,z),(x,h-a-1,z),rad*(1.23-a*.006),sides=12)
        ribs.cylinder('Aged',(x,h-64.8,z),(x,h-74,z),rad*.7,.17,12)
    def mark(name,x,z,h,r=4):
        m=Mesh()
        rose(m,0,0,-2,r,16)
        fixture(name,m,(x,h+2,z))
    # CP1 to the yard. Keep the lower return and the stone ramp on separate piers.
    slab(383.71,0,162.58,9)
    slab(482.5,0,35,30)
    slab(480,67.5,12,105)
    slab(590,0,20,10)
    slab(610,-5,20,20)
    yoke(ribs,(303,-3,0),(465,-3,0),width=4,depth=5,bays=14)
    for x in (339,390,441,480,540,610):
        column(x,-.7,0,2.4)
    for x in (322,374,426,459):
        arrow(ribs,'Aged',x,0,1,0,1.35,-.7)
    for z in (22,48,74,100):
        arrow(ribs,'Aged',480,z,0,1,1.3,-.7)
    workshop=any('origin' in p for p in route['sectors'][3])
    for z in (178,250):
        slab(540,z,18,28,15.3)
        slab(466,z,48,28)
        column(540,15.3,z,2.1)
        column(452,-.7,z,2)
        column(480,-.7,z,2)
        for x in ((480,) if workshop and z==178 else (452,480)):
            arrow(ribs,'Brass' if x==480 else 'Aged',x,z,0,1,1.28,-.7)
            for k in (-1,1):
                ribs.box('Brass' if x==480 else 'Aged',(x+k*3.48,-.657,z),(.26,.035,9.8))
        for a in ((466,471) if workshop and z==178 else (461,466,471)):
            ribs.box('Iron',(a,-.659,z),(1.53,.033,.21))
        for x in (540,):
            rose(ribs,x,z,15.3,6,16)
    # Three overhanging fingers off the upper gallery. Short end walls catch overshoot.
    slab(610,117,11,34,15.3)
    for z in (142,214,286):
        slab(610,z,16,16,15.3)
        slab(584,z,36,12,15.3)
        apron.box('Floor_Wood',(566.5,17,z),(.5,1.8,6))
        if z<286:slab(610,z+36,11,56,15.3)
        column(610,15.3,z,2.4)
        yoke(ribs,(569,12,z),(611,12,z),width=4,bays=4)
        for x in ((597,602) if z==214 else (587,594,601)):
            arrow(ribs,'Brass',x,z,-1,0,1.1,15.3)
    slab(610,303.5,10,19,15.3)
    slab(634,214,32,8,15.3)
    apron.box('Floor_Wood',(649.5,17,214),(.5,1.8,4))
    yoke(ribs,(610,12,214),(649,12,214),width=3,bays=5)
    for x in (619,623):arrow(ribs,'Aged',x,214,1,0,1,15.3)
    # Captive rollers run on the existing deck. Match the collars and
    # target engravings to the two receiving shoes visible from below.
    for key,x,finish,material in [('Inside',588,573,'Brass'),('Outside',631,643,'Aged')]:
        drum=Mesh()
        drum.cylinder(material,(0,0,-2.44),(0,0,2.44),2.06,sides=28)
        for k in (-1,1):
            drum.cylinder('Iron',(0,0,k*1.89),(0,0,k*2.46),2.13,sides=28)
            drum.cylinder('Gold',(0,0,k*2.46),(0,0,k*2.6),1.13,sides=16)
            mid=580 if key=='Inside' else 636
            long=13
            apron.box('Floor_Side',(mid,16.61,214+k*3.42),(long,1.36,.48))
            ribs.box(material,(mid,18,214+k*3.42),(long,.095,.54))
            for ax in (mid-10,mid,mid+10):
                ribs.box('Iron',(ax,18.08,214+k*3.42),(.38,.21,.6))
                ribs.cylinder('Gold',(ax,18.24,214+k*3.42),(ax,18.38,214+k*3.42),.26)
        fixture(key+'Roll',drum,(x,17.47,214),True)
    mark('OuterDie',643,214,15.3,2.78)
    sensor=Mesh()
    sensor.box('Brass',(0,-2.14,0),(.45,.54,.5))
    fixture('LandingEye',sensor,(480,-.7,142))
    mark('FarWitness',540,328,15.3,7)
    mark('HaulLever',469,328,-.7,4.3)
    for i,(key,z) in enumerate(zip('ABC',(142,214,286))):
        mark('Die'+key,573,z,15.3,2.78 if key=='B' else 4.65)
        width=5.0 if key!='B' else 4.0
        m=Mesh()
        m.box('Floor_Wood',(0,-.65,0),(width,.65,22))
        fixture('Cast'+key,m,(540,15.3,z),True)
        m=Mesh()
        yoke(m,(0,-.85,-21.45),(0,-.85,21.45),width=width-.35,depth=3,bays=6)
        for k in (-1,1):
            m.box('Iron',(k*(width-.38),.03,0),(.24,.029,21.85))
            for u in range(-18,19,6):
                m.box('Brass',(k*(width-.38),.086,u),(.26,.035,.38))

        for j in range(3-i):
            v=(j-(2-i)*.5)*2.3
            m.box('Brass',(0,.03,v),(width*.58,.025,.43))
            ribs.box('Iron',(582,15.33,z+v),(.46,.025,.49))
        fixture('Lace'+key,m,(540,15.3,z))
        # Paired diagonal shoes and deep, open seats flank the moving leaf.
        for k in (-1,1):
            zz=z+21.25*k
            ribs.cylinder('Iron',(540,11.1,zz),(480,-5,zz),.74,sides=12)
            ribs.cylinder('Brass',(540,10.25,zz),(480,-5.85,zz),.29)
            if key=='B':ribs.cylinder('Aged',(480,-5,zz),(452,-5,zz),.66)
            for x in ((480,452) if key=='B' else (480,)):
                ribs.box('Iron',(x,-3.1,zz),(6,.9,.67))
                for dx in (-5.7,5.7):
                    ribs.box('Brass',(x+dx,-1.75,zz),(.56,1,.72))
        for x in ((480,452) if key=='B' else (480,)):
            yoke(ribs,(x,-6,z-21.8),(x,-6,z+21.8),width=5,depth=3.5,bays=5)
        ribs.cylinder('Iron',(566,13,z),(548,13,z),.54)
        ribs.cylinder('Brass',(549,13,z),(549,15.8,z),1.55,sides=16)
        ribs.cylinder('Iron',(549,15.8,z),(549,16.2,z),.85,sides=8)
        ribs.cylinder('Aged',(549,12,z),(549,-12,z),.68)
        ribs.cylinder('Iron',(549,-12,z),(540,10,z+21),.5)
    gate=Mesh()
    gate.box('Floor_Wood',(0,0,0),(5,2.5,.8))
    fixture('MillGate',gate,(480,1.75,346.6),True)
    # A physical run-out from a cable cradle. The axle is parallel to Z.
    apron.box('Iron',(458.6,1.4,328),(.8,2.25,4))
    x0,x1=375,455
    def pt(x,y,k):return (x,-.7+(455-x)*.235+y,328+5*k)
    for k in (-1,1):
        y=0 if k==1 else -1.6
        apron.quad('Floor_Wood',pt(x0,y,-1),pt(x0,y,1),pt(x1,y,1),pt(x1,y,-1),(0,k,0))
        apron.quad('Iron',pt(x0,0,k),pt(x1,0,k),pt(x1,-1.6,k),pt(x0,-1.6,k),(0,0,k))
        x=x0 if k==-1 else x1
        apron.quad('Iron',pt(x,0,-1),pt(x,0,1),pt(x,-1.6,1),pt(x,-1.6,-1),(k,0,0))
        ribs.cylinder('Brass',pt(x0,0,k),pt(x1,0,k),.27)
    slab(457.5,328,5,10)
    yoke(ribs,(375,16,328),(455,-2.7,328),width=4,bays=10)
    for x in (380,416,452):column(x,-.7+(455-x)*.235,328,1.8)
    # The receiver senses the end of the incline. Its inlay sits on the
    # flat shoe between the slope (455) and the face of the stop (457.8).
    eye=Mesh()
    rose(eye,1.4,0,-2,1.30,12)
    fixture('CapstanEye',eye,(455,1.3,328))
    for z in (322,334):
        ribs.cylinder('Iron',(380,-44,z),(380,95,z),1.5,sides=16)
        for h in (12,23,66,88,95):
            ribs.cylinder('Brass',(380,h,z),(380,h+1.3,z),2,sides=16)
    for dx in (-6,6):
        ribs.cylinder('Iron',(-497+dx,93,-120),(380+dx,93,328),.51)
        ribs.cylinder('Aged',(-497+dx,-22,-127),(-497+dx,93,-127),.87)
        ribs.cylinder('Iron',(-497+dx,93,-127),(-497+dx,93,-120),.68)
    yoke(ribs,(460,-3,328),(500,-3,328),width=12,bays=5)
    # Each pressure disc has a paired sliding clamp outside the running
    # surface. Collars along the approach identify one, two and three.
    for letter,z,n in [('C',286,1),('B',214,2),('A',142,3)]:
        for j in range(n):
            ribs.box('Brass',(610-2*(j-(n-1)/2),15.34,z),(.38,.032,2.5))
        clamps=Mesh()
        for k in (-1,1):
            c=z+6.65*k
            ribs.cylinder('Iron',(569,-14,c),(569,14.5,c),.84,sides=12)
            ribs.cylinder('Brass',(569,12,c),(569,15.8,c),1.17,sides=12)
            ribs.cylinder('Aged',(569,-14,c),(578,12,z+4*k),.54)
            clamps.cylinder('Iron',(0,-8,6.65*k),(0,4,6.65*k),.68,sides=12)
            clamps.cylinder('Oxide',(0,.8,6.65*k),(0,3.5,6.65*k),1.07,sides=16)
            clamps.cylinder('Gold',(0,3.5,6.65*k),(0,4.2,6.65*k),1.14,sides=16)
            clamps.box('Brass',(-3.6,2.35,6.65*k),(3.6,.27,.35))
        fixture('Clamp'+letter,clamps,(569,15.3,z))
    # Fixed casting frames and tapered braces carry each bank.
    for x,h,z in [(540,15.3,110),(540,15.3,328),(610,15.3,328),(480,-.7,328)]:
        for k in (-1,1):
            column(x+7*k,h,z,1.7)
            ribs.cylinder('Aged',(x+7*k,h-19,z),(x,h-4,z),.63)
    for z in (0,328):
        rose(ribs,540 if z==0 else 486,z,-.7,8 if z==0 else 5.75,24)
    for a in (518,525,555,562):
        for k in (-1,1):
            ribs.box('Brass',(a,-.655,5*k),(3,.036,.12))
    arrow(ribs,'Brass',540,12,0,1,1.08,-.7)
    for k in (-1,1):
        ribs.box('Iron',(480+5.65*k,1.2,346.6),(.62,3.9,.94))
        ribs.box('Brass',(480+5.65*k,5.13,346.6),(.78,.33,1.08))
    # Suspended clamps travel with the old carriage and withdraw before release.
    carrier=Mesh()
    for k in (-1,1):
        carrier.cylinder('Aged',(0,0,k*3.3),(0,6.8,k*3.3),.35)
        carrier.cylinder('Brass',(0,0,k*2.84),(0,0,k*3.9),.79,sides=16)
    carrier.box('Iron',(0,6.8,0),(.66,.4,3.85))
    carrier.cylinder('Brass',(-1,6.8,0),(1,6.8,0),1,sides=16)
    fixture('CableYoke',carrier,(-497,90,-120))
    put('WorksFloor',apron,[0,0,0],'floor')
    put('MillFrame',ribs,[0,0,0])
    for x,z in ((-497,-120),(380,328)):
        ribs=Mesh()
        ribs.cylinder('Iron',(x-7,93,z),(x+7,93,z),1.1)
        put('HoistHead'+('W' if x<0 else 'E'),ribs,[0,0,0])

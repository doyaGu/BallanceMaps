"""Enamel-plated mail whales. Long axis Z, head toward -Z, harness at Z=0."""
from math import sin,cos,pi,tau,sqrt
from ballance.kit.sculpt import SculptMesh

# rings: sternward distance, midpoint, breadth, depth
BODY=[(-1.61,.09,.008,.01),(-1.59,.09,.18,.153),(-1.52,.08,.4,.32),
      (-1.4,.07,.61,.47),(-1.21,.05,.79,.615),(-.955,.025,.927,.74),
      (-.66,.01,.99,.811),(-.32,0,1,.838),(0,0,.988,.833),(.32,.004,.94,.785),
      (.65,.01,.844,.7),(.945,.024,.73,.60),(1.23,.042,.61,.51),
      (1.52,.065,.49,.411),(1.77,.1,.38,.315),(2,.16,.295,.243),
      (2.2,.225,.225,.198),(2.4,.308,.172,.158),(2.58,.39,.153,.149),
      (2.74,.45,.174,.12),(2.91,.49,.21,.05),(3,.5,.03,.018)]
def whale(size,coat='Jacket',lining='Ocean',large=False):
    m=SculptMesh(.07)
    def w(a):return tuple(i*size for i in a)
    def tube(color,p,q,r,s=None,n=7):
        m.cylinder(color,w(p),w(q),r*size,(s if s is not None else r)*size,n)
    def ribbon(color,pts,r,n=6):
        for p,q in zip(pts,pts[1:]):tube(color,p,q,r,r,n)
    def surface(i,a,t=1):
        z,h,r,d=BODY[i]
        return (t*r*sin(a),h+t*d*cos(a),z)
    n=40 if large else 28
    for i in range(len(BODY)-1):
        for j in range(n):
            a=j*tau/n;b=(j+1)*tau/n
            theta=(a+b)/2
            up=cos(theta)
            slope=(BODY[i][2]-BODY[i+1][2])/(BODY[i+1][0]-BODY[i][0])
            face=(sin(theta),up,slope)
            if up<-.29:
                col='Pearl' if (j+i//45)%2 else 'China'
            elif up<-.05:col='Brass' if i<2 else 'Teal'
            elif up<.33:col=lining
            elif up<.76:col=coat
            else:col='Navy' if coat!='Wine' else 'Wine'
            m.quad(col,*[w(surface(k,x))for k,x in [(i,a),(i,b),(i+1,b),(i+1,a)]],face)
    # A ribbed underside and the very dark line of a smiling mouth.
    for k in (-1,1):
        for r in (.58,.74,.9):
            ribbon('Brass',[surface(i,k*pi*r,1.004)for i in range(2,13)],.005)
        ribbon('Deep',[surface(i,k*(1.82+.40*sin(pi*i/8)),1.013)for i in range(8)],.017)
        ribbon('Gilt',[surface(i,k*(1.79+.40*sin(pi*i/8)),1.012)for i in range(8)],.006)
        # Tapered sweeping fins with a raised spar. Each station has a convex section.
        def fin(rows,tail):
            def v(i,a):
                x,y,z,r,u=rows[i]
                return k*x,y+u*cos(a),z+r*sin(a)
            for j in range(len(rows)-1):
                for t in range(12):
                    a=t*tau/12;b=(t+1)*tau/12
                    face=(.08*k,cos((a+b)/2),sin((a+b)/2))
                    col='Brass' if t in (8,9) else (lining if t in (0,11) else coat)
                    if j==len(rows)-2:col='Gilt'
                    if t in (3,4,5,6,7):col='Pearl'
                    m.quad(col,*[w(v(i,x)) for i,x in ((j,a),(j+1,a),(j+1,b),(j,b))],face)
            ribbon('Brass',[v(j,0) for j in range(len(rows))],.009)
            for j in ((2,4) if tail else (3,5)):
                ribbon('Gilt',[v(j,s*pi/9)for s in range(-4,5)],.009)
        fin([(.72,-.13,-.10,.29,.09),(.97,-.15,-.023,.334,.108),
             (1.14,-.20,.083,.34,.104),(1.32,-.26,.26,.305,.084),
             (1.49,-.305,.482,.256,.066),(1.63,-.32,.71,.17,.045),
             (1.74,-.294,.91,.081,.023),(1.81,-.25,1.04,.001,.001)],False)
        fin([(0,.465,2.748,.219,.091),(.18,.468,2.895,.302,.104),
             (.4,.485,2.982,.303,.082),(.63,.526,3.04,.246,.065),
             (.831,.601,3.124,.186,.044),(.972,.683,3.233,.112,.027),
             (1.082,.77,3.374,.004,.004)],True)
        # Recessed glass eye assembly, angled slightly up and forward.
        def eye(dy,dx=0,dz=0):return (k*(.925+dy*.88+dz*.41),.143+dy*.21+dx,-.926-dy*.41+dz*.88)
        for c,y0,y1,r0,r1 in [('Deep',-.106,.018,.252,.252),('Brass',.018,.061,.243,.22),
            ('Gilt',.061,.077,.218,.205),('Deep',.077,.085,.197,.18),
            ('SeaGlass',.085,.099,.167,.145),('Ink',.099,.134,.136,.107)]:
            tube(c,eye(y0),eye(y1),r0,r1,20)
        tube('China',eye(.131,.052,-.037),eye(.142,.052,-.037),.044,.036,10)
        tube('Lit',eye(.13,-.035,.035),eye(.139,-.035,.035),.019,.016,8)
        for j in range(8):
            a=j*pi/4;u=.23*cos(a);v=.23*sin(a)
            tube('Gilt',eye(.023,u,v),eye(.06,u,v),.013,.013,6)
        # Flank portholes aft of the harness, with amber cabin lamps.
        for j in [9,10,11,12,13]:
            a=k*1.29
            r=.076 if j<12 else .055
            tube('Deep',surface(j,a,.96),surface(j,a,1.03),r*1.31,r*1.24,12)
            tube('Brass',surface(j,a,1.03),surface(j,a,1.06),r*1.18,r*1.15,12)
            tube('Lit',surface(j,a,1.06),surface(j,a,1.068),r*.83,r*.83,10)
    # Two embossed leather harnesses. Rivets follow the cross sections.
    for i in (6,10,14,17):
        rad=.031 if i<11 else .017
        ring=[surface(i,t*tau/n,1.004) for t in range(n+1)]
        ribbon('Chestnut',ring,rad)
        ribbon('Gilt',[surface(i,t*tau/n,1.037 if i<11 else 1.052)for t in range(n+1)],rad*.36)
        if i<11:
            for t in range(-6,7):
                tube('Brass',surface(i,t*pi/13,1.028),surface(i,t*pi/13,1.054),.022,.018)
    # Dorsal vane and forehead insignia.
    for k in [-1,1]:
        ribbon('Gilt',[surface(i,k*(i-2)*.186,1.016) for i in range(2,7)],.013)
        ribbon('Teal',[surface(i,k*(i-2)*.186,1.022) for i in range(3,6)],.005)
        for i,a in [(3,.16),(4,.2),(5,.24),(5,.36),(5,.5)]:
            tube('Gilt',surface(i,k*a,1.0),surface(i,k*a,1.022),.023,.019,7)
    for a,b,c in [((0,.51,1.19),(0,.94,1.88),(0,.48,1.65)),((0,.94,1.88),(0,.3,2.12),(0,.48,1.65))]:
        for k in [-1,1]:
            m.triangle(lining,w(a),w(b),w(c),(k,0,0))
    ribbon('Gilt',[(0,.51,1.19),(0,.94,1.88),(0,.3,2.12)],.017)
    if large:
        # Brass postal cabin and observation platform, suspended from the crown.
        for y,t,r1,r2,c in [(.755,.85,.48,.455,'Chestnut'),(.85,.889,.458,.46,'Brass'),(.889,.96,.39,.32,'Deep'),
               (.96,1,.328,.33,'Gilt'),(1,1.22,.28,.28,'Lit'),(1.22,1.26,.32,.35,'Brass'),
               (1.26,1.34,.371,.28,'Ocean'),(1.34,1.42,.28,.13,'Jacket'),(1.42,1.46,.13,.042,'Brass')]:
            tube(c,(0,y,0),(0,t,0),r1,r2,24)
        for j in range(12):
            a=tau*j/12
            tube('Deep',(.28*cos(a),1,.28*sin(a)),(.28*cos(a),1.24,.28*sin(a)),.016)
        tube('Brass',(0,1.44,0),(0,1.79,0),.019,.012)
        m.triangle('Scarlet',w((0,1.78,0)),w((0,1.65,0)),w((0,1.71,.43)),(1,0,0))
    return m

"""Short vault edit. A span can be a roof, a crossing or an open shaft."""
from math import pi,sin,cos
from vault import H,halt,release
from tide import Mesh,slab,follow,ribbon,bend
from ornament import wheel
Z1,Z2=-170,-226
LOW=MID=H-13.5
FANS=[(-490,LOW,-46),(-384,MID,Z1),(-384,MID,Z2)]

# (start tick, missing ticks, normal of continuous lane, drop)
CUTS=[(21,1,1,4.5),(55,1.5,-1,6)]
def clock_point(t,off=0,lift=0):
    a=pi*t/80
    y=H+25-14.5*t/80
    for begin,length,_,drop in CUTS:
        y-=drop*max(0,min(1,(t-begin)/length))
    return (-634.92-(140+off)*sin(a),y+lift,70+(140+off)*cos(a))

def dial_path(safe=False):
    def offset(t):
        if not safe:return 0
        for begin,length,side,_ in CUTS:
            u=max(0,abs(t-begin-length/2)-3)
            if u<10:return side*6.5*(1+cos(pi*u/10))/2
        return 0
    return follow([clock_point(i,offset(i)) for i in range(1,81)])

def clock_road(g,trim):
    def strip(t,a,b,h=0):
        return (clock_point(t,a,h),clock_point(t,b,h))
    def wide(t):
        return min(11,7+.5*min(t,80-t))
    def run(times):
        ribbon(g,[strip(t,-wide(t),wide(t)) for t in times])
        for side in (-1,1):
            rail=[clock_point(t,side*(wide(t)-.22)) for t in times]
            trim.sweep('Brass',rail,[(-.06,-.14),(.06,-.14),(.06,.14),(-.06,.14)],reference=(0,1,0))
            for x,y,z in rail[3::7]:
                trim.cylinder('Iron',(x,y-.1,z),(x,y-12,z),.57,.27,10)
                trim.cylinder('Gold',(x,y-2,z),(x,y-2.6,z),.72,sides=10)
    last=0
    for begin,length,side,_ in CUTS:
        run([last]+list(range(int(last)+1,begin+1)))
        last=begin+length
        # The turquoise line continues down the shoulder. Gold marks the lip.
        a,b=sorted((side*2,side*11))
        ribbon(g,[strip(t,a,b) for t in (begin,last)],'Floor_Wood')
        for edge in (a+.22,b-.22):
            ribbon(trim,[strip(t,edge-.14,edge+.14,.045) for t in (begin,last)],'Aged',.08)
        for i in (1,3,5,7):
            for lo,hi,mat in ((-10.5,1.7,'Gold'),(2.4,10.5,'Aged')):
                left,right=sorted((side*lo,side*hi))
                ribbon(trim,[strip(t,left,right,.045) for t in (begin-i-.14,begin-i)],mat,.08)
    run([last]+list(range(int(last)+1,81)))

def sweep():
    # The retreat loses one floor while the old prop walk drops below it.
    return [(x,y,z) for z,y,x in bend(129,-340,-480,H-9,LOW,18)]

def select(far):
    a,b=(Z2,Z1) if far else (Z1,Z2)
    return [halt(-490,a),halt(-330,a,40),halt(-330,b),halt(-490,b),halt(-490,-70)]

def descend():
    return [halt(-330,40),halt(-330,129)]+follow(sweep())+[
            halt(-490,129),[-490,-46,H+1.6],halt(-490,-115,50)]

def rise(far):
    z=Z2 if far else Z1
    return [halt(-434,-115),halt(-434,z),[-384,z,H+1.6],
            halt(-330,z,80)]+([halt(-330,Z1,60)] if far else [])

def unlock():
    return [[-310,-170],halt(-270,-170),halt(-270,-110),halt(-300,-110),
            halt(-300,-55,160),halt(-300,-70)]

def path(far=False):
    return select(far)+release()+descend()+rise(far)+unlock()

def setup(l,sec):
    for x,y,z in FANS:
        l.housings.append((sec,[x,y-.35,z]))
        l.elements.append(('P_Modul_18',sec,[x,y-.35,z]))
    for kind,x,y,z in [('Wood',-565,H,-70),('Paper',-490,LOW,91),('Wood',-310,H,-170)]:
        l.elements.append(('P_Trafo_'+kind,sec,[x,y+.8,z]))
    for x,y,z in [(-610,H,-70),(-330,H,Z2),(-490,LOW,129)]:
        l.elements.append(('P_Extra_Life',sec,[x,y+2,z]))

def north(g,m,part,pad,span,eye,deck,ink,latch):
    # Both landing buttons are on the far bank. Choose by crossing.
    span(-490,-80,-490,-105)
    pad(-490,-115,r=4)
    span(-490,-125,-490,-160)
    eye('VaultWindEye',-490,-115)
    ink(-482,-115,1,0,'Gold')
    latch('WindLatch',-478,-115,1.4,13)
    for x in (-490,-330):
        span(x,-180,x,-216,width=10)
    for z,w,name,tint,number in [(Z1,12,'LoanSpan','Gold',3),(Z2,6,'ReedSpan','Aged',2)]:
        pad(-490,z)
        pad(-330,z)
        span(-480,z,-450,z,width=w,mat=tint)
        span(-370,z,-340,z,width=12,mat=tint)
        deck(name,-410,z,80,w)
        bands=Mesh()
        for i in (-28,0,28):
            for j in range(number):
                bands.box(tint,(i+1.6*(j-(number-1)*.5),.035,0),(.33,.03,w/2-.2))
        for k in (-1,1):
            bands.box('Iron',(0,-1,k*w/2),(39.93,.99,.18))
            bands.box(tint,(0,.025,k*(w/2-.14)),(39.92,.035,.09))
        part(name+'Trim',bands,[-410,H,z],False)
        for x in (-482,-338):
            ink(x,z,1,0,tint)
        for j in range(number):
            m.box(tint,(-473+j*1.5,H+.045,z),(.31,.035,w/2-.35))
        eye('LoanCrank' if z==Z1 else 'ReedCrank',-330,z)
    ink(-490,-178,0,-1,'Aged')
    ink(-490,-218,0,1,'Gold')
    # This gate can be seen from both initial plates. Only paper returning
    # from below can reach the witness with both the prop and loan seated.
    span(-320,Z1,-280,Z1,width=11)
    pad(-270,Z1)
    span(-270,-160,-270,-120,width=11)
    pad(-270,-110)
    ink(-270,-162,0,1,'Gold')
    ink(-278,-110,-1,0,'Gold')
    latch('PaperShutter',-317,Z1,1.6,12)
    ink(-322,Z1,1,0,'Gold')

def lower(g,trim,m,part,pad,span,way,eye,ink,latch,put):
    span(-330,50,-330,119,H,H-9,12,'Aged')
    pad(-330,129,H-9)
    ink(-338,129,-1,0,'Aged',H-9)
    way([(p,(0,1)) for p in sweep()],12,'Aged')
    pad(-490,129,LOW)
    ink(-490,121,0,-1,'Aged',LOW)
    span(-490,119,-490,58,LOW,LOW,12,'Aged')
    # The old bridge slides back as it drops. Its nose now feeds the fan.
    span(-480,-115,-444,-115,H,MID,12,'Gold')
    pad(-434,-115,MID,r=4)
    ink(-434,-123,0,-1,'Gold',MID)
    for i,(x,y,z) in enumerate(FANS):
        for k in (-1,1):
            slab(g,x+k*8.25,y,z,11.5,28)
            slab(g,x,y,z+k*8.25,5,11.5)
            for j in (-1,1):
                u,v=x+12*k,z+12*j
                trim.cylinder('Iron',(u,y-26,v),(u,y+2,v),.79,sides=10)
                trim.cylinder('Brass',(u,y-.6,v),(u,y+2.2,v),1,sides=12)
        ring=Mesh()
        for h in (-23,-16,-9,-2):
            ring.ring_prism('Aged',h,h+.55,13.6,14.2,36)
        ring.ring_prism('Gold' if i==1 else 'Brass',.015,.06,4,4.6,48)
        put('LoanFan'+str(i),ring,[x,y,z])
    span(-434,-125,-434,-160,MID,MID,12)
    span(-434,-180,-434,-216,MID,MID,12)
    for z,tint,name,number in [(Z1,'Gold','NearStop',3),(Z2,'Aged','FarStop',2)]:
        pad(-434,z,MID)
        ink(-426,z,1,0,tint,MID)
        span(-424,z,-398,z,MID,MID,12,tint)
        # The wrong lane stays sealed. Its closed beam is directly above.
        latch(name,-410,z,1.4,13,MID)
        for i in range(number):
            m.box(tint,(-421+i*1.55,MID+.032,z),(.35,.02,5))
    ink(-434,-178,0,-1,'Aged',MID)
    ink(-434,-218,0,1,'Gold',MID)
    for i,(x,y,z,r) in enumerate([(-332,92,H-17,22),(-445,136,LOW-10,34),
            (-520,-140,LOW-7,19),(-444,-198,MID-12,28),(-256,-126,H-14,27)]):
        put('BorrowGear'+str(i),wheel(r,32,i%2==0),[x,y,z])

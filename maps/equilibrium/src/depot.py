"""One moving beam, two independent loads and three distances from the same axle."""
from ballance.kit.sculpt import SculptMesh as Mesh
from ornament import rose,segment,yoke,wheel


def construct(route,l,put):
    x,h,z=l.hall
    origins={}
    def pt(u,v,w):
        return [x+u,h+v,z+w]
    def install(name,model,a=0,b=0,c=0,solid=False):
        origins[name]=pt(a,b,c)
        put(name,model,origins[name],'floor' if solid else 'none')
    def slab(name,mat,center,half,where):
        model=Mesh()
        model.box(mat,center,half)
        install(name,model,*where)
    def mark(name,a,c,r):
        m=Mesh()
        if name in ('SidingCrank','Backstop'):
            rose(m,0,0,-2,11 if name=='SidingCrank' else 5.55,32 if name=='SidingCrank' else 16)
        else:
            m.ring_prism('Gold',-1.99,-1.935,r-.37,r,48)
            if name=='ReceiverSocket':
                m.ring_prism('Aged',-1.99,-1.935,1.17,1.49,40)
        install(name,m,a,2,c)

    slab('BalanceBeam','Floor_Wood',(-40,-.65,0),(40,.65,5),(0,0,0))
    ribs=Mesh()
    yoke(ribs,(-79,-.56,0),(-.5,-.56,0),4.98,3,10)
    for i in range(1,10):
        ribs.box('Iron',(-i*8,-1.42,0),(.23,.22,5.1))
    from ironwork import needle,masonry
    needle(ribs)
    install('BalanceRibs',ribs)
    masonry(route,l,put)
    slab('BridgeBolt','Floor_Wood',(0,0,0),(.7,2.3,5.1),(-1.3,2.25,0))
    slab('SidingLeaf','Floor_Wood',(0,-.5,0),(21.25,.5,4.2),(-161.25,-18,0))
    slab('LoopShutter','Floor_Wood',(0,0,0),(3.6,2.3,.7),(20,2.25,45))
    slab('UpperShutter','Floor_Wood',(0,0,0),(4.5,2.3,.7),(50,2.25,-46))
    for name,u,b in [('NearPawl',41,2.1),('FarPawl',75,2.1),('MiddlePawl',48,-3.9)]:
        slab(name,'Oxide',(0,0,0),(.65,2.1,3.02),(u,b,-17.5))

    m=Mesh()
    for k in (-1,1):
        m.box('Floor_Side',(47,1.65,-17.5+k*3.63),(33,1.68,.6))
    m.box('Floor_Side',(16.5,2.45,0),(.85,2.5,4.7))
    install('WeighChannel',m,solid=True)
    for name,start,v,w,r,depth in [('Poise',24,2.3,-17.5,2.2,2.52),('Carriage',-68,18.6,0,2.25,2.7)]:
        m=Mesh()
        m.cylinder('Aged' if name=='Poise' else 'Oxide',(0,0,-depth),(0,0,depth),r,sides=36)
        for k in (-1,1):
            # The inner shoulder must stay inside the hull defined by
            # the two rims. Four collinear points on a generator can
            # defeat the native convex triangulator on the sliding poise.
            taper=.025 if name=='Poise' and route['sectors'][2][1].get('backstage')=='shuttle' else 0.
            m.cylinder('Brass',(0,0,k*(depth-.44)),(0,0,k*depth),r+.05-taper,r+.05,sides=36)
            m.cylinder('Iron',(0,0,k*depth),(0,0,k*(depth+.13)),1.53,sides=16)
            m.cylinder('Gold',(0,0,k*(depth+.13)),(0,0,k*(depth+.22)),.77,sides=12)
        install(name,m,start,v,w)
    for name,u in [('NearSocket',38),('FarSocket',72),('MiddleSocket',51)]:
        mark(name,u,-17.5,2.64)
    mark('SidingCrank',-110,0,6.7)
    mark('ReceiverSocket',12,0,3.05)
    mark('Backstop',87,-17.5,5.3)
    route['scripts'].append(dict(id='West',kind='weigh_house',target='BalanceBeam',
        decks=['BalanceBeam','Poise','Carriage','SidingLeaf','LoopShutter','UpperShutter',
               'NearPawl','FarPawl','MiddlePawl','BridgeBolt'],origins=dict(origins),seat=pt(72,2.28,-17.5),
        centre=pt(51,2.28,-17.5),bay=pt(13,2.34,0)))

from trial import *
def test(mode):
    mechanics.BONUS=mode=='vault'
    mechanics.FAST=mode in ('cargo','speed')
    if mode=='untipped':route['sectors'][0][3]['branches'][0]['visit']=False
    if mode=='idle':route['sectors'][3][1]['branches'][0]['visit']=False
    pts=Layout(route).points
    if mode in ('staywood','speed'):
        # Keep the wood ball on its original bridge. Roll back from the
        # island before reaching the stone machine.
        a=next(i for i,p in enumerate(pts) if i>81 and p[0]<75)
        b=next(i for i,p in enumerate(pts) if i>a and p[0]>78)
        pts=pts[:a+1]+pts[b:]
    os.environ['FRAMES']=str(dict(classic=19400,vault=21200,idle=6990,untipped=2410,staywood=18300,cargo=19400,speed=17800)[mode])
    run(mode,pts)
if __name__=='__main__':
    import sys
    test(sys.argv[1])

import sys
from course import Layout, course
from trial import simulate
from west import low_pass

def probes():
    l=Layout(course())
    p=l.points
    cut=l.retry_at
    end=p.index(p[cut-1],cut+1)
    mid=p.index(p[l.retrace],cut+1)
    x,z=l.slot
    j,k=l.near_point,l.far_point
    u=l.service[0]
    bridge=[[u,-12.5],[u,-55],[u,-97.5]]
    # The fan works as a second entrance when approached from the plaza.
    # Descend as wood, follow the clock rail in reverse, and seat the load as paper.
    start=p[:l.retrace+1]+[[l.pivot[0],v] for v in (12.5,32,50,70)]
    change=next(i for i in range(cut,mid) if (abs(p[i][0]-l.pivot[0])<.01 and p[i][1]==65))
    via_fan=start+p[change-1:cut+6:-1]+p[cut+3:]
    from east import direct, outside
    east=direct(l)
    first=east[:east.index([540,0,-12,15])+1]
    via_quay=low_pass(l,short=True)
    yard=via_quay.index(l.points[l.forge_entry])
    other=via_fan[:len(via_fan)-len(p)+l.sector_starts[1]['point']]+first+[
        [480,0],[320,0],[287.42,0,-12,20]]+via_quay[l.compass_index+1:yard+1]+[
        [540,0,-12,15]]+p[l.east_lower:]
    return {
        'downshaft':via_fan,
        'both':outside(other),
        'quay':low_pass(l),
        'early':p[:j+1]+bridge+p[k:k+2],
        'bridge':p[:j+1]+bridge+p[k:],
        'retrace':p[:k]+[[u,-110,0,118],*bridge[::-1],[u,0,0,40],*bridge]+p[k:],
        'high':p[:k+4]+[[u-31,-175],[u-51,-185]],
        'berth':p[:l.compass_index+1]+[[320,0],[320,24],[320,46]],
        'miss':p[:cut+3]+[[x+14,13],[x+14,62]]+p[cut+9:end+3],
        'edge':p[:cut+3]+[[x-14,10],[x-14,87]],
        'unlatched':p[:cut+5]+[[x,12],[x-12,11],[x-12,90]],
        'latched':p[:cut+7]+[[x-14,14],[x-14,87]],
        'direct':p[:l.retrace+1]+[[l.pivot[0],12.5],[l.pivot[0],32],[l.pivot[0],70]],
        'finish':p[:cut]+p[end+1:],
        'after':p[l.sector_starts[1]['point']:],
    }
if __name__=='__main__':
    for label in sys.argv[1:]:
        if label=='downshaft_view':
            simulate(probes()['both'],label,70000,record=True,shots=(836,1300,2040,2630,3500,10690,12580,12700,13200,13400,14750,17100,22220,25600,26370))
            continue
        path=probes()[label]
        simulate(path,label,dict(latched=2400,miss=3000,early=1150,high=7780,berth=10500,retrace=70000,downshaft=70000,quay=70000).get(label,1930))

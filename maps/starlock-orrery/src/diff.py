import csv,math
from build import *
r=list(csv.DictReader(open(project/'steer.csv')))
dat={int(i['frame']):[float(i[c]) for c in 'xyz'] for i in r}
for j in json.loads((out/'poses.json').read_text()):
 i=j['frame']
 if i in dat and math.dist(j['ball']['position'],dat[i])>.002:
  print(i,[round(v,3) for v in j['ball']['position']],dat[i],j['keys'],r[i-360]);break
else: print('All positions match')

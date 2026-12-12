"""Bind the actual map views and two independent native camera runs into a postcard album."""
from build import out
import json,base64
sheets=[
 ('鲸邮局','空中邮路','给云海上第一位来寄信的人','这里没有固定的船期。只要一封信落进对的地方，就会有鲸从云底浮上来。',
  '从木球开始。找一找路上那些比你小不了多少的包裹。到第二站时，记住你选的那枚邮戳。',
  [('母鲸与钟楼','Letter'),('全图鸟瞰','View')]),
 ('初次投递','入港','收件人住在桥的另一端','小鲸在等一件木头包裹。到了路尽头，先听听它有没有落进窝里。',
  '对正双轨，把前面的木球推到尽头的凹槽里。放慢一点，等鲸背升到与路面齐平，从侧面登船。',
  [('启程',432),('登上鲸背',810)]),
 ('两封风信','分拣台','太阳和月亮，各收一封信','分拣槽里只剩下一颗纸球。你打算把它寄给谁？',
  '从想投递的印记对面绕进槽口，推纸球穿过分拣槽。看见亮起的两道短线后，从这一侧上船。',
  [('太阳线',1456),('月亮线',-1454)]),
 ('盖戳机','包裹间','一枚会吞掉木箱的邮戳','包裹太沉，路又很窄。把木箱往投递口送，留心它落下后脚边的变化。',
  '换成石球，顺着中间的槽把箱子推进投递口。横向滑来的信封盖板合好后，沿中线通过。',
  [('投件',3896),('合盖',3920)]),
 ('折页','转运处','把路折成一个直角','两根圆木在半空交叉。一根的尽头，正好能看到下一根的脊背。',
  '临近交叉处时先收速度，控制落点靠近下层圆木的中线。着地先刹住横向的惯性，再转向。',
  [('错层',5045),('落点',5205)]),
 ('特快专递','货运站','今天要和包裹赛跑吗？','这里有两份时刻表。一份留了看风景的时间，另一份只管把你尽快送到。',
  '先把石球送上直行的下坡双轨。你可以跟着它冲下去，也可以转去变成木球，乘秋千绕过钟楼，途中多拿一颗命。',
  [('秋千环线',6466),('货运直达',-6180)]),
 ('归航','背风面','云里最细的一根线','木板随着风起伏，桥下只剩晚霞。抬眼看远一点，下一段路会替你指方向。',
  '在进入单轨前把木球对到双轨的正中。上了细梁，用短促的按键微调。过木板时留一点上坡的速度。',
  [('独轨',8092),('波浪木桥',8325)]),
 ('远方回信','回信码头','这次，信封上写着你的名字','最后一封信已经到了。再想想那天在分拣台，你把它寄给了谁。',
  '找到与第二站相同的图案。亮起青色灯环的风口会把纸球托起，升到甲板上方再向前。过桥后记得去领最后一颗命。',
  [('太阳线',9360),('月亮线',-8585)])
]
def embed(asset):
    file=out/(asset+'.png' if isinstance(asset,str) else ('game' if asset>0 else 'moon')+'/'+str(abs(asset))+'.png')
    return 'data:image/png;base64,'+base64.b64encode(file.read_bytes()).decode()
cards=[dict(title=t,stop=b,heading=h,note=n,clue=c,photos=[dict(label=k,src=embed(v)) for k,v in a]) for t,b,h,n,c,a in sheets]
html=(__import__('pathlib').Path(__file__).with_name('postal.html')).read_text().replace('__POSTCARDS__',json.dumps(cards,ensure_ascii=False,separators=(',',':')))
(out/'WhalePost.html').write_text(html)
qa="""
;(async()=>{
function test(ok){if(!ok)throw Error("check failed")}
for(let i=0;i<8;i++){
  tabs.children[i].click()
  test(id===i && !tip.open)
  document.querySelector('summary').click()
  test(tip.open)
  for (let j=0;j<2;j++){
    flips.children[j].click()
    await photo.decode()
    test(photo.naturalWidth>=640 && photo.src===cards[i].photos[j].src)
  }
}
tabs.children[2].click()
test(photo.src===cards[2].photos[1].src)
flips.children[0].click();tabs.children[7].click();test(photo.src===cards[7].photos[0].src);tabs.children[2].click()
document.dispatchEvent(new KeyboardEvent('keydown',{key:'ArrowRight'}))
test(id===3)
tabs.children[0].click(); flips.children[0].click()
test(document.documentElement.scrollWidth<=innerWidth)
console.log("WHALE_OK")
})()
"""
(out/'WhalePost-check.html').write_text(html.replace('</script>',qa+'</script>'))

"""Bundle the playable map, offline viewer and regenerable original source."""
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from build import here,out,project
from evidence import check

def bundle():
    check()
    read=lambda p: json.loads(p.read_text())
    package=out/'Starlock_Orrery.zip'
    raw=out/'Starlock_Orrery.nmo'
    source=['course.py','mechanics.py','orrery.py','build.py','checks.py','trial.py','retry.py',
            'capture.py','evidence.py','panorama.py','atlas.py','atlas.html','round.sh','route.json']
    status=read(out/'verification.json')
    summary={'checks':{name:gate['status'] for name,gate in status['checks'].items()},
             'contracts':status['checks']['gameplay']['contracts'],
             'play':status['checks']['play'],'camera':status['checks']['camera_occlusion']['samples_tested']}
    guide="""星钥天仪  ·  Starlock Orrery

用支持自定义地图的 Ballance 环境加载 Starlock_Orrery.nmo。机关脚本已内嵌。
用浏览器打开 Starlock_Orrery.html 可看离线回放。回放根据实测样本插值，背景和配色为预览专用。

第 1、3、5 节看到彩色箭头后，沿右侧支线取加命道具，再返回主路。晶体归位时，桥面锁定，星环启动。
第 2、4、6 节乘升降台。停到台面中央，等上层道路与台面齐平再走。错过一班可以等下一班。
第 7 节换好的木球沿轨道绕过天仪，降到热气球前的直道。

编辑地图
source/course.py 定义路线和通关条件，orrery.py 生成模型，mechanics.py 编排星钥联动。
build.py 会注册本图专用构件、生成 route.json 和模型、构建工程并打包地图。重建时请使用此入口。
在 source 目录运行 python3 build.py 即可生成地图。运行 sh round.sh 可重建并复验全部结果。
依赖本版 BallanceToolkit 和带 IVP 的 libnmo，需设置 PYTHONPATH、NMO、BALLANCE 和 BALLANCE_ELEMENTS_DIR。
可选的 OUT 指定输出目录，默认写入 source/build。游戏本体、工具和元素库需另备。

evidence 中的 motion.json 记录开桥、漏拿钥匙和升降台实测结果，verification.json 汇总验证结果。
"""
    with ZipFile(package,'w',compression=ZIP_DEFLATED,compresslevel=9) as z:
        for name in ('Starlock_Orrery.nmo','Starlock_Orrery.html','Starlock_Orrery.png','Meridian.png'):
            z.write(out/name,name)
        z.writestr('玩法与重建.txt',guide)
        for name in source:z.write(here/name,'source/'+name)
        cfg=read(here/'pipeline.json')
        cfg.update(out='build')
        z.writestr('source/pipeline.json',json.dumps(cfg,indent=2))
        for f in ('motion.json','main_signals.log'):z.write(out/f,'evidence/'+f)
        for f in ('scripts.json','script_keyframes.json'):z.write(project/f,'evidence/'+f)
        z.writestr('evidence/verification.json',json.dumps(summary,indent=2,ensure_ascii=False))
    with ZipFile(package) as z:
        assert z.testzip() is None and z.read(raw.name)==raw.read_bytes()
        print(package,package.stat().st_size,hashlib.sha256(raw.read_bytes()).hexdigest())
if __name__=='__main__':
    bundle()

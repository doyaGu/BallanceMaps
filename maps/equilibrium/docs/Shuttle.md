# 天衡 · 飞梭

八区主线和初代工坊都在这张地图里。飞梭是 CP2 到西库的另一段路。想在完整流程中遇到它，可以先送北井和南岸的货，再从下层回到西库。

## 开始

用自己的 Ballance 游戏和支持自制地图的加载器打开 Equilibrium-Shuttle.nmo。原版相机全程由游戏控制。项目中的启动器依赖本机 libnmo、BallanceToolkit 和游戏资源。

- PlayShuttle.command 从起点开始。
- ShuttleJunction.command 从 CP2 练习。两条运输线都还没完成。沿正前方的铜色箭头向西，过第一座小圆盘就到新路。
- Shuttle.mp4 包含同一条路的三次实录，依次展示直冲、提前转弯和落到木台后的回程。视频无声。

## 试试三种走法

**借速**　直线穿过铜色小圆盘，在缓坡上加速。两条红线标出断口，落在三道金色箭头上能拿到加分物。

**绕行**　在圆盘处沿铜绿箭头转入侧坡。顺着低处弯道绕过轮轴，在末端抬升回到西路。

**失速后找路**　如果在红线前收了力，掉进断口后可以沿木台的青色箭头离开。下层弯道会把你带回同一座桥头。木台只接住断口下方的球，从外侧跌出仍会掉命。

**北井等货**　推过起坡点后，纸球可能先到风井。停在第一只铜环上等货球入筐、挡板完全落下，再去下一个风口。如果已经离开，退回铜环即可。

CP2 大盘中央的两枚彩色箭头分别指向仍有货物待送的方向。一侧运输完成，对应箭头就沉下去。两侧都完成后，朝南的箭头升起，回中心开挡板，再沿外圈绕到滚筒背后。

## 隐藏区

带刻线的铜环分散在前三区。用木球进入环心，点亮的环会同步到工坊的地面图。修齐六件可在 CP3 旁直达。漏了也可以绕过钟盘，找侧窗木坡或两级落台，在工坊补修。想先返回时，沿带两道刻线的木台旁的长坡上行。

## 验证范围

本机 libnmo 和 IVP，普通生命，种子 1，每帧 16.667 毫秒。16 组测试包括三条从起点至飞艇的完整路线、三种飞梭走法、工坊补修及复活、支线和终局试错。另用纯方向键回放从 CP3 至飞艇的路线。checks.json 记录通关与机关事件、指定接缝和标记检查。transfer.json 记录跨过 CP2 前后共 601 帧的机关切换。切区时允许一段短暂的空档，同一零件不能同时出现两份。

球影由游戏原生投射。多层道路保留完整碰撞体，单独按高度划分显示面。checks.json 的 shadows 项记录固定路面、活动桥板、地面标记和分层检查。单独截帧时先渲染前一帧，以免跳过画面后沿用旧视野。双轨和护栏沿用原版做法，不当作整块地面投影。

跳跃由原生物理决定，地图不设置起跳速度，也不搬运玩家。工坊的滚木入槽和终局配平会触发原生脚本。未穷举所有入射角、相机方向或游戏版本，零售版客户端兼容性尚未验证。

## 工程复测

在已配置的 BallanceMaps 项目 src 目录执行。飞梭版保存在 build/Shuttle，旧版保存在 build/Origin。

    python3 origin.py --shuttle build
    python3 origin.py --shuttle whole north secret mixed mill drop out escape fall retry wide weigh
    NMO="$NMO_VIEW" python3 origin.py --shuttle flight bank short
    python3 origin.py --shuttle viewer issue
    python3 play.py --shuttle --verify
    python3 origin.py --shuttle transfer check
    python3 origin.py --shuttle dial
    python3 origin.py --shuttle film bundle

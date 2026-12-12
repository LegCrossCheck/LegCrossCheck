# CrossCheck 视频运镜说明(代码渲染部分)

> 前期制作稿。成片为 7 分 21 秒，依次为 Tong、Kevin、Yuhao。最终采用 Python 和 OpenGL 渲染，电路按实物接线绘制。实际镜头、素材及时间点见 [制作说明](../video/README.md)。

本文件交给负责渲染的 LLM(编码代理),由它主导运镜并写出渲染代码。台词在 [`video_script.md`](video_script.md),两边用同样的台词编号(T1–T7、K1–K8)对应。Yuhao 的第 3 段是实拍,不在本文件范围内,这里只管它前面的过渡。

---

## 0. 给 LLM 的任务说明(可直接作为提示词开头)

> 你负责渲染 CrossCheck 课程视频的前两段:第 1 段(Tong 配音,约 2:35)和第 2 段(Kevin 配音,约 2:45)。画面完全由代码生成,素材是零件和外壳的 3D 模型、KiCad 原理图、传感器数据。
>
> 1. 读 `docs/video_script.md`(台词)和本文件(运镜规则和分镜)。
> 2. 用配音音频生成逐词时间戳(第 2 节),所有镜头的起止都以时间戳为准,**画面跟着声音走,不要反过来**。
> 3. 按第 5、6 节的分镜实现每个镜头。分镜写的是意图和必须出现的内容;具体机位、构图、缓动曲线由你决定,但要遵守第 4 节的规则。
> 4. 先输出每个镜头的关键帧截图(contact sheet)给团队确认,确认后再渲染完整视频。
> 5. 不要出现第 3.4 节列出的禁止内容。

## 1. 技术栈与输出

| 项 | 要求 |
|---|---|
| 框架 | 推荐 **Remotion**(React,逐帧确定性渲染)+ **@react-three/fiber / drei** 做 3D,原理图用 SVG 图层。也可以用 HyperFrames 等同类工具,只要能逐帧渲染、和音频精确对齐 |
| 分辨率 | 1920×1080,30 fps |
| 输出 | `render/segment1_tong.mp4`、`render/segment2_kevin.mp4`(H.264,带配音);另输出一份无字幕版本,方便后期改字 |
| 工程位置 | `video/`(新建目录,和 `ios/`、`firmware/` 平级) |
| 审阅稿 | 每个镜头取中间一帧,拼成 `render/contact_sheet_seg1.png`、`render/contact_sheet_seg2.png` |

## 2. 音画对齐

1. 配音文件:`audio/tong.wav`、`audio/kevin.wav`。录音时每条台词之间停顿约 1 秒。
2. 用 Whisper(`whisper-timestamped` 或 `whisperx`,开启 word timestamps)生成逐词时间戳,存成 `video/timing/tong.json`、`kevin.json`。
3. 把识别文本和 `video_script.md` 的台词对齐,得到每条台词(T1…)的起止时间,以及分镜里标了 **「提示词」** 的那些词的时间点。
4. 镜头切换点 = 对应台词的开始时间减 0.3 s(画面略早于声音)。镜头内的动作(高亮、标签出现)对准提示词的开始时间,误差不超过 2 帧。
5. 配音还没录时,先用 TTS 生成临时音轨按同样流程跑通,换成真人配音后只需重新生成时间戳。

## 3. 素材

### 3.1 3D 模型

| 素材 | 来源 | 处理 |
|---|---|---|
| 外壳 v9:Case A(左)、Case B(右),壳体 + 盖子 | Onshape 装配体(`hardware/enclosure/README.md` 列出的 STEP 文件,目前还在 Windows 电脑上,需要先放进仓库) | Onshape 直接导出 GLB,或 STEP → Blender/FreeCAD → GLB |
| Feather ESP32-S3 | `hardware/cad_parts/5323 Feather ESP32-S3.step` | STEP → GLB |
| Proto FeatherWing | `hardware/cad_parts/2884 Proto FeatherWing.step` | 同上 |
| 9DoF IMU 板 | `hardware/cad_parts/4517 LSM6DSOX-LIS3MDL.step` | 同上 |
| 红外接收板 | `hardware/cad_parts/5939 IR Remote Receiver.step` | 同上 |
| 500 mAh 电池 | `hardware/cad_parts/1578 500mAh battery.step` | 同上 |
| 5 mm 红外 LED、遮光管 | 没有现成模型 | 代码生成:圆柱灯体 Ø5 mm + 凸缘 Ø6 mm,总长 8.5 mm |
| 小腿和脚 | 没有现成模型 | 代码生成的简化人体(胶囊体小腿 + 简化脚),灰色哑光,不需要写实。只用来示意佩戴位置和翘腿姿势 |

要求:

- 最好直接导出**整机装配体**(外壳 + 叠板 + 电池,位置和 Onshape 里一致),再加上单独的零件。GLB 里每个零件要有可识别的节点名,至少包括:`case_body`、`case_lid`、`feather`、`proto_wing`、`imu`、`ir_rx`、`ir_led`、`led_shield`、`battery`。
- 导出时保留真实尺寸(单位 mm),爆炸图沿装配方向(盖子朝上)展开。
- 外壳材质用**黑色哑光**(和实物一致,台词里也强调了黑色)。在暗背景下要加轮廓光或边缘描线,否则黑壳会看不清。

### 3.2 原理图

- 现有 KiCad 工程在 `hardware/schematics/legsen_breadboard/`,但那是**面包板阶段的旧版**:Node A 只发射(三档红外驱动 Q101–Q103),Node B 只接收,还有霍尔传感器和振动马达电路。**和最终版不一致,不能直接用。**
- 最终版两个节点电路完全相同(见 `docs/HANDOFF.md` → 接线):
  - 红外发射:D9 → 1k → PN2222 基极;3V → 100 Ω → 红外 LED → 集电极;发射极接 GND。
  - 红外接收:TSSP77038 的 Sig → D5,V+ → 3V,GND → GND。
  - IMU:9DoF 板经 STEMMA QT 走 I2C(0x6A、0x1C)。
  - 电源:500 mAh 锂电池接 Feather 的 JST 口。
- 做法(二选一,建议第一种):
  1. Kevin 在 KiCad 里按最终版画一张干净的 `crosscheck_node.kicad_sch`,用 `kicad-cli sch export svg` 导出 SVG。
  2. LLM 按上面的接线直接画一张矢量电路图(SVG),风格统一为暗底、浅色线。
- 高亮需要知道每个功能块在图上的位置:从 `.kicad_sch` 里读各元件的坐标(单位 mm,和导出的 SVG 坐标一致),算出四个区域的包围框,存成 `video/assets/schematic_regions.json`:`feather`、`ir_tx`(PN2222 + 1k + 100 Ω + LED)、`ir_rx`(TSSP77038)、`imu`。

### 3.3 数据与界面素材

| 素材 | 来源 | 用在 |
|---|---|---|
| IMU 波形 | `yuhao_data/yuhao/yuhao_20261125_r*.jsonl` 里 `sit_flat`(静止)和 `bounce_R`(抖腿)两段的加速度数据 | K4 |
| 结果数字 | 台词 K6、K7 里的数字 | K6、K7 |
| app 截图 | iOS app 在模拟器里的截图(Simulated nodes 打开,只用于示意图,不冒充实测) | K5 |
| 红外波形 | 代码生成:38 kHz 载波组成的脉冲串,A 约 0.5 ms,B 约 1 ms | K1、K3 |

### 3.4 禁止出现

- 振动马达及其驱动电路(M101、Q104、D102、1N4001)。台词里只说提醒是通知和提示音。
- 磁铁、霍尔传感器(DRV5032)、TSOP38238、三档红外驱动。这些是已放弃的旧方案。
- 任何把模拟数据说成实测数据的画面。

## 4. 全局视觉与运镜规则

### 配色(与 app 一致)

| 用途 | 颜色 |
|---|---|
| 背景渐变 | `#0F1424` → `#030409` |
| 正常 / 平静 | `#4DE0C2` |
| 红外 / 翘腿 | `#FFA145`(红外光束、红外相关高亮都用这个) |
| IMU / 抖腿 | `#AD8CFF` |
| 蓝牙数据流 | `#7FB2FF` |
| 次要文字 | 白色 58% 不透明 |
| 板上状态灯 | 红 `#FF4D4D`(看到对方)、蓝 `#4D7CFF`(没看到) |

### 字体与文字

- 字体:Inter 或 SF Pro。屏幕文字一律英文。
- 每个画面最多一条标题(≤ 6 个词)和若干零件标签(≤ 3 个词)。标签用细引线指向零件,随零件移动。
- 不放整句字幕;如果要字幕,另外生成 SRT,不烧进画面。

### 运镜

- 一个镜头只做一种主要运动:推、拉、环绕、平移、爆炸展开,选一种。
- 缓动用 ease-in-out(三次方或更柔和),不要线性起停。
- 环绕速度不超过 20°/s,推拉不超过画面高度 30%/s。
- 台词点到某个零件时,该零件至少在画面中稳定停留 1.5 s,并且有高亮(轮廓发光或其余部分变暗到 30%)。
- 等效焦距 35–50 mm,景深轻微。避免剧烈的透视畸变。
- 转场:同一段内用硬切或 0.4 s 交叉溶解;两段之间(T7 → K1、K8 → Yuhao)用 0.6 s 黑场过渡。
- 每段第一个镜头叠一个姓名条(lower third):`Tong Li — Hardware`、`Kevin Chen — Circuit & Sensing`,停留 3 s。

## 5. 第 1 段分镜(Tong 配音)

| 镜头 | 台词 | 画面意图 | 必须出现 | 运镜 / 动作(**提示词** = 动作对准的词) |
|---|---|---|---|---|
| S1.1 | T1 | 片头:项目名 + 3D 节点亮相 | 文字 "CrossCheck";一个完整节点(Case B)在暗场中被轮廓光勾出;Tong 姓名条 | 从黑场淡入,节点缓慢环绕 30°;**CrossCheck** 时标题出现 |
| S1.2 | T2 前半 | 问题:坐太久、不自觉翘腿抖腿 | 简化人体小腿坐姿;一个 "8+ hours" 数字计数 | 侧面中景。**cross their legs** 时右腿翘到左腿上;**bounce** 时脚跟上下抖 3 次 |
| S1.3 | T2 后半 | 解决方案:两个节点 + app | 两个节点出现在两只脚踝外侧;右侧出现手机轮廓,显示 app 截图 | 从腿部拉远到全景;**two small sensor nodes** 时两个节点弹出;**app** 时手机滑入 |
| S1.4 | T3 | 两个节点并排,介绍零件 | Case A 和 Case B 并排,标签 "Case A · Left"、"Case B · Right";然后 Case B 半透明,依次显示 Feather、IMU、IR LED、IR receiver、battery | 正面略俯视;每念到一个零件名(**ESP32-S3 Feather**、**IMU**、**infrared LED**、**infrared receiver**、**500 mAh battery**)对应零件高亮并出标签 |
| S1.5 | T4 | 叠板结构 + 左右不是简单镜像 | 爆炸图:盖子、电池、Feather、Proto Wing、壳体沿竖直方向展开;然后左右两个壳体并排,传感器板位置不同 | **stacks under the Feather** 时爆炸展开;**flipped** 时切到左右对比,两边传感器板用 `#AD8CFF` 和 `#FFA145` 高亮,画箭头示意换到对面壁 |
| S1.6 | T5 | 外壳迭代 + 两个设计细节 | 9 个版本的外壳快速排开(没有旧版模型时用 v9 的轮廓叠 "v1…v9" 字样);浅色壳 vs 黑色壳的红外漏光对比;LED 遮光管剖面 | **nine versions** 时版本条一字排开;**printed in black** 时对比镜头:浅色壳里 `#FFA145` 光线穿透外壁照到接收头,黑色壳光线被挡住;**shield tube** 时剖面推近 LED,显示光只从前方射出 |
| S1.7 | T6 | 佩戴方式 + 状态灯 | 小腿模型,节点在脚踝外侧,LED 朝外,绑带;板上状态灯 | 环绕脚踝 45°;**red** 时双腿交叉,两个节点之间出现红外光束,状态灯变红;**blue** 时分开,光束消失,灯变蓝 |
| S1.8 | T7 | 电池与功耗 | 电池模型 + "≈ 5 h" ;一个功耗分配条(radio 占大头) | 推近电池;**radio** 时功耗条展开,radio 部分用 `#7FB2FF`;**Kevin** 时画面淡出到黑场 |

## 6. 第 2 段分镜(Kevin 配音)

| 镜头 | 台词 | 画面意图 | 必须出现 | 运镜 / 动作 |
|---|---|---|---|---|
| S2.1 | K1 | 原理图全貌 → 发射电路 | 完整原理图(SVG);Kevin 姓名条;发射区域 `ir_tx` | 先显示全图 2 s,然后推近 `ir_tx`;**PN2222** 时三极管高亮;**38 kilohertz** 时旁边出现载波波形动画 |
| S2.2 | K2 | 接收电路 + IMU 接口 | 区域 `ir_rx` 和 `imu`;STEMMA QT 接口 | 平移到 `ir_rx`,**clean digital pulse** 时显示输入载波 → 输出方波;平移到 `imu`,**STEMMA QT** 时 QT 线缆高亮 |
| S2.3 | K3 | 两个节点如何区分 | 两个节点面对面(3D 或扁平示意);A 发短脉冲、B 发长脉冲的时序图;"ignore own light" 的屏蔽窗口 | 左右分屏:**Node A** 时左边发出短脉冲光束;**twice as long** 时右边发长脉冲;**pulse width** 时时序图上标出宽度测量;**its own light** 时显示发射后的灰色屏蔽窗 |
| S2.4 | K4 | IMU 数据 | 小腿模型 + IMU 坐标轴;两段真实波形:静止(平)和抖腿(周期 5–6 Hz) | **tilted** 时小腿倾斜,重力矢量箭头跟着转;**bounce** 时切到真实 `bounce_R` 波形滚动显示,标注 "≈ 5.5 Hz" |
| S2.5 | K5 | 系统架构与检测规则 | 两个节点 → BLE → 手机 app 的数据流图;两条规则卡片 | **Bluetooth Low Energy** 时数据流粒子从两个节点流向手机(`#7FB2FF`);**crossing** 时左卡片 "IR link seen → crossed"(`#FFA145`);**bouncing** 时右卡片 "2.5–9 Hz energy → bouncing"(`#AD8CFF`);**threshold** 时出现计时环填满 |
| S2.6 | K6 | 数据集 + 抖腿结果 | "≈ 1 h labeled data · 3 rounds × 16 postures";抖腿结果条形图:bouncing 100%,still / crossed / walking 0%,fidget ≈ 30% | 数字逐个计数出现;**every two-second window** 时 bouncing 条长满;**fidgets** 时 fidget 条长到 30%,旁注 "too short to trigger" |
| S2.7 | K7 | 翘腿结果 | 6 个翘腿姿势的小图标(knee / ankle / figure-four × 左右),每个下面打勾 + "100%";"0 false alarms" | **six crossing postures** 时 6 个图标依次出现;**100 percent** 时依次打勾;**no false alarms** 时出现正常坐姿图标 + "0" |
| S2.8 | K8 | 过渡到实拍 demo | 文字 "Live demo" | 画面收成中心一点,0.6 s 黑场,接 Yuhao 实拍 |

## 7. 交付检查清单

- [ ] 每条台词的起止时间和镜头切换点吻合(随机抽 5 处,误差 ≤ 2 帧)。
- [ ] 第 3.4 节的禁止内容一处都没出现。
- [ ] 所有零件标签和台词用词一致(Feather、IMU、IR LED、IR receiver、battery)。
- [ ] 黑色外壳在暗背景下轮廓清楚。
- [ ] 两段总时长分别约 2:35 和 2:45,和 Yuhao 实拍合在一起不超过 10:00。
- [ ] contact sheet 已经给团队看过并确认。

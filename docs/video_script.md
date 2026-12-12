# CrossCheck 演示视频脚本(v6:台词)

> 前期制作稿。成片为 7 分 21 秒，依次为 Tong、Kevin、Yuhao。最终采用 Python 和 OpenGL 渲染，电路按实物接线绘制。实际镜头、素材及时间点见 [制作说明](../video/README.md)。

本文件只放**台词**和 Yuhao 实拍部分的拍摄说明。Tong 和 Kevin 两段的画面全部用代码渲染(3D 模型 + KiCad 原理图),画面安排见 [`video_shots.md`](video_shots.md)。两个文件用同样的台词编号(T1、K1……)对应。

- 时长目标:约 8:20,上限 10:00(课程要求)。英文语速约 140 词/分钟。
- 每人只讲一整段,开头先自我介绍,中间不来回切人:

  | 段落 | 讲话的人 | 内容 | 画面 | 时长 |
  |---|---|---|---|---|
  | 1 | Tong | 自我介绍、动机、硬件、电池 | 代码渲染,Tong 配音 | 2:35 |
  | 2 | Kevin | 自我介绍、原理图、传感原理、检测算法、测试结果 | 代码渲染,Kevin 配音 | 2:45 |
  | 3 | Yuhao | 自我介绍、现场 demo、结尾 | 实拍(OBS 画中画) | 3:00 |

- 课程要求:视频不超过 10 分钟,要有 demo 并且边操作边讲解;每个人都要出镜或讲话,而且不能太少。
- "难点和收获"不放进视频,它属于论文的 Results 部分。
- 电池时长(约 5 小时)是按 500 mAh 和持续蓝牙传输估算的,拍之前最好实测一次确认;demo 里的 15 个/秒和 5.5 Hz 以录制时 app 上实际显示的为准。
- 台词只是起点,建议每人用自己的话改一遍再念。

## 配音录制(Tong、Kevin)

- 每人把自己那段**一口气录完**,保存成一个音频文件:`audio/tong.wav`、`audio/kevin.wav`(48 kHz,单声道)。
- 每条台词之间停顿约 1 秒,方便后期按台词编号切分、对齐画面。
- 安静房间,手机或耳机麦克风离嘴 15–20 cm。录完先自己听一遍。

---

## 第 1 段 自我介绍、动机与硬件(0:00–2:35)— Tong(配音)

**T1**
> Hi, we're Team CrossCheck, and this is our CS 437 final project. I'm Tong, and I built the hardware.

**T2**
> Most of us sit for eight hours or more a day, and a lot of people cross their legs or bounce a leg without even noticing. Crossing your legs for a long time puts uneven pressure on the hips and the lower back, and leg bouncing is often a sign of stress or restlessness. The hard part is that these are unconscious habits. You can't fix something you don't notice. So we built CrossCheck: two small sensor nodes you wear on your ankles, plus an app that gives you a gentle reminder when you've been crossing your legs or bouncing a leg for too long.

**T3**
> Here are the two nodes. They're identical inside, but the cases are mirrored: Case A goes on the left ankle, Case B on the right. Each node has an ESP32-S3 Feather, a nine-axis IMU, an infrared LED, an infrared receiver, and a 500 mAh battery, so it runs completely wireless.

**T4**
> All the parts are soldered onto a proto board that stacks under the Feather. Because you can't mirror a circuit board, the right case isn't just a mirror image of the left one. The sensor boards are flipped and moved to the opposite wall.

**T5**
> The enclosure took us nine versions. Two details mattered a lot. First, it has to be printed in black, because light-colored plastic is almost transparent to infrared, and the receiver would see its own LED through the wall. Second, the IR LED sits in a small shield tube so light doesn't leak backwards into the case.

**T6**
> You wear one on the outside of each ankle with this strap, with the LED facing out. The colored light on the board turns red when it sees the other node, and blue when it doesn't.

**T7**
> With constant Bluetooth streaming, a node lasts about five hours on one charge. Most of the power goes to the radio, not the sensors, so sending only state changes would extend that a lot. Next, Kevin will explain how it senses your legs.

---

## 第 2 段 自我介绍、原理与结果(2:35–5:20)— Kevin(配音,单独录制)

**K1**
> Hi, I'm Kevin, and I'll walk you through the circuit and how the detection works. On the transmit side, the Feather drives the infrared LED through a PN2222 transistor, because the pin alone can't supply enough current. The LED is modulated at 38 kilohertz, which is the frequency the receiver is tuned to, so it ignores ordinary room light.

**K2**
> On the receive side, a TSSP77038 receiver outputs a clean digital pulse whenever it sees a 38 kilohertz burst. The IMU connects over I2C through the STEMMA QT port, so it needs no extra wiring.

**K3**
> Since both nodes send and receive, we need to tell them apart. Node A sends short bursts, about half a millisecond, and Node B sends bursts twice as long. Each node measures the pulse width it receives and only counts the other node's length. It also ignores its receiver right after it transmits, so it never counts its own light.

**K4**
> The IMU samples acceleration and rotation 100 times per second. When the leg is still, the accelerometer tells us which way the shin is tilted. When you bounce your leg, it shows up as a clear periodic signal at around five to six hertz.

**K5**
> Both nodes stream their data over Bluetooth Low Energy to the app, and the app does the detection. For crossing, it watches the infrared link: when either ankle receives the other one's pulses, your legs are crossed. For bouncing, it checks how strong the motion is and whether most of the energy is between 2.5 and 9 hertz, so walking or shifting your feet doesn't count. If either one lasts longer than the threshold, it reminds you.

**K6**
> To measure how well this works, we recorded about an hour of labeled data from one team member, including three rounds of sixteen postures, ten seconds each. For bouncing, our rule flagged every two-second window of real bouncing, and none of the windows from sitting still, crossing, or walking. Small fidgets triggered about 30 percent of windows, but they never last long enough to cause a reminder.

**K7**
> For crossing, the infrared link detected 100 percent of crossed windows across all six crossing postures: knees, ankles, and figure-four, each with either leg on top. And it raised no false alarms while sitting normally.

**K8**
> Now Yuhao will show you the whole system live.

---

## 第 3 段 自我介绍与现场演示(5:20–8:20)★ 重点 — Yuhao(实拍)

### 拍摄准备

| 项目 | 说明 |
|---|---|
| 提醒阈值 | app 设置里设为 **5 秒**(默认值)。腿放回去后提醒马上消失 |
| 模拟数据 | 设置里的 "Simulated sensors" **录 demo 时一定关掉**,视频里必须是真实数据 |
| 录制 | Mac 上跑 CrossCheck(带 iPhone 外壳),OBS 同时录 Mac 窗口和 iPhone 摄像头(Continuity Camera)拍腿,合成画中画:主画面拍腿,右侧是 app。iPhone 用支架固定,从侧前方拍到膝盖以下;先点开始录制再坐好,结束后剪掉头尾 |
| 节点佩戴 | 开拍前把两个节点戴好、开机,确认 app 里两只脚都已连接 |
| 声音 | Mac 不要静音,提醒的提示音要录进去;Yuhao 戴麦或靠近麦 |
| 灯光 | 别在阳光直射下拍,太阳光里的红外会干扰接收头 |

演示过程中不需要碰手机或电脑。

### Y1 自我介绍(Yuhao 出镜)
> Hi, I'm Yuhao, and I built the app. Let me show you how it works in real life.

### Y2 连接与正常坐姿(切到画中画)
> Here's the app. It finds the two nodes automatically, left and right, and both are connected. Each ankle card shows the connection, battery, the infrared link, and a live motion trace. The reminder threshold is adjustable; we're using five seconds.

> I'm wearing both nodes and sitting normally, with both feet on the floor. The big ring is green and says "All good", and the infrared chip says "No IR link", because the two ankles can't see each other.

### Y3 翘腿 → 提醒
> Now I'll cross my right knee over my left. Right away the infrared link lights up, about 15 pulses per second, and the ring turns orange: "Legs crossed". It starts filling up … three, four, five, and there's the reminder, with a sound and a notification.

> As soon as I uncross, the reminder goes away and the ring is back to "All good".

> It works for other styles too. Here's ankles crossed, … and again, the reminder after five seconds.

### Y4 抖腿 → 提醒
> Now I'll bounce my right heel, the way a lot of us do when we're nervous. On the right ankle card the motion trace starts oscillating, at about 5.5 hertz. The ring turns purple, "Bouncing", and after five seconds, another reminder.

### Y5 不该误报的情况 + 历史
> It's just as important not to bother people for nothing. I'll shift around, stretch, and tuck my feet under the chair. … None of these trigger a reminder: shifting is too short and not rhythmic, and with the feet tucked the ankles never face each other, so there's no infrared link. At the bottom, the app keeps today's history: how many times, and for how long.

### Y6 结尾(回到 Yuhao 出镜)
> That's CrossCheck. Thanks for watching.

---

## 讲话量核对

| 人 | 段落 | 讲话时长(约) |
|---|---|---|
| Tong | 1 | 2:35 |
| Kevin | 2 | 2:45 |
| Yuhao | 3 | 3:00 |
| **合计** | | **8:20** |

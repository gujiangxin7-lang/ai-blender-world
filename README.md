# ai-blender-world

> **安装完这个 Skill 之后，搭配任意 AI Agent 工具结合使用，只需要跟 AI 说一句“帮我建造一个【任意地点】的模型”，就能自动在 Blender 里建出全世界任何真实地点的 3D 场景！**
>
> 支持 **商业综合体 / 湖泊公园 / 高铁站 / 大学校园 / 历史街区 / 全球任意 OpenStreetMap 实景** + **8 套物理天气光影** + **可选 Three.js 网页漫游** + **一键导演级 3D 宣传视频（MP4）**。
>
> *Install once, pair with ANY AI Agent (Codex, Claude Code, Antigravity, Cursor, DeepSeek, Doubao) — just say "Build me a 3D Blender model of `<any place on Earth>`" and let the 8-module pipeline handle research, modeling, lighting, QA, Three.js GLB export, and promo video generation.*

---

## 新手怎么用？只需 3 步

**你不需要懂 Blender 代码，也不需要自己调复杂参数。** 安装完本 Skill 之后，可以搭配任意 AI Agent 工具结合使用：

### 第 1 步：把本 Skill 安装到你的 AI Agent 工具里

前提：电脑上先安装免费的 **[Blender](https://www.blender.org/)**（4.0 ~ 5.3+ 均可，推荐 4.2 LTS 或 5.2 / 5.3+）。

然后把本仓库放入你使用的 AI Agent 技能目录即可自动识别（**两种方式任选其一**）：

- **方式 A：命令行一键克隆（推荐）**
  ```bash
  # Antigravity / 通用 .agents 标准目录
  git clone https://github.com/gujiangxin7-lang/ai-blender-world.git ~/.agents/skills/ai-blender-world

  # Codex
  git clone https://github.com/gujiangxin7-lang/ai-blender-world.git ~/.codex/skills/ai-blender-world

  # Claude Code
  git clone https://github.com/gujiangxin7-lang/ai-blender-world.git ~/.claude/skills/ai-blender-world
  ```
- **方式 B：不会用 Git？直接手动下载**
  1. 点击本页面右上角绿色 **`<> Code`** 按钮 → 点击 **`Download ZIP`** 下载压缩包；
  2. 解压后把文件夹改名为 `ai-blender-world`，直接复制放到上面对应的技能目录（例如 Windows 的 `C:\Users\你的用户名\.agents\skills\ai-blender-world` 或 `.codex\skills\ai-blender-world`）即可。
- **方式 C：只用豆包 / DeepSeek 网页聊天版（没有 Agent 工具）**
  1. 把本仓库下载解压到本地任意文件夹（比如 `D:\ai-blender-world`）；
  2. 打开仓库里的 **[CHAT_PROMPT.md](./CHAT_PROMPT.md)**，把里面的整段提示词复制发给豆包、DeepSeek、Kimi 或通义千问即可。

---

### 第 2 步：跟任意 AI Agent 说一句话，直接开始建造！

安装完成后，打开你常用的任意 AI Agent 工具，**直接用大白话跟它说你想建什么地方、想要什么天气**就可以了，例如：

- **建商业综合体**
  > “帮我建造一个**秦皇岛茂业天地**的 Blender 3D 模型，天气是**霓虹雨夜**，要有阶梯商业裙楼、大型户外发光 LED 屏、玻璃写字楼塔楼和雨后地面倒影。”
- **建湖泊湿地公园**
  > “帮我建造一个**太原晋阳湖**的 Blender 3D 模型，天气是**金色黄昏**，要有开阔湖面、亲水木栈道、湖心岛、中式飞檐亭台、跨湖拱桥和远处西山轮廓。”
- **建高铁站枢纽（自动搜周边、连配套一起建）**
  > “帮我建造一个**长治东站高铁站**的 Blender 3D 模型，天气是**雪后夕阳**。”（Skill 会先自动搜索周边真实环境，查出旁边有进站高架桥、市政公路、站前广场和站后轨交，全部一并建出！）
- **建滨江地标塔（自动搜周边、连河和公园一起建）**
  > “帮我建造一个**广州塔**的 Blender 3D 模型，天气是**霓虹雨夜 / 金色黄昏**。”（Skill 会先自动扫描和检索广州塔周边真实配套，搜出脚下珠江、广州塔公园、跨江桥梁和对岸建筑后自动全部纳入建模，绝不只给你一根孤零零的塔！）
- **建大学校园 / 家乡任意地标**
  > “帮我建造一个**【你母校或家乡任意地标名称】**的 Blender 3D 模型，天气是**清晨薄雾 / 粉色晚霞 / 鹅毛大雪**。”

发出这句话之后，AI 会自动帮你走完下面全流程：
1. **自动全网查资料**：横扫抖音、小红书、B站、百度、谷歌、卫星图与 OpenStreetMap，摸清真实建筑尺寸、屋顶轮廓与材质细节；
2. **先出施工蓝图再动工**：统一按真实米制尺寸规划好建筑、道路、远山与周边天际线；
3. **自动调用 Blender 建模 + 上材质 + 加物理天气光影**；
4. **自动几何体检 + 出图核对**：自动排查浮空、穿模、比例错乱，合格后交付 `.blend` 工程文件和高清渲染图。

---

### 第 3 步：建完之后，一句话解锁两个炫酷玩法（可选）

模型建好后，如果你想发短视频或者放到网页里逛，随时再补一句指令即可：

- **一键拍 3D 宣传片（模块 8）**
  > 直接跟 AI 说：**“帮我做一下这个模型的宣传视频（横屏 16:9 或 抖音竖屏 9:16）”**
  - AI 会以独立导演审美自动拍片：先像无人机拉到高空展示完整全貌、快速长出白模线框（约 3 秒）→ 0.8 秒瞬间扫光上色 → 快切冲击力强的建筑特写（或校园/湖岸防眩晕一镜到底）→ 高空全景收尾，直接输出成品 MP4！
  - 内置 3 种运镜模式（`director_cut` 导演快切特写 / `one_take` 防眩晕一镜到底 / `hybrid` 混合俯冲特写）与 3 档时长（`15 秒` 抖音高完播默认档 / `20 秒` / `30 秒`）。
- **一键导出 Three.js 网页漫游版（模块 7）**
  > 直接跟 AI 说：**“顺便帮我导出一份 Three.js 网页 3D 漫游版”**
  - 自动按 Blender → Three.js 五步避坑规范导出 `.glb`（杜绝模型发黑、躺平翻转、尺寸错乱、材质花掉），并附带开箱即用的网页预览器，浏览器打开就能用 WASD 键盘逛模型、按 `P` 实时切天气。

---

## 为什么做这个 Skill？（缩小不同 AI 模型的差距）

全网爆火的 AI + Blender 校园/高铁站/城市复刻视频看似“一句话直出”，但普通人实操时（尤其使用豆包、DeepSeek 等轻量或国产对话模型时）往往会遇到 4 大翻车现场：
1. **比例失控与浮空穿模**：AI 边写代码边编坐标，站台比列车窄、树比大楼高、柱子悬在空中；
2. **Blender 4.x / 5.x 接口报错**：AI 经常写出旧版 API（如 `sky_type='NISHITA'`、`BLENDER_EEVEE_NEXT`、`use_auto_smooth`、`Specular`），一运行就崩；
3. **塑料白模感 + 虚空孤岛**：纯色无倒角方盒子、毫无天气氛围、地平线一片死灰；
4. **导出 Three.js 全踩坑**：模型发黑、躺平翻转、尺寸暴走、材质花掉。

**`ai-blender-world` 把最容易出错的 3D 底层几何、周边配套设施、材质、天气和质检全部写成了实测可靠的 Python 积木库**，大幅拉平豆包、DeepSeek 与 Codex、Claude Code、Antigravity 之间的建模差距：
- **自动搜周边 · “搜出什么建什么”引擎（v1.4 核心升级）**：不再靠死板穷举建筑库，而是新增 **`scripts/discover_context.py` 自动周边发现引擎** + 全平台周边搜索协议 + **`arch_kit.build_discovered_context()` 数据驱动构建器** + **`QA-10` 配套漏建自动拦截**！不管你让 AI 建长治东站、广州塔，还是世界上任何一个海边/山谷/城市地标，AI 都会**先自动查出它旁边真实有什么河流、公园、高架桥、公路、桥梁和相邻建筑，搜出来有什么，就全部考虑进去一起建出来**！
- **全球通用实景积木库 (`scripts/arch_kit.py` + `fetch_osm.py`)**：不局限于某一种建筑！覆盖高铁站枢纽、滨江地标塔、商业综合体裙楼/玻璃摩天楼/户外 LED 大屏、湖泊岸线/亲水栈道/拱桥/中式亭台、校园校门/教学楼/400m 操场、发光汉字招牌、远山/城市天际线，并支持免费拉取 **OpenStreetMap 全球任意经纬度真实建筑与路网水系一键生成 3D**。
- **Blender 4.0–5.3+ 自适应安全层 (`scripts/compat_bpy.py`)**：自动抹平跨版本 API 差异，零幻觉报错。
- **8 套物理天气光影 + 去塑料感材质工厂 (`pbr_kit.py` / `weather_kit.py`)**：一句话联动天空、太阳角度、积雪遮罩、雨后积水反光与室内暖光窗，支持**时间轴第 1~4 帧一键切天气**。
- **自动几何硬体检 + 视觉验收闭环 (`qa_audit.py`)**：纯文本模型也能靠 `[PASS]/[FAIL]` 体检单精准排雷浮空/穿模/缩放错误，并用四视角白模拼图 + 同机位前后对比保障最终还原度。

---

## 8 大模块流程总览

```text
一句话需求（全球任意地点 + 天气 + 细节要求）
   │
   ├─ 模块 1：全平台实景调研（抖音/小红书/B站/百度/谷歌/OSM）& 真实尺度施工蓝图 (blueprint.json)
   ├─ 模块 2：铺地面 / 远景山脉与天际线 + 摆白模体块 (自动出四视角俯视拼图核验比例)
   ├─ 模块 3：调用全球通用建筑积木精修主角地标 (商业广场 / 湖泊公园 / 高铁站 / 校园 / 全球 OSM 街区)
   ├─ 模块 4：实例化布置街景细节与植被 (路灯 / 树木 / 长椅 / 标识牌 / 列车与车辆)
   ├─ 模块 5：去塑料感 PBR 材质 + 8 套物理天气光影 (支持单天气或时间轴多帧切天气)
   ├─ 模块 6：自动化几何硬体检 (qa_audit.py) + 英雄机位渲染 + 四件事同机位返修闭环
   ├─ 模块 7（可选）：Blender → Three.js 五步合规 GLB 导出 + 网页 WASD 漫游/天气控制台
   └─ 模块 8（可选）：导演级宣传片生成（高空无人机白模生长 → 快速上色 → 电影特写或一镜到底 → 高空收尾 MP4）
```

---

## 支持的 8 套一键物理天气预设

| 预设 ID | 视觉氛围 | 自动联动的材质与场景效果 |
| :--- | :--- | :--- |
| `clear_day` | 晴朗通透日景 | 物理晴空 + 明快日光 + 清澈阴影 |
| `golden_hour` | 金色黄昏 / 晚霞 | 低角度暖橙夕阳 + 冷蓝阴影 + 建筑室内暖光初亮 |
| `pink_dusk` | 粉色暮色 / 蓝调时刻 | 柔和紫粉晚霞 + 广场微反光 + 发光站牌/路灯亮起 |
| `light_rain_dusk` | 细雨傍晚 | 路面动态水洼镜面反光 + 湿润深色质感 + 细雨丝 |
| `rainy_night` | 霓虹雨夜 | 深蓝夜空 + 强镜面水洼倒影 + 建筑泛光与室内暖光 |
| `snow_sunset` | 雪后夕阳 | 屋顶/地面自动法线积雪覆层 + 金色低阳冷暖撞色 |
| `heavy_snow` | 鹅毛大雪 / 暴风雪 | 厚积雪 + 三层景深雪花粒子 + 低温体积雾 + 路灯光晕 |
| `morning_mist` | 清晨薄雾 | 低海拔晨雾 + 柔和青金晨光 + 远山层次感 |

---

## 仓库目录结构

```text
ai-blender-world/
├── SKILL.md                           # 核心总控技能文件（Agent Skills 标准入口）
├── CHAT_PROMPT.md                     # 豆包 / DeepSeek 网页端专用精简提示词包
├── README.md                          # 新手使用简介与接入指南
├── LICENSE                            # MIT License
├── references/                        # 按需加载的分模块专业指南（共 10 篇）
│   ├── 01_research_and_blueprint.md   # 全平台实景调研、OSM/卫星图校界、真实尺寸蓝图规范
│   ├── 02_archetype_hsr_station.md    # 高铁站与铁路枢纽建筑参数与结构规范
│   ├── 03_archetype_campus.md         # 高校/中小学校园规划与建筑模块规范
│   ├── 04_archetype_landmark.md       # 城市地标、市民广场与远景山体/天际线规范
│   ├── 05_materials_and_weather.md    # 去塑料感 PBR 材质、8套物理天气与 AgX 调色
│   ├── 06_qa_jury_and_debug.md        # 四件事效果提示词、五维评审与同机位返修协议
│   ├── 07_bpy_4x_5x_guardrails.md     # Blender 4.0–5.3+ Python API 避坑指南
│   ├── 08_threejs_glb_export.md       # Blender→Three.js 五步合规导出与 Web 漫游规范
│   ├── 09_universal_composer.md       # 【全球通用拆解指南】商业综合体/湖泊公园/全球任意 OSM 实景五件套拆解法
│   └── 10_promo_video_mode.md         # 【模块 8】导演级宣传片指南（快切特写 / 一镜到底 / 混合模式 + 15/20/30s）
├── scripts/                           # 确定性 Python 积木与质检引擎（已在 Blender 5.3.1 实测）
│   ├── compat_bpy.py                  # Blender 4.0–5.3+ 跨版本兼容封装层
│   ├── arch_kit.py                    # 全球通用建筑与整片区配套积木库（高架桥/市政路网车流/江河堤岸/跨江斜拉桥/地标塔/广场公园/商业综合体/湖泊栈道/高铁站/校园/OSM转3D）
│   ├── pbr_kit.py                     # 20+ 去塑料感建筑 PBR 材质工厂（含积雪遮罩、雨天湿面反光接口）
│   ├── weather_kit.py                 # 8 套物理天气光影 + 时间轴多帧切天气引擎
│   ├── fetch_osm.py                   # 可选：免费拉取 OpenStreetMap 轮廓/路网 + 2D 校界图
│   ├── discover_context.py            # 【v1.4 核心】自动地理扫描任意地点周边真实河流/公园/高架/桥梁/路网，输出配套清单与 1:1 坐标
│   ├── qa_audit.py                    # 自动几何硬体检（含 QA-10 周边配套覆盖校验）+ 四视角白模拼图 + 英雄机位渲染器
│   ├── export_glb.py                  # 一键 Three.js 五步规范清洗与 GLB 导出
│   └── promo_video.py                 # 导演级宣传片引擎（高空无人机白模生长→快速上色→特写或一镜到底→高空收尾 MP4）
└── templates/
    ├── blueprint.schema.json          # 标准场景蓝图 JSON Schema
    ├── project_starter/               # 8 阶段模块化工程脚手架（_01_site.py ~ _08_promo_video.py + build_all.py）
    └── threejs_viewer/                # 开箱即用的 Three.js 第一人称/轨道漫游 + 天气控制台模板
```

---

## 环境要求

- **Blender 4.0 – 5.3+**（推荐 Blender 4.2 LTS 或 5.2 / 5.3+；已在 Windows Blender 5.3.1 完整实测通过）
- **Python**：使用 Blender 内置 Python 运行全部建模与渲染脚本，无需额外安装第三方依赖（`fetch_osm.py` 与拼图合成若装有 `Pillow` 体验更佳，无 `Pillow` 也可自动降级运行）
- **可选模块 7（Three.js 预览）**：任意现代浏览器 + 本地静态服务器（如 `python -m http.server 8080`）
- **可选模块 8（一键宣传片 MP4）**：优先调用系统 `ffmpeg`（未安装 `ffmpeg` 时自动降级使用 Blender 内置 VSE 编码 MP4）

## License

MIT License — 欢迎自由使用、二次改造与分享你的 AI 3D 建筑作品！

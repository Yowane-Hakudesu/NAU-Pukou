# 南审漫游 · 南京审计大学浦口校区

**Nanjing Audit University · Pukou Campus**  
An unofficial campus reconstruction for Godot, Blender and Garry’s Mod. Walk the lakeside paths, fly above the campus or explore the scene files.

[下载 Windows 独立版](https://github.com/Yowane-Hakudesu/NAU-Pukou/releases/download/v1.0.0/NAU-Windows.zip)　·　[Steam 创意工坊](https://steamcommunity.com/sharedfiles/filedetails/?id=3865087867)　·　[模型与贴图](https://github.com/Yowane-Hakudesu/NAU-Pukou/releases/tag/v1.0.0)　·　[开发指南](docs/DEVELOPMENT.md)

![Garry’s Mod 实机 · 隔着润泽湖看得一楼](GMod/Workshop/Previews/01_campanile.jpg)

从润泽广场出发，沿着白栏走到湖边，或者起飞看看浦口校区的山水与建筑。独立版可以切换天光、风力和水面反射，也能进入得一楼阅览区、教室、体育馆和沁园宿舍样间。

## 开始漫游

**Windows 独立版**　下载并完整解压 `NAU-Windows.zip`，双击 `Explorer/NAU_Explorer.exe`。保留旁边的 `Campus` 和 `notices` 文件夹。需要 Windows x64 和支持 Vulkan 的显卡，首次运行请等待着色器编译。按 `Esc` 可调画质、视野和步行晃动。详见[操作说明](Explorer/开始漫游.txt)。

**Garry’s Mod**　订阅[工坊地图](https://steamcommunity.com/sharedfiles/filedetails/?id=3865087867)，在单人游戏里选择 `gm_nau_pukou`，或在控制台输入 `map gm_nau_pukou`。可以进入图书馆、教学楼、审咖、润园餐厅和体育馆。地图沿用原版沙盒角色、道具与移动设置。水面默认使用环境反射。在控制台输入 `nau_reflections 1` 开启近岸实时倒影，输入 `nau_reflections 0` 恢复默认。

[地图与 Hammer 工程下载](https://github.com/Yowane-Hakudesu/NAU-Pukou/releases/tag/v2.1.0) · [性能与回归测试](docs/PERFORMANCE.md)

1080p 实测中，20 个固定机位的帧率中位数从 37.5 提升到 58.2 FPS。体育馆与北门两处有所回落，详见[各机位对照](docs/PERFORMANCE.md)。

### 独立版按键

| 操作 | 独立版 |
| --- | --- |
| 行走、转头 | WASD、鼠标 |
| 起飞或返回、全校鸟瞰 | F6、B |
| 开关步行晃动、隐藏界面 | F7、F8 |
| 地图、取景机位 | M、J |

独立版按 **I** 选择室内场景，**Tab** 返回室外。按 **T** 换天光、**G** 调风力、**P** 保存照片。想看临湖标语和双徽旗，可以在 **J** 的 60 个机位中从第 46 号开始。

| 独立版 · 芦苇与晚霞 | 独立版 · 临水标语 |
| --- | --- |
| ![晚霞](Explorer/Screens/芦苇与晚霞.png) | ![夜色](Explorer/Screens/夜景·临水标语.png) |
| **GMod · 润泽广场** | **GMod · 三旗台** |
| ![校友归来](GMod/Workshop/Previews/02_f128.jpg) | ![双徽校旗](GMod/Workshop/Previews/03_weave0.jpg) |

## 打开工程

Git 仓库保存程序、地图源文件和数据索引。体积较大的模型、贴图与运行数据分两版发布。地图与建模工程见 [v2.1.0](https://github.com/Yowane-Hakudesu/NAU-Pukou/releases/tag/v2.1.0)，独立版与 Blender 资源见 [v1.0.0 发布页](https://github.com/Yowane-Hakudesu/NAU-Pukou/releases/tag/v1.0.0)。仅下载 GitHub 自动生成的 Source code 压缩包不会包含这些资源。

```sh
git clone https://github.com/Yowane-Hakudesu/NAU-Pukou.git
cd NAU-Pukou
python tools/check_project.py
```

根据需要运行下表中的命令。脚本使用 Python 3.10+ 标准库，按 [SHA-256 清单](SHA256SUMS.txt)检查下载内容。如果已手动下载，在命令末尾加 `--from-dir "下载目录"`。

| 目标 | 补齐资源 | 入口 |
| --- | --- | --- |
| Godot 4.8 | `python tools/fetch_assets.py windows` | [Explorer/src/project.godot](Explorer/src/project.godot) |
| Blender 5.3.1 | `python tools/fetch_assets.py blender` | `NAU_Pukou.blend` 及四个室内工程 |
| 其他引擎 | `python tools/fetch_assets.py gltf` | [Game/levels.json](Game/levels.json) 中的 14 个 GLB |
| Garry’s Mod | [工坊订阅](https://steamcommunity.com/sharedfiles/filedetails/?id=3865087867) | [VMF 源文件](Source/SourceEngine/Daylight/gm_nau_pukou.vmf) · [Lua](GMod/nau_pukou/lua/) |

[开发指南](docs/DEVELOPMENT.md)介绍目录结构、渲染和测试方法，以及重新编译 GMod 地图所需的外部工具。

## 建模依据与许可

[场地目录](Game/Metadata/sites.csv)收录 147 项建筑、设施和组团，其中 8 项规划示意默认隐藏。部分尺寸和室内陈设由照片推定。详见[参考资料与精度](资料与精度.md)。本项目为非官方重建，仅供漫游与展示，不能用于测绘或精确导航。

原创程序代码采用 [GNU GPL v3.0](LICENSE)（`GPL-3.0-only`）。独立美术素材、地图数据和第三方资源分别适用相应许可。两枚徽章随资源包提供，**各自权利人保留权利**。详见[权利与署名](NOTICE.md)。

Original code is licensed under GPL-3.0-only. Separate assets, including both emblems, are subject to [their own terms](NOTICE.md). Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright).

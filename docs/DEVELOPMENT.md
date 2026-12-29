# 开发与恢复

`main` 对应 GMod 性能更新版。程序源码采用 [GPL-3.0-only](../LICENSE)，美术、徽章和外部数据的许可见 [NOTICE](../NOTICE.md)。参照照片只用于建模，未包含私人照片、登录信息、Steam 组件或商业字体。

## 从空目录恢复

在 Windows 上用 Git 克隆，推荐使用简短路径。以下命令从仓库根目录执行。Python 自检及下载工具只用标准库。手动下载时，可在两个还原命令末尾加 `--from-dir D:\Downloads`，保留发布页上的压缩包文件名。两个版本分别使用自己的 SHA-256 清单。

```powershell
git clone https://github.com/Yowane-Hakudesu/NAU-Pukou.git
Set-Location NAU-Pukou
python tools/check_project.py
python tools/fetch_assets.py windows blender gltf
$env:GMOD = 'D:\SteamLibrary\steamapps\common\GarrysMod'
python tools/restore_daylight.py hammer foundation inputs gallery
python tools/check_project.py
```

将 `GMOD` 改为本机游戏目录。重新生成布局需要上一步从 Scenes 还原的 `Source/geometry.nau` 和 glTF 包中的导航数据。`hammer` 会调用游戏的 `bin/win64/gmad.exe`，在干净目录解开地图和模型，逐个比对文件与 CRC。还原工具不会写入游戏安装目录。只想玩地图时可以订阅[创意工坊](https://steamcommunity.com/sharedfiles/filedetails/?id=3865087867)，也可以单独运行 `python tools/restore_daylight.py game`，把 `GMod/gm_nau_pukou.gma` 放进 `garrysmod/addons`。避免重复挂载。

| 发布附件 | 内容 |
| --- | --- |
| v2.1.0 · GMod | 经测试的工坊 GMA、文件计数与哈希 |
| v2.1.0 · Hammer | 当前模型的 QC、SMD、碰撞源、地形坐标、基准测试数据与水面输入 |
| v2.1.0 · Foundation | 上一代几何、素材、重映射和照明输入，供修改生成器时使用 |
| v2.1.0 · Inputs | 扫描材质、植物、Godot 准备数据 |
| v2.1.0 · Gallery | Blender 渲染、独立版截图和历次 GMod 游戏画面。包含此前的实时倒影画面 |
| v1.0.0 · Windows | Godot 可执行程序与 Campus 运行资源 |
| v1.0.0 · Scenes、Textures | 5 个主场景、建模中间文件、贴图及植物库 |
| v1.0.0 · glTF | 14 组交换模型、导航与实例数据 |

## Garry’s Mod

[Daylight](../Source/SourceEngine/Daylight/) 中的 [VMF](../Source/SourceEngine/Daylight/gm_nau_pukou.vmf) 是本版地图。[当前 Lua](../GMod/nau_pukou/lua/) 只处理水面。旧版脚本保留在 `GMod/Legacy`、`Source/SourceEngine` 上层与 `Sandbox`，请勿与本版混装。室外和室内使用不同的空间换算，详见[建模说明](../Source/SourceEngine/Daylight/参考与精度.md)。

使用游戏附带的 64 位 Hammer 和编译工具。解包后，`Daylight/engine` 是独立的游戏资源目录。运行生成器会依据环境变量 `GMOD` 创建该目录的 gameinfo.txt。Python 依赖按本版实测环境列出，开发使用 Windows x64、Python 3.14。请在副本内修改，执行生成器会覆盖工作副本中的 VMF。

```powershell
$day = 'Source/SourceEngine/Daylight'
python -m pip install -r "$day/requirements.txt"
python "$day/campusmap.py"
python "$day/campusmap.py" --stage --run
python "$day/distribution.py" --stage
python "$day/pack.py"
```

- 只修改 VMF 时跳过重新生成布局的步骤，使用 `--stage --run` 编译已编辑的地图。编译调用 VBSP、VVIS 和 VRAD，烘焙 LDR 与 HDR 及四次间接光反弹。输出为 `Daylight/upload/gm_nau_pukou.gma`。分发脚本要求使用空输出目录。重新编译的时间戳与编译器版本可影响文件哈希。
- 模型清单见 `models/*.json`。可在 `smd` 中用 StudioMDL 修改单个模型，材质位于 `engine/materials/nau`。地形与水岸见 `terrain2.py`、`bankplan.py`，建筑见 `academy.py`、`jingxiu.py`、`library.py`。静态物件绘制距离由 `visibility.py` 控制。独立碰撞体不会随渲染模型淡出。
- 独立版预处理时可把 `NAU_WORK` 设为仓库中的 `.work`，`NAU_SCANS` 和 `NAU_ASSETS` 设为其下的 `assets`。可在 `.work/studio` 执行 `npm ci` 安装网格简化工具，调用 C++ 加速器需要本机 C++17 工具链。
- 已提供烘焙完成的纹理。重新创作校旗原图时，将有权使用的干净徽章放到 `NAU_PHOTO` 指向的私有目录，参照 `banners.py` 的图幅约定。再绘制中文标牌使用本机字体。正常编辑 VMF 无需参考照片。部分生成器依赖上游素材、Windows 字体、外部工具和按需生成的缓存。
- `qa.lua` 仅供本地单人测试，未打入工坊。回归测试点在 `fpsrelease.json`，`temporal.py` 测试地面的连续画面，`phys_qc.py` 检查碰撞，`scores.py` 比较固定机位。结果见[性能记录](PERFORMANCE.md)。

## 独立版、渲染与交换

还原 Windows 资源后，可用 Godot 4.8 打开 `Explorer/src/project.godot`，游戏读取相邻的 `Explorer/Campus`。建模脚本位于 `Source`，Godot 预处理器在 `Source/Realtime`。使用 Blender 5.3.1 打开仓库根目录下的 `NAU_Pukou.blend` 或四个室内场景，贴图保留相对目录。机位在 `Game/Metadata/cameras.csv`。交换用 GLB 对应 `Game/levels.json`，可用自检命令检查数量与大小。

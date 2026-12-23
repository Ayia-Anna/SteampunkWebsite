# 阁楼建筑资产

主场景把完成资产放在 `Finished`，仍使用的白盒留在 `WhiteBox`。已替换的旧模型收进 `WhiteBox/Replaced`，关闭可见性、处理和 GI。替换下一件时，保留白盒的原位姿，隐藏对应模型，检查同名父节点下的布料和灯光是否仍需显示。移动任一组家具时，同步检查另一棵树的布料位置。旧导出清单保留 WhiteBox 路径作为稳定资源名。

主场景保留门轴，外开窗扇的转轴移至室外合页轴心。建筑按父节点与材质合批，共 48 批不透明 ArrayMesh 和一份共用的半圆玻璃 ArrayMesh，分别位于 Arts/Scenes/L_MainRoom/Models/Architecture。固定框架和活动扇分开。运行时的扇形遮板由 Finished/Windows/FanlightDrive 生成，未包含在 Blender 文件中。

## 编辑已有构件

打开 ../SteampunkArt/SourceArt/Blender/AtticJoinery.blend。保留对象自定义属性 path、原有材质名与 UV。材质预览只作基色参考。修改后保存，在工程根目录运行以下命令。将 blender 和 godot 替换为本机 Blender 5.3 和项目定制引擎的可执行文件路径。

```
blender --background ../SteampunkArt/SourceArt/Blender/AtticJoinery.blend --python-exit-code 1 --python Tools/Architecture/export_edits.py
godot --headless --path . --script res://Tools/Architecture/build.gd
```

两个命令通过 Windows TEMP 下的 joinery.json 交接。后者重写合批网格。每个对象使用一种材质，导出时保留 Blender 的逐角法线，Godot 按法线和 UV 生成切线。新增材质批次需在场景添加对应的 MeshInstance3D。profiles.py 定义窗拱、合页、门锁与木装修截面。按 42 度阈值区分光滑边和硬边。原始尺寸和父级坐标记录在 AtticForms.json.gz。joinery.py 用于从这些记录重新生成初始模型，会覆盖 blend 文件，手工修改后请勿运行。

## 贴图与渲染

模型定稿后，从项目根目录执行 `python Tools/Furnishing/layers.py`，再执行 `python Tools/Furnishing/finishing.py`。前者按接缝、铆钉和接触区制作局部遮罩，后者在基础扫描与邻接项目 SourceArt/Furnishing 源图上合成十套表面并重绑材质。Surface 图为法线 XY、粗糙度、金属度，缩放时四通道独立。重新导入后再烘焙 GI。不要用初装脚本 install.py 覆盖当前层级。

使用定制引擎依次以 `--path . --script res://Tools/Furnishing/check.gd`、`tubes.gd`、`finish_views.gd` 检查层级、UV、法线、切线和开关窗，查看 Docs/Previews/Attic 下的 FinalFit、Tubes 和 Finish 系列截图。数值检查不涵盖穿插、悬空和反光断层，需要结合局部截图复查。

pack.py 使用 Pillow 和 NumPy 读取相邻项目 SteampunkArt/PBR_Textures，重建 2K 色图、线性 RGBA 表面图及材质参数。来源为 ambientCG 的 Wood006、Wood026、Wood009、PaintedPlaster011 和 Metal007，均为 CC0，原始地址为 https://ambientcg.com/a/ 加资源名。保留贴图的 import 文件以沿用 mipmap、BPTC 和关闭透明边缘修补的设置。

通用场景材质新增 vertex_tint，默认 0。地板和屋顶板设为 1，以顶点 RGB 乘算板间色差和边缘阴影。场景保留 Hybrid 模式。主房间的 AyionphosGIVolume 已使用 Forward+ 重新烘焙，体素 8 cm，网格 72 × 64 × 84。修改静态材质后在定制引擎中重新 Bake AyionphosGI，写回 L_MainRoom.AyionphosGIVolume_aygi.res。请使用支持空间着色器采样的版本，避免 headless 模式回退为灰色。玻璃禁用 GI，遮光叶片与背板动态注入。当前固定姿态的木窗扇和门参与静态烘焙，若增加开合动画，需先把活动部分从静态烘焙中移出并重烘。

## 接缝与使用痕迹

patina.py 按局部米制坐标生成九块投影区域，和 build.gd 中的 REGIONS 及 region 函数一一对应。JoineryMasks.png 是线性遮罩，红通道为接缝积灰，绿通道为擦亮，蓝通道为划痕和局部露底。通用材质的 PATINA_ENABLE 默认关闭，打开时使用 CUSTOM0.xy，不能和占用同一通道的植被风场共用。木材圆角另用顶点 A 混合清漆磨损。修改构件位置后检查遮罩坐标，尤其注意门锁、窗台和墙裙。更新贴图可运行 python Tools/Architecture/pack.py。

## 曲梁与清漆磨损

每侧用一根连续弯曲的木料支撑椽子。曲梁先展开 UV，再沿三次贝塞尔曲线弯曲。build.gd 按局部截面厚度将圆角带写入顶点 A，修改厚度时同步调整遮罩范围。

../SteampunkArt/SourceArt/Houdini/OakWear.hip 的 Broken_varnish 节点用周期噪声生成斑驳和划痕，wear 浮点属性导出为 OakWear.npy。varnish.py 在空白 Houdini 会话中重建该工程。Tools/Architecture/wear.py 组合木纹和噪声，输出 WornOak.png。Beam 材质使用 Detail 的 VERTEX_A 乘贴图 Alpha。pack.py 重建材质后会自动执行这一步。

## Millwork

`millwork.py` defines purlins, braces, ironwork, the half hub and rebated casements. The half hub sits on the transom. The moving hinge axis is at local Z = -0.105 m in each window. Leaf meshes include a 35 mm depth offset relative to the old forms. Keep the matching offsets in joinery.py and export_edits.py together. Glazing is separate from the opaque meshes. build.gd generates FanPane.res and the scene shares one QuadMesh across the four leaves.

Wood026 uses a 90 degree counterclockwise turn in pack.py. Rotate the OpenGL tangent normal as (-Y, X, Z) with it. The blue channel of Surface stores linear roughness.

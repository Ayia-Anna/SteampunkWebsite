# 木作源件和实机复查

美术根目录为工程同级的 `SteampunkArt/SourceArt`。模型调整优先打开 Blender 下的 WindowShop.blend，在 Attic - Window Joinery 场景编辑。切割件和板料在同一组坐标，修改前先检查控制关系。屋面为避免挡住展示而在视口隐藏。成品节点沿用 Godot 原有相机、动态枢轴和材质引用。

## 来源

- WindowShop.blend 保存扇窗、活动窗扇、窗框、门板、侧面护墙板和扶手、屋面、桌面和抽屉等母件。修改后保存，在该文件的 Blender 文本编辑器执行 `Tools/Furnishing/window_export.py`，生成同目录 WindowShop.json。导出器使用求值网格，旋转后的顶点和法线必须一起变换。
- Houdini/AtticWood.hip 保存先前通过原生 SOP 制作的搁板、柱头、窗台下嵌板、地板及部分直料。沿用原有 OBJ 接口。板件对应关系在 `wood_parts.json`。名称为空值代表移除旧叠层。搁板用 Shelf_low，Shelf_high 是烘焙候选，尚未烘法线。
- Blender/StockInput.json.gz 保存建筑原输入。Furnishing 下的 interior.bin 和 manifest.json 保存家具原输入。改动家具模板后要重新核实部件编号，尤其是抽屉、桌面、柜顶。直接运行旧生成器可能覆盖输入。不要以旧白盒重新覆盖这些成品。

## 从工程根目录更新

1. 运行 `python Tools/Furnishing/sop_transfer.py`。将现有母件装配到原节点坐标。校验失败时不要继续安装。
2. 用定制 Godot 依次运行 `--headless --script Tools/Architecture/build.gd -- --wood --sop` 和 `--headless --script Tools/Furnishing/finish.gd -- --wood --sop`。省略 --sop 会读旧数据。
3. 在图形模式运行 `--resolution 1280x720 --script Tools/Furnishing/check.gd` 和 `--resolution 1280x720 --script Tools/Furnishing/salon.gd`。前者检查切线法线、UV 和指定间距，后者拍主场景局部。变更静态几何后要更新场景 GI。
4. 运行 `--resolution 384x320 --script Tools/Furnishing/wood_review.gd`。临时目录 WoodReview 有按批次分离的灰模和节点索引，便于查异常高光和轮廓。分离查看无法验证跨批次的接触，仍须看装配和运动。

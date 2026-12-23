## 植被、书籍和灯具

主场景的植物在 Finished 下，位置和缩放跟随各自的花盆。工作目录为项目根目录。下面的重建步骤会重写相邻美术项目中的 Conservatory.hip 和 Interior.blend，手工修改源文件后先另存。

1. 用 hython 运行 Tools/Furnishing/botany.py。它将 growth.py 嵌入七个 Houdini Python SOP，并把各节点烹饪后的几何和叶片明度写入相邻 SteampunkArt/SourceArt/Furnishing/plants.npz。
2. 用系统 Python 运行 Tools/Furnishing/leaf_maps.py 和 page_edge.py。前者读取本地纹理库的 Megascans Fern we2fbabp2、Soil and Fern olsgf0 以及 ambientCG LeafSet017、LeafSet003。HerbBase 的 Alpha 为轮廓，HerbSurface 的 RG 和 B 分别为法线 XY 和粗糙度，HerbThickness 的蓝通道为估算厚度，部分蕨叶使用库中现有透光图。图片生成结果只作为视觉参考。
3. 在 Godot 重新导入贴图。用 Blender 后台运行 Tools/Furnishing/interior.py。bindery.py 和 glasshouse.py 由它载入。启动 Godot 时传入 --path . --script Tools/Furnishing/finish.gd -- --library 以更新本组网格，重烘 AyionphosGI。
4. 用 Forward+ 运行 Tools/Furnishing/conservatory.gd 可生成固定机位的细节图。check.gd 还会检查立书沿书架方向的最小间距、玻璃罩内部叶片与罩体的距离。它不检查所有叶片之间的互穿。

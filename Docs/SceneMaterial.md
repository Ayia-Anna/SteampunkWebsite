# 场景通用材质

用项目定制的 Godot 4.8.1 RC 打开。复制 Arts/Shared/Materials/Scene 下的 M_Default、M_Foliage、M_Fabric、M_ClearCoat 或 M_Glass，再给模型指定副本。五个预设引用同一份 Arts/Shaders/Scene/scene.gdshader。用 F6 运行 Tools/MaterialPreview/MaterialPreview.tscn，F 切换植被近景，T 切换透光。场景运行时生成模型和灯光，预览颜色只改副本。

![材质对比](Previews/scene_lit.png)

## 面板与变体

Shader Features 是本项目引擎扩展。预处理器强制大写静态组名，实际 uniform 使用 snake_case。切换组会刷新对应参数，已编辑的隐藏值由 ShaderMaterial 保存。原版 Godot 不支持这套 pragma。发布时让实际使用的变体有被导出资源引用的材质，尤其在启用 strict_shader_features 时，不能只在运行时拼新组合。

| 静态组 | 用法 |
| --- | --- |
| SURFACE_TYPE | 默认 OPAQUE，TRANSPARENT 和 GLASS 写 ALPHA。叶卡优先用不透明加裁剪，透明混合会受排序和投影限制。 |
| ALPHA_CLIP_ENABLE | 开启后显示 alpha_cutoff 和 alpha_dither。抖动用屏幕像素噪声，0.5 阈值对应原始覆盖率。 |
| CULL_MODE | BACK 剔背，FRONT 剔前，ALL 双面。后两项显示 flip_back_normal。开启时背面使用引擎翻转结果。 |
| SHADING_MODEL | DEFAULT、FOLIAGE、FABRIC、CLEARCOAT、GLASS 分别编译。切换到植被时记得同时设置剔除和裁剪，或直接复制植被预设。 |
| DETAIL_ENABLE | 开启细节采样。DETAIL_MASK_TYPE 选顶点色、处理后的网格数据四通道之一，或 UP。UP 按世界空间几何法线 Y 用 up_threshold 和 up_softness 过渡。 |
| DETAIL_UV_CHANNEL | UV1、UV2、UV3、UV4 分别读取 UV、UV2、CUSTOM0.xy、CUSTOM0.zw。独立缩放和平移，后三者可绕 detail_uv_pivot 旋转，单位为度。法线仍使用模型主切线基。 |

## 玻璃

复制 M_Glass 后保留 TRANSPARENT。GLASS 使用预乘混合，关闭深度写入，按折射率和视角计算反射。主色 Alpha 控制整层覆盖率，清玻璃保留 1。单面弧罩用 BACK，平面窗片用 ALL。平板模式不读取屏幕颜色，用透射色的亮度近似吸收。

GLASS_REFRACTION 开启后，使用屏幕颜色和深度做薄片折射，glass_transmittance 表示每 10 毫米的 RGB 透过率。屏幕外物体和其他透明层不参与折射。glass_extra_mm_vertex_a 用顶点 Alpha 增加厚度，默认 0，不要和同通道磨损遮罩叠用。可选矩形反光源使用世界坐标中心和两根半轴，轴叉积朝向室内。glass_source_mask 控制亮区，glass_source_radiance 按场景曝光设置，glass_source_visibility 是实例参数。

主房间第 20 层给玻璃专用探针。培养罩的反光遮罩按窗框尺寸程序化生成，移动窗墙后需同步修改 BellGlass 的光源位置。改变遮光板会调节反光强度，探针没有逐帧重拍。运行 Tools/Architecture/bell_surface.py 重建表面和窗光遮罩，运行 Godot 脚本 Tools/Architecture/bell.gd 重建罩体。

## 贴图

- main_tex 用 sRGB，RGBA 与 color 相乘。tiling_offset 的 XY 是缩放，ZW 是偏移，同步影响主材质、网格数据、自发光和清漆。透明度额外乘 alpha_intensity。
- material_tex 和 detail_material_tex 用线性 RGBA。RG 是 OpenGL 切线法线 XY，B 粗糙度，A 金属度。保留四通道，避免导成只保留 RG 的法线压缩。主层 metallic_intensity 默认 0，有金属时调到 1。模型需导出切线。
- mesh_data_tex 用线性数据。R 曲率以 0.5 为中性，G AO，B 在植被中表示厚度，A 自定义。曲率通过 MESH_R 影响细节层，默认不染色。无材质图回退到 (0.5,0.5,1,0)，无网格数据回退到 (0.5,1,0,0)。Forward+ 用 4×4 透明黑占位，因此避免使用含全零像素的 4×4 数据图。
- emission_tex 的 sRGB 颜色乘 A 遮罩、emission_color 和 emission_intensity。用强度调 HDR 亮度。detail_main_tex 的 A 乘所选遮罩作为混合权重，不改变主层剪影。只叠法线时注意白色默认细节主图会覆盖底色。

## 植被制作

M_Foliage 已打开双面、翻背面法线和裁剪。让主光从叶后斜射，先用 transmission_strength 调总量，再调整 transmission_color。transmission_wrap 控制侧向过渡，scatter_power 越大越集中在逆光方向。叶脉、厚茎在 mesh_data_tex.B 涂亮，薄叶涂暗，thickness_strength 控制厚度影响。光照受阴影和距离衰减，完全遮光处不会自行发亮。参考图中的窗边雾光、泛光和曝光需要场景环境配合。

![开启透光](Previews/scene_leaf.png)
![关闭透光](Previews/scene_leaf_control.png)

| wind_data | 制作约定 |
| --- | --- |
| Local Y | 适合单株。root_y 是局部根部 Y，plant_height 是根到顶的高度。 |
| UV3 + Color A | 每株全部顶点的 UV3 填相同根部局部 X、Z，相对模型原点，允许负值。顶点色 A 从根 0 到尖 1。此时 UV3 和顶点色 A 已占用。 |
| Custom1 | glTF 的 _CUSTOM1 用浮点 vec4，XY 根部局部 XZ，Z 归一化高度，W 额外相位 0 到 1。保留 UV1 至 UV4 和全部顶点色。 |
| Branch + blade | wind_data 为 3。CUSTOM0.x 填沿枝条累积的弯曲权重，CUSTOM0.y 填叶尖颤动权重，范围均为 0 到 1。根部两项为零，枝叶接点的弯曲权重一致，接点颤动为零。此模式占用 UV3，避免同用 Patina 或 UV3 Detail。 |

开放盆栽的 Leaf 与 Stem 共用世界空间风场、风向、速度、强度。Branch + blade 直接使用已整形的弯曲权重，另叠加横摆和尖端颤动。密封罩内保持静止。用 Tools/Furnishing/breeze.gd 检查根部、叶柄连接、末梢和玻璃边界。

以导入 Godot 后的值为准，检查导出器的 UV 翻转和坐标轴转换。弯叶沿茎长写权重，同一叶柄接缝两侧保持一致。前三种模式的顶点位移乘高度平方，根部严格为零。wind_direction 为世界 XZ，wind_strength 为世界空间位移尺度，wind_speed 控制速度，flutter 控制细颤。任一强度或速度归零可停风。给 MeshInstance3D 的 extra_cull_margin 预留至少 (1.35 + flutter) × wind_strength。当前为小幅位移，未逐顶点重算法线。

## 光照与扩展

vertex.gdshaderinc 传递 VertexAttributes，surface.gdshaderinc 用 SurfaceAttributes 合并基础层和细节层。lighting.gdshaderinc 在 integrate_bxdf 中用静态分支选择直接光。Forward+ 在逐灯累加后统一乘漫反射底色和非金属比例。不要在新分支重复相乘。

- Default 使用 GGX、Smith 可见性和 Schlick 菲涅耳。
- Foliage 参考 UE 5.9 ShadingModels.ush 的 TwoSidedBxDF，采用背面包裹光和可调的前向散射近似。
- Fabric 用 Charlie 分布和 Neubelt 可见性近似绒毛高光。sheen_color、sheen_strength 和 sheen_roughness 控制颜色、权重和宽度。
- ClearCoat 叠加介电 GGX 层并衰减底层。coat_tex 线性 R 乘 coat_amount，G 乘 coat_roughness。coat_normal_strength 在几何法线和底层扰动法线间插值。

间接光由 Forward+ 根据 ALBEDO、NORMAL、ROUGHNESS、METALLIC、AO 和清漆输出处理，沿用项目环境、GI 和探针。自定义叶片透射和绒毛高光只用于直接光。引擎的间接清漆使用内置法线处理。

FOLIAGE 的透射由厚度图蓝通道和光线入射角共同控制。蓝通道越亮，叶片越厚。先在阴影下调好固有色，再逆光检查叶脉和叶缘。提高 scatter_power 会让透光更集中在朝向光源的视角，提高 pigment_lift 会减轻暗色固有色对透射的抑制。两者都保留光源衰减和阴影。窗边叶片发白时先降低 transmission_strength 和 leaf_specular，并从侧面检查颜色。

## 回归检查

在项目根目录使用定制 Godot 可执行文件运行以下参数。

- `--headless --script Tools/MaterialPreview/check.gd` 检查 45 组变体、可见字段和参数恢复。
- `--resolution 1200x650 --max-fps 60 res://Tools/MaterialPreview/MaterialPreview.tscn -- --test-wind` 检查树冠跨帧变化。
- `--resolution 1200x650 res://Tools/MaterialPreview/MaterialPreview.tscn -- --capture` 暂停风动，重写 Docs/Previews 下的四张 scene_ 对照图。

### 家具网格的擦亮与沉积

在 Tools/Furnishing 中依次运行 porcelain.py、Blender 后台 interior.py 和 Godot 的 finish.gd。前者依赖 NumPy、SciPy、PyMCubes、fast-simplification。中间文件保存在相邻 SteampunkArt 的 SourceArt/Furnishing 目录。新版 interior.bin 每顶点 14 个浮点数，须配套重新导出。

edge_bake.py 计算带符号的边二面角和每顶点 10 条半球射线的局部遮蔽，半径 18 mm。按父节点隔离，避免在桌面留下移动茶具的固定阴影。凸面还会按朝向、手部接触位置和凹隙遮蔽筛选。CUSTOM0.xy 保留原有 Patina 坐标。使用该烘焙的表面占用 UV4，CUSTOM0.z 保存 1 加擦亮权重，w 保存沉积权重。未烘焙的表面 z 为零。geometry_finish 默认为零，开启后在 Detail 和 Patina 之后混合。不要同时把 UV4 用作另一个 Detail 的坐标。

使用 atelier.gd 配合参数 -- Foundry 输出同机位成品和关闭 geometry_finish 的 Base 对照。追加 --masks 显示模型遮罩，橙色为擦亮，蓝色为沉积。这是插值前由几何生成的两个选区，最终强度还取决于局部法线、粗糙度和材质权重。低密度大平面仍需专用贴图定位局部划痕。

## 地毯短绒

Finished/Rugs 使用 FABRIC 的底层和两个 next_pass。底层保持完整的织物表面。短绒层开启 ALPHA_CLIP_ENABLE，通过 pile_height_mm 沿法线抬升，material_tex 的 G 通道提供同一纤维分布，两次 alpha_cutoff 分别为 0.47 和 0.73。床边地毯绒高为 1.25 和 2.5 毫米，门垫为 0.94 和 1.88 毫米。将底层 next_pass 置空可关闭短绒。普通 FABRIC 默认绒高为零。

在项目根目录运行 Tools/Furnishing/weaver.py 生成纹理，Godot 导入后运行 weave.gd 生成两块织物的网格与材质，fringe.gd 生成床边地毯的线束。保留隐藏的 WhiteBox/Rugs 尺寸与摆位参考。图案读取 SteampunkArt/SourceArt/Furnishing/survey.json 中原始菱形和罗盘纹在地面上的投影。

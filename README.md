# SteampunkWebsite 目录指南

先看资源由谁使用。只在一个房间使用的内容跟着房间走，多个房间复用时再移到共享目录。

- Arts/Scenes/L_MainRoom/ 对应 UE 的关卡或 Unity 的场景目录。主场景、烘焙数据放在这里，专属模型、材质、贴图、环境和脚本分别放入 Models、Materials、Textures、Environments、Scripts。
- Props/ 放可实例化的道具场景，例如台灯 Lamp.tscn 和配套脚本。Godot 的 .tscn 既能做完整关卡，也能像 Prefab 一样嵌套使用。
- Arts/Shared/ 放跨场景复用的模型、贴图和材质。Arts/Shaders/ 放着色器，Arts/VFX/ 放特效场景。
- Scripts/ 下的 Components 放复用行为，Utilities 放通用函数，Autoload 放全局服务。需要在项目设置中注册后才会自动加载。
- UI/ 下的 Screens、Components、Themes、Fonts、Icons 分别放页面、控件、主题、字体和图标。页面专属脚本与页面放一起。
- Audio/ 下的 Music、SFX、Ambience 分别放音乐、音效和环境声。
- Data/ 放配置和数据资源，Localization/ 放翻译表。
- Tools/WhiteBox/ 是白盒生成工具，运行前先备份场景。addons/ 保留插件原有结构。
- Docs/Previews/ 存放预览图。SourceArt/ 存放 Blender、Houdini 工程。两处都有 .gdignore，Godot 不会导入其中的文件。导出的运行时资源放回对应场景或共享目录。

移动已引用资源时优先使用 Godot 文件系统面板，并搜索脚本中的 res:// 字符串。新房间在 Arts/Scenes/ 下与 L_MainRoom 并列创建，按需添加子目录。

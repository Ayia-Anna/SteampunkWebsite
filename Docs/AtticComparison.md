# 阁楼画面对比

图 1 是构图与光照参考。图 2 只提供墙面色彩和灰泥痕迹，不能用它设定整屋曝光。两张参考图保留在本地。

## 复现

从工程根目录使用自定义 Godot 4.8 和有图形输出的 Forward+。先让编辑器导入资源。将两张原图的本地路径分别传给 $wide 和 $wall，$previous 指向改动前保存的广角 PNG。Python 需要 Pillow 和 NumPy。

```powershell
$out = 'Docs/Previews/Attic'
Start-Process -WindowStyle Hidden -FilePath $g -ArgumentList '--resolution 1440x810 --script Tools/MaterialPreview/attic_capture.gd' -Wait
python Tools/MaterialPreview/attic_compare.py $wide $wall $previous "$out/AtticCheck.png"
```

## 检查顺序

1. 保留改动前的 AtticCheck.png，另存为 $previous。固定 C_Wide_20mm、原始镜头属性和窗扇状态。每个视角等待 65 帧，检查体积雾关闭。近景只移动测试实例中的相机。
2. 先看 AtticCheck.compare.png。三列从左到右为图 1、旧版和新版。核对桌面和桌底、茶几和地面、挂衣区、书桌墙、床品。扩散图移动过家具，先看轮廓再选取样框。凳面单独定位，地毯与原画木地板只能比较大块亮暗关系。
3. 对照 18 区显示亮度的第 10、50、90 百分位。按 sRGB 编码值加权，范围 0 到 255，不能当作物理照度。同一区域检查高光是否剪白、暗部是否失去材质。对比桌面与桌下、日照和阴影的亮度差，防止全局调亮掩盖局部问题。
4. 先检查直射、投影和漏光，再检查局部补光、窗光束、间接光。最后评估曝光和分区调色。单独重看窗棂、桌边五金与披风包边，不能因整体指标改善而丢掉局部细节。
5. 对图 2 和实机广角各取三块裸墙，用 R−G、B−G 的分位数观察低饱和度下的偏色和变化幅度。放大 AtticCheckWall.png 检查旧灰露底、冷暖过渡、长裂纹与平静区域，避免将光照色偏当作颜料。
6. 重新打开磁盘场景渲染，核对编辑器中的环境资源、材质覆盖和灯光值。动态尘埃和 GI 可能有小幅波动，边界结果重复采样。

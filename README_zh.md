# 沉孔搭桥

这是一个适用于 Autodesk Fusion360 的插件，用于为 FDM 3D 打印优化沉头孔结构。

原作者为 [Finn Weithoff](https://github.com/Finn2708/CounterboreBridging) 及其他贡献者。本仓库是 0.1 版的分支，更换了图标，并可选择将按钮放入单独的工具栏分组。

<img src="media/addin_output.png" height=200/><img src="media/slicer_output.png" height=200>

## 安装方法

1. [下载 CounterboreBridging-0.1-erikbuild.2.zip](https://github.com/erikbuild/CounterboreBridging/releases/download/0.1-erikbuild.2/CounterboreBridging-0.1-erikbuild.2.zip) 并解压。

2. 将其中的 `erikbuild-CounterboreBridging` 文件夹整个复制到 Fusion 的插件目录：Windows 为 `%appdata%\Autodesk\Autodesk Fusion 360\API\AddIns`，Mac 为 `~/Library/Application Support/Autodesk/Autodesk Fusion 360/API/AddIns`。如果你是克隆本仓库，请确保文件夹名称为 `erikbuild-CounterboreBridging`。此版本仅在 macOS 上测试过。

3. 在 `设计工作区 - 工具选项卡 - 插件分组 - 脚本与插件（Scripts and Addins）` 中找到 `erikbuild-CounterboreBridging` 并启动插件。

插件将在 `设计工作区 - 实体选项卡 - 修改分组` 中显示，在 `平移/复制（Move/Copy）` 命令旁边。

如需将按钮放入单独的 `ERIKBUILD` 分组，请将 `erikbuild-CounterboreBridging/config.json` 中的 `use_custom_panel` 设为 `true`，然后重新启动插件。更新插件会覆盖该文件，更新后需要重新设置。

## 使用方法
先创建一个带有圆柱形沉头孔的零件（例如使用 `孔(Hole)` 命令或普通拉伸）。然后：
1. 启用该命令
2. 选择一个或多个沉头孔底面
3. 选择一个主要桥接应平行于的边

![](media/addin_input.png)

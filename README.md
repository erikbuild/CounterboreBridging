# Counterbore Bridging

This is an addin for Autodesk Fusion360 that provides easy optimization of counterbores for FDM 3d printing.

It was made by [Finn Weithoff](https://github.com/Finn2708/CounterboreBridging) and contributors. This is a fork of version 0.1, with a different icon and an option for [a toolbar panel of its own](#installation).

<img src="media/addin_output.png" height=200/><img src="media/slicer_output.png" height=200>

[中文文档](README_zh.md)

## Installation

1. [Download CounterboreBridging-0.1-erikbuild.2.zip](https://github.com/erikbuild/CounterboreBridging/releases/download/0.1-erikbuild.2/CounterboreBridging-0.1-erikbuild.2.zip) and unzip it.
2. Copy the `erikbuild-CounterboreBridging` folder from it into Fusion's add-ins folder. Copy the folder itself, not just the files in it.

   | OS | Add-ins folder |
   | --- | --- |
   | macOS | `~/Library/Application Support/Autodesk/Autodesk Fusion 360/API/AddIns/` |
   | Windows | `%AppData%\Autodesk\Autodesk Fusion 360\API\AddIns\` |

   The add-in should work on Windows, but this version has only been tested on macOS.

3. In Fusion, open `Design Workspace - Utilities Tab - Addins Group - Scripts and Addins`. Find `erikbuild-CounterboreBridging` in the list and turn on its `Run` switch. `Run on Startup` is already ticked, so the addin starts with Fusion from then on.

The addin will show up in `Design Workspace - Solid Tab - Modify Group` next to the `Move/Copy` command.

To put the button in its own group instead, `ERIKBUILD` on the `Solid Tab`, set `use_custom_panel` to `true` in `erikbuild-CounterboreBridging/config.json` and restart the addin. An update replaces that file, so set it again afterwards.

If you unpin the button in the toolbar, it stays unpinned when Fusion restarts. An update may pin it again.

If you clone this repository instead, name the folder `erikbuild-CounterboreBridging`.

## Usage
Create a part with a cylindrical counterbore (e.g. using the `Hole` command or generic extrusions). Then:
1. Activate the command
2. Select one or more counterbore faces
3. Select an edge the primary bridges should be parallel to

![](media/addin_input.png)

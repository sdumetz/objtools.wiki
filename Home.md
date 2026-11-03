# objtools documentation

objtools converts large OBJ, VRML and glTF meshes to glTF and reports model statistics. Installation, the complete command reference and inspection statistics are in the [README](https://github.com/sdumetz/objtools#readme).

## Conversion

[Conversion](Conversion) describes what is preserved, converted or omitted:

- [Supported formats and geometry](Geometry-and-format-support)
- [glTF and GLB input](glTF-input)
- [glTF extensions](glTF-extensions)
- [Georeferenced coordinates](Georeferenced-coordinates)
- [Image formats and texture handling](Images)
- [Material approximations](Materials)

## How it works

[How it works](How-it-works) explains the implementation and its resource use:

- [Disk-backed conversion](Disk-backed-conversion): the streaming pipeline, heap, memory mapping and workspace requirements.
- [Resource usage comparison](Resource-usage-comparison): practical conversion and inspection tradeoffs, with [methodology and caveats](Resource-comparison-methodology).
- [Texture occupancy calculation](Texture-occupancy): sampling rules and coverage maps.
- [Development](Development): checks, glTF validation, memory measurements, the end-to-end check against Blender and wiki editing.

The wiki has its own [Git repository](https://github.com/sdumetz/objtools.wiki.git); its sources are maintained separately from the main repository.

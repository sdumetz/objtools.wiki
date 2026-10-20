# Command reference

```text
objtools import [OPTIONS] <file.obj|file.wrl|file.vrml>

-o, --output FILE  Destination .gltf (default: input with .gltf extension)
    --center       Subtract the whole-input bounding-box center
    --up-axis AXIS Source up axis: y (default) or z
    --tmp-dir DIR  Workspace directory (default: the output's directory)
    --keep-tmp     Preserve the workspace for debugging
    --images MODE  auto (default), keep or copy
    --convert-images BOOL  auto (default), true or false
    --image-format FORMAT  jpg (default) or png
    --image-quality N      JPEG quality 1..100 (default 95)
    --no-color     Drop OBJ vertex colors
    --progress     Report reading and conversion progress on stderr
-h, --help         Show help
```

Output directories must already exist. Existing output files are never overwritten. A failed import removes only output files it created. Geometry is assembled in a private workspace before publication, and JSON is written last. Publication of multiple files is not an atomic filesystem transaction.

See [Images](Images) for texture options and [Georeferenced coordinates](Georeferenced-coordinates) for centering and axis conventions.

[Documentation home](Home)

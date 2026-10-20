# Inspect

```text
objtools inspect [OPTIONS] <file.gltf|file.obj|file.wrl|file.vrml>

    --tmp-dir DIR  Workspace for the import and coverage maps (default: the input's directory)
    --keep-tmp     Preserve the workspace for debugging
    --progress     Report progress on stderr
-h, --help         Show help
```

```text
Vertices:           2.25M
Faces:              4.37M
Diffuse texels:     268M in 1 texture
Texture occupancy:  0.018

Texture                                        Size  Occupancy
Arc_de_Triomphe_FULL_u1_v1_diffuse.png  16384x16384  0.018
```

Statistics are always those of a glTF. OBJ and VRML inputs are first imported into a private workspace, exactly as `objtools import` would convert them, and the temporary glTF is inspected and deleted, so `inspect model.obj` and `inspect model.gltf` after an import report the same figures. Import warnings still reach stderr. Texture images are referenced in place, without conversion, so any format the import accepts can be measured. Nothing is written beside the input except the workspace.

- **Vertices** are glTF vertices: one per distinct position/UV/normal combination within a primitive. This is what a renderer uploads. It exceeds the source position count only where glTF requires it: at UV and normal seams, and where a position is used by several materials, since each material is its own primitive. Each mesh counts once, and a POSITION accessor shared by several primitives counts once.
- **Faces** are triangles after triangulation; degenerate faces skipped by import are not counted. Triangle strips and fans count `n - 2`; point and line primitives count none.
- **Diffuse texels** are the width × height of every image used as a material's base-colour texture, each image once.
- **Texture occupancy** is the fraction of those texels a renderer reads when drawing the model, counting texels shared by several triangles once. Padding and unused atlas space are excluded. A texel counts when sampling some point of a UV triangle reads it from the full-resolution level, following the texture's glTF sampler as engines do. With linear filtering (the default, and what `import` writes) that is the 2×2 texels around the point: every texel whose center is less than one texel away on each axis, so charts extend half a texel beyond their edges. With nearest filtering (`magFilter` and `minFilter` both nearest) it is the texel containing the point. UVs go through the texture's `KHR_texture_transform` first, when it has one: offset, rotation, scale and `texCoord` override, as the extension's reference shader applies them. Wrap modes (repeat, mirrored repeat, clamp) apply to these footprints too, so with repeat a chart touching an edge also reads the opposite edge. The global figure is used texels over total texels; each image also reports its own size and occupancy. A triangle that repeats its texture more than 64 times vertically is left out with a warning.

  This follows how GPUs filter textures. OpenGL, OpenGL ES, WebGL and Vulkan define linear filtering at texel coordinate `u` as a blend of texels `⌊u − ½⌋` and `⌊u − ½⌋ + 1` on each axis, whose weights vanish only exactly at a texel center. So a texel is read whenever a sample falls less than one texel from its center. glTF leaves unset filters to the implementation, and common engines such as three.js and Babylon.js default to linear filtering, with mipmaps for minification. Counting only texels whose center a triangle covers would miss texels engines do read: along chart borders, and under triangles smaller than a texel. Lower mipmap levels are not counted: they are derived from the base level, padding included.

Large figures use SI multipliers (k, M, G, T) with three significant digits.

Coverage is one bit per texel in a sparse workspace file per image, memory-mapped like the import spools (32 MiB for a 16k × 16k texture). Buffers are mapped read-only, and image sizes come from file headers without decoding pixels. glTF support covers what objtools writes and the common core: external `.bin` buffers, indexed or non-indexed triangle primitives, float or normalized integer UVs, and `TEXCOORD_n` chosen by `texCoord`. Embedded `data:` URIs, `.glb` and sparse accessors are rejected explicitly.

[Documentation home](Home)

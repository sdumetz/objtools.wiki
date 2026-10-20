# Resource usage comparison

objtools trades a disk workspace and additional I/O for keeping geometry off the heap. That tradeoff matters most when a mesh's working data would consume too much RAM in an importer that retains it in memory. Existing PNG/JPEG textures can also be transferred without decoding all their pixels. Image conversion has a different memory cost; see [Images](Images).

The examples below illustrate those tradeoffs against obj2gltf and Blender for conversion, and glTF Transform and TexMetro for inspection. They are four synthetic workloads on one workstation, with one recorded run per configuration. **They are not a neutral benchmark or a general speed ranking.** The [methodology](Resource-comparison-methodology) explains the choices, commands, failed attempts and shortcuts; scripts and run records are in the wiki's Git repository.

## The samples

Each OBJ is a connected triangle grid in one object, with explicit normals. The two texture cases have the same total image pixel count. Solid-color PNGs keep the input files small while exercising large decoded dimensions.

| Sample | Source positions / triangles | Textures | OBJ size |
| --- | --- | --- | --- |
| Small, untextured | 10,000 / 19,602 | None | 0.57 MiB |
| Large, untextured | 10,000,000 / 19,987,002 | None | 787 MiB |
| One large texture | 99,856 / 198,450 | One 16k × 16k PNG | 11.7 MiB |
| Several large textures | 99,856 / 198,450 | Four 8k × 8k PNGs, four materials | 11.7 MiB |

These cover small geometry, large geometry and image-heavy inputs. They do not represent complex scans, UV seams, many-object scenes or expensive triangulation.

## Converting OBJ to glTF

Each completed run writes glTF JSON, an external geometry buffer and external images. Cells show **peak process RSS / elapsed time**, rounded deliberately. See the methodology for measurement limits and export settings.

| Sample | objtools | obj2gltf 3.2.0 | Blender 5.2.1 |
| --- | --- | --- | --- |
| Small, untextured | 12 MiB / ~0.1 s | 147 MiB / 1.0 s | 364 MiB / 2.9 s |
| Large, untextured | 500 MiB / 22 s | 1.7 GiB / 63 s | **Stopped at the 8 GiB RSS guard**, after 12 s; incomplete |
| One large texture | 12 MiB / 0.3 s | 195 MiB / 1.2 s | 1.5 GiB / 5.6 s |
| Several large textures | 12 MiB / 0.7 s | 189 MiB / 2.4 s | 1.5 GiB / 11 s |

On the small mesh, startup and fixed application costs are prominent. On the large mesh, objtools' sampled anonymous memory stayed around 1 MiB; most of its RSS was resident file-backed data. [obj2gltf's importer](https://github.com/CesiumGS/obj2gltf/blob/main/lib/loadObj.js) retains expandable attribute and index arrays, so its working memory grows with geometry. Blender's run crossed our chosen guard; we did not establish what it would need to finish or tune its exporter to reduce memory.

The texture cases show that compressed image-file size is a poor guide to memory use. A 16k image is 768 MiB as RGB8 or 1 GiB as RGBA8, before any extra copies or analysis buffers. objtools and obj2gltf kept their existing PNGs without a forced re-encode in these runs; Blender's path used substantially more memory. This does not predict the result when objtools must decode and convert an image.

## An input larger than the allowed memory

The **787 MiB large OBJ completed with a 512 MiB service memory limit and no swap**, producing all 19,987,002 triangles and a 458 MiB geometry buffer identical to the ordinary run. The successful configuration also set a **384 MiB soft memory threshold**, allowing pressure throttling before the hard ceiling. It took about 49 seconds, with a service memory peak of 386 MiB, including the monitor and charged file cache.

This result needs its qualification: plain 256 MiB and 512 MiB hard-cap attempts were OOM-killed during spooling. Low heap use alone did not make those configurations work. The host had 32 GiB physical RAM; only the conversion service was constrained. This demonstrates one input-larger-than-budget configuration on this SSD/filesystem, not a universal minimum RAM requirement. The [methodology records all three attempts](Resource-comparison-methodology#constrained-memory-check-failures-included).

Keep the workspace on a real disk, allow ample free space, and expect throughput to depend on storage and memory pressure. [Disk-backed conversion](Disk-backed-conversion) explains the pipeline and why mapped RSS can grow when RAM is available.

## Inspecting models

objtools and glTF Transform inspect the **same objtools-generated glTF**, so these times exclude OBJ import. TexMetro reads the original textured OBJ and runs its full analysis. Its rows use a source-linked local build with Qt's image allocation limit raised to accept the 16k image.

Again, cells show **peak process RSS / elapsed time**. A dash means the UV-free sample was not run through TexMetro.

| Sample | objtools inspect | glTF Transform 4.5.0 inspect | TexMetro full analysis |
| --- | --- | --- | --- |
| Small, untextured | 12 MiB / ~0.1 s | 130 MiB / 0.4 s | — |
| Large, untextured | 12 MiB / ~0.1 s | 1.0 GiB / 10 s | — |
| One large texture | 42 MiB / 0.7 s | 131 MiB / 0.6 s | 4.2 GiB / 19 s |
| Several large textures | 40 MiB / 0.8 s | 131 MiB / 1.0 s | 1.5 GiB / 19 s |

The commands answer different questions:

| Tool | Useful for | Work that affects this comparison |
| --- | --- | --- |
| objtools inspect | Vertex/triangle counts, diffuse texel totals and sampled texture occupancy | Untextured glTF counts can be read from metadata without scanning geometry. Textured occupancy traverses UVs and uses disk-backed coverage maps; image dimensions come from headers. |
| [glTF Transform inspect](https://gltf-transform.dev/cli) | A broader inventory of scenes, meshes, materials, textures, animations and resource-size estimates | Reads the glTF into its document model and performs its own analysis. It does not compute objtools' sampled texture occupancy. |
| [TexMetro](https://github.com/cnr-isti-vclab/texmetro) | Detailed mesh topology, atlas quality, distortion, seams and texture raster metrics | Retains a mesh and computes considerably more information, including raster metrics across mip levels and seam-color analysis. Its occupancy definition differs from objtools'. |

The fast untextured objtools row reflects how little that particular question requires. The TexMetro rows include additional analyses and a different input format. Neither comparison establishes the relative speed of equivalent algorithms. For `objtools inspect model.obj`, also account for the temporary import before inspection.

[Methodology, scripts and caveats](Resource-comparison-methodology) · [How it works](How-it-works)

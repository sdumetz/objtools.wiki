# Image formats and texture handling

## Supported formats

Supported conversion inputs include BMP, TGA, TIFF, WebP, GIF, PNM, HDR, DDS, ICO, QOI and EXR, in addition to JPG/PNG. Unsupported codecs, missing files and corrupt input images are errors. Animation is reduced to the decoded image/frame.

## Reference or copy source textures

`--images auto` keeps original image references when output and input are in the same folder and the image needs no conversion. It copies images otherwise. `--images keep` explicitly references original files using relative, escaped URIs, even across folders; `--images copy` explicitly copies images. Sources are never modified. Conversion always writes a new image in the output folder, even with `--images keep`.

## When to convert

`--convert-images auto` does not convert JPG/JPEG or PNG; all other source formats require conversion. `--convert-images true` converts every referenced image. `--convert-images false` forbids conversion: encountering a non-JPG/PNG image is an error and aborts the import. Both `--convert-images=false` and `--convert-images false` are accepted.

## glTF and GLB input

The same options apply to every image a glTF uses, not only base colour, and unused images are omitted. Embedded images are always written as files. WebP, AVIF and KTX2 images selected through their extension are valid glTF, so they are kept by default and accepted by `--convert-images false`. `--convert-images true` converts WebP, and is an error for AVIF and KTX2, which this build can't decode. Formats are read from the content rather than the file name or `mimeType`, and a `mimeType` that contradicts the content is corrected with a warning. See [glTF extensions](glTF-extensions#image-decoding).

## Output format, quality and transparency

Conversion defaults to `--image-format jpg --image-quality 95`. PNG conversion is lossless and keeps alpha; quality only applies to JPEG. JPEG composites transparent pixels onto white and reports this explicitly. Choosing a format does not itself force conversion of already-supported files: use `--convert-images true` for that.

## Examples

```sh
objtools import mesh.obj --images keep -o elsewhere/mesh.gltf
objtools import mesh.obj --convert-images true --image-format jpg --image-quality 95
objtools import mesh.obj --convert-images true --image-format png
```

## Image memory use

Conversion decodes one image at a time with the image library's allocation limits (default 512 MiB); its memory usage depends on image dimensions, separately from the bounded geometry pipeline. Unconverted JPG/PNG images use header checks and byte copies, without decoding all pixels.

[Conversion](Conversion) · [Documentation home](Home)

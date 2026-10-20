"""Deterministic grids; Python 3 + Pillow. Run from the measurement directory."""
from pathlib import Path
import json
from PIL import Image

cases = [("small", 100, 100, []), ("large", 2500, 4000, []),
         ("one-texture", 316, 316, [16384]),
         ("four-textures", 316, 316, [8192] * 4)]
manifest = []
for name, nx, ny, sizes in cases:
    folder = Path(name)
    folder.mkdir(exist_ok=True)
    path = folder / "mesh.obj"
    if not path.exists():
        with path.open("w") as f:
            if sizes:
                f.write("mtllib mesh.mtl\n")
            f.write("o grid\nvn 0 0 1\ns 1\n")
            for y in range(ny):
                f.writelines(f"v {x} {y} 0\n" for x in range(nx))
            if sizes:
                for y in range(ny):
                    f.writelines(f"vt {x/(nx-1):.8f} {y/(ny-1):.8f}\n" for x in range(nx))
            previous = None
            for y in range(ny-1):
                material = min(y * len(sizes) // (ny-1), len(sizes)-1)
                if sizes and material != previous:
                    f.write(f"usemtl mat{material}\n")
                    previous = material
                def corner(i):
                    return f"{i}/{i}/1" if sizes else f"{i}//1"
                for x in range(nx-1):
                    a = y*nx+x+1
                    b, c, d = a+1, a+nx, a+nx+1
                    f.write(f"f {corner(a)} {corner(b)} {corner(c)}\nf {corner(b)} {corner(d)} {corner(c)}\n")
        if sizes:
            with (folder / "mesh.mtl").open("w") as f:
                for i, size in enumerate(sizes):
                    f.write(f"newmtl mat{i}\nKd 1 1 1\nKs 0 0 0\nNs 1\nd 1\nmap_Kd texture{i}.png\n")
                    image = Image.new("RGB", (size, size), (70+i*30, 110, 150))
                    image.save(folder / f"texture{i}.png")
                    image.close()
    manifest.append(dict(name=name, nx=nx, ny=ny, vertices=nx*ny,
                         triangles=2*(nx-1)*(ny-1), texture_sizes=sizes,
                         obj_bytes=path.stat().st_size))
    print(manifest[-1], flush=True)
Path("samples.json").write_text(json.dumps(manifest, indent=2)+"\n")

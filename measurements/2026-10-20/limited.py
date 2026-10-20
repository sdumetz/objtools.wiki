from run import ROOT, OBJTOOLS, measure
import sys

budget = sys.argv[1] if len(sys.argv) > 1 else "256m"
destination = ROOT / f"large/limited-{budget}"
destination.mkdir(exist_ok=True)
result = measure(f"large-convert-objtools-{budget}", [OBJTOOLS, "import",
                 str(ROOT/"large/mesh.obj"), "--progress", "-o", str(destination/"mesh.gltf")])
raise SystemExit(result["exit_code"])

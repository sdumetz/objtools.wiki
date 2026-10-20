"""Sequential Linux observations, not a benchmark. Run from this directory."""
import json
import os
from pathlib import Path
import signal
import subprocess
import time

ROOT = Path.cwd()
NODE = os.environ.get("NODE", "node")
OBJ2GLTF = os.environ.get("OBJ2GLTF_CLI", str(ROOT/"node_modules/obj2gltf/bin/obj2gltf.js"))
TRANSFORM = os.environ.get("GLTF_TRANSFORM_CLI", str(ROOT/"node_modules/@gltf-transform/cli/bin/cli.js"))
OBJTOOLS = os.environ["OBJTOOLS"]
TEXMETRO = os.environ.get("TEXMETRO", "texmetro")

def measure(name, command, env=None):
    report = ROOT / f"{name}.json"
    if report.exists():
        return json.loads(report.read_text())
    print("Starting", name, flush=True)
    start = time.monotonic()
    peak_anon = peak_sample_rss = 0
    stopped = None
    environment = os.environ.copy()
    environment.update(env or {})
    with (ROOT / f"{name}.log").open("w") as log:
        process = subprocess.Popen(command, stdout=log, stderr=log, env=environment,
                                   start_new_session=True)
        while True:
            pid, status, usage = os.wait4(process.pid, os.WNOHANG)
            if pid:
                process.returncode = os.waitstatus_to_exitcode(status)
                break
            try:
                values = {}
                for line in Path(f"/proc/{process.pid}/status").read_text().splitlines():
                    key, _, rest = line.partition(":")
                    if key in ("VmRSS", "RssAnon"):
                        values[key] = int(rest.split()[0])
                peak_anon = max(peak_anon, values.get("RssAnon", 0))
                peak_sample_rss = max(peak_sample_rss, values.get("VmRSS", 0))
                # Stop only our process group, to keep the workstation responsive.
                if not stopped and values.get("VmRSS", 0) > 8*1024*1024:
                    stopped = "Stopped by harness after sampled RSS exceeded 8 GiB"
                if not stopped and time.monotonic()-start > 600:
                    stopped = "Stopped by harness at 600 seconds"
                if stopped:
                    os.killpg(process.pid, signal.SIGKILL)
            except (FileNotFoundError, ProcessLookupError):
                pass
            time.sleep(.1)
    result = dict(name=name, command=command, environment=env or {},
                  exit_code=process.returncode, stopped=stopped,
                  elapsed_seconds=round(time.monotonic()-start, 3),
                  peak_rss_kib=usage.ru_maxrss, sampled_peak_anon_kib=peak_anon,
                  sampled_peak_rss_kib=peak_sample_rss)
    report.write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps(result), flush=True)
    return result

if __name__ == "__main__":
    for case in json.loads(Path("samples.json").read_text()):
        name = case["name"]
        folder = ROOT / name
        source = str(folder / "mesh.obj")
        for tool in ("objtools", "obj2gltf", "blender"):
            out = folder / tool
            out.mkdir(exist_ok=True)
            destination = str(out / "mesh.gltf")
            commands = {
                "objtools": [OBJTOOLS, "import", source, "-o", destination],
                "obj2gltf": [NODE, OBJ2GLTF, "-i", source, "-o", destination, "--separate"],
                "blender": ["blender", "--background", "-noaudio", "--factory-startup", "--python-exit-code", "1",
                            "--python", str(ROOT/"blender_convert.py"), "--", source, destination],
            }
            measure(f"{name}-convert-{tool}", commands[tool],
                    {"BLENDER_USER_CONFIG": str(ROOT/"blender-config")} if tool == "blender" else None)
        gltf = str(folder / "objtools/mesh.gltf")
        measure(f"{name}-inspect-objtools", [OBJTOOLS, "inspect", gltf])
        measure(f"{name}-inspect-transform", [NODE, TRANSFORM, "inspect", gltf])
        if case["texture_sizes"]:
            measure(f"{name}-inspect-texmetro", [TEXMETRO, source, "--json", str(folder/"texmetro.json")],
                    {"QT_QPA_PLATFORM": "offscreen", "QT_IMAGEIO_MAXALLOC": "2048"})

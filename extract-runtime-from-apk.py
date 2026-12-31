#!/usr/bin/env python3
"""Reuse the official DSH Go 2.3.3 APK's runtime assets for a local test build.

Run from the dsh-Go repository root:
  python3 extract-runtime-from-apk.py /path/to/dsh-go-2.3.3-arm64.apk
Then:
  python3 -I tooling/check_runtime_bundle.py arm64
"""
import json
import shutil
import sys
import zipfile
from pathlib import Path

apk_path = Path(sys.argv[1] if len(sys.argv) > 1 else "dsh-go-2.3.3-arm64.apk")
repo = Path.cwd()
out = repo / "runtime" / "out" / "arm64-v8a"
required = ("libproot.so", "libproot-loader.so", "libtalloc.so", "libandroid-shmem.so")

with zipfile.ZipFile(apk_path) as z:
    manifest = json.loads(z.read("assets/runtime/manifest.json"))
    if manifest.get("abi") != "arm64-v8a":
        sys.exit(f"not an arm64-v8a runtime: {manifest.get('abi')!r}")
    if set(manifest.get("jniLibs", {})) != set(required):
        sys.exit(f"unexpected runtime jniLibs: {sorted(manifest.get('jniLibs', {}))}")

    if out.exists():
        shutil.rmtree(out)
    (out / "assets" / "runtime").mkdir(parents=True)
    (out / "jniLibs" / "arm64-v8a").mkdir(parents=True)

    for name in z.namelist():
        if name.startswith("assets/runtime/") and not name.endswith("/"):
            target = out / "assets" / "runtime" / name[len("assets/runtime/"):]
            target.parent.mkdir(parents=True, exist_ok=True)
            with z.open(name) as src, target.open("wb") as dst:
                shutil.copyfileobj(src, dst)

    for name in required:
        target = out / "jniLibs" / "arm64-v8a" / name
        with z.open("lib/arm64-v8a/" + name) as src, target.open("wb") as dst:
            shutil.copyfileobj(src, dst)

print(f"runtime extracted to {out}")

"""Fail closed on mismatched interpreter, executable or installed payload."""
import os
import platform
import struct
import subprocess
import sys
from pathlib import Path

arch = os.environ["ARCH"]
expected = {"x64": "amd64", "arm64": "arm64", "x86_64": "x86_64"}[arch]
print(platform.platform(), platform.machine(), sys.version)
if platform.machine().lower() != expected or struct.calcsize("P") != 8:
    raise SystemExit("Native interpreter required")
if len(sys.argv) > 1:
    path = Path(sys.argv[1]).resolve(strict=True)
    if sys.platform == "win32":
        with path.open("rb") as binary:
            binary.seek(60)
            binary.seek(int.from_bytes(binary.read(4), "little"))
            if binary.read(6) != b"PE\0\0" + struct.pack("<H", {"x64":0x8664,"arm64":0xaa64}[arch]):
                raise SystemExit("PE machine mismatch")
    elif subprocess.check_output(["lipo", "-archs", path], text=True).strip() != arch:
        raise SystemExit("Mach-O mismatch")
    subprocess.run([path, "--smoke-test"], check=True, timeout=90)

"""List paths and project markers without running tools or opening devices."""

import argparse
import fnmatch
import json
import os
from pathlib import Path
import shutil
import sys


TOOLS = (
    "git", "python", "python3", "cmake", "ninja", "make", "pio",
    "arm-none-eabi-gcc", "arm-none-eabi-gdb", "riscv-none-elf-gcc",
    "riscv32-esp-elf-gcc", "xtensa-esp32-elf-gcc", "avr-gcc", "avr-gdb",
    "idf.py", "esptool", "esptool.py", "west", "arduino-cli", "avrdude",
    "openocd", "pyocd", "probe-rs", "STM32_Programmer_CLI", "JLink",
    "JLinkExe", "JLinkGDBServerCL", "JLinkGDBServerCLExe", "UV4", "cl2000",
    "tiarmclang", "msp430-elf-gcc", "sdcc", "vivado", "quartus_sh",
    "aarch64-linux-gnu-gcc", "arm-linux-gnueabihf-gcc", "adb",
)
MARKERS = (
    "platformio.ini", "sdkconfig*", "idf_component.yml", "partitions*.csv",
    "*.ioc", "*.uvproj*", "*.ewp", ".cproject", "*.ccxml", "*.projectspec",
    "west.yml", "prj.conf", "*.overlay", "*.ino", "sketch.yaml",
    "cmakelists.txt", "cmakepresets.json", "makefile", "*.ld", "*.icf",
    "*.sct", "*.dts", "*.dtsi", "*defconfig", "*.xpr", "*.qpf", "*.xdc",
    "*.qsf", "*.kicad_pro", "*.kicad_sch", "*.kicad_pcb",
)
SKIP = {".git", ".pio", ".venv", "venv", "node_modules", "build", "dist",
        "out", "__pycache__", ".cache", ".svn", ".hg", ".vscode"}


def project_markers(root):
    found = []
    errors = []
    truncated = False
    for count, (base, dirs, files) in enumerate(
        os.walk(root, onerror=lambda err: errors.append(str(err)))
    ):
        if count >= 500:
            truncated = True
            break
        here = Path(base)
        depth = len(here.relative_to(root).parts)
        # Skip symbolic links and Windows junctions, including on Python 3.9.
        kept = []
        for name in sorted(dirs):
            child = here / name
            if name.lower() in SKIP or name.lower().startswith("cmake-build-"):
                continue
            try:
                if child.is_symlink() or getattr(child.lstat(), "st_file_attributes", 0) & 0x400:
                    continue
            except OSError as err:
                errors.append(str(err))
                continue
            if depth < 4:
                kept.append(name)
            else:
                truncated = True
        dirs[:] = kept
        for name in sorted(files):
            if any(fnmatch.fnmatchcase(name.lower(), pat) for pat in MARKERS):
                if len(found) >= 100:
                    return found, True, errors
                found.append((here / name).relative_to(root).as_posix())
    return found, truncated, errors


def extra_paths():
    home = Path.home()
    pio = Path(os.environ.get("PLATFORMIO_CORE_DIR") or home / ".platformio")
    for item in ("penv/Scripts/pio.exe", "penv/bin/pio", "packages/tool-esptoolpy/esptool.py"):
        yield pio / item
    for key, suffix in (("IDF_PATH", "tools/idf.py"), ("ZEPHYR_BASE", "west.yml")):
        if os.environ.get(key):
            yield Path(os.environ[key]) / suffix
    for pattern in ("packages/toolchain-*/bin/*-gcc", "packages/toolchain-*/bin/*-gcc.exe"):
        yield from pio.glob(pattern)
    if os.name == "nt":
        bases = {Path(os.environ[key]) for key in ("ProgramFiles", "ProgramFiles(x86)",
                                                  "ProgramW6432") if os.environ.get(key)}
        # Include the secondary software drive used by this workstation.
        bases.update((Path("D:/Program Files"), Path("D:/Program Files (x86)")))
        for base in bases:
            for name in ("JLink.exe", "JLinkGDBServerCL.exe", "JLinkRTTLogger.exe"):
                yield from base.glob("SEGGER/JLink*/" + name)
            yield base / "STMicroelectronics/STM32Cube/STM32CubeProgrammer/bin/STM32_Programmer_CLI.exe"
            yield base / "Arduino/hardware/tools/avr/bin/avr-gcc.exe"
        for ti in (Path("C:/ti"), Path("D:/ti")):
            for name in ("armcl.exe", "tiarmclang.exe", "cl2000.exe", "cl6x.exe", "cl430.exe"):
                yield from ti.glob("ccs*/ccs/tools/compiler/*/bin/" + name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, help="Optional project root, depth limited to 4")
    args = parser.parse_args()
    report = {
        "scope": "Paths only. No version, project compatibility or device checks.",
        "interpreter": sys.executable,
        "path_tools": {cmd: path for cmd in TOOLS if (path := shutil.which(cmd))},
        "other_paths": sorted({str(p) for p in extra_paths() if p.is_file()}),
    }
    if args.project is not None:
        root = args.project.resolve()
        if not root.is_dir() or root.parent == root:
            parser.error("--project must be an existing project directory, not a volume root")
        files, limited, errors = project_markers(root)
        report["project"] = {"root": str(root), "markers": files,
                             "truncated": limited, "errors": errors}
    print(json.dumps(report, ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()

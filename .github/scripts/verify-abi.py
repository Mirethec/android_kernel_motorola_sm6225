#!/usr/bin/env python3
"""Check known Motorola module ABI CRCs; report missing complete Himax manifests."""
import pathlib
import sys

root = pathlib.Path(sys.argv[1])
symbols = {}
for line in (root / "Module.symvers").read_text().splitlines():
    fields = line.split()
    if len(fields) >= 2:
        symbols[fields[1]] = int(fields[0], 16)

expected = {
    "module_layout": 0x7b99c8ef,
    "kmalloc_caches": 0x32aff550,
    "release_firmware": 0x0f795d0f,
    "request_firmware": 0x85cdd841,
    "kmem_cache_alloc_trace": 0x1e306377,
}
failures = [
    f"{name}: expected {crc:#010x}, actual {symbols.get(name, 0):#010x}"
    for name, crc in expected.items() if symbols.get(name) != crc
]
config = (root / "kernel.config").read_text().splitlines()
if "CONFIG_KSU=y" not in config:
    failures.append("CONFIG_KSU=y is missing")
if "CONFIG_KSU_SYSCALL_TABLE_HOOK=y" not in config:
    failures.append("CONFIG_KSU_SYSCALL_TABLE_HOOK=y is missing")

all_manifests_present = True
for name, count in (
    ("himax-original-crc.txt", 111),
    ("himax-hx83102d-original-crc.txt", 14),
):
    path = pathlib.Path(".github/abi") / name
    if not path.is_file():
        all_manifests_present = False
        print(f"INCOMPLETE: original manifest unavailable: {path}")
        continue
    rows = [line.split() for line in path.read_text().splitlines() if line.strip()]
    if len(rows) != count or len({p[1] for p in rows if len(p) > 1}) != count:
        failures.append(f"{name}: invalid/incomplete manifest")
        continue
    for parts in rows:
        try:
            expected_crc, symbol = int(parts[0], 16), parts[1]
        except (ValueError, IndexError):
            failures.append(f"{name}: malformed entry {parts!r}")
            continue
        if symbols.get(symbol) != expected_crc:
            failures.append(f"{name}: {symbol} CRC differs")

if failures:
    print("FAILED known ABI checks:\n" + "\n".join(failures), file=sys.stderr)
    sys.exit(1)
print("PASS: known module CRCs and KernelSU syscall-hook configuration")
if all_manifests_present:
    print("PASS: 125 original Himax symbol CRC requirements")
else:
    print("PROVISIONAL ONLY: full Himax module ABI and runtime touchscreen remain unverified")

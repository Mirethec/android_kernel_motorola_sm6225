import pathlib, sys
root = pathlib.Path(sys.argv[1])
symbols = {}
for line in (root / "Module.symvers").read_text().splitlines():
    p = line.split()
    if len(p) >= 2:
        symbols[p[1]] = int(p[0], 16)
assert symbols.get("module_layout") == 0x7b99c8ef, "module_layout mismatch"
assert "CONFIG_KSU=y" in (root / "kernel.config").read_text().splitlines(), "KSU disabled"
for name, count in [("himax-original-crc.txt",111),("himax-hx83102d-original-crc.txt",14)]:
    path = pathlib.Path(".github/abi") / name
    if not path.exists():
        sys.exit("Missing original manifest: " + name)
    rows = [line.split() for line in path.read_text().splitlines() if line.strip()]
    assert len(rows) == count and len({p[1] for p in rows}) == count, "Unexpected manifest size"
    bad = [p[1] for p in rows if symbols.get(p[1]) != int(p[0],16)]
    if bad:
        sys.exit(name + ": mismatches: " + ", ".join(bad))
print("All 125 original symbol requirements match; runtime testing remains necessary.")

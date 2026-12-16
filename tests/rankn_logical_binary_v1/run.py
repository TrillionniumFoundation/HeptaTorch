"""Complete 1269-case actual/native logical gate; inherited numerical and ownership predicates remain exact."""
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "rankn_mixed_compare_v1/run.py"
ORIGINAL_SHA256 = '4dd2722388caf49839dc4f26c8825dd51897c5977baa23534cbd8e39ef33d8f3'
DERIVED_SHA256 = '62ad4e430631b37d0829bec281b8efcff58662d068a822c1914d32372df8a0eb'
EDITS = (('mixed_compare', 'logical_binary', 8), ('mixed-compare', 'logical-binary', 7), ('MIXED_COMPARE', 'LOGICAL_BINARY', 1), ('1125', '1269', 3), ('6750', '3807', 2), ('6720', '3792', 1), ('report["error_calls"] == fixed["error_calls"] == 30', 'report["error_calls"] == fixed["error_calls"] == 15', 1), ('sum(row.get("output_first_calls", 0) for row in records) == 18', 'sum(row.get("output_first_calls", 0) for row in records) == 9', 1), ('output_first_comparison_calls=18', 'output_first_comparison_calls=9', 1), ('700 * (1 << 20)', '750 * (1 << 20)', 1), ('600 * (1 << 20)', '300 * (1 << 20)', 2), ('def resource_snapshot(*, initial=False):\n    disk = os.statvfs("/tmp")\n    free = disk.f_bavail * disk.f_frsize\n    mem = int(next(line.split()[1] for line in Path("/proc/meminfo").read_text().splitlines()\n                   if line.startswith("MemAvailable:"))) * 1024\n    seen, allocated = set(), 0\n    for root in Path("/tmp").glob("HeptaTorch-logical-binary*"):\n        paths = [root] if root.is_file() else root.rglob("*")\n        for path in paths:\n            if not path.is_file():\n                continue\n            st = path.stat(); identity = (st.st_dev, st.st_ino)\n            if identity not in seen:\n                allocated += st.st_blocks * 512; seen.add(identity)\n    if free < (1400000000 if initial else 750 * (1 << 20)) or mem < (2000000000 if initial else 0) or allocated > 300 * (1 << 20):\n        raise RuntimeError(("declared execution budget", dict(tmp_free_bytes=free, mem_available_bytes=mem,\n                            all_logical_binary_allocated_bytes=allocated, maximum_allocated_bytes=300 * (1 << 20))))\n    return dict(tmp_free_bytes=free, mem_available_bytes=mem, all_logical_binary_allocated_bytes=allocated)', 'def resource_snapshot(output, *, initial=False):\n    output = Path(output).absolute()\n    filesystem = output\n    while not filesystem.exists():\n        filesystem = filesystem.parent\n    disk = os.statvfs(filesystem)\n    free = disk.f_bavail * disk.f_frsize\n    temporary = os.statvfs("/tmp")\n    tmp_free = temporary.f_bavail * temporary.f_frsize\n    mem = int(next(line.split()[1] for line in Path("/proc/meminfo").read_text().splitlines()\n                   if line.startswith("MemAvailable:"))) * 1024\n    seen, allocated = set(), 0\n    paths = [output] if output.is_file() else output.rglob("*") if output.is_dir() else ()\n    for path in paths:\n        if not path.is_file():\n            continue\n        st = path.stat(); identity = (st.st_dev, st.st_ino)\n        if identity not in seen:\n            allocated += st.st_blocks * 512; seen.add(identity)\n    observed = dict(output_path=str(output), output_filesystem_path=str(filesystem),\n                    output_filesystem_device=filesystem.stat().st_dev,\n                    output_free_bytes=free, tmp_free_bytes=tmp_free,\n                    mem_available_bytes=mem, native_output_allocated_bytes=allocated,\n                    maximum_native_output_bytes=300 * (1 << 20))\n    if free < (1400000000 if initial else 750 * (1 << 20)) or mem < (2000000000 if initial else 0) or tmp_free < 700 * (1 << 20) or allocated > 300 * (1 << 20):\n        raise RuntimeError(("declared actual-output execution budget", observed))\n    return observed', 1), ('resource_snapshot(initial=True)', 'resource_snapshot(args.output, initial=True)', 1), ('resource_snapshot()', 'resource_snapshot(args.output)', 2))
raw = ORIGINAL.read_bytes()
if hashlib.sha256(raw).hexdigest() != ORIGINAL_SHA256:
    raise ValueError("entire frozen comparison producer identity")
source = raw.decode()
for before, after, count in EDITS:
    if source.count(before) != count or after in source:
        raise ValueError("exact logical-binary specialization site")
    source = source.replace(before, after)
inverse = source
for before, after, count in reversed(EDITS):
    if inverse.count(after) != count:
        raise ValueError("exact logical-binary inverse occurrence")
    inverse = inverse.replace(after, before)
if inverse.encode() != raw or hashlib.sha256(source.encode()).hexdigest() != DERIVED_SHA256:
    raise ValueError("entire original producer restores byte for byte")
scope = dict(__name__="logical_binary_complete_run", __file__=str(Path(__file__).resolve()))
exec(compile(source, str(HERE / "derived-run.py"), "exec"), scope)
DERIVATION = dict(original_sha256=ORIGINAL_SHA256, derived_sha256=DERIVED_SHA256,
                  complete_original_inverse=True, inherited=scope.get("DERIVATION"),
                  edits=[dict(before=a, after=b, occurrences=n) for a, b, n in EDITS])
read_reference = scope['read_reference']
main = scope['main']
resource_snapshot = scope['resource_snapshot']
main.__globals__["DERIVATION"] = DERIVATION


if __name__ == "__main__":
    main()

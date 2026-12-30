"""Complete original gate with exact byte inverse for the fixed unary population."""
import hashlib
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / 'tests/rankn_minmax_v1/run.py'
ORIGINAL_SHA256 = '7eae8a65302e97f4c0108a6174e66909824676df783bc14229bcb813bd0aa77b'
DERIVED_SHA256 = '294196199771f1cd0390366f9021e9d1cf038ca946e3b8d02515af2dfa0c0a40'
EDITS = (('minmax_', 'logical_not_', 9), ('rankn-minmax', 'rankn-logical-not', 3), ('native-minmax', 'native-logical-not', 1), ('NATIVE_ACTUAL_TORCH_MINMAX', 'NATIVE_ACTUAL_TORCH_LOGICAL_NOT', 1), ('report["calls"] == fixed["calls"] == 2058 and len(samples) == 1029', 'report["calls"] == fixed["calls"] == 731 and len(samples) == 731', 1), ('report["success_calls"] == fixed["success_calls"] == 2048', 'report["success_calls"] == fixed["success_calls"] == 731', 1), ('report["error_calls"] == fixed["error_calls"] == 10', 'report["error_calls"] == fixed["error_calls"] == 0', 1), ('control = module(HERE / "controls.py", "logical_not_full_controls")', 'control = module(HERE / "controls.py", "logical_not_full_controls")\ngradient = module(HERE / "gradient.py", "logical_not_full_gradient")\nvalidation = module(HERE.parent / "rankn_mixed_compare_v1/run.py", "logical_not_original_graph_admission")', 1), ('        s.need(all(not identity["requires_grad"] and identity["grad_fn"] is None for identity in row["source_identities"]),\n               "explicit fixed noAD input domain")', '        validation.validate_source_domain(s, sample, row)', 1), ('entry["snapshot"]["dtype"] == row["common_dtype"]', 'entry["snapshot"]["dtype"] == "torch.bool"', 1), ('    s.pin_helpers()\n', '    s.pin_helpers()\n    initial_resources = resource_snapshot(args.output, initial=True)\n', 1), ('"cases.py", "reference.py", "collect_reference.py", "binding.py", "native.py", "controls.py", "run.py", "inputs-lock.json")}', '"cases.py", "reference.py", "collect_reference.py", "binding.py", "native.py", "controls.py", "run.py", "inputs-lock.json", "gradient.py", "observer.py", "producer-derivations.json")}', 1), ('    names |= {str(path.relative_to(ROOT)) for path in binder.source_paths()}\n', '    names |= {str(path.relative_to(ROOT)) for path in binder.source_paths()}\n    names |= {str(path.relative_to(ROOT)) for path in gradient.observer.source_paths()}\n', 1), ('dict(build=bound, sources=sources,\n', 'dict(build=bound, sources=sources, initial_resources=initial_resources, derivations=dict(run=DERIVATION, native=native.DERIVATION, gradient=gradient.DERIVATION),\n', 1), ('            row = native.execute(active, sample, refs[sample["id"]], index)', '            executor = gradient.execute if "gradient" in sample else native.execute\n            row = executor(active, sample, refs[sample["id"]], index)', 1), ('                print(json.dumps(dict(stage="native-logical-not", completed=len(records))), flush=True)', '                print(json.dumps(dict(stage="native-logical-not", completed=len(records), resources=resource_snapshot(args.output))), flush=True)', 1), ('sample["id"] == "promotion-d0-d4-scalar00"', 'sample["id"] == "d0-scalar0-word0"', 1), ('        report = dict(schema="heptatorch.rankn-logical-not.native.v1",', '        s.need(sum(bool(row.get("gradient_input")) for row in records) == 93 and sum(row.get("inline_gradient_leaves", 0) for row in records) == 36 and sum(row.get("output_first_calls", 0) for row in records) == 3, "complete original graph and output-first populations")\n        report = dict(schema="heptatorch.rankn-logical-not.native.v1",', 1), ('            **controls, stale_input_rollbacks=', '            gradient_input_cases=93, inline_gradient_leaves=36, output_first_unary_calls=3, final_resources=resource_snapshot(args.output),\n            **controls, stale_input_rollbacks=', 1), ('tests/rankn_logical_not_v1/', 'tests/rankn_logical_not_v2/', 2))
raw = ORIGINAL.read_bytes()
if hashlib.sha256(raw).hexdigest() != ORIGINAL_SHA256:
    raise ValueError("whole original gate identity")
source = raw.decode()
for before, after, count in EDITS:
    if source.count(before) != count or after in source:
        raise ValueError("exact whole gate specialization")
    source = source.replace(before, after)
inverse = source
for before, after, count in reversed(EDITS):
    if inverse.count(after) != count:
        raise ValueError("exact whole gate inverse")
    inverse = inverse.replace(after, before)
if inverse.encode() != raw or hashlib.sha256(source.encode()).hexdigest() != DERIVED_SHA256:
    raise ValueError("all original gate bytes restore")
DERIVATION = dict(original_sha256=ORIGINAL_SHA256, derived_sha256=DERIVED_SHA256, complete_original_inverse=True,
    edits=[dict(before=a, after=b, occurrences=n) for a,b,n in EDITS])

import os

def resource_snapshot(output, *, initial=False):
    output = Path(output).absolute()
    filesystem = output
    while not filesystem.exists():
        filesystem = filesystem.parent
    disk, temporary = os.statvfs(filesystem), os.statvfs("/tmp")
    available = int(next(line.split()[1] for line in Path("/proc/meminfo").read_text().splitlines()
                         if line.startswith("MemAvailable:"))) * 1024
    seen, allocated = set(), 0
    for path in output.rglob("*") if output.is_dir() else ():
        if path.is_file():
            info = path.stat(); identity = (info.st_dev, info.st_ino)
            if identity not in seen:
                allocated += info.st_blocks * 512; seen.add(identity)
    observed = dict(output_free_bytes=disk.f_bavail*disk.f_frsize, tmp_free_bytes=temporary.f_bavail*temporary.f_frsize,
                    mem_available_bytes=available, output_allocated_bytes=allocated)
    if min(observed["output_free_bytes"], observed["tmp_free_bytes"]) < (1100000000 if initial else 700*(1<<20)) or available < (2000000000 if initial else 512*(1<<20)) or allocated > 200*(1<<20):
        raise RuntimeError(("fixed whole-population resource budget", observed))
    return observed

scope = dict(__name__="logical_not_full_gate_run_py", __file__=str(Path(__file__).resolve()), DERIVATION=DERIVATION, resource_snapshot=resource_snapshot)
exec(compile(source, str(HERE / 'derived-run.py'), "exec"), scope)
read_reference = scope['read_reference']
main = scope['main']

if __name__ == "__main__":
    main()

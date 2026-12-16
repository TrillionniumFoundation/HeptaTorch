#!/usr/bin/env python3
"""Full 1125-case actual Torch/native comparison, ownership and rollback gate."""
import hashlib
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "rankn_minmax_v1/run.py"
ORIGINAL_SHA256 = "7eae8a65302e97f4c0108a6174e66909824676df783bc14229bcb813bd0aa77b"


def validate_source_domain(s, sample, row):
    if "gradient" not in sample:
        s.need(all(not identity["requires_grad"] and identity["grad_fn"] is None for identity in row["source_identities"]),
               "explicit fixed noAD input domain")
        s.need("gradient_input" not in row, "ordinary source population remains distinct")
        return
    config = sample["gradient"]
    s.need(row["gradient_input"] is row["input_gradients_unchanged"] is True
           and set(row["gradient_states"]) == {"leaf", "view", "source"}, "complete actual graph input observation")
    for index, identity in enumerate(row["source_identities"]):
        differentiable = index == config["position"] or bool(sample.get("same_input"))
        expected = "CloneBackward0" if "clone" in config["mode"] else "AsStridedBackward0" if "view" in config["mode"] else None
        s.need(identity["requires_grad"] is differentiable and identity["grad_fn"] == (expected if differentiable else None)
               and identity["is_leaf"] is (not differentiable or expected is None), "literal configured input graph identity")
    states = row["gradient_states"]
    s.need(states["leaf"]["identity"]["requires_grad"] and states["leaf"]["identity"]["is_leaf"]
           and states["leaf"]["identity"]["grad_fn"] is None, "actual existing differentiable factory leaf")
    s.need((states["view"] is not None) is ("view" in config["mode"]), "complete actual retained view population")
    if states["view"] is not None:
        s.need(states["view"]["identity"]["grad_fn"] == "AsStridedBackward0"
               and states["view"]["identity"]["requires_grad"], "actual retained differentiable view")
    position = config["position"]
    s.need(states["source"]["snapshot"] == row["sources"][position]
           and states["source"]["identity"] == row["source_identities"][position], "source binds complete final actual graph node")


def resource_snapshot(*, initial=False):
    disk = os.statvfs("/tmp")
    free = disk.f_bavail * disk.f_frsize
    mem = int(next(line.split()[1] for line in Path("/proc/meminfo").read_text().splitlines()
                   if line.startswith("MemAvailable:"))) * 1024
    seen, allocated = set(), 0
    for root in Path("/tmp").glob("HeptaTorch-mixed-compare*"):
        paths = [root] if root.is_file() else root.rglob("*")
        for path in paths:
            if not path.is_file():
                continue
            st = path.stat(); identity = (st.st_dev, st.st_ino)
            if identity not in seen:
                allocated += st.st_blocks * 512; seen.add(identity)
    if free < (1400000000 if initial else 700 * (1 << 20)) or mem < (2000000000 if initial else 0) or allocated > 600 * (1 << 20):
        raise RuntimeError(("declared execution budget", dict(tmp_free_bytes=free, mem_available_bytes=mem,
                            all_mixed_compare_allocated_bytes=allocated, maximum_allocated_bytes=600 * (1 << 20))))
    return dict(tmp_free_bytes=free, mem_available_bytes=mem, all_mixed_compare_allocated_bytes=allocated)


raw = ORIGINAL.read_bytes()
if hashlib.sha256(raw).hexdigest() != ORIGINAL_SHA256:
    raise ValueError("complete original fixed-population minmax gate identity")
EDITS = (
    ("minmax_", "mixed_compare_"),
    ("rankn-minmax", "rankn-mixed-compare"),
    ("native-minmax", "native-mixed-compare"),
    ("NATIVE_ACTUAL_TORCH_MINMAX", "NATIVE_ACTUAL_TORCH_MIXED_COMPARE"),
    ("2058", "6750"), ("1029", "1125"), ("2048", "6720"),
    ('report["error_calls"] == fixed["error_calls"] == 10', 'report["error_calls"] == fixed["error_calls"] == 30'),
    ('''        s.need(all(not identity["requires_grad"] and identity["grad_fn"] is None for identity in row["source_identities"]),
               "explicit fixed noAD input domain")''', '''        validate_source_domain(s, sample, row)'''),
    ('entry["snapshot"]["dtype"] == row["common_dtype"]', 'entry["snapshot"]["dtype"] == "torch.bool"'),
    ('control = module(HERE / "controls.py", "mixed_compare_full_controls")',
     'control = module(HERE / "controls.py", "mixed_compare_full_controls")\ngradient = module(HERE / "gradient.py", "mixed_compare_full_gradient")\nreference_module = module(HERE / "reference.py", "mixed_compare_complete_reference_derivation")'),
    ('    s.pin_helpers()\n', '    s.pin_helpers()\n    initial_resources = resource_snapshot(initial=True)\n'),
    ('"cases.py", "reference.py", "collect_reference.py", "binding.py", "native.py", "controls.py", "run.py", "inputs-lock.json")}',
     '"cases.py", "reference.py", "collect_reference.py", "binding.py", "native.py", "controls.py", "run.py", "inputs-lock.json", "gradient.py", "observer.py")}'),
    ('    names |= {str(path.relative_to(ROOT)) for path in binder.source_paths()}\n',
     '    names |= {str(path.relative_to(ROOT)) for path in binder.source_paths()}\n    names |= {str(path.relative_to(ROOT)) for path in gradient.observer.source_paths()}\n    names.add("tests/rankn_minmax_v1/run.py")\n'),
    ('dict(build=bound, sources=sources,\n',
     'dict(build=bound, sources=sources, initial_resources=initial_resources,\n        derivations=dict(run=DERIVATION, native=native.DERIVATION, reference=reference_module.DERIVATION,\n                         gradient=gradient.DERIVATION, observer=gradient.observer.DERIVATION),\n'),
    ('            row = native.execute(active, sample, refs[sample["id"]], index)',
     '            executor = gradient.execute if "gradient" in sample else native.execute\n            row = executor(active, sample, refs[sample["id"]], index)'),
    ('                print(json.dumps(dict(stage="native-mixed-compare", completed=len(records))), flush=True)',
     '                print(json.dumps(dict(stage="native-mixed-compare", completed=len(records), resources=resource_snapshot())), flush=True)'),
    ('        report = dict(schema="heptatorch.rankn-mixed-compare.native.v1",',
     '        s.need(sum(bool(row.get("gradient_input")) for row in records) == 93\n               and sum(row.get("inline_gradient_leaves", 0) for row in records) == 36\n               and sum(row.get("output_first_calls", 0) for row in records) == 18, "complete gradient and output-first populations")\n        report = dict(schema="heptatorch.rankn-mixed-compare.native.v1",'),
    ('            **controls, stale_input_rollbacks=',
     '            gradient_input_cases=93, inline_gradient_leaves=36, output_first_comparison_calls=18,\n            gradient_views_and_clones_unchanged=True, final_resources=resource_snapshot(),\n            **controls, stale_input_rollbacks='),
)
source = raw.decode()
for before, after in EDITS:
    if before not in source:
        raise ValueError("missing complete gate specialization: " + before[:100])
    source = source.replace(before, after)
inverse = source
for before, after in reversed(EDITS):
    if after not in inverse:
        raise ValueError("missing complete gate inverse: " + after[:100])
    inverse = inverse.replace(after, before)
if inverse.encode() != raw:
    raise ValueError("all original population, reference, numeric and process predicates restore")
DERIVATION = dict(original_sha256=ORIGINAL_SHA256, derived_sha256=hashlib.sha256(source.encode()).hexdigest(),
                  complete_original_inverse=True, population=1125, actual_reference_calls=6750)
scope = dict(__name__="mixed_compare_complete_gate", __file__=str(Path(__file__).resolve()),
             validate_source_domain=validate_source_domain, resource_snapshot=resource_snapshot, DERIVATION=DERIVATION)
exec(compile(source, str(HERE / "derived-run.py"), "exec"), scope)
read_reference, main = scope["read_reference"], scope["main"]

if __name__ == "__main__":
    main()

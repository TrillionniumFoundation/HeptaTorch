"""Challenge the complete lookup proof without relying only on outer source pins."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("module", "actual", "canonical", "guard", "partition", "output"):
        ap.add_argument("--" + name, type=Path, required=True)
    a = ap.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    namespace = {"__name__": "resource_lookup_controls_module", "__file__": str(a.module)}
    raw = a.module.read_bytes()
    exec(compile(raw, str(a.module), "exec", dont_inherit=True, optimize=0), namespace)
    load = namespace["load_module"]
    part = load(a.partition, "resource_lookup_control_partition", namespace["PARTITION_SHA"])
    guard = part.load_guard(a.guard)
    actual = namespace["functions"](a.actual.read_bytes())
    canonical = namespace["functions"](a.canonical.read_bytes())
    originals = {str(p): hashlib.sha256(p.read_bytes()).hexdigest()
                 for p in (a.module, a.actual, a.canonical, a.guard, a.partition)}
    positive = namespace["prove"](actual, canonical, guard, part)
    assert positive["completed_leaves"] == 7
    assert positive["original_owner_implies_offset_bound"] is False
    mutations = [
        ("saved-limit-lower-than-complete-domain", "semantic", "so_saved_live",
         'v50:u64 = const() {"value":1073741824}', 'v50:u64 = const() {"value":1073741823}'),
        ("saved-nonempty-rejects-small-offset", "semantic", "so_saved_live",
         'bool.and(saved_span_nonempty,offset_above_limit)', 'bool.or(saved_span_nonempty,offset_above_limit)'),
        ("saved-continuation-span-substituted", "semantic", "so_saved_live",
         'b8(v39,v41,v42,v46,v49)', 'b8(v39,v41,v42,v46,v46)'),
        ("saved-guard-direction", "semantic", "so_saved_live",
         'branch v51 b7(v39) b8(v39,v41,v42,v46,v49)',
         'branch v51 b8(v39,v41,v42,v46,v49) b7(v39)'),
        ("tensor-encoded-path-reaches-legal-endpoint", "semantic", "so_tensor_live",
         'owner_high:u64 = const() {"value":9223372036854775808}',
         'owner_high:u64 = const() {"value":1073741824}'),
        ("tensor-large-offset-includes-legal-endpoint", "semantic", "so_tensor_live",
         'compare.gt(ob_offset,v50)', 'compare.ge(ob_offset,v50)'),
        ("tensor-continuation-storage-substituted", "semantic", "so_tensor_live",
         'b8(ob_s,ob_row,ob_storage,ob_offset,ob_span)',
         'b8(ob_s,ob_storage,ob_row,ob_offset,ob_span)'),
        ("tensor-extra-descriptor-read", "semantic", "so_tensor_live",
         'od_field:u64 = const() {"value":232}', 'od_field:u64 = const() {"value":240}'),
        ("saved-mutating-reader", "semantic", "so_saved_live",
         'v46:u64 = call(v39,v45) {"function":"so_uget"}',
         'v46:u64 = call(v39,v45) {"function":"so_uput"}'),
        ("tensor-whole-original-return-changed", "inverse", "so_tensor_live",
         'block b23(v201:mutbuf,v203:u64)\n  ret(v203)',
         'block b23(v201:mutbuf,v203:u64)\n  changed:u64 = const() {"value":0}\n  ret(changed)'),
        ("saved-whole-old-continuation-changed", "inverse", "so_saved_live",
         'v68:bool = compare.gt(v62,v67)', 'v68:bool = compare.ge(v62,v67)'),
        ("whole-current-source-pin", "pins", "so_saved_live",
         'offset_above_limit:bool = compare.gt(v46,v50)',
         'offset_above_limit:bool = compare.ge(v46,v50)'),
    ]
    results = []
    for label, mode, name, before, after in mutations:
        body = actual[name]
        assert body.count(before.encode()) == 1, label
        changed = dict(actual)
        changed[name] = body.replace(before.encode(), after.encode(), 1)
        assert changed[name].replace(after.encode(), before.encode(), 1) == body
        try:
            if mode == "semantic":
                namespace["prove_branch_domains"](changed, canonical, guard, part)
            elif mode == "inverse":
                namespace["inverses"](changed, canonical)
            else:
                namespace["prove"](changed, canonical, guard, part)
        except ValueError as exc:
            rejection = str(exc)
        else:
            raise AssertionError("broken semantic control accepted: " + label)
        results.append(dict(name=label, mode=mode, function=name, rejected=True, rejection=rejection,
                            mutated_body_sha256=hashlib.sha256(changed[name]).hexdigest(),
                            production_inputs_modified=False))
    assert originals == {str(p): hashlib.sha256(p.read_bytes()).hexdigest()
                         for p in (a.module, a.actual, a.canonical, a.guard, a.partition)}
    report = dict(status="PASS_COMPLETE_RESOURCE_LOOKUP_NEGATIVE_CONTROLS",
                  positive_controls=1, positive_complete_leaves=7,
                  negative_controls=len(results),
                  direct_semantic_controls=sum(r["mode"]=="semantic" for r in results),
                  controls=results, all_complete_inputs_unchanged=True,
                  input_sha256=originals, native_execution_performed=False)
    assert not a.output.exists()
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: report[k] for k in ("status","negative_controls","direct_semantic_controls","positive_complete_leaves")}, sort_keys=True))

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Fault injection into source-only lemmas; no HIA or native execution."""
import argparse
import importlib.util
import json
import pathlib
import time


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("actual", "support", "owners", "observer", "output"):
        p.add_argument("--" + key, required=True)
    a = p.parse_args()
    here = pathlib.Path(__file__).resolve().parent
    spec = importlib.util.spec_from_file_location("rngproof", here / "check.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    raw = {k: pathlib.Path(getattr(a, k)).read_bytes() for k in ("actual", "support", "owners", "observer")}
    before = {k: m.identity(v) for k, v in raw.items()}
    for k, b in raw.items():
        m.need((len(b), m.digest(b)) == m.PINS[k], "negative control basis pin", name=k)
    def changed(source, name, old, new):
        fs, _, _ = m.parse(source)
        body = fs[name].raw
        m.need(body.count(old) == 1 and new not in body, "unique negative control anchor", function=name)
        altered = body.replace(old, new)
        candidate = source.replace(body, altered)
        m.need(candidate.replace(altered, body) == source, "negative control whole inverse")
        return candidate
    cases = []
    def reject(name, expected, run, mutant):
        start = time.monotonic()
        try:
            run()
        except AssertionError as error:
            text = str(error)
            m.need(expected in text, "unexpected negative-control failure", control=name, actual=text, expected=expected)
            cases.append({"control": name, "expected_rejection": expected, "actual_rejection": text,
                          "mutant": m.identity(mutant), "seconds": time.monotonic() - start})
        else:
            raise AssertionError("negative control admitted: " + name)
    bad = changed(raw["support"], "rng_next", b'"function":"rng_refresh"', b'"function":"sourceproof_missing_rng_refresh"')
    reject("unknown_support_import", "unresolved import", lambda: m.linked_analysis(raw["actual"], bad), bad)
    bad = changed(raw["actual"], "rng_create_object", b'call(v40,v41) {"function":"rng_seed"}', b'call(v39,v41) {"function":"rng_seed"}')
    reject("seed_receives_state_instead_of_scratch", "support writable argument is not exclusively scratch", lambda: m.linked_analysis(bad, raw["support"]), bad)
    bad = changed(raw["actual"], "rng_load_scratch", b'buffer.copy_range(v1,v6,v7,v8,v9)', b'buffer.copy_range(v0,v6,v7,v8,v9)')
    reject("load_writes_state_instead_of_scratch", "direct writer role changed", lambda: m.linked_analysis(bad, raw["support"]), bad)
    bad = changed(raw["actual"], "rng_create_object", b'compare.eq(v15,v16)', b'compare.ne(v15,v16)')
    reject("zero_allocation_pointer_can_reach_save", "zero pointer may reach RNG bridge/forwarding call", lambda: m.tagged_pointer_paths(bad), bad)
    bad = changed(raw["owners"], "tensor_step", b'work3:mutbuf = borrow.mut(scratch3)', b'work3:mutbuf = borrow.mut(st3)')
    reject("scratch_borrow_aliases_existing_state", "scratch loan does not originate only in fresh tensor_step owner", lambda: m.owner_separation(bad, raw["actual"], raw["observer"]), bad)
    fs, _, _ = m.parse(raw["actual"])
    entry = fs["entry"]
    block = ("block " + entry.entry + "(" + ",".join(n + ":" + t for n, t in entry.parameters) + ")\n").encode()
    injected = block + b'  sourceproof_control:u64 = call(v0,v2,v0) {"function":"cg_initialize"}\n'
    bad = changed(raw["actual"], "entry", block, injected)
    reject("generator_copy_reachable_from_tensor_entry", "generator helper reachable from tensor entry", lambda: m.linked_analysis(bad, raw["support"]), bad)
    after = {k: m.identity(pathlib.Path(getattr(a, k)).read_bytes()) for k in raw}
    m.need(before == after, "source inputs changed")
    result = {"schema": "heptatorch.rng-generator.source-controls.v1", "status": "PASS_SIX_SOURCE_NEGATIVE_CONTROLS",
              "native_executed": False, "torch_executed": False, "source_inputs_unchanged": True,
              "checker": m.identity((here / "check.py").read_bytes()), "producer": m.identity(pathlib.Path(__file__).read_bytes()),
              "inputs": before, "cases": cases,
              "scope": "Each in-memory mutation is inverse-checked; underlying source analyzers are invoked deliberately below whole-source pin admission to test rejection mechanics."}
    out = pathlib.Path(a.output)
    out.mkdir(parents=True, exist_ok=False)
    (out / "report.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": result["status"], "cases": len(cases), "native_executed": False}, sort_keys=True))


if __name__ == "__main__":
    main()

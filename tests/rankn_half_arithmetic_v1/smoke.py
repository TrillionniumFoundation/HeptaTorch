#!/usr/bin/env python3
"""Exercise four native half operations on literal exact values before the full oracle."""
import argparse
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "build-report", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    assert __debug__
    native = module(HERE / "native.py", "half_literal_smoke_controller")
    s = native.s
    s.pin_helpers()
    binder = module(HERE / "check_build.py", "half_literal_smoke_cold_build")
    bound = binder.bind_build(a.build_report, a.binary)
    wire = s.load("tests/differentiable_view_native_review/protocol.py", "half_literal_smoke_wire")
    observer = s.load("tests/rankn_views/observer.py", "half_literal_smoke_owner")
    store = s.load("tests/rankn_views/owner_cas.py", "half_literal_smoke_cas")
    a.output.mkdir(parents=True, exist_ok=False)
    cas = store.Writer(a.output / "owner-cas")
    sessions, cases = [], []
    for dtype in (5, 6):
        # [one, two, three, four, minus-one, half] exact IEEE encodings.
        words = {5: (0x3c00, 0x4000, 0x4200, 0x4400, 0xbc00, 0x3800),
                 6: (0x3f80, 0x4000, 0x4040, 0x4080, 0xbf80, 0x3f00)}[dtype]
        one, two, three, four, minus_one, half = words
        for rank in (0, 1, 4, 5, 8, 32, 64):
            shape = [1] * max(0, rank - 1) + ([2] if rank else [])
            count = 2 if rank else 1
            left_words = [one, two][:count]
            pack = lambda items: b"".join(word.to_bytes(2, "little") for word in items).hex()
            left = dict(dtype=dtype, width=2, shape=shape,
                strides=native.fixtures.base.contiguous(shape), offset=0,
                storage_elements=count, physical_hex=pack(left_words))
            right = dict(dtype=dtype, width=2, shape=[], strides=[], offset=0,
                storage_elements=1, physical_hex=pack([two]))
            result_words = {1: [three, four], 2: [minus_one, 0], 3: [two, four], 4: [half, one]}
            reference = dict(inputs=[native.fixtures.base.snapshot(x) for x in (left, right)], outputs={})
            for action, values in result_words.items():
                physical = pack(values[:count])
                reference["outputs"][str(action)] = dict(dtype=native.fixtures.base.DTYPES[dtype][1],
                    shape=shape, strides=native.fixtures.base.contiguous(shape), offset=0,
                    numel=count, width=2, storage_bytes=2 * count, physical_hex=physical,
                    logical_hex=physical, version=0, is_view=False)
            sample = dict(id=f"literal-{dtype}-rank-{rank}", dtype=dtype, left=left, right=right, same_handle=False)
            run = s.Run(a.binary, a.output / sample["id"], cas, wire, observer)
            try:
                run.call([], label="initialize")
                cases.append(native.execute(run, sample, reference, len(cases)))
                sessions.append(dict(run.finish(), name=run.path.name))
            except BaseException:
                run.failure()
                raise
    s.need(binder.bind_build(a.build_report, a.binary) == bound, "complete unchanged native build")
    report = dict(status="PASS_EXACT_FINITE_NATIVE_HALF_ARITHMETIC_SMOKE",
        cases=len(cases), calls=4 * len(cases), build=bound, sessions=sessions, owner_cas=cas.report(),
        case_results=cases, oracle="literal exact finite IEEE words only",
        complete_fixed_population=False, actual_torch_comparison=False, native_executed=True,
        torch_executed=False, runtime_qualified=False, full_pytorch_rewrite_complete=False)
    s.save(a.output / "report.json", report)
    print(json.dumps({key: report[key] for key in ("status", "cases", "calls", "complete_fixed_population")}), flush=True)


if __name__ == "__main__":
    main()

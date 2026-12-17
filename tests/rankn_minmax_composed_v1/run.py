#!/usr/bin/env python3
"""Run the whole original minmax gate on the independently admitted2537 image."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/rankn_minmax_v1/run.py"
ORIGINAL_SHA = "7eae8a65302e97f4c0108a6174e66909824676df783bc14229bcb813bd0aa77b"
UTILITY = ROOT / "tests/triangle_integrated_original35_v1/admission.py"
UTILITY_SHA = "cd89a6cc3625baddc53eea95365870910641fedfec2a8430feb84cc7bdbd573a"
BINDING = HERE / "binding.py"

spec = importlib.util.spec_from_file_location("minmax2537_gate_inverse_utilities", UTILITY)
utility = importlib.util.module_from_spec(spec)
spec.loader.exec_module(utility)
utility.read(UTILITY, UTILITY_SHA)
raw = utility.read(ORIGINAL, ORIGINAL_SHA)
body, proof = utility.edited(raw, [
    (b'binder = module(HERE / "binding.py", "minmax_full_binding")',
     b'binder = module(COMPOSED_BINDING_PATH, "minmax_complete2537_binding")', 1,
     "bind the exact cumulative2537 image with the complete original minmax source inverse"),
    (b'    names |= {str(path.relative_to(ROOT)) for path in binder.source_paths()}',
     b'    names |= {str(path.relative_to(ROOT)) for path in binder.source_paths()}\n'
     b'    names |= {str(path.relative_to(ROOT)) for path in COMPOSED_GATE_INPUTS}', 1,
     "capture every new wrapper along with all original and cumulative producers"),
    (b'        reference_observations_sha256=ref_report["observations_sha256"]))',
     b'        reference_observations_sha256=ref_report["observations_sha256"],\n'
     b'        whole_original_gate_inverse=WHOLE_GATE_INVERSE))', 1,
     "retain the complete gate inverse before the first native session"),
    (b'        s.save(args.output / "report.json", report)',
     b'        report.update(selected_profile="extensions2537",\n'
     b'                      whole_original_gate_inverse=WHOLE_GATE_INVERSE)\n'
     b'        s.save(args.output / "report.json", report)', 1,
     "record the exact selected successor without changing original result predicates"),
], allowed_functions={"main"})
proof.update(schema="heptatorch.minmax2537.complete-gate-inverse.v1",
             entire_original_reference_reader_unchanged=True,
             original_actual_reference_invocation_and_producer_paths_unchanged=True,
             original_numeric_controls_and_oom_expectations_unchanged=True,
             inherited_runtime_qualification_transferred=False)
scope = dict(__name__="minmax2537_complete_original_gate", __file__=str(ORIGINAL),
             COMPOSED_BINDING_PATH=BINDING,
             COMPOSED_GATE_INPUTS=(Path(__file__).resolve(), BINDING, UTILITY),
             WHOLE_GATE_INVERSE=proof)
exec(compile(body, str(Path(__file__).resolve()) + ":whole-original-inverse",
             "exec", dont_inherit=True, optimize=0), scope)
main, read_reference = scope["main"], scope["read_reference"]
DERIVATION = proof

if __name__ == "__main__":
    main()

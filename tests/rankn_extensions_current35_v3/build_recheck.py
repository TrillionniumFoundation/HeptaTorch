#!/usr/bin/env python3
"""Keep the full preceding build recheck for the exact nine-stage 2506 image."""
import importlib.util
from pathlib import Path

_here = Path(__file__).resolve().parent
_root = _here.parents[1]
_old = _root / "tests/rankn_extensions_current35_v2/build_recheck.py"
_old_sha = "8266dad729356c46932178706173a777c9346b389e06366f204ad4ff996166a6"
_utility = _root / "tests/triangle_integrated_original35_v1/admission.py"
_spec = importlib.util.spec_from_file_location("extensions2506_build_inverse_utilities", _utility)
_u = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_u)
_u.read(_utility, "cd89a6cc3625baddc53eea95365870910641fedfec2a8430feb84cc7bdbd573a")
_raw = _u.read(_old, _old_sha)
_reader = _root / "tests/rankn_extensions_autograd_v3/admission.py"
_edits = [
    (b"rankn_extensions_current35_v2", b"rankn_extensions_current35_v3", 1,
     "explicit current profile import"),
    (b"rankn_extensions_autograd_v2", b"rankn_extensions_autograd_v3", 1,
     "complete actual nine-stage admission"),
    (b"40415f0549655415e63644cc5b1cc4b9ac03c07c2a646b80f9e2885c5cda0e12",
     b"bf87548c47fb73661a9a51d11a4c5f340ed7ec9b49d5de10ec0544745b48e03e", 1, "pin the complete exact2506 admission source"),
    (b"2455", b"2506", _raw.count(b"2455"), "actual final image identity and labels"),
    (b"all six 2506 source stages, original 2414 ancestry and 44 cold units",
     b"all nine 2506 source stages, original 2414 ancestry and 45 cold units", 1,
     "actual complete source and native unit description"),
    (b'len(proof["added_functions"]) == 41', b'len(proof["added_functions"]) == 92', 1,
     "exact complete92 added native functions"),
    (b'len(proof["changed_original_functions"]) == 9', b'len(proof["changed_original_functions"]) == 16', 1,
     "exact complete16 changed original2414 functions"),
    (b'len(proof["source_inverse_stages"]) == 6', b'len(proof["source_inverse_stages"]) == 9', 1,
     "all nine complete source inverses"),
    (b'six-stage', b'nine-stage', _raw.count(b'six-stage'), "complete actual source stage diagnostic"),
    (b'    for path in (Path(__file__).resolve(), HERE / "image.py", HERE / "derive.py", image.BASE):',
     b'    for path in (Path(__file__).resolve(), HERE / "image.py", HERE / "derive.py", image.BASE,\n'
     b'                 _old, _utility):', 1, "bind both complete old and current recheck producers"),
    (b'                all_inputs_unchanged=True, native_executed=False, Torch_executed=False,',
     b'                whole_build_rechecker_inverse=WHOLE_BUILD_INVERSE,\n'
     b'                all_inputs_unchanged=True, native_executed=False, Torch_executed=False,', 1,
     "retain the entire preceding build reader inverse in each independent readback"),
]
_body, WHOLE_BUILD_INVERSE = _u.edited(_raw, _edits, allowed_functions={"recheck"})
WHOLE_BUILD_INVERSE.update(original_file=_u.identity(_raw),
                          original_native_process_artifact_and_custody_predicates_unchanged=True,
                          candidate_build_paired=False, inherited_result_transferred=False)
exec(compile(_body, str(Path(__file__).resolve()) + ":whole2506",
             "exec", dont_inherit=True, optimize=0), globals())

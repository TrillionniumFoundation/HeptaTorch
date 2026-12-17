"""Preserve the complete legacy image reader while binding exact2537."""
import importlib.util
from pathlib import Path

_here = Path(__file__).resolve().parent
_root = _here.parents[1]
_original = _root / "tests/rankn_extensions_legacy_v1/image.py"
_original_sha = "32584075ca38680e785f192ebbb534bf969a5f5a848bb97ee4119c31e20ea38f"
_utility = _root / "tests/triangle_integrated_original35_v1/admission.py"
_spec = importlib.util.spec_from_file_location("legacy2537_complete_image_inverse_utilities", _utility)
_u = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_u)
_u.read(_utility, "cd89a6cc3625baddc53eea95365870910641fedfec2a8430feb84cc7bdbd573a")
_raw = _u.read(_original, _original_sha)
_edits = [
    (b"e7add973f53e3cf93e7b51efba174c60a0bed41a6d2a50c48e24c9df27e39a14",
     b"a0e88058fc6add7ac038038602f1f4602372fe08f3efab0f330eaa66b6c9712a", 1,
     "the complete actual2537 HIA source"),
    (b"cbb95a8f4bf109bcaf8c361e8f4c206730ef0847500a2df29bc4f7e78f1a44d1",
     b"1c521aca5d469d6589d88cfcfd8f53051f372f3a45ddd562fcdff6d5f7909d42", 1,
     "the complete actual2537 linked native executable"),
    (b"2506", b"2537", _raw.count(b"2506"), "actual candidate labels and function count"),
    (b"1706", b"1737", _raw.count(b"1706"), "all1737 additions in the complete2537-to800 inverse"),
    (b'CHECKER = ROOT / "tests/rankn_extensions_current35_v3/build_recheck.py"',
     b'CHECKER = HERE / "build_recheck.py"', 1,
     "the separate complete eleven-stage source and native reader"),
    (b"3eb6aa614a69629c0e27a497907bc263dd01f8149a880cf26c7727a31327eb23",
     b"8673f6f37c89cbe6d549738a0d11e250425c8c4a35e2511427f3e77df744759b", 1,
     "pin the whole new rechecker before any build reading"),
    (b"extensions2537-complete-legacy-v1", b"extensions2537-complete-legacy-v2", 1,
     "a separate explicit legacy image admission"),
    (b"heptatorch.extensions2537.legacy-admission-config.v1",
     b"heptatorch.extensions2537.legacy-admission-config.v2", 1,
     "the separate v2 configuration schema"),
    (b"preceding_complete_profile_inverse=preceding,",
     b"whole_image_wrapper_inverse=WHOLE_IMAGE_INVERSE,\n"
     b"                 preceding_complete_profile_inverse=preceding,", 1,
     "retain the entire preceding image wrapper inverse with the original Profile inverse"),
    (b"paths = {BASE_PATH, PREVIOUS, CHECKER}",
     b"paths = {BASE_PATH, PREVIOUS, CHECKER, LEGACY_IMAGE_ORIGINAL, LEGACY_IMAGE_UTILITY}", 1,
     "bind both complete original and current image producers"),
    (b'ROOT / "tests/triangle_write_views_original_historical_v2" / name\n'
     b'                 for name in ("entry.py", "run.py", "read.py")',
     b'ROOT / "tests/triangle_write_views_original_f32_v1" / name\n'
     b'                 for name in ("entry.py", "run.py")', 1,
     "bind the whole original F32 native-and-replay coordinator"),
    (b"heptatorch.rankn-extensions.build.v4", b"heptatorch.rankn-extensions.build.v6", 1,
     "the actual cumulative2537 outer build schema"),
    (b'len(original["added_functions"]) == 92', b'len(original["added_functions"]) == 123', 1,
     "all123 additions relative to the actual2414 ancestor"),
    (b'len(original["source_inverse_stages"]) == 9',
     b'len(original["source_inverse_stages"]) == 11', 1,
     "all eleven complete source inverse stages"),
    (b"nine-stage", b"eleven-stage", _raw.count(b"nine-stage"), "complete source-stage diagnostic"),
    (b"all_nine_source_inverses_and_original_native_predicates_rechecked",
     b"all_eleven_source_inverses_and_original_native_predicates_rechecked", 1,
     "the actual scope of the eleven-stage build check"),
]
_body, WHOLE_IMAGE_INVERSE = _u.edited(
    _raw, _edits, allowed_functions={"derive", "producer_paths", "checked", "validate", "admit_build", "install"})
WHOLE_IMAGE_INVERSE.update(schema="heptatorch.extensions2537.whole-legacy-image-inverse.v2",
                          original_file=str(_original),
                          original_case_numeric_owner_rollback_and_failure_predicates_unchanged=True,
                          complete_previous_file_recovered=True,
                          previous_runtime_qualification_transferred=False)
LEGACY_IMAGE_ORIGINAL, LEGACY_IMAGE_UTILITY = _original, _utility
exec(compile(_body, str(Path(__file__).resolve()) + ":whole2537",
             "exec", dont_inherit=True, optimize=0), globals())

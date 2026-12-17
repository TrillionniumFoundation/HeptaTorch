"""Bind the full cumulative2537 build and recover the exact original minmax image."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/rankn_minmax_v1/binding.py"
ORIGINAL_SHA = "d4c7f5d2d9c12e6c2c96b0c847be78ca43a18f85bd46a69bf79766613af91730"
UTILITY = ROOT / "tests/triangle_integrated_original35_v1/admission.py"
UTILITY_SHA = "cd89a6cc3625baddc53eea95365870910641fedfec2a8430feb84cc7bdbd573a"
FULL_PATH = ROOT / "tests/rankn_extensions_autograd_v4/admission.py"
FULL_SHA = "3aeacb5ad2cefa71e5d84e04d4acec466949dcaf4656186dfd62ab5f863b4080"
FINAL_SOURCE = "a0e88058fc6add7ac038038602f1f4602372fe08f3efab0f330eaa66b6c9712a"
FINAL_NATIVE = "1c521aca5d469d6589d88cfcfd8f53051f372f3a45ddd562fcdff6d5f7909d42"
MINMAX_SOURCE = "8cc11c0cf49f3f3d11d36eeffad0ae3e901c8a7d0002d60a074038f7d86bfbb1"

spec = importlib.util.spec_from_file_location("minmax2537_inverse_utilities", UTILITY)
utility = importlib.util.module_from_spec(spec)
spec.loader.exec_module(utility)
utility.read(UTILITY, UTILITY_SHA)
utility.read(FULL_PATH, FULL_SHA)
spec = importlib.util.spec_from_file_location("minmax2537_complete_cumulative_admission", FULL_PATH)
full = importlib.util.module_from_spec(spec)
spec.loader.exec_module(full)
raw = utility.read(ORIGINAL, ORIGINAL_SHA)
body, proof = utility.edited(raw, [
    (MINMAX_SOURCE.encode(), FINAL_SOURCE.encode(), 1, "exact selected cumulative2537 source"),
    (b'    return [ROOT / name for name in INHERITED] + [\n',
     b'    return [*BINDING_INPUTS, *FULL_ADMISSION.source_paths()] + [ROOT / name for name in INHERITED] + [\n', 1,
     "the complete cumulative and original binding producer census"),
    (b'    original = module(ROOT / INHERITED[0], "minmax_original_complete_native_build_reader")',
     b'    INVERSE_UTILITY.need(source_sha256 == SOURCE_SHA256, "exact selected cumulative2537 source")\n'
     b'    outer = Path(report_path).resolve(strict=True).parent.parent / "build.json"\n'
     b'    complete = FULL_ADMISSION.bind(binary, outer, SOURCE_SHA256, FINAL_NATIVE_SHA256)\n'
     b'    original = module(ROOT / INHERITED[0], "minmax_original_complete_native_build_reader")', 1,
     "all eleven original compositions, full paired2414 ancestry and all45 native units"),
    (b'    actual = original.read(Path(report_path).resolve().parent / "runtime.hepta")',
     b'    final_actual = original.read(Path(report_path).resolve().parent / "runtime.hepta")\n'
     b'    comparison = module(ROOT / "tools/current_runtime/rankn_mixed_compare_v1/compose.py",\n'
     b'                        "minmax2537_complete_comparison_inverse")\n'
     b'    actual = comparison.inverse(final_actual, MINMAX_SOURCE_SHA256)', 1,
     "recover every original2527 source byte from the actual linked2537 source"),
    (b'admission["source_sha256"] == source_sha256', b'admission["source_sha256"] == MINMAX_SOURCE_SHA256', 1,
     "check the recovered source against the exact original minmax identity"),
    (b'    result.update(parent_source_sha256=PARENT_SHA256, source_admission=admission)',
     b'    result.update(parent_source_sha256=PARENT_SHA256, source_admission=admission,\n'
     b'                  complete_cumulative_build=complete, selected_profile="extensions2537",\n'
     b'                  projected_minmax_source_sha256=MINMAX_SOURCE_SHA256,\n'
     b'                  whole_original_binding_inverse=WHOLE_BINDING_INVERSE)', 1,
     "retain all original binding outputs together with the complete successor proof"),
], allowed_functions={"source_paths", "bind"})
proof.update(schema="heptatorch.minmax2537.complete-binding-inverse.v1",
             original_native_process_and_artifact_predicates_unchanged=True,
             original_minmax_source_inverse_predicates_unchanged=True,
             entire_final2537_to_original2527_inverse_required=True,
             inherited_runtime_qualification_transferred=False)
scope = dict(__name__="minmax2537_complete_original_binding", __file__=str(Path(__file__).resolve()),
             FULL_ADMISSION=full, INVERSE_UTILITY=utility,
             FINAL_NATIVE_SHA256=FINAL_NATIVE, MINMAX_SOURCE_SHA256=MINMAX_SOURCE,
             BINDING_INPUTS=(Path(__file__).resolve(), ORIGINAL, UTILITY, FULL_PATH),
             WHOLE_BINDING_INVERSE=proof)
exec(compile(body, str(Path(__file__).resolve()) + ":whole-original-inverse",
             "exec", dont_inherit=True, optimize=0), scope)
SOURCE_SHA256, PARENT_SHA256 = scope["SOURCE_SHA256"], scope["PARENT_SHA256"]
source_paths, bind = scope["source_paths"], scope["bind"]
DERIVATION = proof

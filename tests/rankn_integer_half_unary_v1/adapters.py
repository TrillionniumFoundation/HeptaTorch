"""Original integer populations under complete standalone1660 cold-build admission."""
import hashlib
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PROFILE = "half_unary1660"
SOURCE = "6734abfe57f487bcb6df5cdfdfea1df794d1a9c647fe0d4c20745c40c4d30904"
IMAGE = "a8c0a92dd6e472e925248fbfb247ede389af9886fc74dccd586bb27cc2403a3b"
PINS_SHA = "a186040bcdce57369b21f8e575f790913e516547a24a467888741cce083c70aa"
REFERENCES_SHA = "849b6523cd924efb37190e5fdaa3a5df883eb170678487668e75dde0a5585c8e"
CHECKER = "tests/rankn_half_unary_v1/check_build.py"
CHECKER_SHA = "62f7660a791c3fcf6d97cbc44e7c97ee5f862a4a0a9f00c87a6b2a7eb775b65a"
EXT = ROOT / "tests/rankn_integer_extended_v1/adapters.py"
_ext_raw = EXT.read_bytes()
if hashlib.sha256(_ext_raw).hexdigest() != "7a4ba402a114962e7477bb0e7084a42e7bcb2ff68000b01280278dcaa4118265":
    raise AssertionError("whole frozen original-controller adapter")
_spec = importlib.util.spec_from_file_location("frozen_integer_extended_controller_factory", EXT)
ext = importlib.util.module_from_spec(_spec)
exec(compile(_ext_raw, str(EXT), "exec"), ext.__dict__)
need, sha, read, load = ext.need, ext.sha, ext.read, ext.load
KERNELS = ROOT / "tests/rankn_integer_complete_v1/adapters.py"
kernels = load(KERNELS, read(KERNELS, "a382a22042c9bc65bfaaf52d695b8c36f3cbec77ef2619e61096853e6f6e8955"),
               "frozen_unary_bitwise_controller_factory")
NATIVE_MODES = ext.NATIVE_MODES
SPECS = dict(ext.SPECS)
SPECS["all_reduce"] = dict(folder="rankn_i64_reduce", cases=1263, calls=5052, frames=4186,
    modes={"native": ("qualify.py", "PASS_RANKN_I64_REDUCE_NATIVE_TORCH_AND_LIFECYCLE"),
           "replay": ("replay.py", "PASS_INDEPENDENT_RANKN_I64_REDUCE_EVIDENCE_REPLAY")})
SPECS["unary"] = dict(folder="rankn_i64_unary", cases=1295, calls=5180, frames=4006,
    modes={"native": ("run.py", "PASS_RANKN_I64_UNARY_NATIVE"),
           "replay": ("replay.py", "PASS_INDEPENDENT_RANKN_I64_UNARY_REPLAY")})
SPECS["bitwise"] = dict(folder="rankn_i64_bitwise", cases=2559, calls=7677, frames=8109,
    modes={"native": ("qualify.py", "PASS_RANKN_I64_BITWISE_NATIVE_TORCH_AND_LIFECYCLE"),
           "replay": ("replay.py", "PASS_INDEPENDENT_RANKN_I64_BITWISE_EVIDENCE_REPLAY")})


def pin_records():
    value = json.loads(read(HERE / "pins.json", PINS_SHA))
    need(value["original_byte_identical_git_blobs"] == 91 and value["old_registry_dependency_used"] is False,
         "all original sources plus explicit standalone build/custody dependencies")
    return value["sources"]


def capture():
    result = {}
    for name, row in pin_records().items():
        need(len(read(ROOT / name, row["sha256"])) == row["bytes"], "complete fixed source")
        result[name] = row["sha256"]
    for path in HERE.iterdir():
        if path.is_file() and path.suffix in (".py", ".json"):
            result[str(path.relative_to(ROOT))] = sha(read(path))
    return result


def binding(profile):
    need(profile == PROFILE, "explicit standalone1660 profile")
    checker = load(ROOT / CHECKER, read(ROOT / CHECKER, CHECKER_SHA), "complete_half_unary1660_cold_reader")
    def bind_build(report, binary):
        value = checker.bind_build(report, binary)
        need(value["functions"] == 1660 and value["objects"] == 31
             and value["source_sha256"] == SOURCE and value["native_sha256"] == IMAGE,
             "all actual1660 functions,31 objects and fixed native bytes")
        read(ROOT / CHECKER, CHECKER_SHA)
        return value
    return SimpleNamespace(bind_build=bind_build)


def fixed_reference(component, directory):
    manifest = json.loads(read(HERE / "references.json", REFERENCES_SHA))
    need(manifest["parent_native_acceptance_inherited"] is False, "reference reuse grants no native acceptance")
    expected = manifest["collections"][component]
    directory = Path(directory).resolve(strict=True)
    need(str(directory) == expected["directory"], "entire exact original reference collection")
    custodian = ext if expected["custodian"] == "integer_extended_v1" else kernels
    result = custodian.fixed_reference(component, directory)
    need(result["files"] == expected["files"], "every original observation/process/source byte retained")
    return dict(custodian=expected["custodian"], collection=result, files=expected["files"])


def prepare(component, mode, binder):
    spec = SPECS[component]
    need(mode in spec["modes"], "one existing whole original program")
    delegated = None
    if component in ext.SPECS:
        prior = ext.prepare(component, mode, binder)
        path, original, prepared = prior["path"], prior["original"], prior["prepared"]
        changes, delegated = list(prior["substitutions"]), prior["delegated"]
    elif component in ("unary", "bitwise"):
        need(mode in ("native", "replay"), "complete original kernel gate")
        path, _, original, prepared, changes = kernels.prepare(component, mode == "replay", binder)
        changes = list(changes)
        delegated = "binding" if component == "unary" and mode == "native" else None
    else:
        need(component == "all_reduce", "newly executed original all-axis gate")
        path = ROOT / "tests/rankn_i64_reduce" / spec["modes"][mode][0]
        original = read(path, pin_records()[str(path.relative_to(ROOT))]["sha256"])
        prepared, changes = original, []
        if mode == "native":
            changes = [
                (b'build_helper = module(REPO / "tests/rankn_tensor/qualify.py", "reduce_cold_build_binder")',
                 b'build_helper = SUCCESSOR_BINDER'),
                (b'need(build_binding["functions"] == 1353, "expected complete 1353-function candidate")',
                 b'need(build_binding["functions"] == 1660, "expected complete 1660-function successor candidate")'),
            ]
            for before, after in changes:
                need(prepared.count(before) == 1 and after not in prepared, "one explicit all-axis build-admission site")
                prepared = prepared.replace(before, after, 1)

    if mode == "native" and component in ("binary", "default_binary", "compare", "bitwise"):
        before = b'need(build_binding["functions"] == 1646, "complete 1646-function successor candidate")'
        after = b'need(build_binding["functions"] == 1660, "complete 1660-function successor candidate")'
        need(prepared.count(before) == 1 and after not in prepared, "one explicitly advanced successor census")
        prepared = prepared.replace(before, after, 1)
        changes.append((before, after))
    inverse = prepared
    for before, after in reversed(changes):
        need(inverse.count(after) == 1, "one exact whole-source inverse site")
        inverse = inverse.replace(after, before, 1)
    need(inverse == original and ext.bodies(prepared) == ext.bodies(original),
         "complete original controller and every non-main function/class body preserved")
    ns = dict(__name__="integer_half_unary_original_controller", __file__=str(path), SUCCESSOR_BINDER=binder)
    exec(compile(prepared, str(path), "exec"), ns)
    if delegated == "driver.binding":
        ns["driver"].binding = binder
    elif delegated is not None:
        need(delegated in ("binder", "binding"), "only original build-reader delegation")
        ns[delegated] = binder
    return dict(path=path, execute=ns["main"], namespace=ns, original=original,
                prepared=prepared, substitutions=changes, delegated=delegated,
                unchanged_function_and_class_bodies=ext.bodies(original))

result_build = ext.result_build
expected_native_mode = ext.expected_native_mode


def check_result(component, mode, result):
    if component in ext.SPECS:
        return ext.check_result(component, mode, result)
    spec = SPECS[component]
    need(result["status"] == spec["modes"][mode][1], "entire unchanged original program passed")
    if mode == "native":
        need(result["cases"] == spec["cases"] and result["full_matrix"] is True,
             "all original literal recipes executed without a diagnostic subset")
        field = {"all_reduce": "reduction_calls", "unary": "unary_calls", "bitwise": "calls"}[component]
        need(result[field] == spec["calls"], "every original selected operation executed")
    else:
        field = "reference_cases" if component == "unary" else "native_cases"
        need(result[field] == spec["cases"], "every original case independently replayed")
    need(result["frames"] == spec["frames"], "complete original frame population")

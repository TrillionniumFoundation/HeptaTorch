"""Keep the complete cold-build checks and admit the explicit scalar profile."""
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("trunc_profile_binding_common", HERE / "common.py")
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)


def admit_profile(runtime, expected_parent_sha256):
    compose = c.module(c.ROOT / "tools/current_runtime/f64_trunc_profile_v1/compose.py", "trunc_profile_native_composer")
    parent = compose.inverse(runtime, expected_parent_sha256)
    actual, inherited = compose.functions(runtime), compose.functions(parent)
    lock = json.loads((compose.HERE / "source-lock.json").read_bytes())
    for name, digest in lock["dependencies"].items():
        c.need(c.sha(actual[name]) == digest and actual[name] == inherited[name],
               "exact unchanged profile dependency: " + name)
    old_kernels = compose.functions((c.ROOT / "tools/current_runtime/rankn_rounding_v1/kernels.hepta").read_bytes())
    for name, body in old_kernels.items():
        c.need(inherited.get(name) == body, "complete inherited rounding body: " + name)
    for dtype in ("f32", "f64"):
        name = "rankn_" + dtype + "_unary_command"
        original = (c.ROOT / ("tools/current_runtime/rankn_float_unary_v1/added/" + name + ".hepta")).read_bytes()
        expected = original.replace(b'ac_three:u64 = const() {"value":3}', b'ac_three:u64 = const() {"value":6}', 1)
        c.need(actual[name] == inherited[name] == expected, "unchanged complete action admission and forwarding")
    legacy = c.module(c.ROOT / "tools/current_runtime/f64_rounding_nan_v1/compose.py", "trunc_profile_legacy_identity")
    historical = legacy.functions(legacy.read(c.ROOT / legacy.ORIGINAL, legacy.ORIGINAL_SHA256))[legacy.NAME]
    c.need(inherited[legacy.NAME] in (historical, legacy.WRAPPER), "fixed original or repaired legacy scalar entry")
    if inherited[legacy.NAME] == legacy.WRAPPER:
        c.need(actual[legacy.ALIAS] == inherited[legacy.ALIAS] == legacy.alias(historical),
               "entire historical legacy scalar body retained")
    c.need(set(actual) == set(inherited) | set(compose.ALIASES.values()), "exact complete function population")
    for name, body in inherited.items():
        if name in compose.ALIASES:
            c.need(actual[compose.ALIASES[name]] == compose.renamed(body, name, compose.ALIASES[name]),
                   "complete scalar parent retained under one symbol rename")
        else:
            c.need(actual[name] == body, "unchanged entire parent body: " + name)
    return dict(profile=c.PROFILE, parent_source_sha256=c.sha(parent), complete_parent_inverse=True,
                parent_functions=len(inherited), changed_functions=list(compose.ALIASES),
                retained_aliases=list(compose.ALIASES.values()))


def verify_cold_binder_derivation():
    """Every original build/process/stream predicate remains byte-for-byte exact."""
    c.locked_sources()
    original = (c.ROOT / "tests/rankn_rounding_v1/binding.py").read_bytes()
    begin = b'    kernels = composer.functions(read(compose_path.with_name("kernels.hepta")))\n'
    end = b'    need(report["compiler_sha256"] == COMPILER'
    c.need(original.count(begin) == original.count(end) == 1, "one original source-admission region")
    first, last = original.index(begin), original.index(end)
    c.need(first < last, "ordered source-admission region")
    expected = original[:first] + b"    admit_profile(runtime)\n" + original[last:]
    old_signature = b"def bind(report_path, binary, source_sha256):"
    c.need(expected.count(old_signature) == 1, "one original binding entry")
    expected = expected.replace(old_signature,
        b"def bind(report_path, binary, source_sha256, admit_profile):", 1)
    c.need((HERE / "cold_build.py").read_bytes() == expected,
           "only profile source admission and its callback parameter differ from the frozen cold-build binder")
    return dict(original_binder_sha256=c.sha(original), derived_binder_sha256=c.sha(expected),
                all_cold_build_predicates_unchanged=True)


def bind(report_path, binary, source_sha256, expected_parent_sha256):
    derivation = verify_cold_binder_derivation()
    cold = c.module(HERE / "cold_build.py", "trunc_profile_cold_build")
    admissions = []

    def admit(runtime):
        admissions.append(admit_profile(runtime, expected_parent_sha256))

    bound = cold.bind(report_path, binary, source_sha256, admit)
    c.need(len(admissions) == 1, "one complete actual runtime admission")
    bound.update(f64_trunc_profile=admissions[0], binder_derivation=derivation)
    return bound

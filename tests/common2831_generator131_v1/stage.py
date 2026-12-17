#!/usr/bin/env python3
"""Keep the original immutable131 stage writer with explicit current dependencies."""
import hashlib
import importlib.util
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/triangle_write_views_generator131_ci_v1/stage.py"
ORIGINAL_SHA = "a152d52576c40ea9330a4c44c4e15239d0ca24ab56fbf14dffa35286ad43d790"
PRIVATE_SHA = "5b898df70b4c8eb52ecac82daead657c4fb952244077d0bf7934ad6d04588aa3"

ADMISSION = '''def admit(args, root, repository, generated, inputs, report):
    required = ("application", "abi_first", "abi_second", "abi_pair_report",
                "upstream", "stack", "support", "private_prefix", "copied_manifest", "private_before", "install_report")
    need(all(getattr(args, key) is not None for key in required), "all same-run full admission paths are explicit")
    paths = {key: Path(getattr(args, key)).resolve(strict=True) for key in required}
    build = paths["application"] / "native"
    pair = root / "abi16-pair"
    pair.mkdir(exist_ok=False)
    pair_raw = inputs.bind(paths["abi_pair_report"])
    (pair / "build.json").write_bytes(pair_raw)
    (pair / "build.json").chmod(0o644)
    private_path = repository / "tests/triangle_write_views_generator131_ci_v1/private.py"
    private_raw = inputs.bind(private_path, _PRIVATE_SHA)
    private = load(private_path, "generator2831_original_fresh_private_profile")
    need(inputs.bind(private_path, _PRIVATE_SHA) == private_raw, "whole original private profile unchanged")
    report["private_profile"] = private.write(generated / "private-context.json", paths["private_prefix"],
        paths["copied_manifest"], paths["private_before"],
        repository / "tests/rankn_float_copysign_v1/reference_environment.py")
    context = dict(schema="heptatorch.common2831.generator131.paths.v1",
        current_reader=str(repository / "tests/common2831_generator131_v1/cold/binding.py"),
        pair_reader=str(paths["support"] / "tests/generator_workspace32_abi59_ci_v1/pair.py"),
        pair_producer=str(paths["support"] / "tools/current_runtime/generator_abi_workspace32_v2/build.py"),
        pair_first=str(paths["abi_first"]), pair_second=str(paths["abi_second"]),
        pair_upstream=str(paths["upstream"]), pair_stack=str(paths["stack"]), pair_support=str(paths["support"]))
    save(generated / "context.json", context)
    binding = load(generated / "binding.py", "generator2831_full_current_binding")
    unused_runtime, unused_units, summary, unused_manifest, unused_built, proof = binding.bind_current(
        repository, root / "candidate712", build, pin(inputs.bind(build / "build.json"))["sha256"], inputs)
    report["actual_common2831_complete_build_admission"] = proof
    report["actual_complete_source_summary"] = summary
    arguments = types.SimpleNamespace(repository=repository, stack_build=paths["abi_first"],
        tool_build=pair, expected_tool_build_sha256=pin(pair_raw)["sha256"])
    whole_pair, retained_pair = binding.bind_tools(arguments, inputs)
    need(retained_pair == pair_raw and json.loads(pair_raw) == whole_pair,
         "same entire fresh workspace32 strict pair with every original producer path preserved")
    report["actual_complete_abi_pair"] = whole_pair
'''


def derive():
    raw = ORIGINAL.read_bytes()
    if hashlib.sha256(raw).hexdigest() != ORIGINAL_SHA:
        raise ValueError("whole original immutable source-stage producer")
    spec = importlib.util.spec_from_file_location("generator2831_original_stage_editor", HERE / "derive.py")
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    Edit = helper.editor(ROOT)
    e = Edit(raw)
    e.label("2350", "2831")
    e.one("default2831 CI run", "common2831 CI run")
    e.one("heptatorch.generator2831.default-ci.source-stage.v1", "heptatorch.common2831.generator131.source-stage.v1")
    e.one("PASS_COMPLETE_DEFAULT2831_GENERATOR131_STAGE_ADMISSION_ONLY",
          "PASS_COMPLETE_COMMON2831_GENERATOR131_STAGE_ADMISSION_ONLY")
    e.one("triangle_write_views_generator131_default_ci_v1", "common2831_generator131_generated_v1")
    e.one('"tests/triangle_write_views_generator131_ci_v1/derive.py"',
          '"tests/common2831_generator131_v1/derive.py"')
    first = e.text.index("def admit(args, root, repository, generated, inputs, report):\n")
    last = e.text.index("\n\ndef main():", first)
    e.one(e.text[first:last], ADMISSION.rstrip())
    e.one('("application", "build-recheck", "abi-first", "abi-second", "abi-pair-report",',
          '("application", "abi-first", "abi-second", "abi-pair-report",')
    e.one('                  independent_CI_qualified=False)\n',
          '                  independent_CI_qualified=False, source_stage_producer_inverse=_STAGE_INVERSE)\n')
    body, proof = e.done({"admit", "execute", "freeze", "main"})
    if ORIGINAL.read_bytes() != raw:
        raise ValueError("entire original source-stage producer remains unchanged")
    proof.update(original_full_copy_and_mode_reader_unchanged=True,
        original_complete_source_freeze_unchanged_except_profile_schema=True,
        whole_pip_install_report_physical_identity_reader_unchanged=True,
        explicit_application_and_ABI_admission_replacement_only=True,
        original_fresh_private_environment_reader_unchanged=True,
        native_executed=False, Torch_executed=False, full_Generator131_qualified=False)
    return body, proof


def module():
    body, proof = derive()
    value = types.ModuleType("generator2831_complete_original_stage_writer")
    value.__file__ = str(Path(__file__).resolve())
    value.__dict__.update(_STAGE_INVERSE=proof, _PRIVATE_SHA=PRIVATE_SHA)
    exec(compile(body, value.__file__ + ":whole-original-stage", "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


if __name__ == "__main__":
    raise SystemExit(module().main())

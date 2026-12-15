"""Current2019 full native admission and original Generator source obligations."""
import hashlib
import json
from pathlib import Path
import re
import types

SOURCE = "0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
IMAGE = "babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c"
MANIFEST = "142425f3274074e5be358fb393432e0037ec0e29b0289ff37f690dac2cd3daa5"
READER = "14a5f6d453f120ab366374f6b85bc3260b6b262e289767cf5e25c23dbd7150d5"
PAIR = "1ed39e618b2cfeb1e263416a72792c503c3d1431973de857266cef590a24cd15"
PARENT = "ca188c5c0a81ab086b658a4e2b86d15be38e8a89d41e81d940453f9ee994cece"
SUM = "744ce8479fd598af7f81dc44509799806afb1722d89123a6b3b69bf4960d491a"
BUILDER = "9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d"

def need(value, message):
    if not value:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def load(path, pin, name, inputs):
    path = Path(path).resolve(strict=True)
    raw = inputs.bind(path, pin)
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(inputs.bind(path, pin) == raw, "whole loaded reader unchanged")
    return module

def context(repository, inputs):
    root = Path(repository).resolve(strict=True)
    path = root / "tests/common2019_generator131_v1/context.json"
    value = json.loads(inputs.bind(path))
    need(set(value) == {"schema","current_reader","pair_reader","pair_first","pair_second",
                       "pair_producer","pair_upstream","pair_stack","pair_support"}
         and value["schema"] == "heptatorch.common2019.generator131.paths.v1",
         "explicit exact successor path configuration")
    return value

def source_helpers(repository, inputs):
    root = Path(repository).resolve(strict=True)
    parent = load(root / "tests/current_runtime_generator_binding.py", PARENT,
                  "generator131_original800_source_only_binding", inputs)
    helper = load(root / "tests/common2019_sum_f32_v1/source_binding.py", SUM,
                  "generator131_frozen_whole2019_inverse", inputs)
    return parent, helper

def merged_units(units):
    functions = {}
    for _, _, parsed in units:
        for name, body in parsed["definitions"].items():
            need(name not in functions, "unique complete partition body")
            functions[name] = body
    return functions

def bind_current(repository, candidate, build, build_sha, inputs):
    repository, candidate, build = [Path(p).resolve(strict=True) for p in (repository,candidate,build)]
    paths = context(repository, inputs)
    reader = load(paths["current_reader"], READER, "generator131_complete_actual2019_reader", inputs)
    actual = reader.bind_current(build / "build.json", build / "heptatorch")
    need(actual["functions"] == 2019 and actual["units"] == 37 and actual["source_sha256"] == SOURCE
         and actual["native_sha256"] == IMAGE and actual["complete_build_custody_rechecked"]
         and actual["all_external_build_inputs_rechecked"]
         and actual["complete_parent_and_original_source_inverses_rechecked"]
         and actual["complete_child_source_inverses_rechecked"]
         and actual["runtime_qualified"] is False, "complete actual current2019 ancestry admission")
    report_raw = inputs.bind(build / "build.json", build_sha)
    report = json.loads(report_raw)
    need(actual["build_report"] == dict(bytes=len(report_raw),sha256=sha(report_raw)), "same complete build report")
    # The original source parser checks every function, partition, signature and
    # native stack input. Only the full current build is used for native objects.
    builder = load(candidate / "tools/current_runtime/build.py", BUILDER,
                   "generator131_original_full_partition_parser", inputs)
    manifest_raw = inputs.bind(build / "manifest.json", MANIFEST)
    manifest = json.loads(manifest_raw, object_pairs_hook=builder.unique_object)
    source_root = build.parent / "source"
    need(inputs.bind(source_root / "manifest.json", MANIFEST) == manifest_raw,
         "original source manifest equals the actual native copied manifest")
    runtime, units, summary = builder.check_sources(manifest, source_root, inputs.bind)
    need(summary["source_sha256"] == SOURCE and summary["functions"] == 2019
         and summary["complete_core_bodies_matched"] == 2019 and summary["units_planned"] == 37,
         "all current native source bodies and all37 partitions")
    parent, helper = source_helpers(repository, inputs)
    restored, whole_inverse = helper.restore_canonical(runtime, inputs.bind)
    old_runtime, old_units, _, _ = parent.current_source(repository, inputs)
    need(restored == old_runtime, "actual complete2019 inverse equals exact source-only800")
    old712, inverse712 = parent.parent_source_files(repository, inputs)
    for name, raw in old712.items():
        need(inputs.bind(candidate/name, sha(raw)) == raw, "entire explicitly labelled712 source fixture")
    current, previous = merged_units(units), merged_units(old_units)
    witness = json.loads(inputs.bind(repository / "tests/current_runtime_generator_binding.json"))
    roots = witness["generator_functions"]
    need(len(roots) == len(set(roots)) == 11, "all original eleven CG entry functions")
    closure = set()
    for name in roots:
        closure |= helper.closure(current, name)
    old_closure = set()
    for name in roots:
        old_closure |= helper.closure(previous, name)
    need(closure == old_closure and all(current[n] == previous[n] for n in closure),
         "entire transitive Generator and RNG execution closure byte-identical")
    old_support = {e["name"]:raw for e,raw,_ in old_units if e["name"] in ("rng03","owners")}
    support = {e["name"]:raw for e,raw,_ in units if e["name"] in ("rng03","owners")}
    need(support == old_support and set(support) == {"rng03","owners"},
         "whole native RNG and owning family dispatcher modules unchanged")
    # The same original six Tensor/CG family controls remain mandatory. Their
    # Tensor portion creates Float32 rank1 leaves through38 and reads via39.
    # New Tensor behavior is not inferred from the textual inverse: the final
    # reader additionally checks every complete captured Tensor Owner against
    # the original low-rank role/domain constraints.
    _, old_core = helper.functions(old_runtime, 800)
    _, new_core = helper.functions(runtime, 2019)
    changed = sorted(n for n in old_core if old_core[n] != new_core[n])
    proof = dict(schema="heptatorch.common2019.generator131.source-and-native-admission.v1",
        actual_current2019_binding=actual, complete2019_to800_source_inverse=whole_inverse,
        original800_to712_source_only_inverse=inverse712,
        generator_roots=roots, unchanged_generator_dependency_bodies={n:sha(current[n]) for n in sorted(closure)},
        whole_rng_and_owning_dispatcher_modules={n:dict(bytes=len(raw),sha256=sha(raw)) for n,raw in support.items()},
        current_modified_original_functions=changed,
        original_tensor_dispatch_opcodes=[38,39], required_tensor_observed_domain="original complete84Q plus low-rank Sum source domain",
        every_original94_and_dispatch37_assertion_still_required=True,
        historical_ELF_or_objects_substituted=False, historical_runtime_PASS_transferred=False)
    for path,pin in actual["source_files"].items():
        raw = inputs.bind(Path(path), pin["sha256"])
        need(len(raw) == pin["bytes"], "entire current build source stage")
    for path,pin in report["inputs"].items():
        raw = inputs.bind(Path(path),pin["sha256"])
        need(len(raw) == pin["bytes"], "every actual cold external input")
    need(inputs.bind(build/"runtime.hepta",SOURCE) == runtime, "same current source throughout")
    return runtime,units,summary,manifest_raw,report,proof

def bind_tools(args, inputs):
    paths = context(args.repository, inputs)
    reader = load(paths["pair_reader"], PAIR, "generator131_entire_abi32_cold_pair_reader", inputs)
    pair = reader.bind_pair(paths["pair_first"], paths["pair_second"], producer=paths["pair_producer"],
        upstream=paths["pair_upstream"], stack=paths["pair_stack"], support=paths["pair_support"])
    need(Path(args.stack_build).resolve() == Path(paths["pair_first"]).resolve(),
         "original ABI gate uses exactly first actual reproduced ABI32 tools")
    raw = inputs.bind(Path(args.tool_build)/"build.json",args.expected_tool_build_sha256)
    need(json.loads(raw) == pair and pair["status"] == "PASS_COMPLETE_NATIVE_TOOL_COLD_PAIR"
         and pair["original_inputs"] == 422 and pair["total_artifacts"] == 108
         and pair["native_processes"] == 20 and pair["identical_nonreport_artifact_pairs"] == 53
         and pair["ABI59_qualified"] is False and pair["application_executed"] is False,
         "complete original-source and both fresh native tool cold proofs, without ABI qualification transfer")
    for path,pin in pair["inputs"].items():
        value = inputs.bind(Path(path),pin["sha256"])
        need(len(value) == pin["bytes"], "entire ABI tool input including empty module")
    for build in pair["builds"]:
        for relative,pin in build["artifacts"].items():
            value=inputs.bind(Path(build["path"])/relative,pin["sha256"])
            need(len(value)==pin["bytes"], "entire ABI tool artifact including empty stream")
    return pair,raw

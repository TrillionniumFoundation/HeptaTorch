"""Complete current cold/source inverse plus the unchanged physical eight-build binder."""
import argparse
import importlib.util
import json
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("inplace_binding_common", HERE / "common.py")
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)
SOURCE = "a260dead4cf21196c1badbc7e080c33c835e5250692ad7256f9605d52d0b5d7d"
NATIVE = "b85a9acd98fc6cbeda9586ea9b3e9a6b3d85e419281b72e217927eb8422daa88"
NATIVE_BUILD = "c8715608c3d66cd526587f5a037917828941bcf4e1ef4809e8b7dbe28288abd2"
OUTER_BUILD = "1cac17f43bd23cd73027a640673bb828903311503b1410f970aebf8503f67ce4"
PARENT = "c29ae1b2d817800d2ee8c29bdff5ddc31b60af9ae04fdc9e7e81fcb51f9818fd"
PARENT_BINDER = "tests/common2778_native_v1/binding.py"
PARENT_BINDER_SHA = "a4f3f14ffe03ec6bd747e00f57510cbedf47f5d73e99b9aa92e952efca873866"
ORIGINAL = "tests/f64_clone_autograd_smoke_v1/binding.py"
ORIGINAL_SHA = "b1db8fec245232e136c06ba4e580bfcd383e4685c384412eb318489f80d79d9b"
PACKAGE = "tools/current_runtime/rankn_inplace_not_v1"
FIELDS = ("binary", "build_report", "previous_build_report", "parent_source", "parent_build_report",
          "seed_parent_source", "seed_parent_build_report", "ancestor_source", "ancestor_build_report",
          "base_build_report", "common_build_report", "donor_parent_source", "layout_build_report",
          "parent2778_build_report")
ANCESTORS = ("parent2777", "parent2769", "parent2764", "parent2699", "parent2712")
_CONTEXT = None


def arguments(parser):
    for name in FIELDS:
        parser.add_argument("--" + name.replace("_", "-"), type=Path, required=True)
    return parser


def record(row, expected=None):
    c.need(set(row) == {"path", "bytes", "sha256"}, "entire actual file-record schema")
    path = Path(row["path"])
    c.need(path.is_absolute() and path.resolve(strict=True) == path
           and (expected is None or path == Path(expected).resolve(strict=True)), "real original path, no relocated report")
    c.need(c.identity(path) == {key: row[key] for key in ("bytes", "sha256")}, (str(path), "complete actual recorded file"))
    return path


def derive(original_path, candidate_root, ancestors):
    original_path = Path(original_path)
    raw = original_path.read_bytes()
    c.need(c.sha(raw) == ORIGINAL_SHA, "complete unchanged original cold artifact reader")
    edits = (
        ('SOURCE = "cb57878da14f37444766117239eae46ac10da86df6b7b69d56c32af6f43cf6ee"', 'SOURCE = "' + SOURCE + '"', 1),
        ('PARENT = "5dacf7e4e8d4b70ff6e24c5993843a4373c2f89d631fab194f2b2261c0559026"', 'PARENT = "' + PARENT + '"', 1),
        ('ROOT/"tools/current_runtime/f64_clone_autograd_v1/compose.py"', '_CANDIDATE_ROOT/"' + PACKAGE + '/compose.py"', 2),
        ('generated,proof=composer.compose(parent_source)', 'generated,proof=composer.compose(parent_source,composer.PARENT,*_ANCESTORS)', 1),
        ('==2724', '==2784', 1), ('functions=2724', 'functions=2784', 1),
    )
    text = raw.decode()
    for before, after, count in edits:
        c.need(text.count(before) == count and after not in text, "one explicit complete cold-reader specialization")
        text = text.replace(before, after)
    inverse = text
    for before, after, count in reversed(edits):
        c.need(inverse.count(after) == count, "complete original cold-reader inverse cardinality")
        inverse = inverse.replace(after, before)
    c.need(inverse.encode() == raw == original_path.read_bytes(), "every original cold-reader byte restored")
    module = types.ModuleType("inplace_not_complete_original_cold_reader")
    module.__file__ = str(original_path)
    module.__dict__.update(_CANDIDATE_ROOT=candidate_root, _ANCESTORS=ancestors)
    exec(compile(text, str(original_path) + ":inplace-not", "exec", dont_inherit=True, optimize=0), module.__dict__)
    proof = dict(original_sha256=ORIGINAL_SHA, effective_sha256=c.sha(text.encode()), complete_original_file_inverse=True,
        original_units_objects_link_streams_compiler_EOF_and_input_predicates_unchanged=True,
        edits=[dict(before=a, after=b, occurrences=n) for a, b, n in edits])
    return module, proof


def configure(args):
    global _CONTEXT
    values = {name: Path(getattr(args, name)).resolve(strict=True) for name in FIELDS}
    outer_path = values["build_report"].parent.parent / "build.json"
    parent_outer_path = values["parent2778_build_report"].parent.parent / "build.json"
    c.need(c.identity(values["binary"]) == dict(bytes=10555392, sha256=NATIVE)
           and c.identity(values["build_report"]) == dict(bytes=81199, sha256=NATIVE_BUILD)
           and c.identity(outer_path) == dict(bytes=10488, sha256=OUTER_BUILD), "entire actually observed new cold artifacts")
    outer, parent_outer = c.read(outer_path), c.read(parent_outer_path)
    c.need(outer["schema"] == "heptatorch.rankn-inplace-not.build.v1" and outer["status"] == "PASS_COMPLETE_NATIVE_BUILD_ONLY"
           and outer["functions"] == 2784 and outer["units"] == 53, "actual complete ninth cold build, not inferred from a function count")
    builder = record(outer["builder"])
    suffix = Path(PACKAGE) / "build.py"
    c.need(builder.parts[-len(suffix.parts):] == suffix.parts, "actual whole candidate build-driver path")
    root = builder
    for _ in suffix.parts:
        root = root.parent
    parent_binder_path = root / PARENT_BINDER
    c.need(c.identity(parent_binder_path)["sha256"] == PARENT_BINDER_SHA, "whole published original eight-build binder")
    parent_binding = c.load(parent_binder_path, "inplace_not_original_eight_build_binding")
    parent_args = types.SimpleNamespace(**{name: values[name] for name in parent_binding.FIELDS})
    parent_args.binary = record(parent_outer["native"])
    parent_args.build_report = values["parent2778_build_report"]
    parent_context = parent_binding.configure(parent_args)
    parent_source = record(outer["parent"])
    actual_parent_source = record(parent_outer["source"])
    c.need(c.identity(parent_source)["sha256"] == PARENT and parent_source.read_bytes() == actual_parent_source.read_bytes(),
           "complete actual child parent equals the fully qualified eight-build source")
    ancestors = tuple(record(outer["original_" + name]) for name in ANCESTORS)
    expected = [parent_context.parent, *parent_context.ancestors]
    c.need(len(ancestors) == len(expected) == 5 and all(a.read_bytes() == b.read_bytes() for a, b in zip(ancestors, expected)),
           "all five full source-only predecessors equal the actual eight-build composition, with both physical paths retained")
    candidate, inverse = derive(parent_context.baseline_root / ORIGINAL, root, ancestors)
    _CONTEXT = types.SimpleNamespace(args=types.SimpleNamespace(**values), root=root,
        outer=outer, outer_path=outer_path, parent_outer=parent_outer, parent_outer_path=parent_outer_path,
        parent=parent_binding, parent_args=parent_args, parent_context=parent_context,
        parent_source=parent_source, ancestors=ancestors, candidate=candidate, inverse=inverse)
    return _CONTEXT


def source_paths(args=None):
    context = configure(args) if args is not None else _CONTEXT
    c.need(context is not None, "configure every real cold/source argument first")
    composer = c.load(context.root / PACKAGE / "compose.py", "inplace_not_actual_composer_paths")
    return sorted(set(c.source_paths()) | set(context.parent.source_paths()) | set(context.candidate.source_paths())
                  | set(composer.source_paths()))


def outer(context, candidate):
    a, value = context.args, context.outer
    directory = a.build_report.parent.parent
    original_bytes = context.outer_path.read_bytes()
    for name, path in (("source", directory / "aggregate.hepta"), ("native", a.binary), ("native_build", a.build_report),
                       ("source_admission", directory / "source-admission.json")):
        record(value[name], path)
    c.need(value["source"]["sha256"] == SOURCE and value["native"]["sha256"] == NATIVE
           and value["functions"] == candidate["functions"] == 2784 and value["units"] == candidate["units"] == 53,
           "whole actual source/native/cold census joined")
    driver = c.load(context.root / PACKAGE / "build.py", "inplace_not_actual_whole_driver")
    _, proof = driver.derive()
    c.need(proof == value["whole_build_driver_derivation"], "whole original build-driver inverse and exact recorded edits")
    record(value["original_build_driver"], driver.ORIGINAL)
    compiler, linker = record(value["tools"]["compiler"]), record(value["tools"]["linker_image16"])
    c.need(candidate["portable_inputs"][str(compiler)] == c.identity(compiler)
           and candidate["portable_inputs"][str(linker)] == c.identity(linker), "full actual toolchain is captured by native compile inputs")
    expected = [
        ("partition", ["/usr/bin/python3", "-I", "-S", "-B", str(context.root / "tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py"),
            "--runtime", str(directory / "aggregate.hepta"), "--rng", str(context.root / "tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta"),
            "--owners", str(context.root / "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta"),
            "--name", "rankn-inplace-not-v1", "--prefix", "hiainplacenot", "--output", str(directory / "source")]),
        ("native", ["/usr/bin/python3", "-I", "-S", "-B", str(context.root / "tools/current_runtime/linker_image16_v1/portable.py"),
            "--manifest", str(directory / "source/manifest.json"), "--source-root", str(directory / "source"),
            "--compiler", str(compiler), "--linker", str(linker), "--output", str(directory / "native")]),
    ]
    c.need(len(value["processes"]) == len(expected), "both complete original build stages")
    for process, (name, argv) in zip(value["processes"], expected):
        c.need(process["name"] == name and process["argv"][1:] == argv[1:]
               and Path(process["argv"][0]).resolve(strict=True) == Path(argv[0]).resolve(strict=True)
               and process["exit_code"] == 0 and process["timed_out"] is False
               and process["stdout_EOF"] is process["stderr_EOF"] is True and process["stderr"]["bytes"] == 0,
               "all original build argv, exit, timeout and two complete stream EOF predicates")
        record(process["stdout"], directory / (name + ".stdout"))
        record(process["stderr"], directory / (name + ".stderr"))
    c.need(value["native_executed"] is value["runtime_qualified"] is value["full_pytorch_rewrite_complete"] is False
           and context.outer_path.read_bytes() == original_bytes, "original build-only scope and complete immutable receipt")
    return dict(complete_outer_report=value, complete_build_driver_inverse=proof,
        actual_outer_report=c.identity(context.outer_path))


def bind(args):
    context = configure(args)
    before = {str(path): c.identity(path) for path in source_paths()}
    parent = context.parent.bind(context.parent_args)
    c.need(parent["source_sha256"] == PARENT and parent["total_actual_cold_builds"] == 8
           and parent["all_physical_inputs_unchanged"] is True, "entire original eight-build admission executed unchanged")
    candidate = context.candidate.bind(context.args.binary, context.args.build_report, context.parent_source)
    c.need(candidate["source_sha256"] == SOURCE and candidate["native_sha256"] == NATIVE
           and candidate["functions"] == 2784 and candidate["units"] == 53 and candidate["processes"] == 54,
           "complete actual new53-unit cold reader")
    admission_path = record(context.outer["source_admission"])
    admission = c.read(admission_path)
    c.need(admission == candidate["complete_source_proof"] and admission["all_inputs_unchanged"] is True
           and admission["proof"]["complete_common2778_parent_inverse"] is True
           and admission["proof"]["original_functions_unchanged"] == 2777
           and admission["complete_original_common2778_report"] == parent["complete_candidate_cold_binding"]["complete_source_proof"],
           "all new and complete original parent source proofs exactly agree, not a substituted source hash")
    c.need({path: c.identity(path) for path in admission["inputs"]} == admission["inputs"], "every complete new source-composition input physically re-read")
    current_outer = outer(context, candidate)
    after = {str(path): c.identity(path) for path in source_paths()}
    c.need(before == after and c.read(context.outer_path) == context.outer
           and c.read(context.parent_outer_path) == context.parent_outer and c.read(admission_path) == admission,
           "all complete producers and original build receipts unchanged")
    return dict(schema="heptatorch.inplace-not.complete-nine-build-binding.v1", source_sha256=SOURCE,
        native_sha256=NATIVE, functions=2784, units=53, processes=54,
        complete_current_cold_binding=candidate, complete_original_eight_cold_binding=parent,
        complete_current_outer_binding=current_outer, complete_original_cold_reader_inverse=context.inverse,
        total_actual_cold_builds=9, all_physical_producers=before,
        all_original_inputs_unchanged=True, complete_parent_source_inverse=True,
        numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)

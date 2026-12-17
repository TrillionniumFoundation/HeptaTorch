"""Bind the actual common2778 cold build and all seven original physical builds."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = "c29ae1b2d817800d2ee8c29bdff5ddc31b60af9ae04fdc9e7e81fcb51f9818fd"
PARENT = "4e4ec3e55e981e5ebe972e44119785cee752f44d0981bcbb5a411a149f721f40"
PREVIOUS_SOURCE = "d5cbd93455e4e0ce03c84efe988a8e72d769b4964f71617f70ffa282ef11065d"
ORIGINAL = "tests/f64_clone_autograd_smoke_v1/binding.py"
ORIGINAL_SHA = "b1db8fec245232e136c06ba4e580bfcd383e4685c384412eb318489f80d79d9b"
BASE = "tests/common2764_f64_seed_boundaries_v1/binding.py"
BASE_SHA = "17c2b7ea488feefe75ebec86b3d2f4dcfd9dbcbca3a418428407bd6757dccf29"
PACKAGE = "tools/current_runtime/rankn_bool_bitwise_not_v1"
FIELDS = ("binary", "build_report", "previous_build_report", "parent_source",
          "parent_build_report", "seed_parent_source", "seed_parent_build_report",
          "ancestor_source", "ancestor_build_report", "base_build_report",
          "common_build_report", "donor_parent_source", "layout_build_report")
OWN = ("binding.py", "observe.py", "source-lock.json", "execution-lock.json")
_CONTEXT = None


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(path):
    path = Path(path)
    first = path.lstat()
    need(stat.S_ISREG(first.st_mode), "ordinary whole bound file: " + str(path))
    count = 0
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for data in iter(lambda: stream.read(1 << 20), b""):
            digest.update(data)
            count += len(data)
    last = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(count == first.st_size and all(getattr(first, k) == getattr(last, k) for k in fields),
         "stable complete bound bytes: " + str(path))
    return dict(bytes=count, sha256=digest.hexdigest())


def read(path, expected=None):
    path = Path(path)
    before = identity(path)
    raw = path.read_bytes()
    need(identity(path) == before and dict(bytes=len(raw), sha256=sha(raw)) == before,
         "whole stable source or report: " + str(path))
    need(expected is None or before["sha256"] == expected, "entire fixed source: " + str(path))
    return raw


def save(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x") as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


def load(path, name):
    raw = read(path)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    need(read(path) == raw, "whole imported source unchanged: " + str(path))
    return module


def arguments(parser):
    for name in FIELDS:
        parser.add_argument("--" + name.replace("_", "-"), type=Path, required=True)
    return parser


def _record(record, expected_path=None):
    need(set(record) == {"path", "bytes", "sha256"}, "complete original build identity schema")
    path = Path(record["path"]).resolve(strict=True)
    need(str(path) == record["path"] and
         (expected_path is None or path == Path(expected_path).resolve(strict=True)),
         "recorded physical path, without relocation or projection")
    need(identity(path) == {key: record[key] for key in ("bytes", "sha256")},
         "whole recorded original build file: " + str(path))
    return path


def _root(builder, suffix):
    path = _record(builder)
    parts = Path(suffix).parts
    need(path.parts[-len(parts):] == parts, "exact recorded build-driver suffix")
    root = path
    for unused in parts:
        root = root.parent
    need(root / suffix == path, "one actual physical source root")
    return root


def _derive(candidate_root, baseline_root, ancestors):
    path = baseline_root / ORIGINAL
    raw = read(path, ORIGINAL_SHA)
    edits = [
        ('SOURCE = "cb57878da14f37444766117239eae46ac10da86df6b7b69d56c32af6f43cf6ee"',
         'SOURCE = "' + SOURCE + '"', 1),
        ('PARENT = "5dacf7e4e8d4b70ff6e24c5993843a4373c2f89d631fab194f2b2261c0559026"',
         'PARENT = "' + PARENT + '"', 1),
        ('ROOT/"tools/current_runtime/f64_clone_autograd_v1/compose.py"',
         '_CANDIDATE_ROOT/"tools/current_runtime/rankn_bool_bitwise_not_v1/compose.py"', 2),
        ('generated,proof=composer.compose(parent_source)',
         'generated,proof=composer.compose(parent_source,composer.PARENT,*_ANCESTORS)', 1),
        ('==2724', '==2778', 1),
        ('functions=2724', 'functions=2778', 1),
    ]
    source = raw.decode()
    for before, after, count in edits:
        need(source.count(before) == count and after not in source,
             "one whole original cold-reader replacement")
        source = source.replace(before, after)
    inverse = source
    for before, after, count in reversed(edits):
        need(inverse.count(after) == count, "whole cold-reader inverse cardinality")
        inverse = inverse.replace(after, before)
    need(inverse.encode() == raw and read(path, ORIGINAL_SHA) == raw,
         "every original cold-reader byte restored")
    value = types.ModuleType("common2778_original_complete_candidate_reader")
    value.__file__ = str(path)
    value.__dict__.update(_CANDIDATE_ROOT=candidate_root, _ANCESTORS=ancestors)
    exec(compile(source, str(path) + ":common2778", "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value, dict(original_sha256=ORIGINAL_SHA, effective_sha256=sha(source.encode()),
        complete_original_file_inverse=True,
        all_original_native_unit_link_process_and_portable_input_predicates_preserved=True,
        actual_composer_root=str(candidate_root), original_reader_root=str(baseline_root),
        edits=[dict(before=a, after=b, occurrences=n) for a, b, n in edits])


def configure(args):
    global _CONTEXT
    values = {name: Path(getattr(args, name)).resolve(strict=True) for name in FIELDS}
    outer_path = values["build_report"].parent.parent / "build.json"
    previous_outer_path = values["previous_build_report"].parent.parent / "build.json"
    outer = json.loads(read(outer_path))
    previous_outer = json.loads(read(previous_outer_path))
    candidate_root = _root(outer["builder"], PACKAGE + "/build.py")
    baseline_root = _root(previous_outer["builder"], "tools/current_runtime/common2712_clone_union_v2/build.py")
    need(candidate_root != baseline_root, "both distinct original physical build roots retained")
    need(outer["schema"] == "heptatorch.rankn-bool-bitwise-not.build.v1" and
         outer["status"] == "PASS_COMPLETE_NATIVE_BUILD_ONLY" and outer["functions"] == 2778,
         "actual final cold-build report")
    need(previous_outer["schema"] == "heptatorch.common2764.build.v1" and
         previous_outer["status"] == "PASS_COMPLETE_NATIVE_BUILD_ONLY" and
         previous_outer["functions"] == 2764, "actual unchanged seven-build endpoint")
    _record(outer["native"], values["binary"])
    _record(outer["native_build"], values["build_report"])
    _record(previous_outer["native_build"], values["previous_build_report"])
    parent = _record(outer["parent"])
    ancestor_keys = ("original2769_source", "original2764_source",
                     "original2699_source", "original2712_source")
    ancestors = tuple(_record(outer[key]) for key in ancestor_keys)
    need(identity(parent)["sha256"] == PARENT and
         identity(ancestors[1])["sha256"] == PREVIOUS_SOURCE,
         "actual source-only intermediate identities")
    need(read(ancestors[1]) == read(_record(previous_outer["source"])) and
         read(ancestors[2]) == read(values["ancestor_source"]) and
         read(ancestors[3]) == read(values["parent_source"]),
         "both physical roots have whole byte-identical shared ancestor sources")
    admission_path = _record(outer["source_admission"],
                             values["build_report"].parent.parent / "source-admission.json")
    admission = json.loads(read(admission_path))
    need(admission["source"]["sha256"] == SOURCE and admission["functions"] == 2778 and
         admission["status"] == "PASS_COMPLETE_COMMON2778_BOOL_BITWISE_NOT_SOURCE" and
         admission["all_inputs_unchanged"] is True and len(admission["inputs"]) == 65,
         "complete recorded sixty-five-input composition")
    read(baseline_root / BASE, BASE_SHA)
    key = tuple((name, str(values[name])) for name in FIELDS)
    if _CONTEXT is None or _CONTEXT.key != key:
        base = load(baseline_root / BASE, "common2778_actual_original_seven_build_binding")
        candidate, derivation = _derive(candidate_root, baseline_root, ancestors)
    else:
        base, candidate, derivation = _CONTEXT.base, _CONTEXT.candidate, _CONTEXT.derivation
    _CONTEXT = types.SimpleNamespace(key=key, args=types.SimpleNamespace(**values),
        candidate_root=candidate_root, baseline_root=baseline_root, base=base, candidate=candidate,
        derivation=derivation, outer=outer, previous_outer=previous_outer, parent=parent,
        ancestors=ancestors, admission=admission, admission_path=admission_path,
        outer_path=outer_path, previous_outer_path=previous_outer_path)
    _fixed_paths()
    return _CONTEXT


def _fixed_paths():
    need(_CONTEXT is not None, "configure all thirteen physical arguments first")
    lock = json.loads(read(HERE / "source-lock.json"))
    need(lock["schema"] == "heptatorch.common2778.native-source-lock.v1" and
         lock["source_sha256"] == SOURCE and lock["original_cold_reader_sha256"] == ORIGINAL_SHA and
         lock["original_seven_build_binding_sha256"] == BASE_SHA,
         "explicit complete eight-build source profile")
    paths = []
    for group, root in (("baseline", _CONTEXT.baseline_root), ("candidate", _CONTEXT.candidate_root)):
        for relative, expected in lock[group].items():
            p = Path(relative)
            need(not p.is_absolute() and ".." not in p.parts and str(p) == relative,
                 "one explicit physical producer path")
            path = root / p
            need(identity(path) == expected, "whole fixed " + group + " producer: " + relative)
            paths.append(path)
    return paths


def source_paths(args=None):
    if args is not None:
        configure(args)
    need(_CONTEXT is not None, "configure before enumerating actual absolute producer paths")
    expected = set(_fixed_paths())
    inherited = set(_CONTEXT.base.source_paths()) | set(_CONTEXT.candidate.source_paths())
    need(inherited <= expected, "no inherited physical source omitted from fixed source lock")
    own = {HERE / name for name in OWN if name != "execution-lock.json" or (HERE / name).exists()}
    return tuple(sorted(expected | own))


def capture_map(args=None):
    paths = source_paths(args)
    result = {}
    for path in paths:
        if path.is_relative_to(HERE):
            name = "gate/" + path.relative_to(HERE).as_posix()
        elif path.is_relative_to(_CONTEXT.baseline_root):
            name = "baseline/" + path.relative_to(_CONTEXT.baseline_root).as_posix()
        elif path.is_relative_to(_CONTEXT.candidate_root):
            name = "candidate/" + path.relative_to(_CONTEXT.candidate_root).as_posix()
        else:
            raise ValueError("undeclared physical producer root: " + str(path))
        need(name not in result, "one-to-one complete physical capture mapping")
        result[name] = str(path)
    need(len(result) == len(paths) and len(set(result.values())) == len(paths),
         "no physical source path collapsed by the capture mapping")
    return result


def execution():
    value = json.loads(read(HERE / "execution-lock.json"))
    need(value["status"] == "OBSERVED_COMPLETE_EIGHT_COLD_BUILD_BINDING" and
         value["source_sha256"] == SOURCE and value["functions"] == 2778 and
         value["units"] == 53 and value["processes"] == 54 and value["portable_inputs"] == 61 and
         value["complete_original_seven_build_binding"] is True and
         value["intermediate2769_and2777_are_source_only"] is True,
         "actual complete cold observation, without fabricated intermediate builds")
    return value


def _outer(context, candidate):
    a, outer = context.args, context.outer
    directory = a.build_report.parent.parent
    read_before = read(context.outer_path)
    need(json.loads(read_before) == outer, "unchanged whole outer report")
    for name, path in (("source", directory / "aggregate.hepta"),
                       ("native", a.binary), ("native_build", a.build_report),
                       ("source_admission", context.admission_path)):
        _record(outer[name], path)
    need(outer["source"]["sha256"] == SOURCE and
         outer["native"]["sha256"] == candidate["native_sha256"] and
         outer["units"] == candidate["units"] == 53,
         "whole final source and native report join")
    builder = load(context.candidate_root / PACKAGE / "build.py",
                   "common2778_complete_actual_build_driver")
    unused, derivation = builder.derive()
    need(derivation == outer["whole_build_driver_derivation"],
         "complete original build-driver inverse, not projected metadata")
    _record(outer["original_build_driver"], builder.ORIGINAL)
    compiler = _record(outer["tools"]["compiler"])
    linker = _record(outer["tools"]["linker_image16"])
    need(candidate["portable_inputs"][str(compiler)] == identity(compiler) and
         candidate["portable_inputs"][str(linker)] == identity(linker),
         "actual fixed compiler and linker are portable-build inputs")
    root = context.candidate_root
    expected = [
        ("partition", ["/usr/bin/python3", "-I", "-S", "-B",
         str(root / "tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py"),
         "--runtime", str(directory / "aggregate.hepta"),
         "--rng", str(root / "tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta"),
         "--owners", str(root / "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta"),
         "--name", "common2778-bool-bitwise-not-v1", "--prefix", "hiacommonboolnot",
         "--output", str(directory / "source")]),
        ("native", ["/usr/bin/python3", "-I", "-S", "-B",
         str(root / "tools/current_runtime/linker_image16_v1/portable.py"),
         "--manifest", str(directory / "source/manifest.json"),
         "--source-root", str(directory / "source"),
         "--compiler", str(compiler), "--linker", str(linker),
         "--output", str(directory / "native")]),
    ]
    need(len(outer["processes"]) == len(expected), "both complete original builder stages")
    for process, (name, argv) in zip(outer["processes"], expected):
        actual = process["argv"]
        need(actual[1:] == argv[1:] and Path(actual[0]).resolve(strict=True) == Path(argv[0]).resolve(strict=True)
             and process["name"] == name and process["exit_code"] == 0 and
             process["timed_out"] is False and process["stdout_EOF"] is True and
             process["stderr_EOF"] is True and process["stderr"]["bytes"] == 0,
             "all original partition/native argv, exit, timeout, stream and EOF predicates")
        _record(process["stdout"], directory / (name + ".stdout"))
        _record(process["stderr"], directory / (name + ".stderr"))
    need(read(context.outer_path) == read_before and outer["native_executed"] is False and
         outer["runtime_qualified"] is False and outer["full_pytorch_rewrite_complete"] is False,
         "original cold-only scope retained")
    return dict(report=identity(context.outer_path), complete_original_build_driver_inverse=derivation,
                complete_original_outer_report=outer)


def complete(args, require_observation=True):
    context = configure(args)
    before = {str(path): identity(path) for path in source_paths()}
    candidate = context.candidate.bind(context.args.binary, context.args.build_report, context.parent)
    need(candidate["complete_source_proof"] == context.admission and
         {path: identity(path) for path in context.admission["inputs"]} == context.admission["inputs"],
         "whole original composition report and all sixty-five real inputs exactly re-read")
    need(candidate["functions"] == 2778 and candidate["units"] == 53 and candidate["processes"] == 54 and
         len(candidate["portable_inputs"]) == 61,
         "complete actually observed unit, process and portable-input census")
    outer = _outer(context, candidate)
    baseline_args = types.SimpleNamespace(**vars(context.args))
    baseline_args.binary = _record(context.previous_outer["native"])
    baseline_args.build_report = context.args.previous_build_report
    baseline = context.base.bind(baseline_args)
    need(baseline["source_sha256"] == PREVIOUS_SOURCE and baseline["functions"] == 2764,
         "entire actual original seven-build endpoint and its full predecessor proofs")
    after = {str(path): identity(path) for path in source_paths()}
    need(before == after, "all complete physical producers unchanged across both full readers")
    need(json.loads(read(context.admission_path)) == context.admission and
         json.loads(read(context.outer_path)) == context.outer and
         json.loads(read(context.previous_outer_path)) == context.previous_outer,
         "all original physical receipts unchanged across full binding")
    observed = dict(status="OBSERVED_COMPLETE_EIGHT_COLD_BUILD_BINDING",
        source_sha256=SOURCE, native_sha256=candidate["native_sha256"],
        functions=2778, units=candidate["units"], processes=candidate["processes"],
        portable_inputs=len(candidate["portable_inputs"]), native=identity(context.args.binary),
        native_build_report=identity(context.args.build_report), outer_build_report=identity(context.outer_path),
        source_admission=identity(context.admission_path),
        complete_original_seven_build_binding=True, intermediate2769_and2777_are_source_only=True)
    if require_observation:
        need(execution() == observed, "complete previously observed actual candidate identities")
    return dict(source_sha256=SOURCE, native_sha256=candidate["native_sha256"], functions=2778,
        units=candidate["units"], processes=candidate["processes"], portable_inputs=candidate["portable_inputs"],
        complete_candidate_cold_binding=candidate, complete_original_seven_build_binding=baseline,
        complete_candidate_outer_binding=outer, original_whole_cold_reader_inverse=context.derivation,
        actual_execution_lock=observed, all_physical_producers=before,
        physical_source_capture_map=capture_map(), all_physical_inputs_unchanged=True,
        original_and_candidate_source_roots=dict(baseline=str(context.baseline_root),
                                                candidate=str(context.candidate_root)),
        source_only_intermediate_functions=[2769, 2777], total_actual_cold_builds=8,
        numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)


def bind(args):
    return complete(args, require_observation=True)

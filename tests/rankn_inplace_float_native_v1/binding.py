"""Complete floating successor admission above the unchanged nine actual cold builds."""
import importlib.util
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "rankn_inplace_not_v1"
spec = importlib.util.spec_from_file_location("inplace_float_complete_common", OLD / "common.py")
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)
ORIGINAL_BINDING_SHA = "da8b3b46aa27f34b35902aed98544f8b11e5f71eebf418e09b305910d88f55c4"
ORIGINAL_COLD_SHA = "b1db8fec245232e136c06ba4e580bfcd383e4685c384412eb318489f80d79d9b"
LOCK = HERE / "build-profiles.json"
_CONTEXT = None


def original():
    path = OLD / "binding.py"
    c.need(c.identity(path)["sha256"] == ORIGINAL_BINDING_SHA, "complete frozen original nine-cold admission")
    return c.load(path, "float_successor_original_nine_cold_binding")


def arguments(parser):
    original().arguments(parser)
    parser.add_argument("--parent2784-build-report", type=Path, required=True)
    parser.add_argument("--float-noad-build-report", type=Path, required=True)
    parser.add_argument("--candidate-kind", choices=("noad", "grad"), required=True)
    return parser


def apply(raw, edits, label):
    text = raw.decode()
    for before, after, count in edits:
        c.need(text.count(before) == count and after not in text, (label, "complete forward site", before))
        text = text.replace(before, after)
    inverse = text
    for before, after, count in reversed(edits):
        c.need(inverse.count(after) == count, (label, "complete inverse site", after))
        inverse = inverse.replace(after, before)
    c.need(inverse.encode() == raw, (label, "every original byte recovered"))
    return text, dict(original_bytes=len(raw), original_sha256=c.sha(raw),
        effective_bytes=len(text.encode()), effective_sha256=c.sha(text.encode()),
        complete_original_source_inverse=True,
        edits=[dict(before=a, after=b, occurrences=n) for a, b, n in edits])


def routines(profile):
    """Reuse the entire old cold-reader derivation and outer validator bodies."""
    path = OLD / "binding.py"
    raw = path.read_bytes()
    c.need(c.sha(raw) == ORIGINAL_BINDING_SHA, "whole original nine-build binding source")
    edits = (
        ('SOURCE = "a260dead4cf21196c1badbc7e080c33c835e5250692ad7256f9605d52d0b5d7d"',
         'SOURCE = "' + profile["source_sha256"] + '"', 1),
        ('NATIVE = "b85a9acd98fc6cbeda9586ea9b3e9a6b3d85e419281b72e217927eb8422daa88"',
         'NATIVE = "' + profile["native"]["sha256"] + '"', 1),
        ('PARENT = "c29ae1b2d817800d2ee8c29bdff5ddc31b60af9ae04fdc9e7e81fcb51f9818fd"',
         'PARENT = "' + profile["parent_sha256"] + '"', 1),
        ('PACKAGE = "tools/current_runtime/rankn_inplace_not_v1"',
         'PACKAGE = "' + profile["package"] + '"', 1),
        ("('==2724', '==2784', 1), ('functions=2724', 'functions=2784', 1),",
         "('==2724', '==2788', 1), ('functions=2724', 'functions=2788', 1),", 1),
        ('and value["functions"] == candidate["functions"] == 2784 and value["units"] == candidate["units"] == 53,',
         'and value["functions"] == candidate["functions"] == 2788 and value["units"] == candidate["units"] == 53,', 1),
        ('"--name", "rankn-inplace-not-v1", "--prefix", "hiainplacenot",',
         '"--name", "' + profile["partition_name"] + '", "--prefix", "' + profile["partition_prefix"] + '",', 1),
    )
    effective, inverse = apply(raw, edits, "original current-cold reader and full outer validation")
    result = types.ModuleType("float_successor_original_cold_validation_routines")
    result.__file__ = str(path)
    exec(compile(effective, str(path) + ":explicit-floating-successor", "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result, dict(whole_original_binding_inverse=inverse,
        executed_routines=["derive", "outer"], original_configure_and_bind_not_substituted=True,
        original_units_objects_link_requests_stack_ABI_streams_EOF_and_portable_inputs_preserved=True)


def profiles():
    value = c.read(LOCK)
    c.need(value["schema"] == "heptatorch.inplace-float-native.actual-cold-profiles.v1",
           "explicit actual profiles, never select a candidate by function count")
    c.need(set(value["profiles"]) <= {"noad", "grad"} and "noad" in value["profiles"], "finite declared cold profiles")
    return value["profiles"]


def stage(profile, build_report, binary, parent_source, expected_ancestors, baseline_root):
    old = original()
    build_report = Path(build_report).resolve(strict=True)
    binary = Path(binary).resolve(strict=True)
    outer_path = build_report.parent.parent / "build.json"
    c.need(c.identity(binary) == profile["native"] and c.identity(build_report) == profile["native_build"]
           and c.identity(outer_path) == profile["outer_build"], "all complete actual current cold artifact identities")
    outer = c.read(outer_path)
    c.need(outer["schema"] == profile["outer_schema"] and outer["status"] == "PASS_COMPLETE_NATIVE_BUILD_ONLY"
           and outer["functions"] == 2788 and outer["units"] == 53,
           "entire recorded build-only scope and finite function/unit census")
    builder = old.record(outer["builder"])
    suffix = Path(profile["package"]) / "build.py"
    c.need(builder.parts[-len(suffix.parts):] == suffix.parts, "actual new whole build-driver path")
    root = builder
    for unused in suffix.parts:
        root = root.parent
    actual_parent = old.record(outer["parent"])
    c.need(actual_parent.read_bytes() == Path(parent_source).read_bytes()
           and c.identity(actual_parent)["sha256"] == profile["parent_sha256"],
           "complete current parent equals the fully bound physical parent source")
    ancestors = tuple(old.record(outer["original_" + name]) for name in profile["ancestors"])
    c.need(len(ancestors) == len(expected_ancestors)
           and all(a.read_bytes() == Path(b).read_bytes() for a, b in zip(ancestors, expected_ancestors)),
           "all original ancestor source bodies and both physical paths retained")
    templates, template_inverse = routines(profile)
    reader, reader_inverse = templates.derive(baseline_root / old.ORIGINAL, root, ancestors)
    c.need(reader_inverse["original_sha256"] == ORIGINAL_COLD_SHA, "entire unchanged original native-artifact reader")
    source = old.record(outer["source"], build_report.parent.parent / "aggregate.hepta")
    c.need(c.identity(source)["sha256"] == profile["source_sha256"], "complete pinned actual candidate aggregate")
    return types.SimpleNamespace(profile=profile, args=types.SimpleNamespace(binary=binary, build_report=build_report),
        root=root, outer=outer, outer_path=outer_path, parent_source=actual_parent,
        ancestors=ancestors, source=source, template=templates, template_inverse=template_inverse,
        candidate=reader, reader_inverse=reader_inverse)


def configure(args):
    global _CONTEXT
    old = original()
    selected = profiles()
    c.need(args.candidate_kind in selected, "this explicit candidate must have a real observed cold profile")
    values = {name: Path(getattr(args, name)).resolve(strict=True) for name in old.FIELDS}
    parent2784_report = Path(args.parent2784_build_report).resolve(strict=True)
    parent2784_outer = c.read(parent2784_report.parent.parent / "build.json")
    parent_args = types.SimpleNamespace(**values)
    parent_args.build_report = parent2784_report
    parent_args.binary = old.record(parent2784_outer["native"])
    parent_context = old.configure(parent_args)
    actual_parent_source = old.record(parent2784_outer["source"])
    noad_report = Path(args.float_noad_build_report).resolve(strict=True)
    noad_outer = c.read(noad_report.parent.parent / "build.json")
    noad = stage(selected["noad"], noad_report, old.record(noad_outer["native"]), actual_parent_source,
        [parent_context.parent_source, *parent_context.ancestors], parent_context.parent_context.baseline_root)
    stages = [noad]
    if args.candidate_kind == "grad":
        stages.append(stage(selected["grad"], values["build_report"], values["binary"], noad.source,
            [actual_parent_source, *noad.ancestors], parent_context.parent_context.baseline_root))
    else:
        c.need(values["build_report"] == noad_report and values["binary"] == noad.args.binary,
               "noAD route binds the actual noAD ELF and report, not the other2788 image")
    _CONTEXT = types.SimpleNamespace(kind=args.candidate_kind, args=args, parent=old,
        parent_args=parent_args, parent_context=parent_context, parent_outer=parent2784_outer,
        parent_report=parent2784_report, stages=stages, current=stages[-1])
    return _CONTEXT


def source_paths(args=None):
    context = configure(args) if args is not None else _CONTEXT
    c.need(context is not None, "configure real original and current cold paths before capture")
    result = set(context.parent.source_paths(context.parent_args)) | {LOCK, Path(__file__).resolve()}
    for current in context.stages:
        composer = c.load(current.root / current.profile["package"] / "compose.py", "float_gate_actual_composer_sources")
        result.update(composer.source_paths())
        result.update(current.candidate.source_paths())
    return sorted(result)


def bind(args):
    context = configure(args)
    before = {str(path): c.identity(path) for path in source_paths()}
    parent = context.parent.bind(context.parent_args)
    c.need(parent["total_actual_cold_builds"] == 9 and parent["complete_parent_source_inverse"] is True
           and parent["all_original_inputs_unchanged"] is True,
           "all original nine actual cold builds and every original predicate executed")
    predecessor = parent["complete_current_cold_binding"]["complete_source_proof"]
    children = []
    for current in context.stages:
        profile = current.profile
        candidate = current.candidate.bind(current.args.binary, current.args.build_report, current.parent_source)
        c.need(candidate["source_sha256"] == profile["source_sha256"]
               and candidate["native_sha256"] == profile["native"]["sha256"]
               and candidate["functions"] == 2788 and candidate["units"] == 53 and candidate["processes"] == 54,
               "complete actual new53-unit54-process cold admission")
        source_admission = context.parent.record(current.outer["source_admission"])
        admission = c.read(source_admission)
        c.need(admission == candidate["complete_source_proof"] and admission["all_inputs_unchanged"] is True
               and admission[profile["previous_proof_field"]] == predecessor
               and admission["proof"][profile["inverse_field"]] is True
               and admission["proof"]["original_functions_unchanged"] == profile["original_functions_unchanged"],
               "entire new source inverse joins the entire previous physical cold admission")
        c.need({path: c.identity(path) for path in admission["inputs"]} == admission["inputs"],
               "every source and producer file in the complete composition report physically read again")
        outer = current.template.outer(current, candidate)
        c.need(c.read(current.outer_path) == current.outer and c.read(source_admission) == admission,
               "full actual source and outer build reports unchanged")
        children.append(dict(profile=profile, complete_current_cold_binding=candidate,
            complete_outer_binding=outer, whole_original_reader_derivation=current.reader_inverse,
            complete_template_derivation=current.template_inverse))
        predecessor = admission
    after = {str(path): c.identity(path) for path in source_paths()}
    c.need(before == after and c.read(context.parent_report.parent.parent / "build.json") == context.parent_outer,
           "every original and new physical producer and parent receipt unchanged")
    current = context.current
    return dict(schema="heptatorch.inplace-float.complete-actual-cold-binding.v1",
        candidate_kind=context.kind, source_sha256=current.profile["source_sha256"],
        native_sha256=current.profile["native"]["sha256"], functions=2788, units=53, processes=54,
        total_actual_cold_builds=9 + len(children), complete_original_nine_cold_binding=parent,
        complete_floating_cold_bindings=children, all_physical_producers=before,
        all_original_inputs_unchanged=True, complete_parent_source_inverse=True,
        numerical_qualification_transferred=False, backward_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)

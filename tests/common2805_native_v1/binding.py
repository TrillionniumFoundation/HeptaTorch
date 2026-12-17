"""Complete ten-build ancestry followed by the actual grad, lookup and F64 cold builds."""
import importlib.util
from pathlib import Path
import stat
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = ROOT / "tests/rankn_inplace_float_native_v1"
LOCK = HERE / "source-lock.json"
PROFILES = HERE / "build-profiles.json"
OWN = ("binding.py", "source-lock.json", "build-profiles.json", "observe_build.py", "source_preflight.py")
spec = importlib.util.spec_from_file_location("ad13_complete_original_common", ROOT / "tests/rankn_inplace_not_v1/common.py")
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)
_CONTEXT = None


def original():
    lock = c.read(LOCK)
    c.need(lock["schema"] == "heptatorch.ad13-binding.frozen-originals.v1", "explicit whole original producer lock")
    for name, expected in lock["fixed_sources"].items():
        c.need(c.identity(ROOT / name) == expected, (name, "complete unchanged original producer"))
    return c.load(BASE / "binding.py", "ad13_unchanged_complete_noad_ten")


def profiles():
    value = c.read(PROFILES)
    c.need(value["schema"] == "heptatorch.f64-inplace-ad-support.actual-cold-profiles.v1"
           and set(value["profiles"]) == {"grad", "lookup", "f64"}, "three explicitly observed actual profiles")
    expected = {
        "grad": (2788, 53, 54, "c532fc9227d24e823c919991cfc90987540f92f28e16f6f47e42caad3d20024c"),
        "lookup": (2789, 54, 55, "b12572ac9b6c9ba8c9e36247c3343ef99c9a2a11bbd4a00f31c20d8139d7fec9"),
        "f64": (2805, 54, 55, "a7a5169c2285ad407f4c327297cb9f859de9e17dcc748fdca02757ff9756b9fd"),
    }
    for name, row in value["profiles"].items():
        c.need((row["functions"], row["units"], row["processes"], row["source_sha256"]) == expected[name],
               (name, "real observed source and unit census, never selected by size alone"))
    return value["profiles"]


def arguments(parser):
    original().original().arguments(parser)
    for name in ("parent2784_build_report", "float_noad_build_report", "float_grad_build_report"):
        parser.add_argument("--" + name.replace("_", "-"), type=Path, required=True)
    parser.add_argument("--float-lookup-build-report", type=Path)
    parser.add_argument("--candidate-kind", choices=("grad", "lookup", "f64"), required=True)
    return parser


def apply(raw, edits, label):
    text = raw.decode()
    for before, after, count in edits:
        c.need(count > 0 and text.count(before) == count and after not in text,
               (label, "entire forward specialization cardinality", before))
        text = text.replace(before, after)
    inverse = text
    for before, after, count in reversed(edits):
        c.need(inverse.count(after) == count, (label, "entire inverse cardinality", after))
        inverse = inverse.replace(after, before)
    c.need(inverse.encode() == raw, (label, "all original file bytes restored"))
    return text, dict(original_bytes=len(raw), original_sha256=c.sha(raw),
        effective_bytes=len(text.encode()), effective_sha256=c.sha(text.encode()),
        complete_original_source_inverse=True,
        edits=[dict(before=a, after=b, occurrences=n) for a, b, n in edits])


def routines(profile):
    """Specialize only the full native reader's binding and the original outer receipt wiring."""
    base = original()
    path = base.OLD / "binding.py"
    raw = path.read_bytes()
    c.need(c.sha(raw) == base.ORIGINAL_BINDING_SHA, "whole unchanged nine-build validator")
    count = profile["functions"]
    units = profile["units"]
    edits = [
        ('SOURCE = "a260dead4cf21196c1badbc7e080c33c835e5250692ad7256f9605d52d0b5d7d"',
         'SOURCE = "' + profile["source_sha256"] + '"', 1),
        ('NATIVE = "b85a9acd98fc6cbeda9586ea9b3e9a6b3d85e419281b72e217927eb8422daa88"',
         'NATIVE = "' + profile["native"]["sha256"] + '"', 1),
        ('PARENT = "c29ae1b2d817800d2ee8c29bdff5ddc31b60af9ae04fdc9e7e81fcb51f9818fd"',
         'PARENT = "' + profile["parent_sha256"] + '"', 1),
        ('PACKAGE = "tools/current_runtime/rankn_inplace_not_v1"',
         'PACKAGE = "' + profile["package"] + '"', 1),
        ("('==2724', '==2784', 1), ('functions=2724', 'functions=2784', 1),",
         "('==2724', '==" + str(count) + "', 1), ('functions=2724', 'functions=" + str(count) + "', 1),", 1),
        ('and value["functions"] == candidate["functions"] == 2784 and value["units"] == candidate["units"] == 53,',
         'and value["functions"] == candidate["functions"] == ' + str(count) +
         ' and value["units"] == candidate["units"] == ' + str(units) + ',', 1),
        ('"--name", "rankn-inplace-not-v1", "--prefix", "hiainplacenot",',
         '"--name", "' + profile["partition_name"] + '", "--prefix", "' + profile["partition_prefix"] + '",', 1),
    ]
    if profile["composer_kind"] == "repository":
        c.need(profile["driver_kind"] == "repository-derive" and not profile["ancestors"],
               "F64 composer explicitly consumes the true candidate repository")
        edits.extend((
            ('generated,proof=composer.compose(parent_source,composer.PARENT,*_ANCESTORS)',
             'generated,proof=composer.compose(parent_source,composer.PARENT,_CANDIDATE_ROOT)', 1),
            ('_, proof = driver.derive()', '_, proof = driver.derive(context.root)', 1),
            ('value["whole_build_driver_derivation"]', 'value["whole_original_driver_inverse"]', 1),
            ('record(value["original_build_driver"], driver.ORIGINAL)',
             'record(value["original_driver"], context.root / driver.ORIGINAL)', 1),
        ))
    else:
        c.need(profile["composer_kind"] == "ancestors" and profile["driver_kind"] == "original-derive",
               "finite explicit original composer interface")
    text, inverse = apply(raw, edits, "whole original cold and outer reader")
    module = types.ModuleType("ad13_whole_original_cold_outer_" + str(count))
    module.__file__ = str(path)
    exec(compile(text, str(path) + ":explicit-ad13-binding", "exec", dont_inherit=True, optimize=0), module.__dict__)
    c.need(path.read_bytes() == raw, "unchanged original template after complete derivation")
    return module, dict(whole_original_binding_inverse=inverse,
        executed_routines=["derive", "outer"], original_configure_and_bind_not_substituted=True,
        all_original_object_toolchain_ABI_process_stream_EOF_and_input_predicates_preserved=True)


def stage(profile, build_report, binary, parent_source, expected_ancestors, baseline_root):
    old = original().original()
    build_report = Path(build_report).resolve(strict=True)
    binary = Path(binary).resolve(strict=True)
    outer_path = build_report.parent.parent / "build.json"
    c.need(c.identity(binary) == profile["native"] and c.identity(build_report) == profile["native_build"]
           and c.identity(outer_path) == profile["outer_build"], "complete observed actual cold identities")
    outer = c.read(outer_path)
    c.need(outer["schema"] == profile["outer_schema"] and outer["status"] == "PASS_COMPLETE_NATIVE_BUILD_ONLY"
           and outer["functions"] == profile["functions"] and outer["units"] == profile["units"],
           "complete actual cold schema and census")
    builder = old.record(outer["builder"])
    suffix = Path(profile["package"]) / "build.py"
    c.need(builder.parts[-len(suffix.parts):] == suffix.parts, "actual full candidate build driver")
    root = builder
    for unused in suffix.parts:
        root = root.parent
    parent = old.record(outer["parent"])
    previous = Path(parent_source).resolve(strict=True)
    c.need(parent.read_bytes() == previous.read_bytes() and c.identity(parent)["sha256"] == profile["parent_sha256"],
           "whole parent equals the fully bound predecessor, both actual paths retained")
    ancestors = tuple(old.record(outer["original_" + name]) for name in profile["ancestors"])
    c.need(len(ancestors) == len(expected_ancestors)
           and all(a.read_bytes() == Path(b).read_bytes() for a, b in zip(ancestors, expected_ancestors)),
           "all complete source-only ancestor bodies and original physical paths")
    template, template_inverse = routines(profile)
    reader, reader_inverse = template.derive(baseline_root / old.ORIGINAL, root, ancestors)
    c.need(reader_inverse["original_sha256"] == original().ORIGINAL_COLD_SHA
           and reader_inverse["complete_original_file_inverse"] is True,
           "entire frozen original native reader recovered")
    source = old.record(outer["source"], build_report.parent.parent / "aggregate.hepta")
    c.need(c.identity(source)["sha256"] == profile["source_sha256"], "actual candidate source")
    return types.SimpleNamespace(profile=profile, args=types.SimpleNamespace(binary=binary, build_report=build_report),
        root=root, outer=outer, outer_path=outer_path, parent_source=parent, predecessor_source=previous,
        ancestors=ancestors, source=source, template=template, template_inverse=template_inverse,
        candidate=reader, reader_inverse=reader_inverse)


def configure(args):
    global _CONTEXT
    base = original()
    old = base.original()
    selected = profiles()
    c.need(args.candidate_kind in selected, "explicit finite candidate")
    values = {name: Path(getattr(args, name)).resolve(strict=True) for name in old.FIELDS}
    noad_report = Path(args.float_noad_build_report).resolve(strict=True)
    noad_outer = c.read(noad_report.parent.parent / "build.json")
    base_args = types.SimpleNamespace(**vars(args))
    base_args.candidate_kind = "noad"
    base_args.binary = old.record(noad_outer["native"])
    base_args.build_report = noad_report
    base_context = base.configure(base_args)
    c.need(len(base_context.stages) == 1 and base_context.kind == "noad",
           "original ten-build entry used unchanged in its actually published noAD domain")
    baseline_root = base_context.parent_context.parent_context.baseline_root
    parent2784 = old.record(base_context.parent_outer["source"])
    grad_report = Path(args.float_grad_build_report).resolve(strict=True)
    grad_outer = c.read(grad_report.parent.parent / "build.json")
    grad = stage(selected["grad"], grad_report, old.record(grad_outer["native"]), base_context.current.source,
                 [parent2784, *base_context.current.ancestors], baseline_root)
    stages = [grad]
    if args.candidate_kind in ("lookup", "f64"):
        c.need(args.float_lookup_build_report is not None, "actual corrected lookup cold report required")
        lookup_report = Path(args.float_lookup_build_report).resolve(strict=True)
        lookup_outer = c.read(lookup_report.parent.parent / "build.json")
        stages.append(stage(selected["lookup"], lookup_report, old.record(lookup_outer["native"]), grad.source,
                            [base_context.current.source, *grad.ancestors], baseline_root))
    if args.candidate_kind == "f64":
        stages.append(stage(selected["f64"], values["build_report"], values["binary"], stages[-1].source, [], baseline_root))
    c.need(values["build_report"] == stages[-1].args.build_report and values["binary"] == stages[-1].args.binary,
           "public selected candidate is exactly the observed final cold, not an ancestor")
    _CONTEXT = types.SimpleNamespace(args=args, kind=args.candidate_kind, base=base, base_args=base_args,
        base_context=base_context, baseline_root=baseline_root, stages=stages, current=stages[-1])
    return _CONTEXT


def source_paths(args=None):
    context = configure(args) if args is not None else _CONTEXT
    c.need(context is not None, "configure all real cold paths first")
    paths = set(context.base.source_paths(context.base_args)) | {HERE / name for name in OWN}
    for current in context.stages:
        composer = c.load(current.root / current.profile["package"] / "compose.py", "ad13_actual_composer_paths")
        paths.update(composer.source_paths())
        paths.update(current.candidate.source_paths())
    return sorted(Path(path).resolve(strict=True) for path in paths)


def capture_map(args=None):
    paths = source_paths(args)
    result = {}
    for number, path in enumerate(paths):
        c.need(path.is_absolute() and path.resolve(strict=True) == path, "actual original physical producer path")
        name = "%05d-%s-%s" % (number, c.identity(path)["sha256"], path.name)
        c.need(name not in result, "unique complete source capture name")
        result[name] = str(path)
    c.need(set(result.values()) == {str(p) for p in paths}, "one-to-one complete absolute source capture")
    return result


def execution(args=None):
    context = configure(args) if args is not None else _CONTEXT
    c.need(context is not None, "explicit actual candidate configured")
    current = context.current
    return dict(candidate_kind=context.kind, binary=str(current.args.binary), build_report=str(current.args.build_report),
        source=str(current.source), source_sha256=current.profile["source_sha256"],
        native_sha256=current.profile["native"]["sha256"], functions=current.profile["functions"],
        units=current.profile["units"], processes=current.profile["processes"],
        total_actual_cold_builds=10 + len(context.stages),
        actual_candidate_root=str(current.root), actual_baseline_root=str(context.baseline_root))


def bind(args):
    context = configure(args)
    before = {str(path): c.identity(path) for path in source_paths()}
    baseline = context.base.bind(context.base_args)
    c.need(baseline["total_actual_cold_builds"] == 10 and baseline["candidate_kind"] == "noad"
           and baseline["all_original_inputs_unchanged"] is True
           and baseline["complete_parent_source_inverse"] is True,
           "entire unchanged original ten-cold entry executed")
    predecessor = baseline["complete_floating_cold_bindings"][-1]["complete_current_cold_binding"]["complete_source_proof"]
    children = []
    for current in context.stages:
        profile = current.profile
        candidate = current.candidate.bind(current.args.binary, current.args.build_report, current.parent_source)
        c.need(candidate["source_sha256"] == profile["source_sha256"]
               and candidate["native_sha256"] == profile["native"]["sha256"]
               and (candidate["functions"], candidate["units"], candidate["processes"])
                    == (profile["functions"], profile["units"], profile["processes"]),
               "all actually observed current units and processes read with original predicates")
        admission_path = context.base.original().record(current.outer["source_admission"])
        admission = c.read(admission_path)
        c.need(admission == candidate["complete_source_proof"] and admission["all_inputs_unchanged"] is True,
               "whole current source proof equals the complete physical cold receipt")
        if profile["previous_proof_field"] is not None:
            c.need(admission[profile["previous_proof_field"]] == predecessor
                   and admission["proof"][profile["inverse_field"]] is True
                   and admission["proof"]["original_functions_unchanged"] == profile["original_functions_unchanged"],
                   "entire actual previous source proof and inverse retained")
        else:
            proof = admission["complete_source_proof"]
            c.need(proof["complete_parent_inverse"] is True and proof["complete_original_fallbacks"] is True
                   and admission["parent_source"] == c.identity(current.parent_source)
                   and admission["source"] == c.identity(current.source)
                   and proof["changed_functions"] == ["binary", "f64ad_accumulate", "f64ad_chain_check",
                       "f64ad_node_valid", "f64ad_step", "tensor_row_release", "unary"]
                   and len(proof["added_functions"]) == 16
                   and proof["complete_strict_native_envelope"]["parent"]["functions"] == 2789
                   and proof["complete_strict_native_envelope"]["source"]["functions"] == profile["functions"]
                   and current.parent_source.read_bytes() == current.predecessor_source.read_bytes(),
                   "whole F64 parent inverse joins the separately fully admitted actual corrected lookup cold")
        c.need({path: c.identity(path) for path in admission["inputs"]} == admission["inputs"],
               "all original source/composition inputs physically read again")
        outer = current.template.outer(current, candidate)
        c.need(c.read(current.outer_path) == current.outer and c.read(admission_path) == admission,
               "entire source and outer cold receipts unchanged")
        children.append(dict(profile=profile, complete_current_cold_binding=candidate,
            complete_outer_binding=outer, whole_original_reader_derivation=current.reader_inverse,
            complete_template_derivation=current.template_inverse,
            predecessor_source=dict(path=str(current.predecessor_source), **c.identity(current.predecessor_source))))
        predecessor = admission
    after = {str(path): c.identity(path) for path in source_paths()}
    c.need(before == after, "all distinct original and new physical producer files unchanged")
    return dict(schema="heptatorch.ad13-complete-native-binding.v1", **execution(),
        complete_original_ten_cold_binding=baseline, complete_new_actual_cold_bindings=children,
        all_physical_producers=before, absolute_capture_map=capture_map(),
        all_original_inputs_unchanged=True, complete_parent_source_inverse=True,
        numerical_qualification_transferred=False, backward_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)

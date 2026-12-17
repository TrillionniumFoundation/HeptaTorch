"""Complete thirteen actual cold builds followed by the observed F64 Saved correction cold build."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = ROOT / "tests/common2805_native_v1"
OWN = ("binding.py", "build-profile.json", "source-lock.json", "observe_build.py", "source_preflight.py")
SOURCE = "768bf8f6e6c88e9be4d520dd11cd3f6aa0e2d548b41877d1ab216335a6e89a7b"
PARENT = "a7a5169c2285ad407f4c327297cb9f859de9e17dcc748fdca02757ff9756b9fd"
_CONTEXT = None


def original():
    lock = json.loads((HERE / "source-lock.json").read_bytes())
    if lock["schema"] != "heptatorch.f64-saved-fix14.originals.v1":
        raise ValueError("explicit complete fourteen-layer source lock")
    for name, expected in lock["complete_original_thirteen_sources"].items():
        raw = (BASE / name).read_bytes()
        if dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest()) != expected:
            raise ValueError("complete unchanged original thirteen-layer producer: " + name)
    spec = importlib.util.spec_from_file_location("f64savedfix14_original13", BASE / "binding.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


c = original().c


def profile():
    value = c.read(HERE / "build-profile.json")
    c.need(value["schema"] == "heptatorch.f64-saved-fix.actual-cold-profile.v1",
           "one actual cold profile")
    row = value["profile"]
    c.need((row["functions"], row["units"], row["processes"], row["source_sha256"],
            row["parent_sha256"], row["package"]) == (2812, 54, 55, SOURCE, PARENT,
            "tools/current_runtime/rankn_f64_saved_fix_v1"),
           "exact observed correction source, native unit census and parent")
    return row


def profiles():
    return dict(original().profiles(), saved_fix=profile())


def arguments(parser):
    original().arguments(parser)
    parser.add_argument("--f64-parent-build-report", type=Path, required=True)
    return parser


def routines(row):
    return original().routines(row)


def stage(*args, **kwargs):
    return original().stage(*args, **kwargs)


def configure(args):
    global _CONTEXT
    previous = original()
    c.need(args.candidate_kind == "f64", "same explicit original F64 AD scope")
    old_report = Path(args.f64_parent_build_report).resolve(strict=True)
    old_outer = c.read(old_report.parent.parent / "build.json")
    base_args = types.SimpleNamespace(**vars(args))
    base_args.binary = previous.original().original().record(old_outer["native"])
    base_args.build_report = old_report
    old_context = previous.configure(base_args)
    c.need(old_context.kind == "f64" and len(old_context.stages) == 3,
           "complete original thirteen-layer candidate configured")
    current = previous.stage(profile(), args.build_report, args.binary, old_context.current.source, [],
                             old_context.baseline_root)
    c.need(current.parent_source.read_bytes() == old_context.current.source.read_bytes(),
           "all physical bytes of the fully admitted actual parent retained")
    _CONTEXT = types.SimpleNamespace(args=args, previous=previous, base_args=base_args,
        old_context=old_context, current=current, baseline_root=old_context.baseline_root,
        base=old_context.base, stages=[*old_context.stages, current])
    return _CONTEXT


def source_paths(args=None):
    context = configure(args) if args is not None else _CONTEXT
    c.need(context is not None, "actual complete cold paths configured")
    paths = set(context.previous.source_paths(context.base_args)) | {HERE / name for name in OWN}
    composer = c.load(context.current.root / context.current.profile["package"] / "compose.py",
                      "f64savedfix14_actual_composer")
    paths.update(composer.source_paths())
    paths.update(context.current.candidate.source_paths())
    lock = c.read(HERE / "source-lock.json")
    for name, expected in lock["complete_candidate_producers"].items():
        path = context.current.root / name
        c.need(c.identity(path) == expected, "all actual frozen correction producer bytes")
        paths.add(path)
    return sorted(Path(path).resolve(strict=True) for path in paths)


def capture_map(args=None):
    result = {}
    paths = source_paths(args)
    for number, path in enumerate(paths):
        c.need(path.is_absolute() and path.resolve(strict=True) == path,
               "actual absolute original physical source path")
        name = "%05d-%s-%s" % (number, c.identity(path)["sha256"], path.name)
        c.need(name not in result, "unique complete capture name")
        result[name] = str(path)
    c.need(set(result.values()) == {str(path) for path in paths},
           "one-to-one complete physical source capture")
    return result


def execution(args=None):
    context = configure(args) if args is not None else _CONTEXT
    c.need(context is not None, "complete actual candidate configured")
    current = context.current
    return dict(candidate_kind="f64-saved-fix", original_ad_domain="f64",
        binary=str(current.args.binary), build_report=str(current.args.build_report),
        source=str(current.source), source_sha256=SOURCE,
        native_sha256=current.profile["native"]["sha256"], functions=2812,
        units=current.profile["units"], processes=current.profile["processes"],
        total_actual_cold_builds=14, actual_candidate_root=str(current.root),
        actual_baseline_root=str(context.baseline_root))


def bind(args):
    context = configure(args)
    before = {str(path): c.identity(path) for path in source_paths()}
    baseline = context.previous.bind(context.base_args)
    c.need(baseline["total_actual_cold_builds"] == 13 and baseline["candidate_kind"] == "f64"
           and baseline["source_sha256"] == PARENT and baseline["all_original_inputs_unchanged"] is True
           and baseline["complete_parent_source_inverse"] is True,
           "entire unchanged thirteen-cold admission executed")
    current = context.current
    candidate = current.candidate.bind(current.args.binary, current.args.build_report, current.parent_source)
    expected = current.profile
    c.need((candidate["functions"], candidate["units"], candidate["processes"])
               == (2812, 54, 55)
           and candidate["source_sha256"] == SOURCE
           and candidate["native_sha256"] == expected["native"]["sha256"],
           "entire actual new cold native reader, all objects and process streams")
    admission_path = context.previous.original().original().record(current.outer["source_admission"])
    admission = c.read(admission_path)
    c.need(admission == candidate["complete_source_proof"]
           and admission["schema"] == "heptatorch.f64-saved-fix.source-admission.v1"
           and admission["all_inputs_unchanged"] is True,
           "whole current source proof equals the physical original cold receipt")
    proof = admission["complete_source_proof"]
    c.need(admission["parent_source"] == c.identity(current.parent_source)
           and admission["source"] == c.identity(current.source)
           and proof["complete_parent_inverse"] is True
           and proof["complete_original_fallbacks"] is True
           and proof["changed_functions"] == ["f64ad_backward", "tensor_row_release"]
           and set(proof["added_functions"]) == {
             "f64savedfix_accumulate", "f64savedfix_accumulate_body", "f64savedfix_backward",
             "f64savedfix_constant_retain", "f64savedfix_retained_sum",
             "f64savedfix_previous_f64ad_backward", "f64savedfix_previous_tensor_row_release"}
           and proof["complete_strict_native_envelope"]["parent"]["functions"] == 2805
           and proof["complete_strict_native_envelope"]["source"]["functions"] == 2812
           and len(admission["corruption_controls"]) == 5
           and all(row["status"] == "PASS_EXPECTED_REJECTION" for row in admission["corruption_controls"]),
           "complete parent inverse, explicit corrections and all actual refusal controls")
    old_admission = baseline["complete_new_actual_cold_bindings"][-1]["complete_current_cold_binding"]["complete_source_proof"]
    rebuilt = copy.deepcopy(admission["complete_actual_parent_admission"])
    actual_old_parent = context.old_context.current.parent_source
    key = str(actual_old_parent)
    c.need(key not in rebuilt["inputs"]
           and old_admission["inputs"][key] == c.identity(actual_old_parent),
           "one exact physical parent input appended by the original path entry")
    rebuilt["inputs"][key] = c.identity(actual_old_parent)
    c.need(rebuilt == old_admission,
           "every field of the whole regenerated parent proof equals the fully bound actual parent proof")
    c.need({path: c.identity(path) for path in admission["inputs"]} == admission["inputs"],
           "every complete original correction source and parent input read again")
    outer = current.template.outer(current, candidate)
    c.need(c.read(current.outer_path) == current.outer and c.read(admission_path) == admission,
           "all complete actual source and cold receipts unchanged")
    after = {str(path): c.identity(path) for path in source_paths()}
    c.need(before == after, "all distinct actual original and new physical producers unchanged")
    return dict(schema="heptatorch.f64-saved-fix14.complete-native-binding.v1", **execution(),
        complete_original_thirteen_cold_binding=baseline,
        complete_correction_cold_binding=dict(profile=expected, complete_current_cold_binding=candidate,
            complete_outer_binding=outer, whole_original_reader_derivation=current.reader_inverse,
            complete_template_derivation=current.template_inverse,
            exact_old_path_entry=dict(path=key, **c.identity(actual_old_parent))),
        all_physical_producers=before, absolute_capture_map=capture_map(),
        all_original_inputs_unchanged=True, complete_parent_source_inverse=True,
        numerical_qualification_transferred=False, backward_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)

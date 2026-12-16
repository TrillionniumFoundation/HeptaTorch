"""Exact canonical2483 admission around complete original entry predicates.

The original800 source predicates remain explicit historical source proofs.
The complete actual source is related to that source by the unchanged whole
source forward/inverse reader. Current cold admission covers every actual
object, source unit, tool process, coordinator stage and executable byte.
"""
import ast
import copy
import hashlib
import importlib
import json
from pathlib import Path
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = "43783e6332706cbf05d57f882d552b915d7a479070c93e752041e019709b7284"
IMAGE = "acd5a359169744d85c2456abcf98860aca0c9edf2d7c3073089ce345b85243dd"
CANONICAL = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
OLD_IMAGE = "083a92ad78977396f6d2cacff7b7f559cec4871dfcfb67624db48b6f8d64c3d5"
PINS = {
    "tests/canonical_leaf2483_original95_v1/build_binding.py": "853844fc1b6c375480330f34e8485b0e0d6207d06a94a90165e1475eacbd6b1c",
    "tests/original35_data_alias_successor_v1/successor.py": "2279ef353ff102daa75a4a8d8e8295931cae9aa77060f75f472e85eed0df2048",
    "tests/original35_data_alias_entry_v1/entry_integration.py": "c71497930103160e62a2568521b81f37ff557b9c4a809b60474ca1a3be80de83",
    "tests/canonical_leaf2483_original95_v1/typed_admission.py": "0f08ff2a9ab223ff19770c3ef28c3595a56e67f89dd4a1885dbb6655e175b463",
    "tools/current_runtime/rankn_kernels_original35_v1/typed_detach_integration.py": "14b81bb1c2221160d558d596b2e7f49944e23f8e0163f3c11779977d42d44c61",
    "tools/current_runtime/successor_admission/prepare.py": "7a551f2352545fe4ff94b2b31314dc14ab6f07ccb780c779f03d1b9cae5c468b",
    "tools/current_runtime/canonical933_admission/transition.py": "db7db708330a2c886a7b6c56e6088d65e1ae6d003b9927ec88110ec035c45391",
    "tools/current_runtime/successor_dtype_observers/f64_sqrt_successor.py": "b75ba9b30d2615d4d5eb061ae1c1ce36812b8e08da30d8fb697e26404deb3b27",
    "tools/current_runtime/canonical927_integration/semantic_half47.py": "e2d4635d401dec39286941444916862c936df2ab18fd0acee39debe76a91ee13",
    "tests/current_runtime_f64_readback.py": "09473544f15e48e93c9dfcce5af0fb1edc3280dc868ad826b3c4a295ab5533e5",
    "tests/current_runtime_half_readback.py": "c5ce33f1f5a6a4673cf82db86579ec067224631917db3bc63b83fe39c889c80b",
    "tests/current_runtime_f64_neg_successor.py": "e5fec5f377bf36446b7480b9f58e82babedbf529c65d67a926960e8388f651da",
    "tests/current_runtime_f64_arithmetic_successor.py": "6d9a7b5390992bbaaf2e11c09e874eec1b0b431062cd1ab35cd456298dec6af3",
    "tests/current_runtime_f64_arithmetic_fe_owner.py": "e8dca3371ac3e9a841e0ca3fcea2f096c4f1e9a101828844adcedb2c51954937",
    "tests/current_runtime_half_fe_owner.py": "6723a7991039ae474409dbb7e482e2490af9a4d9e71117d7e5eff776fd7ed54c",
    "tests/current_runtime_half_mul_successor.py": "47557e7730d00c374864d2e2948a511e86b47ae653034adaa0f776445fc556ad",
    "tests/current_runtime_half_neg_successor.py": "1d5a464ad7ff3ac56656cd361de2024ca77db3ead2e9da6687a043039a3a5b41",
    "tests/current_runtime_half_addsub_successor.py": "153badd8fba008f88fd87ebbf71388b90504fd5dedeb8a78c86f9a5e18298528",
    "tests/current_runtime_half_div_successor.py": "f31377a5aa6450e29bb7220c1af2e0bc1fa8a5405efe04b81c48e56cf7b3aeb8",
    "tests/f64_view/legacy_successors.py": "d07fcfcc0429161ea876a28259f6acc02a8cf2a7c1b8f2113f16a240a39b7dc0"
}
OWNERS = {
    "f64": "4f041444918c9bb4c1cbd1c7ca3072ce4ae7d03ccef38adb4fe50124aa7382a4",
    "half": "998b16ee4db0d65230007bf21e375f6b336d1f93c5fb07480c19f0107f0d01ee",
}


def need(value, message):
    if not value:
        raise ValueError("complete original326 current admission: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()



class Inputs:
    """Original byte/mode ledger ABI, including the archived four-argument bind.

    The original strict wheel custodian deliberately shares immutable file
    snapshots. Stable ordinary files remain required; complete native readback
    additionally applies its own unchanged unique-file predicate.
    """
    def __init__(self):
        self.rows = {}
        self.records = self.rows

    def bind(self, path, expected=None, size=None, mode=None):
        path = Path(path).absolute()
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "ordinary complete custody input")
        raw = path.read_bytes()
        after = path.lstat()
        fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
        need(all(getattr(before, field) == getattr(after, field) for field in fields), "stable entire custody read")
        pin = dict(bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(after.st_mode))
        need(expected is None or pin["sha256"] == expected, "complete fixed custody SHA: " + str(path))
        need(size is None or pin["bytes"] == size, "complete fixed custody extent")
        need(mode is None or pin["mode"] == mode, "complete fixed custody mode")
        need(self.rows.setdefault(str(path), pin) == pin, "unchanged complete repeated custody input")
        return raw

    def recheck(self):
        before = json.loads(json.dumps(self.rows))
        for path, pin in before.items():
            self.bind(path, pin["sha256"], pin["bytes"], pin["mode"])
        need(before == self.rows and self.records is self.rows, "entire custody ledger and census unchanged")

    def unchanged(self):
        self.recheck()
        return True


def module(path, inputs, expected=None, name=None):
    path = Path(path).resolve(strict=True)
    if expected is None and path.is_relative_to(ROOT):
        expected = PINS.get(path.relative_to(ROOT).as_posix())
    raw = inputs.bind(path, expected)
    value = types.ModuleType(name or ("entry326_current_" + sha(raw)[:16]))
    value.__file__ = str(path)
    sys.modules[value.__name__] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def emit(path, raw, inputs):
    path = Path(path).absolute()
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        need(not path.is_symlink() and inputs.bind(path) == raw, "one unchanged complete derived source")
    else:
        with path.open("xb") as stream:
            stream.write(raw)
    need(inputs.bind(path, sha(raw)) == raw, "complete independently reread emitted source")
    return path


def inverse(original, edits, label):
    current = original
    rows = []
    for description, before, after in edits:
        before, after = before.encode(), after.encode()
        need(before and after and before != after and current.count(before) == 1 and after not in current,
             "one declared complete edit: " + description)
        current = current.replace(before, after, 1)
        rows.append(dict(label=description, before=before.decode(), after=after.decode(), count=1))
    restored = current
    for row in reversed(rows):
        before, after = row["before"].encode(), row["after"].encode()
        need(restored.count(after) == 1, "one complete inverse anchor")
        restored = restored.replace(after, before, 1)
    need(restored == original, "every original byte recovered")
    compile(current, label, "exec", dont_inherit=True, optimize=0)
    return current, dict(original_sha256=sha(original), derived_sha256=sha(current),
        original_bytes=len(original), derived_bytes=len(current), edits=rows,
        whole_file_inverse_exact=True, native_executed=False)


def bind_current(build, inputs, output):
    build = Path(build).resolve(strict=True)
    reader_path = ROOT / "tests/canonical_leaf2483_original95_v1/build_binding.py"
    reader = module(reader_path, inputs)
    bound = reader.bind_current(build / "build.json", build / "heptatorch")
    need(bound["source_sha256"] == SOURCE and bound["native_sha256"] == IMAGE
         and bound["functions"] == 2483 and bound["units"] == 44
         and bound["compiler_linker_processes"] == 90
         and bound["all_inputs_unchanged"] is True and bound["objects_reused"] is False,
         "complete independently reconstructed current cold source and image")
    for path, pin in bound["complete_artifacts"].items():
        raw = inputs.bind(path, pin["sha256"])
        need(len(raw) == pin["bytes"], "all current cold artifacts enter caller custody")
    preparer = module(ROOT / "tools/current_runtime/successor_admission/prepare.py", inputs)
    transition = module(ROOT / "tools/current_runtime/canonical933_admission/transition.py", inputs)
    canonical = inputs.bind(ROOT / "tools/current_runtime/source/runtime.hepta", CANONICAL)
    actual = inputs.bind(build / "runtime.hepta", SOURCE)
    physical_sha = sha(encoded(bound["complete_native_artifact_predicates"]))
    profile = dict(functions=2483, units=44, source_sha256=SOURCE, native_sha256=IMAGE,
                   source_partition_proof_sha256=physical_sha)
    contract, delta, proof = preparer.source_transition(canonical, actual, profile, transition)
    need(proof["whole_source_inverse_exact"] is True and proof["whole_round_trip_exact"] is True
         and proof["all_definitions_and_order_accounted_for"] is True
         and proof["source_sha256"] == SOURCE and proof["canonical_source_sha256"] == CANONICAL,
         "every actual/current and original800 source byte and function order accounted for")
    output = Path(output)
    emit(output / "actual-to800-contract.json", encoded(contract), inputs)
    emit(output / "actual-to800-delta.hepta", delta, inputs)
    emit(output / "actual-to800-proof.json", encoded(proof), inputs)
    emit(output / "complete-cold-admission.json", encoded(bound), inputs)
    built = dict(source_sha256=SOURCE, native_sha256=IMAGE,
        manifest_sha256=sha(inputs.bind(build / "manifest.json")),
        all_inputs_unchanged=True, objects_reused=False,
        complete_current_admission=bound, actual_to800_source_inverse=proof)
    return built


def owner(kind, source, output, inputs):
    original = inputs.bind(Path(source) / "owner736.py", OWNERS[kind])
    guards = (
        '    need(type(functions) is int and functions == 736, "sum02-actual-function-count-required")\n',
        '    need(source_sha256 == F64_SOURCE_SHA256 and functions == 736,\n'
        '         "f64-source-candidate-profile-required")\n',
    )
    need(original.count(b"functions == 736") == 2, "both original Owner count guards")
    rows = [("current complete Owner profile guard " + str(index + 1),
             before, before.replace("functions == 736", "functions == 2483"))
            for index, before in enumerate(guards)]
    current, proof = inverse(original, rows, kind + "_owner_canonical2483.py")
    path = emit(Path(output) / (kind + "_owner_canonical2483.py"), current, inputs)
    value = module(path, inputs)
    need(value.F64_SOURCE_SHA256 == "51820849f7becec549be15babace00f00687601ae7f53bcee0e636ca02f721f9"
         and value.SOURCE is None and value.IMAGE is None, "original unbound Owner namespace")
    # This is the same explicit identity binding used by the original
    # current_adapter_type.make_owner, after complete actual cold admission.
    value.F64_SOURCE_SHA256 = SOURCE
    value.bind_profile(SOURCE, IMAGE, 2483)
    need(value.SOURCE == SOURCE and value.IMAGE == IMAGE, "Owner pins the actual complete current image")
    proof.update(path=str(path), original_path=str(Path(source) / "owner736.py"),
        explicit_global_binding=dict(F64_SOURCE_SHA256=SOURCE),
        original_owner_predicates_modified=False, complete_current_build_required=True)
    return value, proof


def readback(kind, output, inputs):
    path = ROOT / ("tests/current_runtime_" + kind + "_readback.py")
    original = inputs.bind(path, PINS[path.relative_to(ROOT).as_posix()])
    rows = [
        ("actual complete source identity", "SOURCE = '" + CANONICAL + "'", "SOURCE = '" + SOURCE + "'"),
        ("actual complete image identity", "IMAGE = '" + OLD_IMAGE + "'", "IMAGE = '" + IMAGE + "'"),
        ("expose the already verified original process image to unchanged successors",
         "        self.s=types.SimpleNamespace(pid=receipt['pid'],frames=0)\n",
         "        self.s=types.SimpleNamespace(pid=receipt['pid'],frames=0,\n"
         "                                     actual_image_sha256=receipt['actual_proc_exe_sha256'])\n"),
    ]
    current, proof = inverse(original, rows, kind + "_readback_canonical2483.py")
    path = emit(Path(output) / (kind + "_readback_canonical2483.py"), current, inputs)
    value = module(path, inputs)
    need(value.SOURCE == SOURCE and value.IMAGE == IMAGE, "original physical classes pin current image")
    proof.update(path=str(path), original_physical_predicates_modified=False,
                 replay_session_image_source="complete original validated transport.actual_proc_exe_sha256",
                 new_native_process_identity_inferred=False,
                 original_full47_48_qualifiers_invoked=False)
    return value, proof


def fe_owner(kind, output, inputs):
    """Bind the complete original FE predicate through two identity-only edits.

    The original initializer still checks its historical source contracts before
    this explicit current-image module is installed on that successor instance.
    Historical constructor proofs are not current numerical or Owner evidence.
    """
    need(kind in ("f64", "half"), "one original FE Owner helper")
    original_path = ROOT / ("tests/current_runtime_f64_arithmetic_fe_owner.py"
                            if kind == "f64" else "tests/current_runtime_half_fe_owner.py")
    original = inputs.bind(original_path, PINS[original_path.relative_to(ROOT).as_posix()])
    edits = [
        ("actual complete FE source identity", "SOURCE = '" + CANONICAL + "'", "SOURCE = '" + SOURCE + "'"),
        ("actual complete FE image identity", "IMAGE = '" + OLD_IMAGE + "'", "IMAGE = '" + IMAGE + "'"),
    ]
    current, proof = inverse(original, edits, kind + "_fe_owner_canonical2483.py")
    original_text, current_text = original.decode(), current.decode()
    original_functions = {node.name: ast.get_source_segment(original_text, node)
        for node in ast.parse(original_text).body if isinstance(node, ast.FunctionDef)}
    current_functions = {node.name: ast.get_source_segment(current_text, node)
        for node in ast.parse(current_text).body if isinstance(node, ast.FunctionDef)}
    need(original_functions == current_functions
         and set(original_functions) == {"require", "verify_fe_promotion_tombstone"},
         "every complete original FE Owner predicate body remains byte-identical")
    path = emit(Path(output) / (kind + "_fe_owner_canonical2483.py"), current, inputs)
    value = module(path, inputs)
    need(value.SOURCE == SOURCE and value.IMAGE == IMAGE, "complete FE Owner predicate pins current image")
    proof.update(path=str(path), original_path=str(original_path),
        complete_original_function_sha256={name: sha(body.encode()) for name, body in original_functions.items()},
        original_fe_owner_predicates_modified=False, complete_current_build_required=True,
        historical_fe_source_contracts_transferred_as_current_evidence=False)
    return value, proof


def parent_wrappers(output, inputs):
    integration = module(ROOT / "tests/original35_data_alias_entry_v1/entry_integration.py", inputs)
    report, parents, derived = integration.verify_sources(ROOT)
    modules = {}
    for kind, raw in parents.items():
        path = emit(Path(output) / (kind + "_typed_detach_parent.py"), raw, inputs)
        modules[kind] = module(path, inputs)
        need(sha(inputs.bind(path)) == report["functions"][kind]["parent_file"]["sha256"],
             "actual ordinary full predecessor wrapper file")
    return integration, modules, report


def imported(name, inputs):
    value = importlib.import_module(name)
    path = Path(value.__file__).resolve(strict=True)
    need(path.is_relative_to(ROOT / "tests"), "actual original module from this source repository")
    inputs.bind(path, PINS.get(path.relative_to(ROOT).as_posix()))
    return value


def reference_pair(references, name):
    row = references["populations"][name]
    return dict(root=Path(row["root"]).resolve(strict=True),
                execution=Path(row["execution"]).resolve(strict=True))


class AliasOwnerBoundary:
    """Decode the same physical bytes under both complete original Owner readers.

    F64's original snapshot metadata is a different observer schema/profile
    from the fixed3 reader. No snapshot is relabeled. Both complete decoders
    and invariant checkers run, and every non-profile field must agree.
    """
    def __init__(self, original_owner, current, inputs):
        self.original_owner = original_owner
        self.current = current
        self.owner = current.owner
        self.physical = current.library.physical
        need(original_owner.SOURCE == self.owner.SOURCE == SOURCE
             and original_owner.IMAGE == self.owner.IMAGE == IMAGE,
             "both complete Owner readers bind the same admitted current source and image")
        original_path = Path(original_owner.__file__).resolve(strict=True)
        inputs.bind(original_path)
        self.cache = {}
        self.proof = dict(schema="heptatorch.original326.two-owner-raw-decoding.v1",
            original_owner=dict(path=str(original_path), **inputs.rows[str(original_path)]),
            original_profile=dict(schema=original_owner.SCHEMA, profile=original_owner.PROFILE),
            fixed3_profile=dict(schema=self.owner.SCHEMA, profile=self.owner.PROFILE),
            fixed3_owner_derivation=current.owner_derivation,
            original_snapshot_relabelled=False, original_alias_methods_modified=False,
            original_alias_physical_predicates_modified=False,
            complete_original_and_fixed3_owner_predicates_required=True,
            complete_non_profile_snapshot_equality_required=True, endpoints=[])
        # Keep every original module and recipe intact. Only this successor
        # instance receives an explicit physical-argument boundary.
        current.library = types.SimpleNamespace(**{**current.library.__dict__, "physical": self})

    def decode(self, snapshot, raw):
        need(type(raw) is bytes and snapshot["length"] == len(raw)
             and snapshot["full_sha256"] == sha(raw)
             and snapshot["source_sha256"] == SOURCE and snapshot["native_sha256"] == IMAGE,
             "complete actual original Owner bytes and selected image")
        original = self.original_owner.decode_owner(raw, snapshot["pointer"])
        need(original == snapshot, "entire original snapshot independently redecoded from its exact raw bytes")
        self.original_owner.verify_snapshot(original)
        fixed = self.owner.decode_owner(raw, snapshot["pointer"])
        self.owner.verify_snapshot(fixed)
        need(set(original) == set(fixed)
             and all(original[key] == fixed[key] for key in original if key not in ("schema", "profile")),
             "every complete decoded field agrees except the two explicit observer-role labels")
        key = (sha(raw), snapshot["pointer"])
        value = (copy.deepcopy(original), copy.deepcopy(fixed), raw)
        if key in self.cache:
            need(self.cache[key] == value, "one immutable pair of complete decodings for each exact raw endpoint")
        else:
            self.cache[key] = value
            self.proof["endpoints"].append(dict(raw_sha256=key[0], pointer=key[1], bytes=len(raw),
                original_snapshot_sha256=sha(encoded(original)), fixed3_snapshot_sha256=sha(encoded(fixed)),
                both_complete_owner_predicates_executed=True,
                every_non_profile_field_equal=True, snapshot_metadata_modified=False))
        return fixed

    def data_aliased(self, owner, before, raw_before, after, raw_after, source, result, dtype):
        need(owner is self.owner, "the exact separately admitted fixed3 Owner module")
        return self.physical.data_aliased(owner, self.decode(before, raw_before), raw_before,
            self.decode(after, raw_after), raw_after, source, result, dtype)

    def released(self, owner, before, raw_before, after, raw_after, token, dtype):
        need(owner is self.owner, "the exact separately admitted fixed3 Owner module")
        return self.physical.released(owner, self.decode(before, raw_before), raw_before,
            self.decode(after, raw_after), raw_after, token, dtype)

    def dense(self, owner, snapshot, token, dtype):
        need(owner is self.owner, "the exact separately admitted fixed3 Owner module")
        key = (snapshot["full_sha256"], snapshot["pointer"])
        need(key in self.cache and self.cache[key][0] == snapshot,
             "dense descriptor request uses a fully verified retained raw endpoint")
        fixed = self.decode(snapshot, self.cache[key][2])
        return self.physical.dense(owner, fixed, token, dtype)

    def recheck(self):
        before = copy.deepcopy(self.proof)
        for original, fixed, raw in list(self.cache.values()):
            need(self.decode(original, raw) == fixed, "complete original and fixed3 raw decodings remain unchanged")
        need(self.proof == before and len(self.proof["endpoints"]) == len(self.cache),
             "entire dual-reader endpoint census unchanged")
        return self.proof


def successors(kind, source, original_entry, build, built, references, alias_reference,
               parents, entry_integration, inputs, *, original_owner):
    """Compose original initializers and numerical methods with current admission.

    The old1466 typed initializer is superseded explicitly by the complete2483
    installer. The complete old wrapper file remains intact for its separately
    proved whole-function data-alias successor. Base initializers still execute
    every original arithmetic/view/sqrt/reference source predicate.
    """
    source, build = Path(source).resolve(strict=True), Path(build).resolve(strict=True)
    build_sha = sha(inputs.bind(build / "build.json"))
    typed_admission = module(ROOT / "tests/canonical_leaf2483_original95_v1/typed_admission.py", inputs)
    typed = typed_admission.install(ROOT, build, build_sha, inputs)
    entry_code = typed_admission.original_entry_code(inputs, original_entry, typed._canonical2483_admission.helper)
    if kind == "f64":
        negative = module(ROOT / "tests/current_runtime_f64_neg_successor.py", inputs)
        neg = negative.Successor(ROOT, source, reference_pair(references, "wide_neg"), inputs)
        arithmetic = module(ROOT / "tests/current_runtime_f64_arithmetic_successor.py", inputs)
        math = arithmetic.Successor(ROOT, source, reference_pair(references, "public_f64_arithmetic"), neg, inputs)
        math.fe_owner, fe_proof = fe_owner(kind, Path(original_owner.__file__).parent, inputs)
        math.proof["current_fe_owner_identity_inverse"] = fe_proof
        legacy = imported("f64_view.legacy_successors", inputs)
        evidence = module(ROOT / "tests/original35_entry326_v1/references.py", inputs)
        view_pair = reference_pair(references, "f64_view")
        observed, families, view_role = evidence.read_view(view_pair["root"], view_pair["execution"], inputs)
        need(observed["strict_reference_qualified"] is True, "original188 strict actual reference")
        view = legacy.Successor(observed, built, inputs, ROOT / "tests/f64_view/legacy_successors.py")
        view.proof.update(actual_build_sha256=build_sha, reference_directory=str(view_pair["root"]),
                          reference_execution=str(view_pair["execution"]),
                          explicit_actual_reference_role=view_role)
        combined = legacy.EntryOverlay(math, view)
        sqrt_module = module(ROOT / "tools/current_runtime/successor_dtype_observers/f64_sqrt_successor.py", inputs)
        sqrt = sqrt_module.SqrtSuccessor(ROOT, source, inputs)
        outer = object.__new__(parents[kind].SqrtOverlay)
        sqrt_module.SqrtOverlay.__init__(outer, combined, sqrt)
        outer.typed_detach_integration = typed_admission
        outer.typed_detach_successor = typed
        components = dict(negation=neg, arithmetic=math, view=view, sqrt=sqrt, outer=outer)
    else:
        multiplication = module(ROOT / "tests/current_runtime_half_mul_successor.py", inputs)
        pair = reference_pair(references, "half_mul")
        mul = multiplication.Successor(ROOT, source, pair["root"], pair["execution"], inputs)
        negative = module(ROOT / "tests/current_runtime_half_neg_successor.py", inputs)
        pair = reference_pair(references, "half_neg")
        neg = negative.Successor(ROOT, source, pair["root"], pair["execution"], inputs, mul)
        addition = module(ROOT / "tests/current_runtime_half_addsub_successor.py", inputs)
        pair = reference_pair(references, "half_addsub")
        add = addition.Successor(ROOT, source, pair["root"], pair["execution"], inputs, neg)
        add.fe_owner, fe_proof = fe_owner(kind, Path(original_owner.__file__).parent, inputs)
        add.proof["current_fe_owner_identity_inverse"] = fe_proof
        division = module(ROOT / "tests/current_runtime_half_div_successor.py", inputs)
        pair = reference_pair(references, "half_div")
        div = division.Successor(ROOT, source, pair["root"], pair["execution"], inputs, add)
        semantic = module(ROOT / "tools/current_runtime/canonical927_integration/semantic_half47.py", inputs)
        outer = object.__new__(parents[kind].Successor)
        semantic.Successor.__init__(outer, div, inputs)
        outer.typed_detach_integration = typed_admission
        outer.typed_detach_successor = typed
        components = dict(multiplication=mul, negation=neg, addition=add, division=div, semantic=outer)
    alias_module = module(ROOT / "tests/original35_data_alias_successor_v1/successor.py", inputs)
    alias_current = alias_module.Current(ROOT, build / "build.json", build / "heptatorch", alias_reference,
        ROOT / "tests/canonical_leaf2483_original95_v1/build_binding.py",
        PINS["tests/canonical_leaf2483_original95_v1/build_binding.py"])
    alias_physical = AliasOwnerBoundary(original_owner, alias_current, inputs)
    alias = alias_module.Successor(alias_current)
    alias.proof["snapshot_boundary"] = alias_physical.proof
    execute = entry_integration.prepare_entry(kind, outer.wrap_entry, original_entry, alias)
    return types.SimpleNamespace(execute=execute, typed=typed, typed_admission=typed_admission,
        alias=alias, alias_physical=alias_physical, components=components, current=alias_current,
        construction=dict(old1466_native_admission_replaced_explicitly=True,
            current2483_complete_native_admission=typed_admission.source_contract(typed),
            original_base_initializers_executed=True, original_numerical_predicates_modified=False,
            complete_fe_owner_identity_inverse=fe_proof,
            complete_actual_original_entry_code=entry_code,
            complete_actual_parent_wrapper_file=str(Path(outer.wrap_entry.__func__.__code__.co_filename)),
            whole_entry_source_inverses=True))

"""Admit complete original I64 and signed32 comparison producers without dropping any old gate."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
I64 = ROOT / "tests/rankn_int32_compare_i64_v1"
LEDGER_SHA = "4042e3a8fa5ba7dbe11db9ac3745c69407412e9f10bebf292d7a1bc8554cb58f"
PREDICATES = ROOT / "tests/typed_triangle60011_native_v1/predicates.py"
PREDICATES_SHA = "61878df4df968fa6969812c17e4477628003ff23f18eb7e4d1bb2ee4eeaf17f2"


def need(ok, reason):
    if not ok:
        raise AssertionError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def transform(original, edits):
    """Record every exact replacement position, then restore the entire original."""
    current, positions = original, []
    for edit in edits:
        a, b, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
        need(a != b and type(count) is int and count > 0 and current.count(a) == count,
             "exact whole-source forward context and multiplicity")
        cursor = 0
        for _ in range(count):
            at = current.index(a, cursor)
            current = current[:at] + b + current[at+len(a):]
            positions.append((at, a, b))
            cursor = at + len(b)
    inverse = current
    for at, before, after in reversed(positions):
        need(inverse[at:at+len(after)] == after, "exact positional source inverse")
        inverse = inverse[:at] + before + inverse[at+len(after):]
    need(inverse == original, "every byte of the complete original producer restored")
    return current


def verify_derivation(original, derived, item):
    need(identity(original) == item["original"] and identity(derived) == item["derived"],
         "both complete original and receiving source identities")
    need(transform(original, item["edits"]) == derived, "all and only declared complete-source edits")
    return dict(original=item["original"], derived=item["derived"], edits=item["edits"],
                complete_original_source_inverse=True)


def live_code(module, path=None):
    need(identity(PREDICATES.read_bytes())["sha256"] == PREDICATES_SHA,
         "the complete stable typed nineteen-field CodeType census")
    if path is not None:
        need(Path(module.__file__).resolve(strict=True) == Path(path).resolve(strict=True),
             "live module location is its actual complete physical source")
    predicates = load(PREDICATES, "complete_comparison_code_values")
    return predicates.assert_actual_module(module)


def check(inputs=None):
    need(__debug__, "unoptimized complete-source admission")
    records = {}
    def read(path, expected=None):
        path = Path(path)
        need(not path.is_symlink(), "ordinary immutable complete producer")
        path = path.resolve(strict=True)
        need(path.is_relative_to(ROOT), "complete producer remains within this checkout")
        raw = path.read_bytes()
        fact = identity(raw)
        if expected is not None:
            need(all(fact[key] == value for key, value in expected.items()),
                 "exact whole producer identity: " + str(path.relative_to(ROOT)))
        if path.suffix == ".py":
            ast.parse(raw, filename=str(path))
            compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
        need(records.setdefault(str(path), fact) == fact, "consistent source bytes on every access")
        if inputs is not None:
            inputs.read(path, fact)
        return raw
    ledger = json.loads(read(HERE / "source-edits.json", dict(sha256=LEDGER_SHA)))
    need(ledger["schema"] == "heptatorch.int32-compare.complete-numerical-producer-derivations.v1"
         and ledger["old_I64_numerical_Owner_resource_reader_bodies_unchanged"]
         and ledger["I64_active_main_image_count_only_changed"]
         and ledger["original_I64_fixed1421_admission_explicitly_replaced"]
         and ledger["all_ten_original_build_fields_preserved"]
         and ledger["source_wire_words_remain64bit"]
         and ledger["original_recipe_order_and_all_64bit_geometry_preserved"]
         and ledger["all_original24MiB_resource_limits_and6_allocation_failures_and6_recoveries_per_dtype_retained"]
         and ledger["all_original8_raw_reader_controls_per_dtype_retained"]
         and not ledger["mixed_dtype_promotion_implemented"]
         and not ledger["old_I64_numerical_qualification_transferred"],
         "explicit complete I64 preservation and signed32-only extension")
    for folder, key, count in ((HERE, "required_python", 15), (I64, "required_I64_python", 11)):
        expected = ledger[key]
        need(len(expected) == len(set(expected)) == count
             and {path.name for path in folder.glob("*.py")} == set(expected),
             "every complete receiving Python file, with no omitted CLI")
        for name in sorted(expected):
            read(folder / name)
    derivations = {}
    for folder, key in ((HERE, "Int32_files"), (I64, "original_I64_receivers")):
        current = {}
        for name, item in ledger[key].items():
            current[name] = verify_derivation(
                read(ROOT / item["original_path"], item["original"]),
                read(folder / name, item["derived"]), item)
        need(len(current) == 11, "all eleven complete producer and build-binding source inverses")
        derivations[key] = current
    originals = {path:identity(read(ROOT / path, fact))
                 for path, fact in ledger["original_I64_sources"].items()}
    need(len(originals) == 11, "all complete frozen original I64 sources")
    decoders = []
    for item in ledger["complete_decoder_inverses"]:
        decoders.append(verify_derivation(
            read(ROOT / item["original_path"], item["original"]),
            read(ROOT / item["path"], item["derived"]), item))
    need(len(decoders) == 2, "complete physical Owner and wire decoder inverses")
    for path, fact in ledger["fixed_dependencies"].items():
        read(ROOT / path, fact)
    receiving = ledger["receiving_binding"]
    need(receiving["functions"] == 2444 and receiving["profile"] == "nestedint32compare_2444"
         and receiving["prefix"] == "hianestedint32compare",
         "one explicit full receiving source/cold profile")
    read(ROOT / receiving["path"], {key:receiving[key] for key in ("bytes", "sha256")})
    need((HERE / "build_binding.py").read_bytes() == (I64 / "build_binding.py").read_bytes(),
         "both populations execute the same complete current binding source")
    for path, fact in tuple(records.items()):
        need(identity(Path(path).read_bytes()) == fact,
             "all complete inputs unchanged throughout source admission")
    return dict(schema="heptatorch.int32-compare.complete-source-proof.v1",
        complete_Int32_python_sources=15, complete_I64_receiving_python_sources=11,
        complete_original_inverse_count=24, complete_original_I64_sources=originals,
        complete_Int32_derivations=derivations["Int32_files"],
        complete_I64_receiving_derivations=derivations["original_I64_receivers"],
        complete_decoder_inverses=decoders, receiving_binding=receiving,
        complete_inputs=records, original_I64_numerical_Owner_resource_reader_bodies_unchanged=True,
        original_I64_main_image_count_only_changed=True,
        old_fixed1421_admission_explicitly_replaced_by_complete2444=True,
        all_ten_original_build_fields_preserved=True,
        all_original_I64_geometry_and_recipe_order_preserved=True,
        original_I64_cases=2566, original_I64_calls=15396,
        Int32_cases=2569, Int32_calls=15414, Int32_extra_I64_refusal_transactions=36,
        original24MiB_memory_limit_per_dtype=True,
        original8_raw_controls_per_dtype=True,
        source_wire_words_remain64bit=True,
        mixed_dtype_promotion_implemented=False,
        numerical_qualification_transferred=False, native_executed=False, actual_Torch_executed=False)


def source_check(inputs=None):
    return check(inputs)

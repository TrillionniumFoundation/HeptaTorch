"""Complete current-image admission for unchanged original F32 lifecycle predicates."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import struct
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PINS = {
    "tests/acquire2440_f32_public_ad_lifecycle_v4/lifecycle.py": {
        "bytes": 66340,
        "sha256": "edb35e752bc3c0ea522cbd8a2858e3ef04108ba60d0222786abbfff61daa2bab"
    },
    "tests/acquire2440_f32_public_ad_lifecycle_v4/derive.py": {
        "bytes": 19710,
        "sha256": "9fbcd2d1ef06af47167f6b2e64928db98c8f4b81b69a977be9a7840c7f54a722"
    },
    "tools/current_runtime/f32_factory_explicit_modes_v1/compose.py": {
        "bytes": 32042,
        "sha256": "2b37939c63b875b545bdd1a918b0b25a74bc64b995164bce4fe69ce9806aa4a5"
    },
    "tools/current_runtime/f32_factory_explicit_modes_v1/build.py": {
        "bytes": 14815,
        "sha256": "677f7161ce08e8cda0ee6677daacff49ba3431b84553bdde07f50c6d7c93e646"
    },
    "tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py": {
        "bytes": 6372,
        "sha256": "ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de"
    },
    "tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py": {
        "bytes": 18770,
        "sha256": "6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead"
    },
    "tools/current_runtime/linker_image16_v1/portable.py": {
        "bytes": 3844,
        "sha256": "2e7ab60d526a2f201af23ab7f7ea1486c2f971b23cb75f7aeb2692219988171d"
    },
    "tools/stack_budget/inspect_stack.py": {
        "bytes": 4962,
        "sha256": "71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"
    },
    "tests/f32_explicit_factory_modes_v1/cases.py": {
        "bytes": 5649,
        "sha256": "49d8e8a8abd6017f6fa0c3c94158948187f185e74c063d0eed389bab4d9b7242"
    },
    "tests/f32_explicit_factory_modes_v1/reference.py": {
        "bytes": 23229,
        "sha256": "bf288824e3ccf3b02ad96fdb30d1c61f47d377f99bfb21df65336875ca28abaa"
    },
    "tests/f32_explicit_factory_modes_v1/reference_rows.py": {
        "bytes": 26700,
        "sha256": "2c33e8d83b23e2a0a777e35550659b78875b3d8ec0dac376daab6487c196d765"
    },
    "tests/f32_explicit_factory_modes_v1/reference-edits.json": {
        "bytes": 81622,
        "sha256": "eb85b531a84655720479ab8f84f6382b679a03f2417672eb2df80dda69a8169f"
    }
}
PROFILE = "f32-factory-explicit-modes2452-v1"
PREFIX = "hiaf32explicitfactorymodes"
FUNCTIONS = 2452
PARENT = {"bytes":7567571,"sha256":"c335cab06305999c256f3dc69bb75bcdb61d8e4cceaf84765aa754a4e7f7fc9e"}
CURRENT = {"bytes":7653654,"sha256":"8383f0c7d5ce8d3075f41dc0ab4414ab8dd575b3367dbbe71ddb48bf3f87f3cd"}
COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"
BUILDER = "tools/current_runtime/f32_factory_explicit_modes_v1/build.py"
CONSTRUCTOR = "tools/current_runtime/f32_factory_explicit_modes_v1/compose.py"
PARENT_PATH = "reports/f32_factory_explicit_modes_v1/original2440.hepta"
RNG_PATH = "tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta"
OWNER_PATH = "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta"


def need(ok, reason):
    if not ok:
        raise ValueError("explicit F32 complete admission: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()


def complete_read(path):
    need(path.is_file() and not path.is_symlink(), "ordinary nonsymlink file: " + str(path))
    before = path.stat()
    raw = path.read_bytes()
    after = path.stat()
    need(all(getattr(before, key) == getattr(after, key) for key in
             ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns", "st_mode")),
         "unchanged complete physical read: " + str(path))
    return raw, stat.S_IMODE(before.st_mode)


class Inputs:
    def __init__(self):
        self.values = {}

    def read(self, path, expected=None):
        path = Path(path).resolve(strict=True)
        raw, mode = complete_read(path)
        fact = identity(raw)
        need(expected is None or (type(expected) is str and fact["sha256"] == expected)
             or (type(expected) is dict and fact == expected), "whole file identity: " + str(path))
        old = self.values.get(path)
        need(old is None or old == (raw, mode), "bound input changed: " + str(path))
        self.values[path] = (raw, mode)
        return raw

    def json(self, path):
        return json.loads(self.read(path))

    def recheck(self):
        result = {}
        for path, (raw, mode) in self.values.items():
            need(complete_read(path) == (raw, mode), "every complete input and mode unchanged")
            result[str(path)] = dict(mode=mode, **identity(raw))
        return result


def load_fixed(relative, name):
    path = ROOT / relative
    raw, mode = complete_read(path)
    need(identity(raw) == PINS[relative], "complete fixed module: " + relative)
    ast.parse(raw, filename=str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(complete_read(path) == (raw, mode), "fixed module source unchanged after import")
    return module


lifecycle = load_fixed("tests/acquire2440_f32_public_ad_lifecycle_v4/lifecycle.py",
                       "f32_modes_original_complete_lifecycle")
derivation = load_fixed("tests/acquire2440_f32_public_ad_lifecycle_v4/derive.py",
                        "f32_modes_original_complete_code_predicates")
constructor = load_fixed(CONSTRUCTOR, "f32_modes_complete_constructor")
builder = load_fixed(BUILDER, "f32_modes_complete_native_build_driver")
partitioner = load_fixed("tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py",
                         "f32_modes_original_complete_partitioner")
portable_wrapper = load_fixed("tools/current_runtime/linker_image16_v1/portable.py",
                              "f32_modes_original_complete_image16_wrapper")
inspector = load_fixed("tools/stack_budget/inspect_stack.py", "f32_modes_original_complete_stack_reader")


def source_binding(application, inputs):
    parent = inputs.read(ROOT / PARENT_PATH, PARENT)
    rng = inputs.read(ROOT / RNG_PATH, constructor.SUPPORT["rng03"])
    owners = inputs.read(ROOT / OWNER_PATH, constructor.SUPPORT["owners"])
    source, proof = constructor.compose(parent, rng, owners)
    constructor_raw = inputs.read(ROOT / CONSTRUCTOR, PINS[CONSTRUCTOR])
    proof["constructor"] = identity(constructor_raw)
    proof["parent_path"] = str((ROOT / PARENT_PATH).resolve(strict=True))
    proof["support_paths"] = dict(rng03=str((ROOT / RNG_PATH).resolve(strict=True)),
                                 owners=str((ROOT / OWNER_PATH).resolve(strict=True)))
    source_raw = inputs.read(application / "composed/aggregate.hepta", CURRENT)
    actual = inputs.json(application / "composed/source-admission.json")
    need(source_raw == source and actual == proof,
         "every field of the reexecuted complete source constructor and source inverses")
    need(inputs.read(application / "source/runtime.hepta") == source,
         "whole partition runtime equals the constructor result")
    units = partitioner.partition(source, rng, owners, PREFIX)
    parsed = partitioner.build.parse_source(source)
    manifest = dict(schema="heptatorch.complete-runtime-source.v1", name=PROFILE,
        runtime=dict(path="runtime.hepta", sha256=identity(source)["sha256"],
                     **{key: parsed[key] for key in ("functions", "blocks", "instructions")}),
        units=[dict(name=name, path="units/" + name + ".hepta", sha256=identity(raw)["sha256"])
               for name, raw in units])
    need(len(units) == 44 and parsed["functions"] == FUNCTIONS
         and inputs.read(application / "source/manifest.json") == partitioner.build.json_bytes(manifest),
         "all44 full source units and exact canonical manifest regenerated")
    for entry, (name, raw) in zip(manifest["units"], units):
        need(entry["name"] == name and inputs.read(application / "source" / entry["path"]) == raw,
             "every complete partition source regenerated from the full aggregate")
    return source, proof, manifest, units


def cold_binding(application, label, source, manifest, units, inputs):
    directory = application / label
    raw = inputs.read(directory / "build.json")
    report = json.loads(raw)
    implementation, portable_source, portable_proof = portable_wrapper.module()
    need(report["schema"] == "heptatorch.complete-runtime-build.v1"
         and report["status"] == "PASS_NATIVE_BUILD_ONLY" and report["profile"] == PROFILE
         and report["functions"] == FUNCTIONS and report["units_planned"] == 44
         and report["source_sha256"] == CURRENT["sha256"]
         and report["compiler_sha256"] == COMPILER and report["linker_sha256"] == LINKER
         and report["limits"] == implementation.LIMITS
         and report["linker_image16_derivation"] == portable_proof
         and report["objects_reused"] is False and report["all_inputs_unchanged"] is True
         and report["historical_runtime_executed"] is report["result_executable_executed"] is False
         and report["torch_executed"] is report["runtime_qualified"] is False
         and report["full_pytorch_rewrite_complete"] is False and report["link_exit"] == 0,
         "entire current cold-build status, native tools, source scope and original fixed limits")
    runtime, checked, summary = implementation.check_sources(manifest, application / "source", inputs.read)
    need(runtime == source and all(report[key] == value for key, value in summary.items()),
         "all complete original portable source/module/call-graph predicates reexecuted")
    need(inputs.read(directory / "runtime.hepta") == source
         and inputs.read(directory / "manifest.json") == partitioner.build.json_bytes(manifest),
         "whole per-cold source and manifest snapshots")
    for path, expected in report["inputs"].items():
        inputs.read(Path(path), expected)
    for name, expected in (("stack-module-compiler", COMPILER), ("stack-linker-session", LINKER)):
        tool = directory / "toolchain" / name
        need(identity(inputs.read(tool))["sha256"] == expected and stat.S_IMODE(tool.stat().st_mode) == 0o500,
             "whole fixed executable native tool snapshot")
    need(len(report["units"]) == 44 and len(report["processes"]) == 45,
         "exact44 compiler plus1 linker processes")
    object_bytes, views = [], []
    for entry, expected_unit, (name, raw_source), (_, checked_source, parsed) in zip(
            manifest["units"], report["units"], units, checked):
        need(name == entry["name"] == expected_unit["name"] and raw_source == checked_source,
             "complete original unit order")
        need(inputs.read(directory / (name + ".hepta")) == raw_source,
             "whole cold input source copy")
        obj = inputs.read(directory / (name + ".o"))
        need(identity(obj) == dict(bytes=expected_unit["object_bytes"],
                                  sha256=expected_unit["object_sha256"])
             and expected_unit == dict(name=name, source_sha256=identity(raw_source)["sha256"],
                 object_sha256=identity(obj)["sha256"], object_bytes=len(obj),
                 functions=parsed["functions"], blocks=parsed["blocks"], instructions=parsed["instructions"],
                 compiler_exit=0, compiler_stderr_bytes=0)
             and len(obj) <= implementation.LIMITS["object_bytes"]
             and obj[:6] == b"\x7fELF\x02\x01" and struct.unpack_from("<H", obj, 16)[0] == 1
             and struct.unpack_from("<H", obj, 18)[0] == 62,
             "every complete native object and all original parsed source/unit fields")
        object_bytes.append(obj)
        views.append(inspector.inspect(raw_source, obj))
    budget = inspector.longest(views)
    need(budget["maximum_path_bytes"] <= implementation.LIMITS["stack_path_bytes"]
         and report["stack"] == {key: value for key, value in budget.items() if key != "per_function_path_bytes"}
         and report["stack_inspector_sha256"] == PINS["tools/stack_budget/inspect_stack.py"]["sha256"],
         "complete actual native stack proof reexecuted with the original stack inspector")
    request = b"HIACGS01" + struct.pack("<3Q", len(object_bytes), 4, 0) + b"step"
    request += b"".join(struct.pack("<Q", len(obj)) + obj for obj in object_bytes)
    need(inputs.read(directory / "link.request.bin") == request
         and len(request) <= implementation.LIMITS["link_bytes"], "entire actual native link input")
    image = inputs.read(directory / "heptatorch")
    need(identity(image) == dict(bytes=report["native_bytes"], sha256=report["native_sha256"])
         and stat.S_IMODE((directory / "heptatorch").stat().st_mode) == 0o500
         and len(image) <= implementation.LIMITS["image_bytes"]
         and image[:6] == b"\x7fELF\x02\x01" and struct.unpack_from("<H", image, 16)[0] == 2
         and struct.unpack_from("<H", image, 18)[0] == 62,
         "whole actual x86-64 executable and exact original mode")
    process_names = [name for name, _ in units] + ["link"]
    payloads = [raw_source for _, raw_source in units] + [request]
    products = object_bytes + [image]
    for row, name, payload, product in zip(report["processes"], process_names, payloads, products):
        need(row["name"] == name and row["started"] is True
             and row["exit_code"] == 0 and row["stdout_EOF"] is row["stderr_EOF"] is True
             and not row.get("timed_out", False)
             and row["input_bytes"] == len(payload) and row["input_sha256"] == identity(payload)["sha256"]
             and row["stdout_bytes"] == len(product) and row["stdout_sha256"] == identity(product)["sha256"]
             and row["stderr_bytes"] == 0 and row["stderr_sha256"] == identity(b"")["sha256"]
             and inputs.read(directory / (name + ".stderr")) == b"",
             "every actual compiler/linker input, output, EOF and failure predicate")
    return dict(label=label, report=identity(raw), source_sha256=report["source_sha256"],
        native=identity(image), units=report["units"], stack=report["stack"], limits=report["limits"],
        original_complete_portable_source_identity=identity(portable_source),
        original_complete_portable_derivation=portable_proof), object_bytes, image


def admit(binary, candidate):
    binary, candidate = Path(binary).resolve(strict=True), Path(candidate).resolve(strict=True)
    application = candidate.parent
    need(candidate == application / "candidate.json" and binary == application / "cold-a/heptatorch",
         "complete current candidate and first independently compiled native image")
    inputs = Inputs()
    report = inputs.json(candidate)
    for relative, expected in PINS.items():
        inputs.read(ROOT / relative, expected)
    source, proof, manifest, units = source_binding(application, inputs)
    need(report["schema"] == "heptatorch.f32-factory-explicit-modes.cold-build.v1"
         and report["status"] == "PASS_COMPLETE2452_EXPLICIT_FACTORY_MODES_TWO_COLD_BUILDS_ONLY"
         and report["profile"] == PROFILE and report["functions"] == FUNCTIONS
         and report["parent_functions"] == 2440 and report["source"] == CURRENT
         and report["original_source"] == PARENT and report["compiler_sha256"] == COMPILER
         and report["linker_sha256"] == LINKER
         and report["all_inputs_unchanged"] is report["complete_objects_and_native_reproduced"] is True
         and report["complete_original_portable_source_object_stack_and_process_predicates_executed"] is True
         and report["complete_object_count"] == 44 and report["native_tool_processes"] == 90
         and report["default_flags"] == dict(deterministic_algorithms=False, fill_uninitialized_memory=True)
         and report["native_runtime_executed"] is report["actual_Torch_executed"] is False
         and report["historical_runtime_or_objects_reused"] is report["numerical_qualification_transferred"] is False
         and report["runtime_qualified"] is report["full_pytorch_rewrite_complete"] is False
         and report["public_qualification"] == "HOLD",
         "complete actual explicit-mode build report and original scope")
    cold, objects, images = [], [], []
    for label in ("cold-a", "cold-b"):
        fact, obj, image = cold_binding(application, label, source, manifest, units, inputs)
        cold.append(fact)
        objects.append(obj)
        images.append(image)
    need(objects[0] == objects[1] and images[0] == images[1]
         and report["native"] == identity(images[0])
         and [{key: value for key, value in row.items() if not key.startswith("original_complete_portable_")}
              for row in cold] == report["cold_builds"]
         and report["complete_source_admission"] == identity(inputs.read(application / "composed/source-admission.json"))
         and report["manifest"] == identity(inputs.read(application / "source/manifest.json")),
         "all88 objects, both whole native images and every reported cold-source field")
    expected_labels, expected_timeouts = ["compose", "partition", "cold-a", "cold-b"], [600, 600, 7200, 7200]
    need(len(report["processes"]) == 4, "complete four supervised construction stages")
    python = report["processes"][0]["argv"][0]
    compiler = application.parent / "toolchain/hepta-stack-budget/native/stack-module-compiler"
    linker = application.parent / "linker16/generator-session-linker-image16"
    expected_argv = [
        [python, "-I", "-S", "-B", str(ROOT / CONSTRUCTOR),
         "--parent", str(ROOT / PARENT_PATH), "--rng", str(ROOT / RNG_PATH),
         "--owners", str(ROOT / OWNER_PATH), "--output", str(application / "composed")],
        [python, "-I", "-S", "-B", str(ROOT / "tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py"),
         "--runtime", str(application / "composed/aggregate.hepta"), "--rng", str(ROOT / RNG_PATH),
         "--owners", str(ROOT / OWNER_PATH), "--name", PROFILE, "--prefix", PREFIX,
         "--output", str(application / "source")]]
    for label in ("cold-a", "cold-b"):
        expected_argv.append([python, "-I", "-S", "-B",
            str(ROOT / "tools/current_runtime/linker_image16_v1/portable.py"),
            "--manifest", str(application / "source/manifest.json"),
            "--source-root", str(application / "source"), "--compiler", str(compiler),
            "--linker", str(linker), "--output", str(application / label)])
    for row, label, timeout, argv in zip(report["processes"], expected_labels, expected_timeouts, expected_argv):
        directory = application / "processes" / label
        need(inputs.json(directory / "process.json") == row
             and row["label"] == label and row["timeout_seconds"] == timeout and row["argv"] == argv
             and row["started"] is True and type(row["pid"]) is int and row["pid"] > 0
             and row["exit_code"] == 0 and row["timed_out"] is False
             and row["stdout_EOF"] is row["stderr_EOF"] is True
             and row["cwd"] == str(ROOT)
             and identity(inputs.read(directory / "stdout.bin")) == row["stdout"]
             and inputs.read(directory / "stderr.bin") == b""
             and row["stderr"] == identity(b""),
             "all complete outer process receipts, argv and original declared deadlines")
    required = {str(ROOT / name) for name in builder.PINS}
    required.update((str(ROOT / BUILDER), str(Path(python).resolve(strict=True)),
                     str(ROOT / PARENT_PATH), str(compiler), str(linker)))
    need(set(report["complete_inputs"]) == required,
         "the entire actual builder input census with no omitted or extra entries")
    for path, fact in report["complete_inputs"].items():
        expected = {key: fact[key] for key in ("bytes", "sha256")}
        original = inputs.read(Path(path), expected)
        need(stat.S_IMODE(Path(path).stat().st_mode) == fact["mode"]
             and inputs.read(application / fact["path"], expected) == original
             and stat.S_IMODE((application / fact["path"]).stat().st_mode) == 0o400,
             "all complete original build inputs and immutable retained copies")
    return dict(schema="heptatorch.f32-explicit-modes.complete-runtime-admission.v1",
        functions=FUNCTIONS, source_sha256=CURRENT["sha256"], native_sha256=identity(images[0])["sha256"],
        paired_build_report=identity(inputs.read(candidate)), source_admission=identity(inputs.read(application / "composed/source-admission.json")),
        complete_original_source_restored=True, unchanged_original_functions=2439,
        complete_current_cold_builds=cold, complete_source_identity=identity(source),
        all88_objects_and_two_native_images_rechecked=True,
        complete_original_stack_and_process_predicates_rechecked=True,
        complete_inputs=inputs.recheck(), native_executed_by_admission=False,
        actual_Torch_executed_by_admission=False, historical_numerical_PASS_transferred=False)


def frozen_predicates():
    modules = dict(lifecycle.predicate_modules(), lifecycle=lifecycle,
        admission=lifecycle.admission, derive=derivation,
        frozen_lifecycle_admission=lifecycle.admission.core,
        current_acquire_image_admission=lifecycle.admission.current_core)
    return {name: derivation.assert_actual_module(module) for name, module in modules.items()}


def frozen_source_inverses():
    return dict(complete_current_source_derivations=qualification_source_inverses(),
                complete_original_six_inverses=derivation.derive_all(),
                complete_frozen_lifecycle_inverses=lifecycle.admission.successor_source_proof(),
                complete_CodeType_reference_stability=derivation.code_reference_stability(),
                complete_typed_constant_controls=derivation.code_constant_controls())


def producer_paths():
    return sorted({*lifecycle.admission.producer_paths(),
                   *(ROOT / relative for relative in PINS),
                   *(HERE / name for name in ("admission.py", "native.py", "replay.py", "negative.py", "collect.py", "reference_custody.py", "launch.py", "qualify.py", "qualification-edits.json")),
                   ROOT / PARENT_PATH, ROOT / RNG_PATH, ROOT / OWNER_PATH})


DEFAULT_MODE = dict(deterministic_algorithms=False, fill_uninitialized_memory=True, warn_only=False)


def query_abi(build):
    need(build["schema"] == "heptatorch.f32-explicit-modes.complete-runtime-admission.v1"
         and build["functions"] == FUNCTIONS and build["source_sha256"] == CURRENT["sha256"]
         and build["complete_original_source_restored"] is True
         and build["all88_objects_and_two_native_images_rechecked"] is True,
         "complete admitted current source before interpreting physical lifecycle observations")
    return dict(current_functions=FUNCTIONS, current_source=CURRENT, exact_parent=PARENT,
        source_admission=build["source_admission"], native_sha256=build["native_sha256"],
        complete_current_cold_builds=build["complete_current_cold_builds"],
        whole_original2440_source_restored=True, unchanged_original_functions=2439,
        old_backward_ABI_preserved=True, all_original_getter_and_reference_count_bodies_unchanged=True,
        explicit_modes_only_in_new_function_arguments=True, no_new_Owner_storage=True,
        default_factory_mode=DEFAULT_MODE, historical_numerical_qualification_transferred=False)


# These are unchanged process/custody helpers from the frozen lifecycle gate.
# They do not admit the old2440 image and do not transfer an old numerical result.
load = lifecycle.admission.load
sha = lifecycle.admission.sha
completed = lifecycle.admission.completed
current_binding = lifecycle.admission.current_binding
ORIGINAL_PINS = lifecycle.admission.ORIGINAL_PINS
bind = admit


DERIVATION_PARENT = "tests/acquire2440_f32_public_ad_lifecycle_v4"
DERIVATION_PARENTS = {
    "native.py": {
        "bytes": 8597,
        "sha256": "f9761f3e4ee17b7f8c34d7eaeb33f61821ec8021c4ac513afb12067bb565c22c"
    },
    "replay.py": {
        "bytes": 9482,
        "sha256": "4f0c5bca6f1ec54af8513363d6b00b024d569408e13228b9b94a876ea79cfe73"
    },
    "negative.py": {
        "bytes": 4521,
        "sha256": "a466978d1690d58ac24624a2b3cca3520e4fdff743519ad511123f35ff33dc07"
    },
    "collect.py": {
        "bytes": 6357,
        "sha256": "89669a0cdaa188eb7784dfec6b9d1dc0495ff6bd2c59898c3d951ff504a20e01"
    },
    "reference_custody.py": {
        "bytes": 10286,
        "sha256": "532f664f14ad7dce4b6cfc340352a213c7c3e278a14bfa417f9282ea1f81bdae"
    },
    "launch.py": {
        "bytes": 5441,
        "sha256": "d6e1b536f80b96f3ef26fde80d87547c206ca9bb539c987b70c5900890f2b7d1"
    }
}

def qualification_source_inverses():
    """Check each complete physical successor source against its frozen full parent."""
    ledger_path = HERE / "qualification-edits.json"
    ledger_raw, ledger_mode = complete_read(ledger_path)
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.f32-explicit-factory-default.complete-qualification-source.v1"
         and set(ledger["derived"]) == set(DERIVATION_PARENTS)
         and set(ledger["authored"]) == {"admission.py", "qualify.py"},
         "entire independently declared current source census")
    result = {}
    for name, expected in DERIVATION_PARENTS.items():
        old = ROOT / DERIVATION_PARENT / name
        original, old_mode = complete_read(old)
        current, new_mode = complete_read(HERE / name)
        row = ledger["derived"][name]
        need(row["original"] == expected == identity(original)
             and row["derived"] == identity(current), "complete frozen and current source identity")
        forward = original
        for edit in row["edits"]:
            before, after, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
            need(set(edit) == {"before", "after", "count"} and before and after and before != after
                 and type(count) is int and count > 0 and forward.count(before) == count,
                 "exact positive complete-source edit multiplicity")
            forward = forward.replace(before, after)
        need(forward == current, "every current successor source byte reconstructed")
        inverse = current
        for edit in reversed(row["edits"]):
            before, after, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
            need(inverse.count(after) == count, "exact full-source reverse multiplicity")
            inverse = inverse.replace(after, before)
        need(inverse == original and complete_read(old) == (original, old_mode)
             and complete_read(HERE / name) == (current, new_mode),
             "every original byte restored and both physical sources unchanged")
        result[name] = dict(original=expected, current=identity(current),
            complete_original_inverse=True, complete_edit_count=len(row["edits"]))
    authored = {}
    for name, expected in ledger["authored"].items():
        raw, mode = complete_read(HERE / name)
        need(identity(raw) == expected, "whole separately authored current source")
        ast.parse(raw, filename=str(HERE / name))
        need(complete_read(HERE / name) == (raw, mode), "authored source unchanged")
        authored[name] = expected
    need(complete_read(ledger_path) == (ledger_raw, ledger_mode), "entire source ledger unchanged")
    return dict(complete_ledger=identity(ledger_raw), derived=result, authored=authored,
        all_complete_current_source_bytes_bound=True, native_executed=False)

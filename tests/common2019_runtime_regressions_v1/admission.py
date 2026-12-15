"""Explicit current build and fresh-reference dependencies for original gates."""
import hashlib
import json
from pathlib import Path
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BUILD = "tests/common2019_runtime_regressions_v1/build_admission.py"
LEGACY = "tests/native_extensions_v2/inherited_fill.py"
DECIMAL = "tests/native_extensions_v3/inherited_decimal.py"
FRESH_SUPPORT = "tests/rankn_adview_common_v1/support.py"
FRESH_BINDING = "tests/rankn_adview_common_v1/reference_binding.py"
PINS = {
    BUILD: "22f0972bd9307176fbba70d4d6ca96f972d59319f5277e3291008500554497d5",
    LEGACY: "f44db1df16acab629af86c1908c5a705a010dd11610e96f53fcb12f847edfdb5",
    DECIMAL: "8fb29e51a914ab47e46d535d44c851560edc7c79e0f67694c8007234fa0e9233",
    "tests/native_extensions_v3/inherited_fill.py": "0f3b294b64c1fa867949c92811e1af00d3408d79f004bd5f9174cd1a43adc060",
    "tests/native_extensions_v1/inherited_decimal.py": "ee6fbad93a744031b4536b5b7876065374f49f4db13ba6b1430a10fa09ec2217",
    FRESH_SUPPORT: "53ba1ef8482692e1c73ecc8b0ed5cd3243de72e487990d9eb7f7b3e0026583b0",
    FRESH_BINDING: "d92dab5c39fbe3424e46e107a1c7425fe07d57db20b403430722cc13500eb626",
}
SOURCE_SHA = "0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
NATIVE_SHA = "babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c"
OBSERVATIONS_SHA = "2e318b8d6eaeb97315f0ff73f664b7d85480966cf01cd939190d426a3499299a"
MATRIX_SHA = "fccc0e1ce46e278e9c6cfa020dbc1edfb6f8861bf334fce6975b6ac6ba07ba0b"


def need(value, message):
    if not value:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(),
         "ordinary single-link source or evidence: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    need(all(getattr(before, key) == getattr(after, key) for key in fields),
         "stable complete input: " + str(path))
    return raw


def identity(path):
    raw = read(path)
    return dict(bytes=len(raw), sha256=sha(raw))


def document(raw):
    def unique(pairs):
        value = {}
        for key, item in pairs:
            need(key not in value, "unique JSON keys")
            value[key] = item
        return value
    return json.loads(raw, object_pairs_hook=unique)


def save(path, value):
    with Path(path).open("x") as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


def load(path, name, expected):
    raw = read(path)
    need(sha(raw) == expected, "whole original or current source pin: " + str(path))
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def pinned(root, relative, name):
    return load(Path(root) / relative, name, PINS[relative])


def current_inventory(root):
    root = Path(root).resolve(strict=True)
    need(HERE == root / "tests/common2019_runtime_regressions_v1",
         "execute this current adapter inside its declared repository")
    build = pinned(root, BUILD, "common_regressions_build_inventory")
    result = dict(build.current_inventory())
    paths = {root / name for name in PINS}
    for directory in (HERE, root / "tests/rankn_adview_common_v1"):
        paths.update(path for path in directory.rglob("*") if path.is_file())
    for path in sorted(paths):
        relative = str(path.relative_to(root))
        result[relative] = identity(path)
    need(all(result[name]["sha256"] == expected for name, expected in PINS.items()),
         "all explicitly selected original and current producers")
    return result


def bind(root, report, binary):
    module = pinned(root, BUILD, "common_regressions_current_build")
    before = module.current_inventory()
    result = module.bind_current(Path(report), Path(binary))
    need(result["functions"] == 2019 and result["source_sha256"] == SOURCE_SHA
         and result["native_sha256"] == NATIVE_SHA
         and result["complete_build_custody_rechecked"] is True
         and result["all_external_build_inputs_rechecked"] is True,
         "complete actual common2019 build and full source ancestry")
    need(module.current_inventory() == before, "all complete build-admission sources unchanged")
    return result


def retain(root, output, inventory):
    for name, row in inventory.items():
        source, destination = Path(root) / name, Path(output) / name
        need(identity(source) == row, "stable selected producer: " + name)
        destination.parent.mkdir(parents=True, exist_ok=True)
        with destination.open("xb") as stream:
            stream.write(read(source))
        need(identity(destination) == row, "whole retained selected producer: " + name)


def recheck_retained(root, output, inventory):
    for name, row in inventory.items():
        need(identity(Path(root) / name) == identity(Path(output) / name) == row,
             "every complete current and retained producer unchanged: " + name)


def definitions(module):
    return {name: value for name, value in module.__dict__.items()
            if isinstance(value, (types.FunctionType, type))}


def preserved(module, before, excluded=()):
    need(all(module.__dict__.get(name) is value for name, value in before.items() if name not in excluded),
         "every original function and class retains identity")


def fresh_reference(root, directory, original_reference):
    """Replace only old historical custody admission with actual fresh48 custody."""
    root, directory = Path(root).resolve(strict=True), Path(directory).resolve(strict=True)
    support = pinned(root, FRESH_SUPPORT, "common_regressions_fresh48_support")
    previous = sys.modules.get("support")
    sys.modules["support"] = support
    try:
        reader = pinned(root, FRESH_BINDING, "common_regressions_fresh48_binding")
    finally:
        if previous is None:
            sys.modules.pop("support", None)
        else:
            sys.modules["support"] = previous
    custody = reader.bind(directory)
    raw = read(directory / "reference/observations.jsonl")
    need(len(raw) == 1661133 and sha(raw) == OBSERVATIONS_SHA,
         "entire original full48 observation stream")
    # fixed() validates the original immutable capsule inputs; it does not
    # execute or fabricate the old historical custody process receipts.
    complete = original_reference.fixed()
    declaration = document(complete["verification_input"]["text"])
    entries = [entry for entry in declaration["full_body_manifest"]
               if Path(entry["name"]).name == "observations.jsonl"]
    need(len(entries) == 1, "one original complete fill48 observation body")
    original = entries[0]
    blob = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
    need(original["bytes"] == len(raw) and original["sha256"] == sha(raw)
         and original["git_blob_sha1"] == blob,
         "fresh48 equals every byte of the original matrix's own frozen observation body")
    rows = [document(line) for line in raw.splitlines()]
    need(len(rows) == 48 and [row["spec"]["index"] for row in rows] == list(range(48))
         and sum(len(row["fill_steps"]) for row in rows) == 112,
         "whole original ordered48 and every original112 fill call")
    need(sum(step["status"] == "SUCCESS" for row in rows for step in row["fill_steps"]) == 107
         and sum(step["status"] == "REJECTED" for row in rows for step in row["fill_steps"]) == 5,
         "all original successful and refused reference operations")
    return dict(schema="heptatorch.common2019-regressions.fresh48-admission.v1",
        status="PASS_FRESH_ORIGINAL48_REFERENCE_FOR_COMMON2019",
        cases=48, fill_calls=112, snapshots=1568,
        observations=identity(directory / "reference/observations.jsonl"),
        original_matrix_observation_manifest=original, actual_fresh_custody=custody,
        old_historical_custody_wrapper_executed=False,
        original_frozen_capsule_input_pins_rechecked=True,
        fresh48_actually_recollected=True, all_original48_observation_bytes_equal=True,
        prior_native_acceptance_inherited=False), rows

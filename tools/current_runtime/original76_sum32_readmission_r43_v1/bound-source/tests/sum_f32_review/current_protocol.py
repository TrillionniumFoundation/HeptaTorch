"""Exact current protocol binding for the complete frozen Sum17 fusion entry."""
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import sys

HERE = Path(__file__).resolve().parent
PINS = {'owned_gradient.py': {'bytes': 10692, 'sha256': 'af1f20cb6b5bdd01e2578f81d48ecb744068dfa56efb6214b72a8b9d9933a42e'}, 'current_error.py': {'bytes': 5231, 'sha256': 'd0f38cf308f12ebe3189f5dca140039c2ce74160b07ec3e784cebfba5be0cb59'}, 'CONTRACT.json': {'bytes': 122072, 'sha256': '4d2500302329a668ea77dd0deb0ab5be78ff1edd3a4aee68d6ffee8df8070167'}, 'SOURCE_PROOF.json': {'bytes': 5296, 'sha256': '405519784aa9a33f8843ac2839ac261d080187f3fba00e09d1018d9c981d4fd8'}, 'no-grad-source-inverse.json': {'bytes': 1170, 'sha256': 'd2e1289a0edbd6dd9f0bd12a38d82feb1a3022e7aa267a99ba862e2d2c65e4b8'}, 'Tensor.backward.py': {'bytes': 3482, 'sha256': '15bf1d07104d5adeaf75bdd5eeb41000f870dc3d1099d61811dcd57bf958c365'}}
READERS = {'allocation_controls.py': {'bytes': 11402, 'sha256': '29341dcf264c7449e32ae132aa879531462f48073845ad33274450a061e669f4'}, 'baseline/runtime.hepta': {'bytes': 2322513, 'sha256': 'b83a8346b162e12c5ed77e0287d626619a18f84bf7a1ab02a2514d30ae4295b4'}, 'cases.py': {'bytes': 4416, 'sha256': 'b43046f57884880be4c936826f9fd36e5d153ce19fb3f9b6f4355a56c01f9b16'}, 'cat-delta.json': {'bytes': 10975, 'sha256': 'cf90860307f8b4dac2d369371a0c23176f5e8d8fc1d050a7daf03eb4e6a8726d'}, 'common.py': {'bytes': 1786, 'sha256': '7784ea8a57ea02adac975a69f0aeccb825b87a51989608dfac710e97e223f2c7'}, 'controls.py': {'bytes': 4850, 'sha256': '5e10237b7fc7ae831adcfc9368c16f9b3db6590b091826bc7327a7f430f25b59'}, 'emit_cat.py': {'bytes': 5519, 'sha256': '2b4e162ca8cd1c8c4b27184ddf72ef7e0a35ec903ee918ce4d9223546d740248'}, 'native.py': {'bytes': 35016, 'sha256': '8599ede3bace8c41a0e62e6672b03b2b885247dcc099defb2227a45869432252'}, 'native_support.py': {'bytes': 20312, 'sha256': '5e0a66b1a45c469f6c80ec611ff49d26288230b736b6939f957cba8a7ad21ec1'}, 'owner_adapter.py': {'bytes': 7539, 'sha256': '4ef9545bb42dbc1ef5da603814a157163bed18418992d9b2489fd39378c3a4aa'}, 'reference.py': {'bytes': 13954, 'sha256': 'd00c56de5577b3d85433010a7163e125ab0d723432b8c014a0f4789811980fe7'}, 'sf_sum_f32.hepta': {'bytes': 3310, 'sha256': 'da9e19a49edfa40679d732f3873a805703bdf4ec1aebae6aa963c5aa1d585b4e'}, 'transition.json': {'bytes': 24286, 'sha256': 'fc102e38302708bbee94f7021071ee11875aeb28563dc07c26b890c68d09c840'}}
SOURCE = "5d582fd8071689102005a5e6bf3da3d7c0f80538e23956238986bacf8d937379"
IMAGE = "f84698a4747b14eaf27291c12f3149c23e3e27489748063d542fc14ab6236d31"
FIELDS = ("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")

def require(ok, message):
    if not ok:
        raise AssertionError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module

def admit(cfg):
    inputs = {}
    def read(path, expected=None):
        path = Path(path)
        before = path.lstat()
        require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(),
                "ordinary entire protocol input")
        physical = {key: getattr(before, key) for key in FIELDS}
        raw = path.read_bytes()
        require(physical == {key: getattr(path.lstat(), key) for key in FIELDS},
                "complete protocol input nine-field stability")
        row = dict(path=str(path), bytes=len(raw), sha256=sha(raw),
                   mode=stat.S_IMODE(before.st_mode), physical=physical)
        if expected is not None:
            require(all(row[key] == value for key, value in expected.items()),
                    "complete protocol input identity " + str(path))
        require(str(path) not in inputs or inputs[str(path)] == row, "protocol input changed")
        inputs[str(path)] = row
        return raw
    read(Path(__file__).resolve())
    folder = HERE / "current_protocol_v1"
    assets = {name: read(folder / name, pin) for name, pin in PINS.items()}
    contract = json.loads(assets["CONTRACT.json"])
    proof = json.loads(assets["SOURCE_PROOF.json"])
    require(contract["status"] == "CLASSIFIED_NO_NATIVE_PATCH"
            and contract["source_or_reference_values_changed"] is False
            and proof["status"] == "PASS_SOURCE_ONLY_NOT_EXECUTED"
            and proof["all_original_driver_and_boolean_predicates_retained"] is True,
            "complete previously reviewed source contracts, without numerical credit")
    require(cfg["expected_source_sha256"] == SOURCE and cfg["expected_native_sha256"] == IMAGE,
            "only exact admitted f846 source and native image")
    source = read(cfg["source"], dict(bytes=contract["runtime"]["f846"]["bytes"], sha256=SOURCE))
    read(cfg["binary"], dict(sha256=IMAGE))
    read(cfg["build_report"], dict(sha256=cfg["expected_build_sha256"]))
    actual_reference = read(cfg["reference"], {key:contract["reference"][key] for key in ("bytes","sha256")})
    require(cfg["expected_reference_sha256"] == sha(actual_reference), "same complete actual Torch reference")
    function_matches = list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\n.*?^end\n", source, re.M|re.S))
    functions = {m.group(1).decode():m.group() for m in function_matches}
    require(len(functions) == len(function_matches) == 3950, "complete actual source function inventory")
    for name, row in proof["source_functions"]["f846"].items():
        require(len(functions[name]) == row["bytes"] and sha(functions[name]) == row["sha256"],
                "whole current owned-reference function " + name)
    inverse = json.loads(assets["no-grad-source-inverse.json"])
    current = functions["dtype_original_partial_admit"]
    require(len(current) == inverse["current"]["bytes"] and sha(current) == inverse["current"]["sha256"],
            "complete current no-gradient source function")
    restored = current
    for edit in reversed(inverse["edits"]):
        before, after = edit["before"].encode(), edit["after"].encode()
        require(edit["count"] == 1 and restored.count(after) == 1, "unique whole no-gradient inverse")
        restored = restored.replace(after, before, 1)
    require(len(restored) == inverse["original"]["bytes"] and sha(restored) == inverse["original"]["sha256"],
            "entire original no-gradient source function restored")
    forward = restored
    for edit in inverse["edits"]:
        before, after = edit["before"].encode(), edit["after"].encode()
        require(forward.count(before) == 1, "unique whole no-gradient forward derivation")
        forward = forward.replace(before, after, 1)
    require(forward == current, "complete no-gradient source forward equality")
    reader_root = Path(cfg["reader_directory"])
    members = {str(p.relative_to(reader_root)) for p in reader_root.rglob("*") if p.is_file()}
    require(members == set(READERS) and len(members) == 13, "entire unchanged original reader package")
    for rel, expected in READERS.items():
        read(reader_root / rel, expected)
    reference_before = contract["reference"]
    reference_after = inputs[str(Path(cfg["reference"]))]
    contract["reference"] = reference_after
    contract["source_contract_sha256"] = sha(assets["CONTRACT.json"])
    def recheck():
        for path, row in list(inputs.items()):
            read(path, row)
    source_proof = dict(status="PASS_EXACT_CURRENT_PROTOCOL_SOURCE_ONLY",
        source_sha256=SOURCE, native_sha256=IMAGE, complete_function_count=3950,
        full_no_grad_function_inverse=inverse,
        all_original13_reader_files_byte_identical=True,
        source_contract_sha256=contract["source_contract_sha256"],
        original_reference_record=reference_before, actual_reference_record=reference_after,
        reference_bytes_unchanged=True, original_no_grad_semantic_category=5,
        required_native_raw_error_status=12, native_executed=False)
    return contract, source_proof, inputs, read, recheck

def run(native, cfg):
    if cfg["prepare_only"]:
        return native.main()
    contract, proof, inputs, read, recheck = admit(cfg)
    require(Path(native.__file__).resolve() == (Path(cfg["reader_directory"])/"native.py").resolve(),
            "same exact original reader module selected")
    before_bindings = dict(native.Driver.__dict__)
    original_methods = {name: getattr(native.Driver, name) for name in ("__init__","tensor","issue")}
    folder = HERE / "current_protocol_v1"
    owned_module = load(folder/"owned_gradient.py", "sum17_complete_entry_owned_gradient")
    error_module = load(folder/"current_error.py", "sum17_complete_entry_error_category")
    owned = owned_module.install(native)
    mappings = error_module.install(native, contract)
    try:
        result = native.main()
    finally:
        for name, method in original_methods.items():
            setattr(native.Driver, name, method)
        require(dict(native.Driver.__dict__) == before_bindings,
                "entire original Driver method binding inverse")
    require(len(mappings) == 17 and sorted(x["case_index"] for x in mappings) == list(range(17)),
            "all seventeen exact no-gradient error bindings")
    require(len(owned) == 17 and sorted(x["case"] for x in owned) == ["case-%02d"%i for i in range(17)],
            "all seventeen exact already-held gradient observation bindings")
    recheck()
    report = dict(status="PASS_CURRENT_PROTOCOL_BINDING_ALL_ORIGINAL17",
        original_reader_exit=result, original_no_grad_reference_category_unchanged=True,
        actual_native_raw_status12_retained=True, original_method_binding_inverse_exact=True,
        reference_rebinding=proof, mappings=mappings, owned_observations=owned,
        original_source_and_comparison_files_changed=False, all_inputs_bytes_and9fields_unchanged=True,
        original35_qualified=False, inputs=inputs)
    raw = (json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+chr(10)).encode()
    path = Path(cfg["output"])/"current-protocol-bindings.json"
    with path.open("xb") as stream:
        require(stream.write(raw) == len(raw), "complete actual protocol bindings")
    require(path.read_bytes() == raw, "whole protocol binding output readback")
    return result

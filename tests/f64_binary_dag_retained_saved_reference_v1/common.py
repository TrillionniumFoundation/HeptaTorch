"""Exact reference-only sources; no HIA image admission or replacement custody."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASIS = ROOT / ".fixed-torch-basis"
CONTRACT = ROOT / "tools/f64_binary_dag_retained_saved_reference_v1/contract.json"
FIXED_PUBLICATION = "0597247e0f8b606d5de68a4c2769cb1db875c846"
F_PIN = {"bytes": 9931, "sha256": "369c4d1b6572d980123e26a0ce728c8de08d1b523f7aaddf93a3feda6791fc7d"}
G_PIN = {"bytes": 3791, "sha256": "b47734b600809793c12d5ce3ad1c6b8ba8192d870572d37a32eff812f0bf5cec"}


def bootstrap(path, pin, name):
    raw = path.read_bytes()
    if (path.resolve(strict=True) != path or
            dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest()) != pin):
        raise ValueError("exact complete original reference helper")
    value = importlib.util.module_from_spec(importlib.util.spec_from_file_location(name, path))
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    if path.read_bytes() != raw:
        raise ValueError("original helper changed through import")
    return value


F = bootstrap(BASIS / "tests/main3908_cumsum_autograd_f32_v1/forward224/common.py",
              F_PIN, "deep_saved_original_pure_forward_common")
G = F.bootstrap(BASIS / "tests/main3908_exp_public48_v1/common.py",
                G_PIN, "deep_saved_original_physical_common")
need, identity, decode, environment, save = (
    F.need, F.identity, F.decode, F.environment, F.save)
check_process = F.check_process


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def error(exc):
    return dict(type=type(exc).__name__, message=str(exc),
                complete_traceback="".join(traceback.format_exception(type(exc), exc, exc.__traceback__)))


def pair(pin):
    need(type(pin) is dict and type(pin.get("bytes")) is int and pin["bytes"] >= 0
         and type(pin.get("sha256")) is str and len(pin["sha256"]) == 64,
         "complete source identity")
    return {name: pin[name] for name in ("bytes", "sha256")}


def bind_source(inputs, root, pin):
    path = G.relative(root, pin["path"])
    raw = inputs.bind(path, pair(pin))
    need(hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()
         == pin["blob_sha"], "complete physical Git source identity")
    return path, raw


def check_private_reference_successor(env):
    d = env["declaration"]
    bridge = d["private_reference_successor"]
    expected_original = {"path": "tests/main3908_cumsum_autograd_f32_v1/public/private_reference.py", "blob_sha": "ff5f4eb33a672b33b258a35b85bdfbe6e60b8b66", "bytes": 6860, "sha256": "de03220a969f9799c41465351dc82be5ef52253813f64266a8546a6b876d2f62"}
    need(bridge["schema"] == "heptatorch.fixed-reference.explicit-private-cache-successor.v1" and
         bridge["original"] == expected_original and
         bridge["current"]["path"] == d["entry_points"]["private_reference"] ==
             "tests/f64_binary_dag_retained_saved_reference_v1/private_reference_cache.py" and
         bridge["initial_environment_unchanged"] is True and
         bridge["all_original_process_fields_compared"] is True and
         bridge["original_eleven_predicates_unchanged"] is True,
         "exact whole isolated reference successor and original environment predicates")
    _, before = bind_source(env["inputs"], BASIS, bridge["original"])
    _, after = bind_source(env["inputs"], ROOT, bridge["current"])
    need(sum(pin == bridge["current"] for pin in d["production_files"]) == 1,
         "one complete current private reference source")
    text = after.decode("utf-8")
    edits = bridge["complete_edits"]
    need(type(edits) is list and len(edits) == 9,
         "complete finite private reference successor inverse")
    for edit in reversed(edits):
        need(type(edit) is dict and set(edit) == {"label", "offset", "before", "after"} and
             type(edit["offset"]) is int and edit["offset"] >= 0 and
             type(edit["before"]) is str and type(edit["after"]) is str and edit["after"],
             "complete unique private reference edit")
        at = edit["offset"]
        need(text[at:at + len(edit["after"])] == edit["after"],
             "exact current private reference inverse span")
        text = text[:at] + edit["before"] + text[at + len(edit["after"]):]
    need(text.encode("utf-8") == before,
         "entire immutable original private reference restored")
    protocol = d["process_contract"]
    need(protocol["private_reference"] == bridge["current"]["path"] and
         protocol["immutable_original_private_reference"] == bridge["original"] and
         protocol["initial_environment"] == {"PATH": "/bin:/usr/bin", "LANG": "C.UTF-8",
                                             "LC_ALL": "C.UTF-8"} and
         protocol["declared_child_updates"] == {"ATEN_CPU_CAPABILITY": "avx2",
             "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"} and
         protocol["declared_child_output_relative_updates"] ==
             {"TORCHINDUCTOR_CACHE_DIR": "private-reference-custody/torchinductor-cache"},
         "exact initial three fields, original four updates and one private output role")


def sources(contract_sha256, reference=False):
    environment(torch=reference)
    need(ROOT.resolve(strict=True) == ROOT and BASIS.resolve(strict=True) == BASIS
         and BASIS.parent == ROOT and ROOT != BASIS, "two explicit real source roots")
    need(type(contract_sha256) is str and len(contract_sha256) == 64,
         "explicit complete oracle declaration digest")
    inputs = F.Inputs(G)
    raw = inputs.bind(CONTRACT, contract_sha256)
    value = decode(raw)
    need(value["schema"] == "heptatorch.f64-binary-deep-saved.fixed-reference-contract.v1"
         and value["status"] == "SOURCE_BOUND_REFERENCE_EXECUTION_PENDING"
         and value["fixed_reference_publication"] == FIXED_PUBLICATION
         and value["fixed_torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and value["timeout_seconds"] == 600
         and value["population"] == dict(graphs=2, uninstrumented=2, hook_companions=2,
                                         total_observations=4)
         and value["native_execution_enabled"] is False
         and value["HIA_qualification_granted"] is False
         and value["original_eleven_predicates_unchanged"] is True,
         "strict reference-only declaration without native qualification")
    for label, root in (("basis_files", BASIS), ("production_files", ROOT)):
        pins = value[label]
        need(type(pins) is list and pins and
             [p["path"] for p in pins] == sorted(set(p["path"] for p in pins)),
             "complete unique sorted immutable source roles")
        for pin in pins:
            bind_source(inputs, root, pin)
    env = dict(producer=BASIS, source_root=ROOT, G=G, inputs=inputs,
               declaration=value, contract=identity(raw), contract_sha256=contract_sha256)
    for role in ("observer", "worker", "runner", "source_checker", "common", "private_reference"):
        path = G.relative(ROOT, value["entry_points"][role])
        need(sum(path == G.relative(ROOT, pin["path"]) for pin in value["production_files"]) == 1,
             "one actual complete source for each oracle role")
    need(G.relative(ROOT, value["entry_points"]["common"]) == Path(__file__).resolve(),
         "actual current common body is bound")
    check_private_reference_successor(env)
    return env


def module(env, path, name):
    path = Path(path).absolute()
    if path.is_relative_to(BASIS):
        root, rows = BASIS, env["declaration"]["basis_files"]
    else:
        need(path.is_relative_to(ROOT), "module belongs to declared source roots")
        root, rows = ROOT, env["declaration"]["production_files"]
    relative = path.relative_to(root).as_posix()
    pins = [pin for pin in rows if pin["path"] == relative]
    need(len(pins) == 1, "exact declared complete module path")
    bind_source(env["inputs"], root, pins[0])
    return G.module(path, name, pair(pins[0]))


def modules(env):
    d = env["declaration"]
    return dict(
        observer=module(env, ROOT / d["entry_points"]["observer"], "deep_saved_reference_observer"),
        private=module(env, ROOT / d["entry_points"]["private_reference"],
                       "deep_saved_explicit_cache_private_reference"),
        supervisor=module(env, BASIS / "tests/current_runtime_process.py",
                          "deep_saved_original_process_supervisor"),
        verifier=module(env, BASIS / "tests/rankn_float_copysign_v1/reference_environment.py",
                        "deep_saved_original_private_environment"),
    )


def recorded_inputs(env, rows):
    need(type(rows) is dict and rows, "entire worker source and process-input custody")
    for path, wanted in rows.items():
        _, actual = G.read(Path(path), wanted["identity"])
        need(F.canonical(actual) == F.canonical(wanted),
             "every whole worker input and original physical field is unchanged")
        env["inputs"].bind(Path(path), wanted["identity"])


def save_exact(path, value):
    raw = encode(value)
    F.write(path, raw)
    need(decode(path.read_bytes()) is not None and path.read_bytes() == raw,
         "complete strict JSON bytes read back")
    return identity(raw)

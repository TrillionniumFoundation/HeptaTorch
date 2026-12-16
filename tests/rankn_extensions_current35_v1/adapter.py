"""Explicit 2434 identities; the complete original Current35 numerical gates remain fixed."""
import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = ROOT / "tests/common2019_original35_v1"
PINS = ROOT / "tests/triangle_write_views_current35_v1/original-inputs.json"
sys.path.insert(0, str(ROOT / "tests"))
from rankn_extensions_current35_v1 import contract, image
utility = image.base
CONFIG = None

NEW_BIND = b'''def bind_build(directory, expected, inputs):
    """Rebind every actual single2434 build input and its complete source ancestry."""
    directory = Path(directory).resolve(strict=True)
    admitted = EXACT_PROFILE.admit_build(directory, inputs.bind, expected)
    require(admitted["source_sha256"] == SOURCE and admitted["native_sha256"] == IMAGE
            and admitted["functions"] == 2434 and len(admitted["units"]) == 44,
            "complete actual2434 source and all44 freshly compiled native units")
    source = inputs.bind(directory / "runtime.hepta", SOURCE)
    inputs.bind(directory / "heptatorch", IMAGE)
    matches = FUNCTION.findall(source)
    bodies = {name.decode(): body for body, name in matches}
    require(len(bodies) == len(matches) == 2434, "every unique complete actual2434 source body")
    raw = inputs.bind(directory / "build.json", expected)
    built = dict(admitted, units=44, units_planned=44,
                 complete_core_bodies_matched=len(bodies), actual_build_sha256=sha(raw),
                 original35_runtime_qualified_by_build_admission=False,
                 complete_exact2434_build_rechecked=True,
                 complete_exact2434_parent_source_inverse_rechecked=True,
                 complete_exact2434_child_source_inverses_rechecked=True,
                 candidate_paired_build_qualified=False)
    return built, bodies
'''


def original(name):
    pins = json.loads(utility.read(PINS))
    pin = pins[name]
    raw = utility.read(OLD / name, pin["sha256"])
    utility.need(utility.identity(raw) == pin, "whole exact original Current35 source")
    return raw


def derive(kind):
    raw = original(kind + ".py")
    if kind == "binding":
        edits = [
            (b"0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6", image.SOURCE.encode(), 1, "actual2434 source"),
            (b"babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c", image.IMAGE.encode(), 1, "actual2434 ELF"),
            (utility.function_span(raw, "bind_build"), NEW_BIND.rstrip(b"\n"), 1,
             "complete freshly rechecked single2434 source/native custody and original paired2414 ancestry"),
        ]
        allowed = {"bind_build"}
    elif kind == "admission":
        edits = [(b"FUNCTIONS, UNITS = 2019, 37", b"FUNCTIONS, UNITS = 2434, 44", 1,
                  "only actual image metadata; all original report qualifiers unchanged")]
        allowed = set()
    elif kind == "source":
        edits = [
            (b'CONTRACT = Path(__file__).with_name("source-contract.json")', b'CONTRACT = EXACT_CONTRACT', 1, "explicit whole inverted2434 source contract"),
            (contract.OLD_SHA.encode(), contract.NEW_SHA.encode(), 1, "whole reviewed2434 source contract identity"),
            (b'contract["functions"] == 2019', b'contract["functions"] == 2434', 1, "complete actual source census"),
            (b'contract["units"] == 37', b'contract["units"] == 44', 1, "complete actual cold unit census"),
            (b'build["complete_build_custody_rechecked"]', b'build["complete_exact2434_build_rechecked"]', 1, "name the actual single2434 custody"),
            (b'build["complete_parent_and_original_source_inverses_rechecked"]', b'build["complete_exact2434_parent_source_inverse_rechecked"]', 1, "whole2431 and paired2414 source inverses"),
            (b'build["complete_child_source_inverses_rechecked"]', b'build["complete_exact2434_child_source_inverses_rechecked"]', 1, "whole actual read-only repair inverse"),
        ]
        allowed = {"reviewed"}
    elif kind == "observer":
        edits = [
            (b'NAME = "common2019-original35-F32-ViewInfo-Saved"', b'NAME = "readonly2434-original35-F32-ViewInfo-Saved"', 1, "explicit selected runtime profile"),
            (b'Path(__file__).with_name("source-contract.json")', b'EXACT_CONTRACT', 2, "bind actual whole reviewed source contract"),
            (b'Path(__file__).with_name("source.py").resolve()', b'EXACT_SOURCE_DERIVATION', 1, "bind every executed source-admission byte"),
            (b'Path(__file__).with_name("binding.py").resolve()', b'EXACT_BINDING_DERIVATION', 1, "bind every executed build-admission byte"),
            (b'"current_identity_adapter": Path(__file__).resolve()', b'"current_identity_adapter": EXACT_OBSERVER_DERIVATION', 1, "bind every executed observer adapter byte"),
            (b'    state = source_tag(bodies, "init_state", "state_header")',
             b'    require(sha(bodies["state_header"]) == "53f91fb22e2363dc607c2d8a9a1b343e2875b3b4540be72f8035b82a06680c86"\n'
             b'            and sha(bodies["ua2019_state_header"]) == "2d8c85f0b97bb4011655115a512e6079319913caf6f1e9a7b2a5f92488e65cbb",\n'
             b'            "whole unchanged actual wrapper and delegated original checker")\n'
             b'    state = source_tag(bodies, "init_state", "ua2019_state_header")', 1,
             "original tag predicate on the byte-pinned delegated checker"),
        ]
        allowed = {"configure"}
    elif kind == "run":
        edits = [
            (b'from verify_migration import verify', b'from rankn_extensions_current35_v1.adapter import verify', 1, "whole original and actual source inverses"),
            (b"package = ROOT / 'tests/common2019_original35_v1'", b"package = ROOT / 'tests/rankn_extensions_current35_v1'", 1, "explicit current image wrappers"),
            (b"        common = [\n", b"        common = [\n            '--admission-config', str(EXACT_CONFIG),\n", 1, "same explicit configuration in all three original phases"),
        ]
        allowed = {"main"}
    elif kind == "worker":
        edits = [(b'from verify_migration import verify', b'from rankn_extensions_current35_v1.adapter import verify', 1, "all original and current whole source inverses")]
        allowed = {"main"}
    else:
        raise ValueError("explicit original gate kind required")
    body, proof = utility.edited(raw, edits, allowed_functions=allowed)
    proof.update(schema="heptatorch.readonly2434.current35.whole-source-inverse.v1", gate=kind,
                 source_sha256=image.SOURCE, native_sha256=image.IMAGE,
                 original_numerical_owner_error_transition_or_control_predicates_changed=False,
                 original_cases=35, original_frames=6344, original_positive_controls=4,
                 original_negative_controls=18, inherited_PASS_transferred=False)
    return body, proof


def planned():
    files = {}
    for kind in ("binding", "admission", "source", "observer", "run", "worker"):
        body, proof = derive(kind)
        files["current35-" + kind + "-derived.py"] = body
        files["current35-" + kind + "-inverse.json"] = image.json_bytes(proof)
    body, proof = contract.derive()
    files["current35-contract-derived.py"] = body
    files["current35-contract-inverse.json"] = image.json_bytes(proof)
    return files


def verify():
    utility.need(CONFIG is not None, "explicit current2434 admission installed")
    for name in json.loads(utility.read(PINS)):
        original(name)
    old = utility.load(OLD / "verify_migration.py", "readonly2434_original_current35_inverse")
    cfg = json.loads(utility.read(CONFIG))
    source = utility.read(Path(cfg["build_directory"]) / "runtime.hepta", image.SOURCE)
    return dict(status="PASS_WHOLE_CURRENT35_AND_READONLY2434_SOURCE_ADMISSION_INVERSES",
                original=old.verify(), contract=contract.verify(source, utility),
                derivations={kind: derive(kind)[1] for kind in
                             ("binding", "admission", "source", "observer", "run", "worker")},
                numerical_or_Owner_comparator_changed=False, native_executed=False, Torch_executed=False)


def install(config_path):
    global CONFIG
    CONFIG = Path(config_path).resolve(strict=True)
    cfg = json.loads(utility.read(CONFIG))
    utility.need(cfg["schema"] == image.CONFIG_SCHEMA and cfg["image_admission"] == image.KIND
                 and Path(cfg["original_repository"]).resolve(strict=True) == ROOT,
                 "same explicit profile in one independent frozen source tree")
    directory = Path(cfg["derivations_directory"]).resolve(strict=True)
    for name, raw in planned().items():
        pin = cfg["executed_derivations"][name]
        path = Path(pin["path"]).resolve(strict=True)
        utility.need(path == directory / name and utility.identity(raw) == {k: pin[k] for k in ("bytes", "sha256")}
                     and utility.read(path, pin["sha256"]) == raw
                     and cfg["producers"][str(path)] == utility.identity(raw),
                     "all entire executed2434 derivations rebound")
    profile = image.Profile(CONFIG)
    body, unused = derive("binding")
    utility.module(body, OLD / "binding.py", "binding", dict(EXACT_PROFILE=profile))
    body, unused = derive("admission")
    utility.module(body, OLD / "admission.py", "admission")
    utility.module(original("constructor_transition.py"), OLD / "constructor_transition.py", "constructor_transition")
    body, unused = derive("source")
    utility.module(body, OLD / "source.py", "source", dict(EXACT_CONTRACT=HERE / "source-contract.json"))
    body, unused = derive("observer")
    utility.module(body, OLD / "observer.py", "observer", dict(EXACT_CONTRACT=HERE / "source-contract.json",
                   EXACT_SOURCE_DERIVATION=directory / "current35-source-derived.py",
                   EXACT_BINDING_DERIVATION=directory / "current35-binding-derived.py",
                   EXACT_OBSERVER_DERIVATION=directory / "current35-observer-derived.py"))
    verify()
    return CONFIG


def entry(kind):
    p = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    p.add_argument("--admission-config", type=Path, required=True)
    a, rest = p.parse_known_args()
    utility.need(__debug__ and sys.flags.dont_write_bytecode and not sys.flags.optimize,
                 "original assertions enabled without bytecode writes")
    config = install(a.admission_config)
    body, unused = derive(kind)
    module = utility.module(body, HERE / (kind + ".py"), "readonly2434_current35_" + kind,
                            dict(EXACT_CONFIG=config))
    sys.argv = [str(HERE / (kind + ".py"))] + rest
    return module.main()

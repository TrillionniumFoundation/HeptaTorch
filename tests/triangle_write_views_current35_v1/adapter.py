"""Whole inverse admission adapters for the unchanged current35 live-Torch gate."""
import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = ROOT / "tests/common2019_original35_v1"
sys.path.insert(0, str(ROOT / "tests"))
from triangle_write_views_base270_v1 import adapter as base270
from triangle_write_views_current35_v1 import contract
image, utility = base270.image, base270.image.base
CONFIG = None

def original(name):
    pins = json.loads(utility.read(HERE / "original-inputs.json"))
    pin = pins[name]
    raw = utility.read(OLD / name, pin["sha256"])
    utility.need(utility.identity(raw) == pin, "whole exact original current35 source")
    return raw

def derive(kind):
    raw = original(kind + ".py")
    if kind == "binding":
        old = utility.function_span(raw, "bind_build")
        new = base270.NEW_BIND.rstrip(b"\n").replace(
            b"original35_runtime_qualified_by_build_admission=False)",
            b"original35_runtime_qualified_by_build_admission=False,\n"
            b"                 complete_exact2350_paired_build_rechecked=True,\n"
            b"                 complete_exact2350_parent_source_inverse_rechecked=True,\n"
            b"                 complete_exact2350_child_source_inverses_rechecked=True)")
        edits = [(b"0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6", image.SOURCE.encode(), 1, "exact2350 source"),
                 (b"babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c", image.IMAGE.encode(), 1, "exact2350 ELF"),
                 (old, new, 1, "strict same-run original complete paired2350 reader and all its source inverses")]
        allowed = {"bind_build"}
    elif kind == "source":
        edits = [(b'CONTRACT = Path(__file__).with_name("source-contract.json")', b'CONTRACT = EXACT_CONTRACT', 1, "explicit fully inverted2350 source contract"),
                 (contract.OLD_SHA.encode(), contract.NEW_SHA.encode(), 1, "complete declared2350 contract identity"),
                 (b'contract["functions"] == 2019', b'contract["functions"] == 2350', 1, "actual source function count"),
                 (b'contract["units"] == 37', b'contract["units"] == 42', 1, "actual complete cold unit count"),
                 (b'build["complete_build_custody_rechecked"]', b'build["complete_exact2350_paired_build_rechecked"]', 1, "name the actual new image custody scope"),
                 (b'build["complete_parent_and_original_source_inverses_rechecked"]', b'build["complete_exact2350_parent_source_inverse_rechecked"]', 1, "state the complete provided2330-to2350 source inverse without claiming historical cold reconstructions"),
                 (b'build["complete_child_source_inverses_rechecked"]', b'build["complete_exact2350_child_source_inverses_rechecked"]', 1, "state the exact two new cold child source inverses")]
        allowed = {"reviewed"}
    elif kind == "observer":
        edits = [(b'NAME = "common2019-original35-F32-ViewInfo-Saved"', b'NAME = "exact2350-original35-F32-ViewInfo-Saved"', 1, "explicit actual profile identity"),
                 (b'Path(__file__).with_name("source-contract.json")', b'EXACT_CONTRACT', 2, "bind the actual new complete contract"),
                 (b'Path(__file__).with_name("source.py").resolve()', b'EXACT_SOURCE_DERIVATION', 1, "bind every executed source-admission byte"),
                 (b'Path(__file__).with_name("binding.py").resolve()', b'EXACT_BINDING_DERIVATION', 1, "bind every executed build-admission byte"),
                 (b'"current_identity_adapter": Path(__file__).resolve()', b'"current_identity_adapter": EXACT_OBSERVER_DERIVATION', 1, "bind every executed observer adapter byte"),
                 (b'    state = source_tag(bodies, "init_state", "state_header")',
                  b'    require(sha(bodies["state_header"]) == "53f91fb22e2363dc607c2d8a9a1b343e2875b3b4540be72f8035b82a06680c86"\n'
                  b'            and sha(bodies["ua2019_state_header"]) == "2d8c85f0b97bb4011655115a512e6079319913caf6f1e9a7b2a5f92488e65cbb",\n'
                  b'            "exact actual2350 wrapper and delegated original checker")\n'
                  b'    state = source_tag(bodies, "init_state", "ua2019_state_header")', 1, "original tag predicate on the byte-pinned actual delegated checker")]
        allowed = {"configure"}
    elif kind == "run":
        edits = [(b'from verify_migration import verify', b'from triangle_write_views_current35_v1.adapter import verify', 1, "whole original and new source inverses"),
                 (b"package = ROOT / 'tests/common2019_original35_v1'", b"package = ROOT / 'tests/triangle_write_views_current35_v1'", 1, "actual explicit image wrappers"),
                 (b"        common = [\n", b"        common = [\n            '--admission-config', str(EXACT_CONFIG),\n", 1, "same explicit configuration in all three original child phases")]
        allowed = {"main"}
    elif kind == "worker":
        edits = [(b'from verify_migration import verify', b'from triangle_write_views_current35_v1.adapter import verify', 1, "all original and actual new whole source inverses")]
        allowed = {"main"}
    body, proof = utility.edited(raw, edits, allowed_functions=allowed)
    proof.update(schema="heptatorch.exact2350.current35.whole-source-inverse.v1", gate=kind,
        source_sha256=image.SOURCE, native_sha256=image.IMAGE,
        original_numerical_owner_error_transition_or_control_predicates_changed=False,
        original_cases=35, original_frames=6344, original_positive_controls=4, original_negative_controls=18,
        inherited_PASS_transferred=False)
    return body, proof

def planned():
    files = dict(base270.planned())
    for kind in ("binding", "source", "observer", "run", "worker"):
        body, proof = derive(kind)
        files["current35-" + kind + "-derived.py"] = body
        files["current35-" + kind + "-inverse.json"] = image.json_bytes(proof)
    return files

def verify():
    utility.need(CONFIG is not None, "explicit current35 admission is installed")
    old = utility.load(OLD / "verify_migration.py", "exact2350_original_current35_inverse")
    cfg = json.loads(utility.read(CONFIG))
    source = utility.read(Path(cfg["build_directory"]) / "runtime.hepta", image.SOURCE)
    return dict(status="PASS_WHOLE_CURRENT35_AND_EXACT2350_SOURCE_ADMISSION_INVERSES",
        original=old.verify(), contract=contract.verify(source, utility),
        derivations={kind: derive(kind)[1] for kind in ("binding", "source", "observer", "run", "worker")},
        numerical_or_Owner_comparator_changed=False, native_executed=False, Torch_executed=False)

def install(config_path):
    global CONFIG
    CONFIG = base270.install(config_path)
    cfg = json.loads(utility.read(CONFIG))
    directory = Path(cfg["derivations_directory"]).resolve(strict=True)
    for name, raw in planned().items():
        pin = cfg["executed_derivations"][name]
        path = Path(pin["path"]).resolve(strict=True)
        utility.need(path == directory / name and utility.identity(raw) == {k: pin[k] for k in ("bytes", "sha256")} and
                     utility.read(path, pin["sha256"]) == raw and cfg["producers"][str(path)] == utility.identity(raw), "all entire executed current35 derivations rebound")
    import binding
    profile = binding.EXACT_PROFILE
    body, unused = derive("binding")
    utility.module(body, OLD / "binding.py", "binding", dict(EXACT_PROFILE=profile))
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
    utility.need(__debug__ and sys.flags.dont_write_bytecode and not sys.flags.optimize, "original assertions remain enabled")
    config = install(a.admission_config)
    body, unused = derive(kind)
    module = utility.module(body, HERE / (kind + ".py"), "exact2350_current35_" + kind, dict(EXACT_CONFIG=config))
    sys.argv = [str(HERE / (kind + ".py"))] + rest
    return module.main()

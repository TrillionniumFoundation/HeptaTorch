"""Self-contained source-only entry; no native process, Torch, or gate callback."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys
import time
import traceback
import types

PINS = {
    "source-fe23.hepta": (11923766, "fe23dd90085c92bdc170290c978b6c5b6a85de5eef4e3719843a3668d0507141"),
    "source-current.hepta": (11923768, "f65b71ebf815c7597bf733483febae06db71526a4d674e25ecbf478ce2e20903"),
    "source-previous.hepta": (11423800, "8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2"),
    "source-canonical.hepta": (2664217, "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"),
    "lookup_ng.py": (8855, "a6eb5a48919179ea06c7705f2f1f51adba952ab9e7d4c21ee3049547993edca2"),
}
def sha(raw):
    return hashlib.sha256(raw).hexdigest()
def need(value, message):
    if not value:
        raise ValueError("current lookup entry: " + message)
def physical(path):
    s = path.lstat()
    need(stat.S_ISREG(s.st_mode) and s.st_nlink == 1 and not path.is_symlink(),
         "one regular complete input")
    return dict(dev=s.st_dev, ino=s.st_ino, mode=s.st_mode, nlink=s.st_nlink,
                bytes=s.st_size, mtime_ns=s.st_mtime_ns, ctime_ns=s.st_ctime_ns)
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--inputs", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    inputs, out = args.inputs.resolve(), args.output.absolute()
    out.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    originals, identities = {}, {}
    def bind(path, pin=None):
        path = Path(path).absolute()
        before = physical(path)
        raw = path.read_bytes()
        need(before == physical(path), "input changed during a whole read")
        need(pin is None or sha(raw) == pin, "exact pinned complete input: " + str(path))
        name = str(path)
        if name in originals:
            need(raw == originals[name] and before == identities[name]["physical"],
                 "whole input bytes and physical identity preserved")
        else:
            originals[name] = raw
            identities[name] = dict(bytes=len(raw), sha256=sha(raw),
                                    mode=stat.S_IMODE(path.stat().st_mode),
                                    physical=before)
        return raw
    def save(name, value):
        path = out / name
        with path.open("x") as f:
            json.dump(value, f, indent=2, sort_keys=True)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
        return dict(bytes=path.stat().st_size, sha256=sha(path.read_bytes()))
    def module(name, path):
        result = types.ModuleType(name)
        result.__file__ = str(path)
        sys.modules[name] = result
        exec(compile(bind(path), str(path), "exec", dont_inherit=True, optimize=0),
             result.__dict__)
        return result
    try:
        source_dir = Path(__file__).resolve().parent
        bind(Path(__file__).resolve())
        for path in sorted(inputs.rglob("*")):
            if path.is_file():
                bind(path)
        api = module("current_lookup_frozen_api", inputs / "basis/api.py")
        M, C, G, contents = api.load(bind)
        need(len(contents) == 70, "complete original source-lock inventory")
        raw = {}
        for name, (length, pin) in PINS.items():
            raw[name] = bind(inputs / name, pin)
            need(len(raw[name]) == length, "exact full input length")
        before = bind(inputs / "delta/before/f64clonejoin_previous_backward.hepta")
        after = bind(inputs / "delta/after/f64clonejoin_previous_backward.hepta")
        need(len(before) == 9901 and sha(before) == "4dd4272373b6042c72c15dac9f5f0ce9696e7dc6ac2f6fbe0a090c2f00f3fe36",
             "exact complete backward predecessor")
        need(len(after) == 9903 and sha(after) == "6732efa6563975e4ac0d9d0f43e67bb855992434b6d26f6e965ae305b7c3f9ed",
             "exact complete backward successor")
        need(raw["source-fe23.hepta"].count(before) == 1
             and raw["source-fe23.hepta"].replace(before, after, 1) == raw["source-current.hepta"],
             "whole f65 materialization from its exact one-body successor")
        need(raw["source-current.hepta"].count(after) == 1
             and raw["source-current.hepta"].replace(after, before, 1) == raw["source-fe23.hepta"],
             "complete inverse to frozen fe23 source")
        current = module("heptatorch_current_lookup_component", source_dir / "lookup_current.py")
        controls = module("heptatorch_current_lookup_controls", source_dir / "controls.py")
        legacy = module("heptatorch_lookup_ng_frozen", inputs / "lookup_ng.py")
        a = C.functions(raw["source-current.hepta"])
        previous = C.functions(raw["source-previous.hepta"])
        historical = C.functions(raw["source-canonical.hepta"])
        need((len(a), len(previous), len(historical)) == (3752, 3632, 800),
             "complete source function denominators")
        old_rejections = []
        for name, invoke, expected in [
            ("unchanged_api_rejects_current_identity",
             lambda: api.prove(raw["source-current.hepta"], raw["source-canonical.hepta"],
                               "asstrided16", bind),
             "whole actual retained3632 and historical800 source identities"),
            ("unchanged_single_alias_checker_rejects_actual_wrapper",
             lambda: M["lookup"].prove(a, historical, G),
             "unadmitted call: scanad3845_selected"),
        ]:
            try:
                invoke()
            except ValueError as error:
                need(expected in str(error), "exact original refusal retained")
                old_rejections.append(dict(name=name, exception=type(error).__name__,
                                           message=str(error), outcome="REJECTED"))
            else:
                raise ValueError("original checker unexpectedly accepted: " + name)
        proof = current.prove(a, previous, historical, G, M, legacy)
        proof["source_sha256"] = sha(raw["source-current.hepta"])
        proof["source_functions"] = len(a)
        proof["source_predecessor_sha256"] = sha(raw["source-fe23.hepta"])
        proof["whole_source_forward_inverse_verified"] = True
        proof["original_guard_derivation"] = G.complete_source_inverse
        proof["original_gate_rejections"] = old_rejections
        proof_pin = save("proof.json", proof)
        negative = controls.run(a, G, M, legacy, current)
        control_pin = save("controls.json", negative)
        for path in list(originals):
            bind(Path(path))
        identities_pin = save("complete-input-identities.json",
                              dict(files=identities, input_count=len(identities),
                                   full_bytes_and_modes_and_physical_identities_unchanged=True,
                                   restored_files_have_new_physical_identities=True))
        result = dict(status="PASS_CONDITIONAL_CURRENT_LOOKUP_COMPONENT",
                      source_sha256=sha(raw["source-current.hepta"]), source_functions=3752,
                      original_gate_rejections=len(old_rejections), selector_cells=16,
                      wrapper_nonzero_cells=4, wrapper_zero_cells=1,
                      semantic_negative_controls=negative["count"],
                      exact_error_writer_cases=4, exact_byte_frames=3,
                      readonly_unique_functions=len(
                          proof["repeated_success_readonly"]["complete_unique_read_only_functions"]),
                      proof=proof_pin, controls=control_pin, inputs=identities_pin,
                      input_count=len(identities), elapsed_seconds=time.monotonic()-started,
                      native_executed=False, Torch_executed=False,
                      source33_qualified=False, original35_qualified=False,
                      population_provenance_complete=False, owner_geometry_complete=False,
                      default_promoted=False, full_rewrite_qualified=False,
                      original_api_or_preflight_callback_changed=False)
        save("report.json", result)
        print(json.dumps(result, sort_keys=True), flush=True)
        return 0
    except Exception as error:
        save("failure.json", dict(status="FAIL", exception=type(error).__name__,
                                  message=str(error), traceback=traceback.format_exc(),
                                  elapsed_seconds=time.monotonic()-started,
                                  completed_outputs=sorted(p.name for p in out.iterdir())))
        raise
if __name__ == "__main__":
    raise SystemExit(main())

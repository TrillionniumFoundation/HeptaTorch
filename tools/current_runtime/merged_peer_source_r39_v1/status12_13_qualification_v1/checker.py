#!/usr/bin/env python3
"""Validate original finite populations against the fixed merged 35-unit two-cold products."""
import argparse
import base64
import gzip
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import time
import traceback
import types

HOME_REL = "tools/current_runtime/gradient_layout_warning_r39_v1"
GRAD_REL = "tools/current_runtime/grad_owned_f64_dag_r39_v1"
FILL_REL = "tools/current_runtime/f32_nograd_fill_r39_v1"
ELF_REL = "tools/current_runtime/f64_joint_native_r39_v1/inspect_relocations.py"
CHECK31 = {"bytes": 24865, "sha256": "0b8b9ec9b690da0d5ce44e5a8f547d9fd349acc2e080ad137ad1739955ead017"}
SUPERVISOR = {"bytes": 29904, "sha256": "6ac8543ead72b7271e0212ea3663fd27b2ee817d541e43062749219b4d300d39"}
ASSET_CONTRACT = {"bytes": 6448, "sha256": "7459eda4af3c66bdec8f448e70de41e7b32ecc4196cba2699ea2067613db7bd3"}
FROZEN = {"memory2080/plan.json":{"bytes":1349551,"sha256":"b5a7eb69b564bb990883c8fcae3fd4623c8bfc3d318a24af881aba3535e159fd"},"memory2080/reference.jsonl":{"bytes":10857314,"sha256":"dc139f96d5fb4c1781df2ad6ce29a9cb1cdd2aa5c79eb0afb9554bd65e4a1917"},"memory2080/observer.py":{"bytes":7220,"sha256":"68720670d71d755356f1f6d74aee6b5b201bfcc2ff5aec0955c2faeb6e76214e"},"memory2080/runner.py":{"bytes":11358,"sha256":"c53a4795a6552cc745642bc95f886b532c20046a4f98d32d423789c5c2478b34"},"warning16/plan.json":{"bytes":9212,"sha256":"5fb6c07c827351e56d9457abb55261e5bd3c7abc2a5157aed4a3f1d80af77dd8"},"warning16/reference.jsonl":{"bytes":53372,"sha256":"cc60170fa7da2f80b4ff1d39ee16663267c34d04b00ac460b4f63d4dc759ed5d"},"warning16/observer.py":{"bytes":3590,"sha256":"273f308b5c151161195ad160e0fcbfdf3de8389c58c038e1b981da443bcc7350"},"warning16/worker.py":{"bytes":2690,"sha256":"7d4bb085d163b98300eee44cf2635861cbc963372f27891aa0bca82ff46819a3"},"warning16/collect.py":{"bytes":3682,"sha256":"cfd4f071f316aadf3caf85f14ea3516686c8ca5fb266660704d5bff5004a8212"},"fill34/plan.json":{"bytes":11939,"sha256":"fb75d958d38dafe6b1f30b3fca9e12f3b3601d350479d6a708d500c420aeb960"},"fill34/reference.jsonl":{"bytes":147138,"sha256":"9818734cae467b6c50880266c78b9d11c742de34b2c0b10b3a6b0c5ce07dc20b"},"fill34/observer.py":{"bytes":5149,"sha256":"e2ef697b7a58844ba6db8e154e670bee8a8632d44c3a21c841c058a655713373"},"fill34/runner.py":{"bytes":11352,"sha256":"eeb105e4695e5e750dda30036dfcecfcd9e099cc0d694222072c00948f7005b7"}}
MODULES = {"__init__.py", "_functional.py", "_functional_binary.py", "_functional_complex.py",
           "_functional_ops.py", "_functional_selection.py", "_grad_mode.py", "_hooks.py",
           "_native.py", "_rankn.py", "_tensor.py", "nn.py", "optim.py"}
GROUPS = (("memory2080", 2080, 350235, 141378, 187688),
          ("fill34", 34, 6182, 3014, 3886))
PHYSICAL = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
            "st_size", "st_mtime_ns", "st_ctime_ns")

def require(value, message):
    if not value:
        raise ValueError(message)


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def parse(raw):
    def unique(items):
        result = {}
        for key, value in items:
            require(key not in result, "duplicate JSON key: " + key)
            result[key] = value
        return result
    def invalid(value):
        raise ValueError("nonfinite JSON constant: " + value)
    return json.loads(raw, object_pairs_hook=unique, parse_constant=invalid)


def no_links(path):
    require(not any(p.is_symlink() for p in (path, *path.parents)), "symlink path: " + str(path))


def pin(state):
    return {key: state[key] for key in ("bytes", "sha256")}


def read(path, expected=None):
    path = Path(path).absolute()
    no_links(path)
    fd = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
    with os.fdopen(fd, "rb") as handle:
        info = os.fstat(handle.fileno())
        require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1,
                "single-link regular file required: " + str(path))
        before = {key: str(getattr(info, key)) for key in PHYSICAL}
        raw = handle.read()
        require(before == {key: str(getattr(os.fstat(handle.fileno()), key)) for key in PHYSICAL},
                "open file changed: " + str(path))
    no_links(path)
    require(before == {key: str(getattr(path.lstat(), key)) for key in PHYSICAL},
            "file replaced: " + str(path))
    state = {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(), "physical": before}
    if expected is not None:
        require(pin(state) == pin(expected), "file content differs: " + str(path))
    return raw, state


def save(path, value, replace=False):
    raw = encode(value)
    pending = path.with_name(path.name + ".pending") if replace else path
    fd = os.open(pending, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as handle:
        require(handle.write(raw) == len(raw), "short write")
        handle.flush()
        os.fsync(handle.fileno())
    if replace:
        os.replace(pending, path)
    require(read(path)[0] == raw, "saved bytes differ")


def load_module(path, raw, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), module.__dict__)
    return module


def canonical_relative(text):
    require(isinstance(text, str) and bool(text), "relative path required")
    relative = PurePosixPath(text)
    require(not relative.is_absolute() and ".." not in relative.parts and str(relative) == text,
            "noncanonical relative path: " + text)
    return relative



def unchanged(states):
    for path, expected in states.items():
        require(read(Path(path), expected)[1] == expected, "nine-field identity changed: " + path)


def put(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as handle:
        require(handle.write(raw) == len(raw), "short write")
        handle.flush()
        os.fsync(handle.fileno())
    require(read(path)[0] == raw, "complete saved bytes differ")


def indexed_inputs(repo, home):
    index_raw, index_state = read(home / "CHECK_INPUTS.json")
    index = parse(index_raw)
    require(index["schema"] == "heptatorch.warning-unified-check-inputs.r39.v1", "wrong input index")
    rows = index["files"]
    require(len(rows) == len({row["path"] for row in rows}), "duplicate indexed input")
    bodies = {}
    states = {str(home / "CHECK_INPUTS.json"): index_state}
    for row in rows:
        rel = str(canonical_relative(row["path"]))
        raw, state = read(repo / rel, row)
        bodies[rel] = raw
        states[str(repo / rel)] = state
    def body(relative, expected=None):
        require(relative in bodies, "required indexed input missing: " + relative)
        if expected is not None:
            require(pin(states[str(repo / relative)]) == expected, "fixed dependency differs: " + relative)
        return bodies[relative]
    grad_home = repo / GRAD_REL
    helper_raw = body(GRAD_REL + "/check.py", CHECK31)
    helper = load_module(grad_home / "check.py", helper_raw, "fixed_native31_check_helpers")
    supervisor_raw = body(GRAD_REL + "/process_supervisor.py", SUPERVISOR)
    supervisor = load_module(grad_home / "process_supervisor.py", supervisor_raw, "fixed_phase_supervisor_v2")
    builder_raw = body(GRAD_REL + "/build.py",
        {"bytes": 17455, "sha256": "5d4cd02bdff1c407a77c4c36f1473f63f6b943a196db25aa73ec503113f8e4ea"})
    builder = load_module(grad_home / "build.py", builder_raw, "fixed_public_grad_source_builder")
    original, build_bodies = builder.public_inputs(repo, grad_home)
    required = set(builder.REQUIRED) | {GRAD_REL + "/" + name for name in
        ("INPUTS.json", "check.py", "process_supervisor.py")}
    for relative in (FILL_REL, HOME_REL):
        contract = parse(body(relative + "/contract.json"))
        required.update((relative + "/apply.py", relative + "/contract.json"))
        for path, expected in contract["payloads"].items():
            rel = relative + "/" + str(canonical_relative(path))
            body(rel, expected)
            required.add(rel)
    asset_contract = parse(body(HOME_REL + "/assets/contract.json", ASSET_CONTRACT))
    require(asset_contract["schema"] == "heptatorch.warning-finite-original-assets.r39.v1"
            and asset_contract["expected_regenerated"] is False
            and asset_contract["production_oracle_qualified"] is False, "frozen asset scope differs")
    assets = asset_contract["files"]
    require(len(assets) == len(FROZEN) and {a["name"] for a in assets} == set(FROZEN),
            "complete frozen asset population required")
    for row in assets:
        require(row["decoded"] == FROZEN[row["name"]], "original expected bytes differ")
        rel = HOME_REL + "/assets/" + str(canonical_relative(row["path"]))
        body(rel, row["stored"])
        required.add(rel)
    frontend = parse(body(HOME_REL + "/frontend-contract.json"))
    modules = frontend["modules"]
    require(set(modules) == MODULES, "complete 13-module frontend required")
    require(modules["_tensor.py"] == {"bytes": 73375,
        "sha256": "bc480d9d33569df06dd7e748de18d72f34e0fb4ca78eff40d46c34ab9bcda338"},
        "fixed callback-safe frontend with status 12/13 mapping required")
    for name, expected in modules.items():
        rel = HOME_REL + "/companion/heptatorch/" + name
        body(rel, expected)
        required.add(rel)
    required.update(HOME_REL + "/" + name for name in
        ("check.py", "expected-products.json", "frontend-contract.json", "assets/contract.json",
         "original/protocol-probe.py", "original/protocol-plan.json", "peer-inputs.json"))
    required.add(ELF_REL)
    require(required == set(bodies), "complete exact dependency closure required")
    for path, state in original.items():
        require(path in states and states[path] == state, "source builder input identity differs")
    require(all(bodies[path] == raw for path, raw in build_bodies.items()), "source builder bytes differ")
    expected = parse(body(HOME_REL + "/expected-products.json", {'bytes': 18946, 'sha256': '3fe9aeb3fdab6c017b6d799eb700c7e78106cc41a173dfd368c209f6885a62e1'}))
    body(HOME_REL + "/peer-inputs.json", expected["peer_input_index"])
    require(expected["native_sha256"] == "35d6005cf0163347e53801c0dbc48d45385846707aaae297c79f50c3c3ed558e"
            and expected["source_sha256"] == "73e0bcbfb5dc6e284f9091f319f6932e5e02d884ea6b8426a42fb3f8cb271586"
            and expected["manifest_sha256"] == "a5cd0036b31c97489f64bfdcb503442ab29800e65aee462901c20ff8b238651c"
            and expected["functions"] == 3889 and expected["external_calls"] == 32688
            and expected["external_headroom"] == 80 and len(expected["limits"]) == 14,
            "fixed warning source/build contract differs")
    unchanged(states)
    return helper, supervisor, builder, states, bodies, assets, modules, expected


def checked_read(path, watched, expected=None):
    path = Path(path)
    raw, state = read(path, expected)
    if str(path) in watched:
        require(watched[str(path)] == state, "accepted result changed: " + str(path))
    watched[str(path)] = state
    return raw, state


def tree_files(directory):
    directory = Path(directory)
    no_links(directory)
    require(directory.is_dir(), "completed result directory required")
    result = []
    for path in sorted(directory.rglob("*")):
        require(not path.is_symlink(), "result symlink is unsupported")
        if path.is_dir():
            continue
        require(path.is_file(), "regular result file required")
        result.append(path)
    return result


def accept_tree(directory, watched, accepted_trees):
    directory = Path(directory)
    paths = tree_files(directory)
    require(paths, "complete nonempty result tree required")
    names = [str(path.relative_to(directory)) for path in paths]
    if str(directory) in accepted_trees:
        require(accepted_trees[str(directory)] == names, "accepted result membership changed")
    accepted_trees[str(directory)] = names
    for path in paths:
        checked_read(path, watched)


def unchanged_trees(accepted_trees):
    for directory, names in accepted_trees.items():
        root = Path(directory)
        require([str(path.relative_to(root)) for path in tree_files(root)] == names,
                "accepted result files added, removed or replaced: " + directory)


def replace_once(raw, old, new):
    require(raw.count(old) == 1, "literal relocation occurrence differs")
    changed = raw.replace(old, new)
    require(changed.count(new) == 1 and changed.replace(new, old) == raw,
            "complete literal relocation inverse differs")
    return changed


def materialize_assets(output, home, bodies, assets):
    target = output / "assets"
    restored = {}
    for row in assets:
        stored = bodies[HOME_REL + "/assets/" + row["path"]]
        if row["encoding"] == "gzip-base64":
            require(stored.endswith(b"\n") and stored.count(b"\n") == 1, "canonical base64 line required")
            compressed = base64.b64decode(stored[:-1], validate=True)
            require(base64.b64encode(compressed) + b"\n" == stored
                    and {"bytes": len(compressed), "sha256": hashlib.sha256(compressed).hexdigest()}
                    == row["compressed"], "whole gzip carrier inverse differs")
            raw = gzip.decompress(compressed)
        else:
            require(row["encoding"] == "identity", "unknown asset encoding")
            raw = stored
        require({"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()} == row["decoded"],
                "complete original decoded asset differs")
        path = target / canonical_relative(row["name"])
        put(path, raw)
        restored[row["name"]] = raw
    old_worker = restored["warning16/worker.py"]
    old_parser = b'p.add_argument("--profile",type=Path);a=p.parse_args()'
    new_parser = b'p.add_argument("--profile",type=Path);p.add_argument("--runner",type=Path,required=True);a=p.parse_args()'
    changed = replace_once(old_worker, old_parser, new_parser)
    old_path = b'Path("/var/tmp/HeptaTorch-contiguous-r38-v1/frozen-v2/source/runner.py")'
    changed = replace_once(changed, old_path, b'a.runner')
    require(changed.replace(b'a.runner', old_path).replace(new_parser, old_parser) == old_worker,
            "whole original warning worker inverse differs")
    compile(changed, "warning-worker.py", "exec")
    put(output / "adapters/warning-worker.py", changed)
    original = bodies[HOME_REL + "/original/protocol-probe.py"]
    edits = [{'old': 'import importlib,importlib.util,json,struct,sys,traceback', 'new': 'import argparse,importlib,importlib.util,json,struct,sys,traceback'}, {'old': 'root=Path("/var/tmp/HeptaTorch-contiguous-r38-v1");out=root/"warning-protocol-v1";out.mkdir(exist_ok=False);cfg=json.load(sys.stdin)', 'new': 'p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--profile",type=Path,required=True);p.add_argument("--plan",type=Path,required=True);p.add_argument("--runner",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()\nassert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize\nout=a.output;out.mkdir(exist_ok=False);cfg={"plan":json.loads(a.plan.read_bytes()),"source":Path(__file__).read_text()}'}, {'old': 'spec=importlib.util.spec_from_file_location("fixed_reader",root/"frozen-v2/source/runner.py");', 'new': 'spec=importlib.util.spec_from_file_location("fixed_reader",a.runner);'}, {'old': 'profile=json.loads(bind(root/"frontend-warning-v1/profile.json",{"bytes":3329,"sha256":"1e58f61fdd90179857f3841d7e49e9284d7405fffeab9b060ad27e7d3c326b59"}))', 'new': 'profile=json.loads(bind(a.profile))'}]
    protocol = original
    for edit in edits:
        protocol = replace_once(protocol, edit["old"].encode(), edit["new"].encode())
    inverse = protocol
    for edit in reversed(edits):
        inverse = replace_once(inverse, edit["new"].encode(), edit["old"].encode())
    require(inverse == original, "whole protocol probe inverse differs")
    compile(protocol, "protocol-probe.py", "exec")
    put(output / "adapters/protocol-probe.py", protocol)
    put(output / "adapters/protocol-plan.json", bodies[HOME_REL + "/original/protocol-plan.json"])
    elf_source = bodies[ELF_REL]
    elf_adapter = 'import argparse,hashlib,io,sys\nfrom pathlib import Path\np=argparse.ArgumentParser(allow_abbrev=False)\np.add_argument("--source",type=Path,required=True)\np.add_argument("--request",type=Path,required=True)\na=p.parse_args()\nif not(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode)or sys.flags.optimize:\n raise RuntimeError("isolated unoptimized execution required")\nraw=a.source.read_bytes()\nif hashlib.sha256(raw).hexdigest()!="8db5b12d55662b89668086934f1de3ecc12aa4a87fa655f04ff1c27a9893dc48":\n raise ValueError("complete fixed ELF inspector differs")\nsys.stdin=io.StringIO(a.request.read_text())\nexec(compile(raw,str(a.source),"exec"),{"__name__":"__main__","__file__":str(a.source)})\n'
    compile(elf_adapter, "elf-adapter.py", "exec")
    put(output / "adapters/elf-adapter.py", elf_adapter.encode())
    report = {"status": "PASS_COMPLETE_LITERAL_INVERSES", "frozen_assets": len(restored),
              "expected_regenerated": False, "protocol_edits": edits,
              "warning_worker_edits": [{"old": old_parser.decode(), "new": new_parser.decode()},
                                      {"old": old_path.decode(), "new": "a.runner"}],
              "whole_warning_worker_inverse": True, "whole_protocol_probe_inverse": True,
              "original_protocol": {"bytes": len(original), "sha256": hashlib.sha256(original).hexdigest()},
              "generated": {name: pin(read(output / "adapters" / name)[1])
                            for name in ("warning-worker.py", "protocol-probe.py", "elf-adapter.py")}}
    save(output / "relocation-report.json", report)
    return target

def verify_source(output, source, expected, helper, watched):
    builder_path = source / "tools/current_runtime/build.py"
    builder_raw, builder_state = read(builder_path,
        {"bytes": 18797, "sha256": "7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"})
    watched[str(builder_path)] = builder_state
    builder = load_module(builder_path, builder_raw, "fixed_warning_native_builder")
    root = source / "tools/current_runtime/source"
    def bind(path, expected_pin=None):
        if isinstance(expected_pin, str):
            raw, state = read(path)
            require(state["sha256"] == expected_pin, "generated source digest differs")
        else:
            raw, state = read(path, expected_pin)
        if str(path) in watched:
            require(state == watched[str(path)], "generated source changed")
        watched[str(path)] = state
        return raw
    manifest_raw = bind(root / "manifest.json", expected["products"]["manifest"])
    runtime, units, summary = builder.check_sources(parse(manifest_raw), root, bind)
    helper.exact(expected["source_check"], summary, "complete.source.check")
    require(len(units) == 35 and builder.LIMITS == expected["limits"]
            and hashlib.sha256(runtime).hexdigest() == expected["source_sha256"],
            "full generated source/14 capacities differ")
    require(summary["functions"] == summary["complete_core_bodies_matched"] == 3889
            and summary["global_exports"] == 3900, "complete warning function/export census differs")
    save(output / "source-summary.json", summary)
    save(output / "source-identities.json", watched)
    unchanged(watched)
    return builder_path, root


def verify_cold(output, expected, helper, watched, receipt_output=None):
    receipts = output if receipt_output is None else receipt_output
    cold_dir = output / "cold1"
    def bind(path, expected_pin=None):
        raw, state = read(path, expected_pin)
        if str(path) in watched:
            require(watched[str(path)] == state, "cold product identity changed")
        watched[str(path)] = state
        return raw, state
    cold = parse(bind(cold_dir / "build.json", expected["products"]["build"])[0])
    require(cold["status"] == "PASS_NATIVE_BUILD_ONLY" and cold["all_inputs_unchanged"] is True
            and cold["objects_reused"] is False, "fresh cold build required")
    for key in ("native_sha256", "native_bytes", "source_sha256", "manifest_sha256",
                "functions", "blocks", "instructions", "units_planned", "limits",
                "compiler_sha256", "linker_sha256", "stack_inspector_sha256", "stack"):
        helper.exact(expected[key], cold[key], "cold." + key)
    require(cold["complete_core_bodies_matched"] == 3889 and len(cold["units"]) == 35,
            "complete peer body/object census required")
    require(len(cold["processes"]) == 36 and all(p["started"] is True
            and type(p["exit_code"]) is int and p["exit_code"] == 0
            and p["stdout_EOF"] is True and p["stderr_EOF"] is True for p in cold["processes"]),
            "all 36 real compiler/linker exits and both EOFs required")
    objects = {u["name"]: {"bytes": u["object_bytes"], "sha256": u["object_sha256"]}
               for u in cold["units"]}
    helper.exact(expected["objects"], objects, "cold.objects")
    for name, value in objects.items():
        bind(cold_dir / (name + ".o"), value)
    for path, value in cold["inputs"].items():
        p = Path(path)
        require(p.is_absolute() and str(p) in watched,
                "cold input outside the qualified complete input identity census")
        bind(p, value)
    products = {}
    for name, filename in (("build", "build.json"), ("image", "heptatorch"),
                           ("runtime", "runtime.hepta"), ("manifest", "manifest.json")):
        _, state = bind(cold_dir / filename, expected["products"].get(name))
        products[name] = {"path": str(cold_dir / filename), **pin(state)}
    bind(cold_dir / "link.request.bin", expected["link_request"])
    census = parse(bind(output / "elf-census/report.json",
                        expected["qualified_receipts"]["elf-census/report.json"])[0])
    require(census["status"] == "PASS_EXACT_BUILD_OBJECTS"
            and census["all_input_bytes_and_nine_physical_fields_unchanged"] is True,
            "actual full ELF census incomplete")
    for label in ("cold1", "cold2"):
        actual = census["builds"][label]
        require(actual["native_sha256"] == expected["native_sha256"]
                and actual["relocations"] == actual["undefined_symbol_relocations"] == 32688
                and 32768 - actual["undefined_symbol_relocations"] == 80,
                "actual full ELF census/headroom differs")
        helper.exact(expected["limits"], actual["limits"], "elf." + label + ".limits")
        require(len(actual["units"]) == 35, "whole 35-object ELF census required")
    unchanged(watched)
    save(receipts / "verified-products.json", watched)
    save(receipts / "products.json", products)
    return products


def frozen_rows(path, count, watched):
    rows = [parse(line) for line in checked_read(path, watched)[0].splitlines()]
    require(len(rows) == count, "entire original population required")
    require(len({row["semantic"]["case_id"] for row in rows}) == count, "unique fixed case IDs required")
    return rows


def check_lifetime(checks):
    for row in checks:
        if row["stage"] == "released_handle":
            require(row["status"] == "REJECTED" and row["native_status"] == 1,
                    "released public Tensor handle still live")
        else:
            require(row.get("audit") is True, "whole native object audit failed")


def verify_population(output, name, count, fields, frames, commands, products, helper, watched):
    def accept(path, expected=None):
        return checked_read(path, watched, expected)
    native = output / "runs" / name
    comparison = output / "runs" / (name + "-comparison")
    replay = output / "runs" / (name + "-replay")
    report = parse(accept(native / "report.json")[0])
    require(report["status"] == "COMPLETE_NATIVE_OBSERVATIONS" and report["cases"] == count
            and report["sessions"] == report["native_processes_executed"] == count
            and report["frames"] == frames and report["commands"] == commands
            and report["all_completed_processes_exit_zero_dual_eof"] is True
            and report["source_whole_bytes_and_nine_fields_unchanged"] is True
            and report["released_public_tensor_handles_revoked_and_audits_pass"] is True
            and report["expected_values_generated"] is False and report["Torch_executed"] is False,
            "complete current-image native population required: " + name)
    helper.exact(products["image"], report["product"], name + ".image")
    compare = parse(accept(comparison / "report.json")[0])
    require(compare["status"] == "PASS" and compare["cases"] == compare["passed"] == count
            and compare["failed"] == 0 and compare["compared_fields"] == fields
            and compare["expected_fields_dropped"] is False and compare["float_tolerance"] is None
            and compare["NaN_or_signed_zero_normalization"] is False,
            "all original semantic fields and types must match: " + name)
    require(parse(accept(comparison / "differences.json")[0]) == [], "unresolved semantic differences")
    reference = frozen_rows(output / "assets" / name / "reference.jsonl", count, watched)
    actual = frozen_rows(native / "case-results.jsonl", count, watched)
    independent_fields = 0
    for before, after in zip(reference, actual):
        independent_fields += helper.exact(before["semantic"], after["semantic"], name + ".semantic")
        check_lifetime(after["native_checks"])
    require(independent_fields == fields, "independent full-field recount differs")

    replay_report = parse(accept(replay / "report.json")[0])
    require(replay_report["status"] == "PASS_COMPLETE_SAVED_FRAME_REPLAY"
            and replay_report["cases"] == count and replay_report["sessions"] == count
            and replay_report["native_processes_executed"] == 0
            and replay_report["frames"] == frames and replay_report["commands"] == commands
            and replay_report["same_complete_replay_observations"] is True
            and replay_report["source_whole_bytes_and_nine_fields_unchanged"] is True,
            "complete unchanged saved-frame replay required")
    require(accept(native / "case-results.jsonl")[0] == accept(replay / "case-results.jsonl")[0],
            "whole current-run observations must replay byte-for-byte")
    return {"name": name, "status": "PASS", "cases": count, "compared_fields": fields,
            "native_sessions": count, "frames": frames, "commands": commands,
            "strict_all_original_fields_and_types": True, "complete_saved_wire_replayed": True}


def run_warning16(output, profile_path, runner, helper, run, watched):
    def accept(path, expected=None):
        return checked_read(path, watched, expected)
    directory = output / "runs/warning16"
    directory.mkdir()
    (directory / "cases").mkdir()
    plan = parse(accept(output / "assets/warning16/plan.json")[0])
    reference = frozen_rows(output / "assets/warning16/reference.jsonl", 16, watched)
    require(len(plan) == 16, "original 16 warning cases required")
    total_fields = frames = commands = sessions = 0
    observations = []
    for index, (case, expected) in enumerate(zip(plan, reference)):
        destination = directory / "cases" / canonical_relative(case["id"])
        run("warning16-" + str(index).zfill(2), output / "adapters/warning-worker.py",
            ["--mode", "native", "--profile", profile_path, "--plan",
             output / "assets/warning16/plan.json", "--observer",
             output / "assets/warning16/observer.py", "--runner",
             output / "assets/memory2080/runner.py", "--index", index, "--output", destination])
        raw, _ = accept(destination / "observation.json")
        require(raw == accept(output / ("warning16-" + str(index).zfill(2) + ".stdout"))[0],
                "complete worker stdout/observation bytes differ")
        actual = parse(raw)
        require(actual["semantic"]["case_id"] == case["id"], "warning case order differs")
        total_fields += helper.exact(expected["semantic"], actual["semantic"], "warning16.semantic")
        check_lifetime(actual["native_checks"])
        require(len(actual["transports"]) == len(case["groups"]), "all case groups required")
        for group, transport in enumerate(actual["transports"]):
            current = runner.protocol(destination / ("trace-" + str(group)))
            helper.exact(transport, current, "warning16.complete_transport")
            frames += current["frames"]
            commands += current["commands"]
            sessions += 1
        observations.append(raw)
    require(total_fields == 2339 and sessions == 19 and frames == 1017 and commands == 1263,
            "complete warning16 fixed population/transport totals differ")
    put(directory / "case-results.jsonl", b"".join(observations))
    report = {"name": "warning16", "status": "PASS", "cases": 16, "compared_fields": total_fields,
              "python_processes": 16, "native_sessions": sessions, "frames": frames,
              "commands": commands, "fresh_python_process_for_every_case": True,
              "cross_session_once_groups_in_same_process": True,
              "all_original_semantic_fields_and_types_exact": True}
    save(directory / "report.json", report)
    return report


def main():
    require(not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site
            and sys.flags.dont_write_bytecode, "use isolated unoptimized Python with -I -S -B")
    home = Path(os.path.abspath(__file__)).parent
    repo = home.parents[2]
    require(repo / HOME_REL == home, "entry must remain at its indexed repository path")
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    transport = parser.add_mutually_exclusive_group()
    transport.add_argument("--archive", type=Path)
    transport.add_argument("--packet", type=Path)
    parser.add_argument("--timeout", type=int, default=600)
    parser.add_argument("--reuse-build", type=Path, required=True,
        help="explicitly reuse a separately completed fixed warning build; this run records zero compiler processes")
    args = parser.parse_args()
    require(args.archive is None and args.packet is None,
            "this peer entry only reuses its exact qualified two-cold products")
    require(args.timeout > 0 and args.output.is_absolute(), "positive timeout and absolute output required")
    output = Path(os.path.abspath(args.output))
    no_links(output)
    require(not output.exists() and output.parent.is_dir(), "output must be absent with existing parent")
    require(output != repo and repo not in output.parents, "output must be outside repository")
    helper, supervisor, builder, original, bodies, assets, modules, expected = indexed_inputs(repo, home)
    extra = []
    if args.archive is not None:
        archive = Path(os.path.abspath(args.archive))
        require(output not in archive.parents, "archive cannot be inside output")
        _, state = read(archive, builder.ARCHIVE)
        original[str(archive)] = state
        extra = ["--archive", str(archive)]
    elif args.packet is not None:
        packet = Path(os.path.abspath(args.packet))
        no_links(packet)
        require(packet.is_dir() and output != packet and output not in packet.parents, "invalid packet")
        extra = ["--packet", str(packet)]
    output.mkdir(mode=0o700)
    report = {"schema": "heptatorch.warning-merged35-bc480-finite-check.r39.v1", "status": "RUNNING",
              "phases": [], "groups": [], "all17_global_gates": "HOLD",
              "default_runtime_changed": False, "default_frontend_changed": False,
              "frontend_tensor": modules["_tensor.py"], "prior44b9_qualification_transferred": False,
              "production_oracle_qualified": False, "full_pytorch_rewrite_complete": False,
              "torch_executed": False, "expected_regenerated": False, "automatic_retry": False,
              "separately_completed_build_reused": args.reuse_build is not None}
    save(output / "inputs-before.json", original)
    save(output / "report.json", report)
    watched = {}
    accepted_trees = {}
    reused_input_trees = {}
    started = time.monotonic()
    try:
        def run(name, script, arguments):
            argv = [sys.executable, "-I", "-S", "-B", str(script), *map(str, arguments)]
            terminal = helper.run_phase(output, name, argv, args.timeout, supervisor.supervise)
            report["phases"].append(terminal)
            for suffix in ("-request.json", "-terminal.json", ".stdout", ".stderr"):
                checked_read(output / (name + suffix), watched)
            helper.exact(terminal, parse(checked_read(output / (name + "-terminal.json"), watched)[0]),
                         name + ".accepted_terminal")
            request = {"argv": list(map(str, argv)), "timeout_seconds": args.timeout,
                       "environment": {"PATH": ""}, "automatic_retry": False}
            helper.exact(request, parse(checked_read(output / (name + "-request.json"), watched)[0]),
                         name + ".accepted_request")
            for stream in ("stdout", "stderr"):
                require(pin(checked_read(output / (name + "." + stream), watched)[1]) == terminal[stream],
                        "accepted phase stream differs")
            if name in {"memory2080", "memory2080-comparison", "memory2080-replay",
                        "fill34", "fill34-comparison", "fill34-replay", "protocol14"} or name.startswith("warning16-"):
                arguments = list(arguments)
                require(arguments.count("--output") == 1, "single result output required")
                accept_tree(Path(arguments[arguments.index("--output") + 1]), watched, accepted_trees)
            save(output / "report.json", report, replace=True)
        decoded = materialize_assets(output, home, bodies, assets)
        for path in sorted((output / "assets").rglob("*")) + sorted((output / "adapters").rglob("*")):
            if path.is_file():
                watched[str(path)] = read(path)[1]
        if args.reuse_build is None:
            run("source-chain", repo / GRAD_REL / "build.py",
                ["--output", output / "source-chain", "--source-only", "--timeout", args.timeout, *extra])
            run("fill-source", repo / FILL_REL / "apply.py",
                ["--basis", output / "source-chain/source", "--output", output / "fill-source"])
            run("warning-source", home / "apply.py",
                ["--basis", output / "fill-source", "--output", output / "warning-source"])
            native_builder, source = verify_source(output, output / "warning-source", expected, helper, watched)
            run("cold", native_builder, ["--manifest", source / "manifest.json", "--source-root", source,
                "--compiler", output / "source-chain/base/toolchain/stack-module-compiler",
                "--linker", output / "source-chain/base/toolchain/stack-linker-session",
                "--output", output / "cold"])
            save(output / "elf-request.json", {"root": str(output / "elf-census"),
                 "builds": {"joint": str(output / "cold")}})
            run("elf-census", output / "adapters/elf-adapter.py",
                ["--source", repo / ELF_REL, "--request", output / "elf-request.json"])
            products = verify_cold(output, expected, helper, watched)
            report["fresh_compiler_and_linker_processes"] = 35

        else:
            reused = Path(os.path.abspath(args.reuse_build))
            no_links(reused)
            require(reused.is_dir() and str(reused) == expected["reuse_root"]
                    and reused != output and output not in reused.parents,
                    "exact completed peer two-cold directory required")
            peer_index = parse(checked_read(home / "peer-inputs.json", watched,
                                           expected["peer_input_index"])[0])
            require(peer_index["schema"] == "heptatorch.peer35-complete-input-identities.r39.v1",
                    "complete peer input index required")
            for path, state in peer_index["files"].items():
                current = read(Path(path), state)[1]
                require(current == state, "qualified peer input/product nine fields differ")
                watched[path] = current
            for path, members in peer_index["trees"].items():
                reused_input_trees[path] = members
            unchanged_trees(reused_input_trees)
            previous = parse(checked_read(reused / "report.json", watched,
                                          expected["qualified_receipts"]["report.json"])[0])
            require(previous["schema"] == "heptatorch.warning-peer-two-cold.v3"
                    and previous["status"] == "PASS_TWO_INDEPENDENT_COLD_BUILDS"
                    and previous["native_compiler_and_linker_processes"] == 72
                    and previous["identical_whole_products"] == 39
                    and previous["objects_reused"] is False
                    and previous["runtime_qualified"] is False
                    and previous["all_input_and_output_bytes_and_nine_physical_fields_unchanged"] is True
                    and previous["all_phase_receipts_unchanged"] is True
                    and previous["all_phase_requests_match_actual_invocation"] is True
                    and previous["elf_request_input_unchanged"] is True
                    and previous["all_accepted_output_tree_membership_unchanged"] is True,
                    "complete new peer two-cold qualification required")
            helper.exact(expected["source_check"], previous["source"], "peer.complete_source")
            helper.exact(previous["products"]["cold1"]["whole_products"],
                         previous["products"]["cold2"]["whole_products"], "peer.two_cold_products")
            for filename in ("verified-products.json", "inputs-after.json"):
                ledger = parse(checked_read(reused / filename, watched,
                                            expected["qualified_receipts"][filename])[0])
                for path, state in ledger.items():
                    require(path in watched and watched[path] == state,
                            "qualified peer census entry missing or changed")
            cold = parse(checked_read(reused / "cold1/build.json", watched,
                                      expected["products"]["build"])[0])
            manifests = [Path(path) for path, value in cold["inputs"].items()
                         if Path(path).name == "manifest.json"
                         and value["sha256"] == expected["manifest_sha256"]]
            require(len(manifests) == 1, "single original merged source manifest required")
            source_basis = manifests[0].parent.parents[2]
            verify_source(output, source_basis, expected, helper, watched)
            products = verify_cold(reused, expected, helper, watched, receipt_output=output)
            report["reused_build"] = {"path": str(reused),
                "report": pin(watched[str(reused / "report.json")]),
                "source_whole_bytes_revalidated": True, "all_35_object_bytes_revalidated": True,
                "both_39_product_tables_identical": True, "prior_native_processes": 72,
                "complete_source_and_product_input_index": expected["peer_input_index"]}
            report["fresh_compiler_and_linker_processes"] = 0
        for filename in ("source-summary.json", "source-identities.json", "verified-products.json", "products.json", "relocation-report.json"):
            checked_read(output / filename, watched)
        report["native_products"] = products
        save(output / "report.json", report, replace=True)
        print(json.dumps({"stage": "NATIVE_PRODUCTS_READY", "products": products,
              "separately_completed_build_reused": args.reuse_build is not None}, sort_keys=True), flush=True)
        (output / "profiles").mkdir()
        (output / "runs").mkdir()
        bindings = home / "companion/heptatorch"
        def profile(name):
            path = output / "profiles" / (name + ".json")
            value = {"schema": "heptatorch.warning-unified-native-profile.r39.v1",
                     "variant": name, "bindings": str(bindings), "modules": modules, "products": products}
            if name != "protocol14":
                value.update(plan=FROZEN[name + "/plan.json"], observer=FROZEN[name + "/observer.py"])
            save(path, value)
            watched[str(path)] = read(path)[1]
            return path
        runner_path = decoded / "memory2080/runner.py"
        runner = load_module(runner_path, read(runner_path, FROZEN["memory2080/runner.py"])[0],
                             "fixed_whole_wire_reader")
        for name, count, fields, frames, commands in GROUPS:
            current = profile(name)
            script = decoded / name / "runner.py"
            observer = decoded / name / "observer.py"
            plan = decoded / name / "plan.json"
            run(name, script, ["--mode", "native", "--profile", current,
                "--plan", plan, "--observer", observer, "--output", output / "runs" / name])
            run(name + "-comparison", script, ["--mode", "compare",
                "--reference", decoded / name / "reference.jsonl",
                "--candidate", output / "runs" / name / "case-results.jsonl",
                "--require-pass", "--output", output / "runs" / (name + "-comparison")])
            run(name + "-replay", script, ["--mode", "replay", "--profile", current,
                "--plan", plan, "--observer", observer, "--replay", output / "runs" / name,
                "--output", output / "runs" / (name + "-replay")])
            report["groups"].append(verify_population(output, name, count, fields, frames,
                                                      commands, products, helper, watched))
            save(output / "report.json", report, replace=True)
        report["groups"].append(run_warning16(output, profile("warning16"), runner, helper, run, watched))
        accept_tree(output / "runs/warning16", watched, accepted_trees)
        run("protocol14", output / "adapters/protocol-probe.py",
            ["--profile", profile("protocol14"), "--plan", output / "adapters/protocol-plan.json",
             "--runner", runner_path, "--output", output / "runs/protocol14"])
        protocol = parse(checked_read(output / "runs/protocol14/report.json", watched)[0])
        require(protocol["status"] == "PASS" and protocol["cases"] == 14
                and protocol["declaration_based_protocol_checks"] is True
                and protocol["Torch_oracle_claim"] is False
                and protocol["all_input_bytes_nine_fields_unchanged"] is True,
                "all original 60133 protocol boundaries required")
        helper.exact(products["image"], protocol["native_image"], "protocol14.image")
        current = runner.protocol(output / "runs/protocol14/trace")
        helper.exact(protocol["transport"], current, "protocol14.complete_transport")
        require(current["frames"] == 109 and current["commands"] == 12028,
                "complete original 60133 protocol population required")
        report["groups"].append({"name": "protocol14", "status": "PASS", "cases": 14,
            "native_sessions": 1, "frames": 109, "commands": 12028, "Torch_oracle_claim": False})

        unchanged(original)
        unchanged(watched)
        unchanged_trees(accepted_trees)
        unchanged_trees(reused_input_trees)
        save(output / "accepted-result-trees.json", accepted_trees)
        save(output / "inputs-after.json", {path: read(Path(path))[1] for path in original})
        save(output / "all-products-after.json", watched)
        report.update(status="PASS_WARNING_MERGED35_BC480_ORIGINAL_FINITE_QUALIFICATION",
            original_numerical_cases=2130, declared_protocol_cases=14, native_sessions=2134,
            native_frames=145518, native_commands=204865, numerical_fields=358756,
            original_expected_fields_dropped=False, original_expected_values_regenerated=False,
            all_input_product_bytes_and_nine_fields_unchanged=True,
            complete_saved_frame_replay_for_cases=2114,
            indexed_public_files=len(bodies),
            accepted_result_trees=len(accepted_trees),
            accepted_result_files=len({str(Path(root) / name) for root, names in accepted_trees.items() for name in names}),
            accepted_result_bytes_nine_fields_and_membership_unchanged=True,
            accepted_phase_requests_terminals_and_streams_unchanged=True,
            reused_input_tree_membership_unchanged=True,
            fresh_source_build_supported=False,
            elapsed_seconds=time.monotonic() - started)
    except BaseException as error:
        report.update(status="FAIL", error=str(error), error_type=type(error).__name__,
                      traceback=traceback.format_exc(), elapsed_seconds=time.monotonic() - started)
        save(output / "report.json", report, replace=True)
        raise
    save(output / "report.json", report, replace=True)
    print(json.dumps({key: value for key, value in report.items()
                      if key not in ("groups", "phases")}, sort_keys=True), flush=True)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(json.dumps({"status": "FAIL", "error": str(error)}), file=sys.stderr)
        raise SystemExit(1)

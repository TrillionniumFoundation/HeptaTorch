#!/usr/bin/env python3
"""Bind an independently observed Linux prefix to the original11-wheel gate.

This prepares code and exact arguments; it does not run Torch or native code.
"""
import argparse
import ast
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import resource
import signal
import stat
import sys
import time
import traceback
import zlib

ORIGINAL = {
    "controller": (39519, "3b7e2def4dc4e97ab9f227a7edccbed84d542abd5928a380c055f8556aa96a05"),
    "request": (49439, "238b226f43375f8788d453415b0c13f3dab52c8ba513ba6cb008491040ffe4c7"),
    "smoke": (3292, "d48f328a9bd976cec038f9b1aa273a49979fcc8a1b1350203170bdee44a8c1d3"),
    "downloads": (9971, "09659de0579c007bd2876f6daa133e8f1103fe51690f3357f3f99b6f4352dea0"),
    "historical_request": (4905, "4632056396ff126962ff1102ee476285b26770c2bd09cb10bb0a64c47bc9fbfb"),
    "historical_installation": (39555, "3aa2765279da59561c3e91f1ad9a7e1ba412130b3de38a38e5641c866e9312bc"),
    "observer": (13407, "f7cb098f2f028d600986e67e25ffc65679d8f993a35fc0cbbdb19021d1ee7112"),
    "source_restorer": (11035, "a965302782ea85ab01d5a8ed1ea45e09ff213f23e48faf13138882388e8f04aa"),
    "namespace_checker": (13492, "33c06973fffc9025bf8ee61257bf3332369f558ffb65da156d5a2e240e7802ba"),
}
MAX_FILE = 16777216
WATCH = {}

def need(value, message):
    if not value:
        raise ValueError(message)

def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def identity(s):
    return (s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size,
            s.st_mtime_ns, s.st_ctime_ns, s.st_uid, s.st_gid)

def raw_read(path, expected=None):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path, "physical complete input")
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC)
    try:
        before = os.fstat(fd)
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
             and 0 <= before.st_size <= MAX_FILE, "bounded single-link control input")
        parts = []
        while True:
            block = os.read(fd, 65536)
            if not block:
                break
            parts.append(block)
        raw = b"".join(parts)
        need(identity(before) == identity(os.fstat(fd)) == identity(path.lstat())
             and len(raw) == before.st_size, "whole stable input")
        if expected is not None:
            need((len(raw), pin(raw)["sha256"]) == expected, "entire fixed input identity")
        return raw, list(identity(before))
    finally:
        os.close(fd)

def take(path, expected=None):
    path = Path(path)
    raw, physical = raw_read(path, expected)
    row = {"path": str(path), **pin(raw), "physical": physical}
    previous = WATCH.get(str(path))
    need(previous is None or previous == row, "one immutable identity per input path")
    WATCH[str(path)] = row
    return raw

def take_row(row):
    need(type(row) is dict and set(row) >= {"path", "bytes", "sha256"}, "complete byte identity")
    return take(row["path"], (row["bytes"], row["sha256"]))

def packed(row):
    need(type(row) is dict and set(row) == {"compressed", "decoded"}, "closed complete prefix proof")
    compressed = take_row(row["compressed"])
    wanted = row["decoded"]
    need(set(wanted) == {"bytes", "sha256"} and 0 <= wanted["bytes"] <= MAX_FILE,
         "bounded complete decoded prefix proof")
    decoder = zlib.decompressobj()
    raw = decoder.decompress(compressed, wanted["bytes"] + 1)
    need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
         and decoder.flush() == b"" and pin(raw) == wanted,
         "whole single zlib stream, EOF, Adler32, decoded length and SHA256")
    value = json.loads(raw)
    need(enc(value) == raw, "lossless complete prefix JSON")
    return value

def source_parts(raw):
    text = raw.decode("utf-8", "strict")
    lines = text.splitlines(keepends=True)
    result = {}
    for node in ast.parse(text).body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            need(node.name not in result and not node.decorator_list, "unique original definition")
            result[node.name] = "".join(lines[node.lineno - 1:node.end_lineno]).encode()
    return result

def change(raw, old, new, label, edits):
    old = old.encode() if isinstance(old, str) else old
    new = new.encode() if isinstance(new, str) else new
    need(old != new and raw.count(old) == 1, "unique exact whole-source edit: " + label)
    at = raw.index(old)
    after = raw[:at] + new + raw[at + len(old):]
    edits.append({"label": label, "offset": at, "whole_before": pin(raw), "whole_after": pin(after),
                  "before_utf8": old.decode("utf-8"), "after_utf8": new.decode("utf-8")})
    return after

def inverse(before, after, edits):
    forward = before
    for row in edits:
        at = row["offset"]
        old, new = row["before_utf8"].encode(), row["after_utf8"].encode()
        need(pin(forward) == row["whole_before"] and forward[at:at + len(old)] == old,
             "complete forward intermediate")
        forward = forward[:at] + new + forward[at + len(old):]
        need(pin(forward) == row["whole_after"], "complete forward after")
    need(forward == after, "entire derived source")
    back = after
    for row in reversed(edits):
        at = row["offset"]
        old, new = row["before_utf8"].encode(), row["after_utf8"].encode()
        need(pin(back) == row["whole_after"] and back[at:at + len(new)] == new,
             "complete reverse intermediate")
        back = back[:at] + old + back[at + len(new):]
        need(pin(back) == row["whole_before"], "complete reverse after")
    need(back == before, "entire original source restored")
    return {"before": {**pin(before), "whole_utf8": before.decode()},
            "after": {**pin(after), "whole_utf8": after.decode()},
            "edits": edits, "complete_forward_and_inverse": True}

def closed_name(name):
    need(type(name) is str, "text relative file")
    path = PurePosixPath(name)
    need(name and str(path) == name and not path.is_absolute()
         and all(x not in ("", ".", "..") for x in name.split("/")), "closed relative file")
    return path

def module(raw, path, name):
    spec = importlib.util.spec_from_loader(name, loader=None)
    value = importlib.util.module_from_spec(spec)
    value.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), value.__dict__)
    return value

def metadata_gate(observation, observed, source_bank, namespace):
    need(observation["schema"] == "r54.logical-not.independent-linux-python-observation.v1"
         and observation["status"] == "PASS_INDEPENDENT_COMPLETE_PYTHON_PREFIX_ONLY"
         and observation["all_complete_prefix_identities_unchanged"] is True
         and observation["H_environment_qualification_inherited"] is False,
         "actual independent whole-prefix observation")
    need(observed["schema"] == "r54.logical-not.independent-linux-python-prefix.v1"
         and observed["H_environment_qualification_inherited"] is False
         and observed["Torch_executed"] is False and observed["native_executed"] is False
         and observed["reference_qualification"] is None and observed["native_qualification"] is None,
         "observed prefix does not contain a transferred qualification")
    need(type(observed["python_version"]) is list and len(observed["python_version"]) == 3
         and observed["python_version"][:2] == [3, 12]
         and all(type(n) is int and 0 <= n <= 255 for n in observed["python_version"]),
         "observed exact CPython312 patch")
    need(source_bank["schema"] == "r54.logical-not.independent-linux-source-bank.v1"
         and source_bank["status"] == "PASS_EXACT123_INDEPENDENT_SOURCE_BANK_ONLY"
         and source_bank["all_target_files"] == len(source_bank["files"]) == 123
         and source_bank["original_reference_files"] == 92 and source_bank["checkpoint_files"] == 29
         and source_bank["original_reference_AST"] == 71
         and source_bank["all_complete_input_versions_unchanged"] is True
         and source_bank["local_reference_execution_ready"] is False
         and source_bank["old_H_qualification_inherited"] is False
         and source_bank["reference_qualification"] is None and source_bank["native_qualification"] is None,
         "actual complete local source bank")
    need(namespace["schema"] == "r54.logical-not.independent975-source-replay.v1"
         and namespace["status"] == "PASS_COMPLETE975_SOURCE_AND_NAMESPACE_REPLAY_ONLY"
         and namespace["source_files"] == 85 and namespace["original_cases"] == 731
         and namespace["additional_cases"] == 244 and namespace["total_cases"] == 975
         and namespace["original_gradient_cases"] == 93
         and namespace["all_whole_original_case_bytes_equal"] is True
         and namespace["all_original_native_and_Owner_function_bodies_equal"] is True
         and namespace["all_before_after_input_identities_equal"] is True
         and namespace["Torch_executed"] is False and namespace["native_executed"] is False
         and namespace["reference_qualification"] is None and namespace["native_qualification"] is None,
         "actual complete975 source replay, not a numerical result")

def negative_controls(observation, observed, source_bank, namespace):
    cases = [
        (0, "status", "PASS"), (0, "H_environment_qualification_inherited", True),
        (1, "python_version", [3, 13, 0]), (1, "native_qualification", "historical"),
        (1, "Torch_executed", True), (2, "all_target_files", 122),
        (2, "original_reference_AST", 70), (2, "old_H_qualification_inherited", True),
        (2, "local_reference_execution_ready", True), (3, "original_cases", 730),
        (3, "additional_cases", 243), (3, "original_gradient_cases", 92),
        (3, "all_whole_original_case_bytes_equal", False),
        (3, "all_original_native_and_Owner_function_bodies_equal", False),
        (3, "native_executed", True),
    ]
    answer = []
    for index, key, value in cases:
        values = copy.deepcopy([observation, observed, source_bank, namespace])
        need(values[index][key] != value, "nontrivial metadata negative")
        values[index][key] = value
        try:
            metadata_gate(*values)
        except (ValueError, KeyError, TypeError, AssertionError):
            answer.append({"input": index, "field": key, "rejected": True})
        else:
            raise ValueError("metadata negative accepted: " + key)
    return answer

def validate_actual_inputs(args, original):
    observation_raw = take(args.observation_report, (args.observation_bytes, args.observation_sha256))
    source_raw = take(args.source_bank_report, (args.source_bank_bytes, args.source_bank_sha256))
    namespace_raw = take(args.namespace_report, (args.namespace_bytes, args.namespace_sha256))
    observation, source_bank, namespace = map(json.loads, (observation_raw, source_raw, namespace_raw))
    observed = json.loads(take_row(observation["inputs"]))
    metadata_gate(observation, observed, source_bank, namespace)
    observer = module(original["observer"], args.observer, "independent_prefix_original_observer")
    helpers, helper_pins = observer.original_helpers(original["controller"])
    need(observed["complete_original_helpers"] == helper_pins
         and observation["complete_original_helpers"] == helper_pins,
         "all15 helper identities equal the original complete controller")
    smoke_tree = ast.parse(original["smoke"])
    modules = [ast.literal_eval(node.value) for node in smoke_tree.body
               if isinstance(node, ast.Assign)
               and any(isinstance(t, ast.Name) and t.id == "names" for t in node.targets)]
    need(len(modules) == 1 and len(modules[0]) == 37
         and set(observed["original37_modules"]) == set(modules[0])
         and observation["original37_modules"] == observed["original37_modules"],
         "all actual37 original standard-library imports")
    prefix = Path(observed["source_prefix"])
    python = observed["source_python"]
    need(prefix.is_absolute() and prefix.resolve(strict=True) == prefix
         and python["path"] == str(prefix / "bin/python3.12")
         and observation["actual_executable"] == python["path"], "complete actual prefix executable")
    expected_argv = [python["path"], "-I", "-S", "-B", str(args.observer),
                     "--original-controller", str(args.controller),
                     "--original-smoke", str(args.smoke), "--output", str(args.observation_report.parent)]
    need(observation["actual_argv"] == expected_argv,
         "actual observer argv binds its fixed controller and smoke")
    before = packed(observed["source_before"])
    after = packed(observed["source_after"])
    need(before == after and observed["source_before"] == observation["source_before"]
         and observed["source_after"] == observation["source_after"],
         "both complete prefix proofs and the actual report agree")
    need(before["root"] == str(prefix)
         and pin(enc(helpers["content_projection"](before))) == observed["source_content_projection"]
         and observation["source_content_projection"] == observed["source_content_projection"],
         "complete prefix content projection and physical root")
    actual = helpers["walk_tree"](prefix, 12000, 536870912)
    need(actual == before and helpers["stable_file"](python["path"])["content"] ==
         {k: python[k] for k in ("bytes", "sha256")}, "whole prefix is still the genuinely observed entity")
    metadata = helpers["distribution_metadata"](prefix / "lib/python3.12/site-packages")
    need(set(metadata) == {"pip"} and metadata["pip"]["version"] == observed["pip_version"],
         "one actual original pip distribution")
    pip_path = str(Path(metadata["pip"]["directory"]) / "METADATA")
    need(observed["source_pip_metadata"] == {"path": pip_path, **metadata["pip"]["metadata"]["content"]},
         "exact current pip metadata entity")
    source_root = args.source_bank_report.parent
    for name, row in source_bank["files"].items():
        path = source_root.joinpath(*closed_name(name).parts)
        need(row["path"] == str(path), "all source bank files have their actual exact path")
        take_row(row)
    need(source_bank["files"]["reference-inputs/repository/compatibility/pytorch-official-wheel-members.json"]["bytes"]
         == 2227036, "complete original wheel anchor")
    for name in ("fixed_plan", "namespace_relations", "complete_control_replay"):
        need(Path(namespace[name]["path"]).parent == args.namespace_report.parent,
             "three real namespace evidence files")
        take_row(namespace[name])
    original_manifest = json.loads(take_row(source_bank["files"]["checkpoint/source/ORIGINAL_INPUTS.json"]))
    repo = source_root / "reference-inputs/repository"
    need(len(original_manifest) == 85, "all85 original repository inputs")
    for name, row in original_manifest.items():
        path = repo.joinpath(*closed_name(name).parts)
        need(source_bank["files"]["reference-inputs/repository/" + name]["path"] == str(path),
             "source manifest uses the same actual source bank")
        take(path, (row["bytes"], row["sha256"]))
        need(namespace["all_original_inputs"][str(path)]["pin"] == {k: row[k] for k in ("bytes", "sha256")},
             "namespace replay read the same full85 inputs")
    need(len(namespace["all_final_reads"]) == len(namespace["all_original_inputs"]),
         "all namespace producer inputs received a complete final read")
    final = {row["path"]: row for row in namespace["all_final_reads"]}
    for path, row in namespace["all_original_inputs"].items():
        need(path in final and final[path]["version"] == row["version"]
             and {k: final[path][k] for k in ("bytes", "sha256")} == row["pin"],
             "whole namespace first and final physical identity")
        take(path, (row["pin"]["bytes"], row["pin"]["sha256"]))
    need(namespace["actual_argv"][-2:] == ["--output", str(args.namespace_report.parent)]
         and source_bank["actual_argv"][-2:] == ["--output", str(source_root)]
         and namespace["actual_argv"][1:5] == ["-I", "-S", "-B", str(args.namespace_checker)]
         and source_bank["actual_argv"][1:5] == ["-I", "-S", "-B", str(args.source_restorer)],
         "actual source-only producers use their exact frozen controls")
    negatives = negative_controls(observation, observed, source_bank, namespace)
    return observed, source_bank, namespace, before, helper_pins, negatives

PRODUCTION_PREFIX_BINDING = r'''
def independent_prefix_inputs():
 rows=FIXED["independent_source_inputs"]
 need(len(rows)==len({r["path"] for r in rows}),"unique complete independent input closure")
 initial={}
 for row in rows:
  raw=input_bytes(row)
  initial[row["path"]]=dict(content=pin(raw),physical=entity(row["path"]))
 observation=json.loads(input_bytes(FIXED["independent_observation_report"]))
 observed=json.loads(input_bytes(FIXED["independent_observation_inputs"]))
 bank=json.loads(input_bytes(FIXED["independent_source_bank_report"]))
 namespace=json.loads(input_bytes(FIXED["independent_namespace_report"]))
 metadata_gate(observation,observed,bank,namespace)
 need(observed["source_prefix"]==FIXED["source_prefix"]
      and observed["source_python"]==FIXED["source_python"]
      and observed["source_pip_metadata"]==FIXED["source_pip_metadata"]
      and observed["python_version"]==FIXED["observed_python_version"]
      and observed["pip_version"]==FIXED["pip_version"],"actual observed interpreter identities")
 values=[]
 for row in (observed["source_before"],observed["source_after"]):
  raw=input_bytes(row["compressed"]);wanted=row["decoded"]
  need(0<=wanted["bytes"]<=16777216,"complete bounded prefix evidence")
  decoder=zlib.decompressobj();decoded=decoder.decompress(raw,wanted["bytes"]+1)
  need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
       and decoder.flush()==b"" and pin(decoded)==wanted,"whole original prefix proof, EOF and Adler32")
  value=json.loads(decoded);need(enc(value)==decoded,"complete lossless prefix encoding");values.append(value)
 need(values[0]==values[1],"same complete observed before/after prefix")
 return values[0],initial,dict(observation=observation,observed=observed,source_bank=bank,namespace=namespace)

'''
def derive(args, original, destination):
    observed, bank, namespace, prefix, helper_pins, negatives = validate_actual_inputs(args, original)
    old_request = json.loads(original["request"])
    need(set(old_request) == {"schema", "fixed", "controller", "program"}
         and old_request["program"].encode() == original["controller"]
         and old_request["controller"] == pin(original["controller"]), "whole original environment request")
    fixed = copy.deepcopy(old_request["fixed"])
    need(fixed["qualification"] is None and len(fixed["wheels"]) == 11,
         "all eleven original wheel declarations")
    original_fixed = copy.deepcopy(fixed)
    new_prefix = Path(args.environment_output)
    need(new_prefix.is_absolute() and new_prefix.parent.resolve(strict=True) == new_prefix.parent
         and not new_prefix.exists() and not new_prefix.is_symlink(), "fresh independent environment output")
    for input_root in (Path(observed["source_prefix"]), args.source_bank_report.parent, destination):
        need(new_prefix != input_root and input_root not in new_prefix.parents
             and new_prefix not in input_root.parents, "independent environment and input/output roots")
    fixed.update(source_prefix=observed["source_prefix"], source_python=observed["source_python"],
                 source_pip_metadata=observed["source_pip_metadata"], pip_version=observed["pip_version"],
                 observed_python_version=observed["python_version"], output=str(new_prefix),
                 H_environment_qualification_inherited=False)
    for key, attribute in (("historical_downloads", "downloads"),
                           ("historical_environment_request", "historical_request"),
                           ("comparison_installation", "historical_installation")):
        path = getattr(args, attribute)
        fixed[key] = {"path": str(path), **pin(original[attribute])}
    fixed["wheel_anchor"] = {k: bank["files"]["reference-inputs/repository/compatibility/pytorch-official-wheel-members.json"][k]
                             for k in ("path", "bytes", "sha256")}
    smoke_edits = []
    smoke = original["smoke"]
    version_literal = "(" + ",".join(str(n) for n in observed["python_version"]) + ")"
    if observed["python_version"] != [3, 12, 16]:
        smoke = change(smoke, "assert sys.version_info[:3]==(3,12,16)",
                       "assert sys.version_info[:3]==" + version_literal,
                       "actual independently observed Python patch version", smoke_edits)
    if observed["pip_version"] != "26.3":
        smoke = change(smoke, '"pip":"26.3"', '"pip":' + json.dumps(observed["pip_version"]),
                       "actual preserved source pip version", smoke_edits)
    smoke = change(smoke, '"PASS_RELOCATED_UV_STDLIB_ONLY"',
                   '"PASS_RELOCATED_INDEPENDENT_LINUX_STDLIB_ONLY"',
                   "label independent source interpreter without claiming uv provenance", smoke_edits)
    need(source_parts(smoke) == source_parts(original["smoke"]),
         "all original smoke function bodies unchanged")
    fixed["stdlib_smoke"] = {"path": str(destination / "STDLIB_ONLY_SMOKE.py"), **pin(smoke)}
    for key, value in (
        ("independent_observation_report", args.observation_report),
        ("independent_observation_inputs", Path(json.loads(take(args.observation_report))["inputs"]["path"])),
        ("independent_source_bank_report", args.source_bank_report),
        ("independent_namespace_report", args.namespace_report),
    ):
        fixed[key] = {"path": str(value), **pin(take(value))}
    fixed["independent_source_inputs"] = [
        {k: row[k] for k in ("path", "bytes", "sha256")} for path, row in sorted(WATCH.items())]
    fixed["independent_source_inputs"].append(fixed["stdlib_smoke"])
    need(len(fixed["independent_source_inputs"]) ==
         len({row["path"] for row in fixed["independent_source_inputs"]}), "complete unique production closure")
    for key in ("wheels", "expected_torch", "limits"):
        need(fixed[key] == original_fixed[key], "entire original population and resource data: " + key)
    controller = original["controller"]
    original_tree = ast.parse(controller)
    assignments = [node for node in original_tree.body if isinstance(node, ast.Assign)
                   and any(isinstance(t, ast.Name) and t.id == "FIXED" for t in node.targets)]
    need(len(assignments) == 1, "one full fixed-data declaration")
    lines = controller.decode().splitlines(keepends=True)
    assignment = "".join(lines[assignments[0].lineno - 1:assignments[0].end_lineno])
    need(ast.literal_eval(assignments[0].value.args[0]) ==
         enc(original_fixed).decode(), "complete original encoded fixed object")
    edits = []
    controller = change(controller, assignment, "FIXED=json.loads(" + repr(enc(fixed).decode()) + ")\n",
                        "actual independent identities; all11 wheels and budgets unchanged", edits)
    controller = change(controller, "sys.version_info[:3]==(3,12,16)",
                        'sys.version_info[:3]==tuple(FIXED["observed_python_version"])',
                        "exact independently observed version guard", edits)
    controller = change(controller, '"actual declared isolated uv CPython runtime"',
                        '"actual declared isolated independent CPython runtime"',
                        "independent interpreter provenance label", edits)
    this_raw = take(Path(__file__).resolve(strict=True))
    metadata_body = source_parts(this_raw)["metadata_gate"]
    addition = b"\n" + metadata_body + PRODUCTION_PREFIX_BINDING.encode()
    marker = 'resource.setrlimit(resource.RLIMIT_CPU,(FIXED["limits"]["cpu_seconds"],)*2)\n'
    controller = change(controller, marker, addition + marker.encode(),
                        "complete independent evidence gate before original execution", edits)
    marker = "try:\n fixed_inputs={}\n"
    controller = change(controller, marker,
                        "try:\n independent_prefix,independent_initial,independent_evidence=independent_prefix_inputs()\n fixed_inputs={}\n",
                        "read every bound local input before original preparation", edits)
    marker = ' source_before=walk_tree(source,FIXED["limits"]["source_max_entries"],FIXED["limits"]["source_max_bytes"])\n'
    controller = change(controller, marker,
                        marker + ' need(source_before==independent_prefix,"actual complete prefix equals independent observation")\n',
                        "same entire actual prefix as observed", edits)
    controller = change(controller, 'smoke_report["status"]=="PASS_RELOCATED_UV_STDLIB_ONLY"',
                        'smoke_report["status"]=="PASS_RELOCATED_INDEPENDENT_LINUX_STDLIB_ONLY"',
                        "new actual smoke report identity", edits)
    controller = change(controller, '"entire original uv prefix remains unchanged"',
                        '"entire original independent prefix remains unchanged"',
                        "complete unchanged actual source prefix label", edits)
    marker = ' proof=compressed_proof("COMPLETE_ENVIRONMENT_PROOF.json.zlib",dict(source_before=source_before,copied_runtime=copied,source_after=source_after,\n'
    replacement = (' for row in FIXED["independent_source_inputs"]:\n'
                   '  need(pin(input_bytes(row))==independent_initial[row["path"]]["content"] and entity(row["path"])==independent_initial[row["path"]]["physical"],"all complete independent input identities finally unchanged")\n'
                   ' proof=compressed_proof("COMPLETE_ENVIRONMENT_PROOF.json.zlib",dict(independent_inputs=independent_initial,independent_evidence=independent_evidence,source_before=source_before,copied_runtime=copied,source_after=source_after,\n')
    controller = change(controller, marker, replacement,
                        "full independent-input final read and complete proof extension", edits)
    controller = change(controller, 'schema="r54.smallint-classify.fresh-reference-environment.actual.v1"',
                        'schema="r54.logical-not.independent-linux-reference-environment.actual.v1"',
                        "actual result records this independent environment", edits)
    marker = "original_classify_installation_checks_unchanged=True,subsequent_actual_reference_required=True)"
    controller = change(controller, marker,
                        "original_classify_installation_checks_unchanged=True,subsequent_actual_reference_required=True,\n"
                        "      independent_linux_prefix_observation_verified=True,independent_source_bank_verified=True,H_environment_qualification_inherited=False,\n"
                        "      independent_inputs=FIXED[\"independent_source_inputs\"],observed_python_version=FIXED[\"observed_python_version\"],observed_pip_version=FIXED[\"pip_version\"])",
                        "explicit new environment facts and no inherited qualification", edits)
    before_parts, after_parts = source_parts(original["controller"]), source_parts(controller)
    need(set(after_parts) == set(before_parts) | {"metadata_gate", "independent_prefix_inputs"},
         "all original definitions plus exactly two explicit independent helpers")
    changed = [name for name in before_parts if before_parts[name] != after_parts[name]]
    need(changed == ["checked_request"] and after_parts["metadata_gate"] == metadata_body,
         "every original algorithm, wheel, RECORD, mode, process and audit function remains unchanged")
    for raw, name in ((controller, "ENVIRONMENT_CONTROLLER.py"), (smoke, "STDLIB_ONLY_SMOKE.py")):
        compile(ast.parse(raw, filename=name), name, "exec")
    request = {"schema": old_request["schema"], "fixed": fixed,
               "controller": pin(controller), "program": controller.decode()}
    request_raw = enc(request)
    need(len(request_raw) <= 262144, "original exact request byte limit")
    controller_inverse = inverse(original["controller"], controller, edits)
    smoke_inverse = inverse(original["smoke"], smoke, smoke_edits)
    arguments = {"schema": "r54.logical-not.independent-linux-environment-execution.v1",
        "command": fixed["source_python"]["path"], "args": ["-I", "-S", "-B", "-c", controller.decode()],
        "stdin_file": str(destination / "REQUEST.json"), "stdin": request_raw.decode(),
        "cwd": str(new_prefix.parent), "timeout_seconds": fixed["limits"]["outer_seconds"],
        "memory_bytes": fixed["limits"]["memory_bytes"], "nice": 19,
        "cpu_quota_policy": "omit quota option", "output": str(new_prefix),
        "actual_run": None, "reference_qualification": None, "native_qualification": None}
    return {
        "ENVIRONMENT_CONTROLLER.py": controller, "STDLIB_ONLY_SMOKE.py": smoke,
        "FIXED.json": enc(fixed), "REQUEST.json": request_raw,
        "EXECUTION_ARGS.json": enc(arguments),
        "COMPLETE_CONTROLLER_INVERSE.json": enc(controller_inverse),
        "COMPLETE_SMOKE_INVERSE.json": enc(smoke_inverse),
        "PREPARATION_RELATION.json": enc({
            "schema": "r54.logical-not.independent-linux-environment-binding-relation.v1",
            "original_controller": pin(original["controller"]), "current_controller": pin(controller),
            "original_smoke": pin(original["smoke"]), "current_smoke": pin(smoke),
            "original_definition_count": len(before_parts), "unchanged_definitions": sorted(set(before_parts) - {"checked_request"}),
            "changed_identity_definition": "checked_request", "complete_original_helpers": helper_pins,
            "all11_original_wheel_declarations_equal": True, "all_original_resources_equal": True,
            "metadata_negative_controls": negatives, "source_bank_files": 123, "full_source_population": 975,
            "all_sources_verified_before_output": True, "actual_environment_run": None,
            "reference_qualification": None, "native_qualification": None,
            "H_environment_qualification_inherited": False}),
    }

def emit(root, name, raw):
    path = root.joinpath(*closed_name(name).parts)
    need(len(raw) <= MAX_FILE, "bounded complete prepared file")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    need(raw_read(path, (len(raw), pin(raw)["sha256"]))[0] == raw,
         "every complete prepared file read back")
    return {"path": str(path), **pin(raw)}

def restrict(root):
    def inside(value):
        if isinstance(value, int):
            value = os.readlink("/proc/self/fd/" + str(value))
        path = Path(os.path.abspath(os.fsdecode(value)))
        need(path == root or root in path.parents, "preparation writes only in its fresh output")
    def audit(event, args):
        if event == "import" and (args[0] == "torch" or str(args[0]).startswith("torch.")):
            raise RuntimeError("pure environment binding cannot import Torch")
        if (event in ("subprocess.Popen", "os.system", "os.posix_spawn", "os.posix_spawnp")
                or event.startswith("os.exec") or event.startswith("socket.connect")):
            raise RuntimeError("pure environment binding cannot launch a process or network")
        if event == "open":
            path, mode, flags = args
            if ((isinstance(flags, int) and flags &
                 (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND))
                    or (isinstance(mode, str) and any(c in mode for c in "wax+"))):
                inside(path)
        elif event in ("os.mkdir", "os.remove", "os.rmdir", "os.chmod", "os.utime", "os.truncate"):
            inside(args[0])
        elif event in ("os.rename", "os.link"):
            inside(args[0])
            inside(args[1])
        elif event == "os.symlink":
            raise RuntimeError("binding does not create symlinks")
    sys.addaudithook(audit)

def alarm(signum, frame):
    raise TimeoutError("bounded independent environment binding")

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ORIGINAL:
        parser.add_argument("--" + name.replace("_", "-"), type=Path, required=True)
    for name in ("observation", "source-bank", "namespace"):
        parser.add_argument("--" + name + "-report", type=Path, required=True)
        parser.add_argument("--" + name + "-bytes", type=int, required=True)
        parser.add_argument("--" + name + "-sha256", required=True)
    parser.add_argument("--environment-output", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "isolated nonoptimized standard-library binder")
    destination = Path(os.path.abspath(args.output))
    need(destination.parent.resolve(strict=True) == destination.parent
         and not destination.exists() and not destination.is_symlink(), "fresh physical prepared-control root")
    for name in ORIGINAL:
        path = getattr(args, name)
        need(path.is_absolute() and path.resolve(strict=True) == path
             and destination not in path.parents and destination != path,
             "original complete input outside the prepared output")
    for name in ("observation", "source_bank", "namespace"):
        path = getattr(args, name + "_report")
        need(path.is_absolute() and path.resolve(strict=True) == path
             and destination not in path.parents and destination != path,
             "actual evidence outside the prepared output")
    resource.setrlimit(resource.RLIMIT_CPU, (15, 15))
    resource.setrlimit(resource.RLIMIT_AS, (268435456, 268435456))
    resource.setrlimit(resource.RLIMIT_FSIZE, (MAX_FILE, MAX_FILE))
    signal.signal(signal.SIGALRM, alarm)
    signal.alarm(30)
    restrict(destination)
    started = time.monotonic()
    original = {name: take(getattr(args, name), expected) for name, expected in ORIGINAL.items()}
    take(Path(__file__).resolve(strict=True))
    files = derive(args, original, destination)
    need(len(files) == 8 and all(type(raw) is bytes for raw in files.values()),
         "all eight complete prepared artifacts")
    destination.mkdir(mode=0o700, exist_ok=False)
    report = {"schema": "r54.logical-not.independent-linux-environment-binding.actual.v1",
              "status": "FAIL", "actual_argv": list(sys.orig_argv), "actual_python": sys.version,
              "new_environment_run": None, "Torch_executed": False, "native_executed": False,
              "reference_qualification": None, "native_qualification": None,
              "H_environment_qualification_inherited": False,
              "resource": {"cpu_seconds": 15, "alarm_seconds": 30, "memory_bytes": 268435456}}
    emit(destination, "START.json", enc(report))
    failure = None
    try:
        outputs = {name: emit(destination, name, raw) for name, raw in files.items()}
        final_inputs = []
        for path, row in sorted(WATCH.items()):
            raw, actual = raw_read(path, (row["bytes"], row["sha256"]))
            need(actual == row["physical"], "all actual binding inputs physically unchanged")
            final_inputs.append({"path": path, **pin(raw), "physical": actual})
        report.update(status="PASS_PURE_INDEPENDENT_LINUX_ENVIRONMENT_BINDING_ONLY",
                      files=outputs, complete_initial_inputs=list(WATCH.values()),
                      complete_final_inputs=final_inputs, output_files=8,
                      all_whole_forward_inverse_relations=True, metadata_negatives=15,
                      original_fixed_wheels=11, original37_stdlib_modules=37,
                      original_immutable_Torch_members=12567,
                      original_immutable_Torch_bytes=751277549,
                      installer_execution_requires_this_actual_PASS=True)
    except BaseException:
        failure = traceback.format_exc()
        report["status"] = "FAIL"
        report["error"] = failure
    report["elapsed_seconds"] = time.monotonic() - started
    row = emit(destination, "REPORT.json", enc(report))
    print(json.dumps({"status": report["status"], "report": row, "new_environment_run": None,
                      "reference_qualification": None, "native_qualification": None}, sort_keys=True),
          flush=True)
    if failure:
        print(failure, file=sys.stderr)
    return 1 if failure else 0

if __name__ == "__main__":
    raise SystemExit(main())

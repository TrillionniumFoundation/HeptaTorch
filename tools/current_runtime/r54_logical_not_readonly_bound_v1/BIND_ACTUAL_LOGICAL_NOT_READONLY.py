"""Bind the complete readonly route to the genuine unified machine execution.

This local factory verifies archived bytes. It starts no H/native process and
does not execute the readonly physical replay. Actual raw MCP lexemes survive.
"""
import ast
import base64
import copy
import hashlib
import json
from pathlib import Path
import types

ROOT = Path(__file__).resolve().parent
T = ROOT / "template"
M = ROOT / "machine"
ACT = ROOT / "actual-machine"
OUT = ROOT / "prepared-actual"
H = "/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1"
N = H + "/r54-logical-not-readonly-machine-controls-v1"
A = H + "/r54-logical-not-readonly-machine-actual-v1"
MA = H + "/r54-logical-not-machine-readback-actual-v1"
JOB = "1a2c85d6857-49c7-268a2"


def need(value, message):
    if not value:
        raise AssertionError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def module(raw, name):
    ast.parse(raw)
    value = types.ModuleType(name)
    value.__file__ = name
    exec(compile(raw, name, "exec"), value.__dict__)
    return value


def git(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


ACTUAL = {'REPORT.json': ('c7a9f3ab37196351b2b066e523be5960e6d01729', 688499, '7508c37a173a5d9328d767917c343ce652e58d904870591289c4585383c3c1fe'), 'HANDOFF.json': ('a95395053464bc229e923a55e767dd2479694ac3', 1405, '8df48487cc5ebc9b510d36909fdc4f0b69a625309f832884e1c1409ae51b03ee'), 'COMPLETE64_MACHINE_STACK_PROOF.envelope.json': ('a06ea12df9cdee67f575ca76272703a075cfee2b', 1116261, '0ab755c32b5772b1a8b4f6d2a479b96eb24b0f24b603ade8aa10d7cd74d06e76'), 'H_START.raw': ('b03138531e4a3bfe94c4c08823117265f6432829', 63298, '9b39c1196f5dbe030060f64ae2361f029f44b49556a4b3c6b47c88bff9b6ca0b'), 'H_STATUS.raw': ('391800eb189a1411ec8f435a8118228665b7e731', 730, '517d555fa2c961c7f600fe94c60f4c76aa06aef05acea75151e9240a104392fe'), 'H_STREAMS.raw': ('27c738140c1080882e730550e907cf468b6d59c5', 2588, 'dc5651758718eaffc7ad97f675abe0dd3048dc9faabd5acb43c82032ae8d183a')}
actual = {}
for name, (blob, size, sha) in ACTUAL.items():
    raw = (ACT / name).read_bytes()
    need(pin(raw) == dict(bytes=size, sha256=sha) and git(raw) == blob,
         "whole immutable actual artifact: " + name)
    actual[name] = raw

template_raw = (T / "READONLY_BINDING_FACTORY.unbound.py").read_bytes()
U = module(template_raw, "_unbound_unified_readonly_factory")
F = module((T / "MACHINE_BINDING_FACTORY.py").read_bytes(), "_whole_inverse_helpers")
parse = U.parse
report = parse(actual["REPORT.json"])
handoff = parse(actual["HANDOFF.json"])
envelope = parse(actual["COMPLETE64_MACHINE_STACK_PROOF.envelope.json"])
need(envelope["compressed"] == report["complete_machine_proof"]["compressed"]
     == handoff["complete_machine_proof"]["compressed"]
     and envelope["decoded"] == report["complete_machine_proof"]["decoded"]
     == handoff["complete_machine_proof"]["decoded"], "entire actual proof row correspondence")
need(envelope["native"] == report["native"] and envelope["source_index"] == report["source_index"],
     "envelope names this actual source and fresh native")
packed = base64.b64decode(envelope["data_base64"], validate=True)
need(pin(packed) == U.ident(envelope["compressed"]), "complete archived compressed bytes")
pages = []
offset = 0
version = None
for ordinal, original_raw in enumerate(envelope["all_original_pages"]):
    row = parse(original_raw)
    chunk = base64.b64decode(row["data_base64"], validate=True)
    need(row["path"] == envelope["compressed"]["path"] and row["size"] == len(packed)
         and row["offset"] == offset and row["next_offset"] == offset + len(chunk)
         and pin(chunk)["sha256"] == row["chunk_sha256"]
         and row["eof"] is (row["next_offset"] == len(packed)),
         "whole original fixed-version binary page")
    if version is None:
        version = row["version"]
    need(row["version"] == version and chunk == packed[offset:offset + len(chunk)],
         "one original version and exact archived page bytes")
    pages.append(dict(ordinal=ordinal, offset=offset, bytes=len(chunk),
                      sha256=row["chunk_sha256"], eof=row["eof"],
                      original_MCP_raw=pin(original_raw.encode())))
    offset += len(chunk)
need(offset == len(packed) and len(pages) == 7 and pages[-1]["eof"] is True,
     "all seven original pages reach exact EOF")
decoded = U.strict_proof(packed, envelope["decoded"])
proof = parse(decoded)
need(len(proof["units"]) == 64 and len(proof["original_processes"]) == 65,
     "complete actual64/65 proof population")
need(len(report["watched_inputs"]) == 792, "genuine full watched population")

factory = template_raw
edits = []
for old, new, label in (
    (b"JOB_ID = None\n", ("JOB_ID = " + repr(JOB) + "\n").encode(), "genuine successful machine job"),
    (b"WATCHED_INPUT_COUNT = None\n", b"WATCHED_INPUT_COUNT = 792\n", "complete actual watched population"),
):
    factory, change = F.replacement(factory, old, new, label)
    edits.append(change)
factory_direct = F.source_inverse(template_raw, factory, edits,
    "r54.unified-page-stack.readonly-factory.actual-machine-binding.v1")
factory_prior = parse((T / "FACTORY_WHOLE_INVERSE.unbound.json").read_bytes())
factory_original = (T / "ORIGINAL_READONLY_BINDING_FACTORY.py").read_bytes()
factory_whole = F.source_inverse(factory_original, factory, factory_prior["edits"] + edits,
    "r54.unified-page-stack.readonly-factory.complete-actual-binding.v1")
U.whole_inverse(template_raw, factory, factory_direct, 2)
U.whole_inverse(factory_original, factory, factory_whole, 26)
G = module(factory, N + "/READONLY_BINDING_FACTORY.py")

files = {p.name: p.read_bytes() for p in T.iterdir() if p.is_file()}
files.update({
    "READONLY_BINDING_FACTORY.py": factory,
    "FACTORY_ACTUAL_BINDING_INVERSE.json": enc(factory_direct),
    "FACTORY_WHOLE_INVERSE.json": enc(factory_whole),
    "MACHINE_START.raw.json": actual["H_START.raw"],
    "MACHINE_STATUS.raw.json": actual["H_STATUS.raw"],
    "MACHINE_STREAMS.raw.json": actual["H_STREAMS.raw"],
})
request_before = (T / "FACTORY_REQUEST.unbound.json").read_bytes()
request = parse(request_before)
request["ready"] = True
request["job_id"] = JOB
request["complete_machine_proof"] = report["complete_machine_proof"]
for name, source, target in (
    ("actual_report", "REPORT.json", MA + "/REPORT.json"),
    ("actual_handoff", "HANDOFF.json", MA + "/HANDOFF.json"),
    ("actual_start", "H_START.raw", N + "/MACHINE_START.raw.json"),
    ("actual_status", "H_STATUS.raw", N + "/MACHINE_STATUS.raw.json"),
    ("actual_streams", "H_STREAMS.raw", N + "/MACHINE_STREAMS.raw.json"),
):
    request["inputs"][name] = dict(path=target, **pin(actual[source]))
request_raw = enc(request)
files["FACTORY_REQUEST.ready.json"] = request_raw
files["FACTORY_REQUEST_ACTUAL_BINDING_INVERSE.json"] = enc(F.metadata_inverse(request_before, request_raw,
    "r54.unified-page-stack.readonly-factory-request.actual-binding.v1"))

local = {
    "machine_factory": T / "MACHINE_BINDING_FACTORY.py",
    "readonly_original": T / "ORIGINAL_READONLY_MACHINE_BINDING.py",
    "readonly_unbound": T / "CURRENT_READONLY_MACHINE_BINDING.unbound.py",
    "readonly_inverse": T / "READONLY_WHOLE_INVERSE.unbound.json",
    "readonly_request": T / "READONLY_REQUEST.unbound.json",
    "machine_controller": M / "prepared/CURRENT_MACHINE_READBACK.py",
    "machine_request": M / "prepared/REQUEST.ready.json",
    "machine_adaptation": M / "prepared/MACHINE_ADAPTATION.json",
    "machine_original": M / "prepared/ORIGINAL_MACHINE_READBACK.py",
    "machine_launch": M / "prepared/LAUNCH.ready.json",
    "original_build": M / "actual-original65/build.json",
    "original_inspector": Path("/workspace/scratch/d5c0a953b5f8/precision-logical-not-v1/inputs/current110/source82/tools/stack_budget/inspect_stack.py"),
}
raws = {}
local_map = []
for name, path in local.items():
    raw = path.read_bytes()
    row = request["inputs"][name]
    need(pin(raw) == U.ident(row), "complete actual factory input local bytes: " + name)
    raws[row["path"]] = raw
    local_map.append(dict(name=name, local=str(path), row=row))
for name, source in (("actual_report", "REPORT.json"), ("actual_handoff", "HANDOFF.json"),
                     ("actual_start", "H_START.raw"), ("actual_status", "H_STATUS.raw"),
                     ("actual_streams", "H_STREAMS.raw")):
    row = request["inputs"][name]
    raws[row["path"]] = actual[source]
    local_map.append(dict(name=name, local=str(ACT / source), row=row))
raws[envelope["compressed"]["path"]] = packed
reads = []


def read(row):
    raw = raws[row["path"]]
    need(pin(raw) == U.ident(row), "entire fixed actual local callback")
    reads.append(dict(row))
    return raw


derived = G.bind(read, request)
need(set(derived) == {"CURRENT_READONLY_MACHINE_BINDING.py", "READONLY_REQUEST.ready.json",
     "READONLY_WHOLE_INVERSE.json", "READONLY_ACTUAL_ENDPOINT_INVERSE.json",
     "READONLY_REQUEST_WHOLE_INVERSE.json", "BINDING_FACT.json"}, "all six actual derived artifacts")
for name, raw in derived.items():
    need(type(raw) is bytes, "complete derived bytes")
    files[name] = raw
need(len(reads) == 36 and len({r["path"] for r in reads}) == 18,
     "all18 pure factory inputs initial and final reads")

replay_before = (T / "REPLAY_REQUEST.unbound.json").read_bytes()
replay = parse(replay_before)
replay.update(ready=True,
              factory=dict(path=N + "/READONLY_BINDING_FACTORY.py", **pin(factory)),
              factory_request=dict(path=N + "/FACTORY_REQUEST.ready.json", **pin(request_raw)),
              factory_outputs={name: dict(path=N + "/" + name, **pin(raw)) for name, raw in derived.items()})
replay["readonly"] = replay["factory_outputs"]["CURRENT_READONLY_MACHINE_BINDING.py"]
replay["readonly_request"] = replay["factory_outputs"]["READONLY_REQUEST.ready.json"]
replay_raw = enc(replay)
files["REPLAY_REQUEST.ready.json"] = replay_raw
files["REPLAY_REQUEST_ACTUAL_BINDING_INVERSE.json"] = enc(F.metadata_inverse(replay_before, replay_raw,
    "r54.unified-page-stack.readonly-replay-request.actual-binding.v1"))
replay_original = (ROOT / "original/REPLAY_REQUEST.ready.json").read_bytes()
files["REPLAY_REQUEST_WHOLE_INVERSE.json"] = enc(F.metadata_inverse(replay_original, replay_raw,
    "r54.unified-page-stack.readonly-replay-request.complete-actual-binding.v1"))

launch_original = (ROOT / "original/REPLAY_LAUNCH.json").read_bytes()
launch = parse(launch_original)
launch.update(args=["-I", "-S", "-B", "-c", files["RUN_READONLY_MACHINE.py"].decode()],
              stdin=replay_raw.decode(), idempotency_key="r54-logical-not-original64-readonly-replay-v1")
need(launch["host"] == "ai395" and launch["cwd"] == H and launch["env"] == {}
     and launch["executable"] == "/usr/bin/python3" and launch["timeout_seconds"] == 600
     and launch["memory_max_bytes"] == 4294967296 and launch["nice"] == 19
     and "cpu_quota_percent" not in launch, "all original600s4GiB launch fields unchanged")
launch_raw = enc(launch)
files["REPLAY_LAUNCH.json"] = launch_raw
files["REPLAY_LAUNCH_WHOLE_INVERSE.json"] = enc(F.metadata_inverse(launch_original, launch_raw,
    "r54.unified-page-stack.readonly-replay-launch.complete-binding.v1"))
syntax = []
for name, raw in files.items():
    if name.endswith(".py"):
        ast.parse(raw); compile(raw, name, "exec"); syntax.append(name)
    else:
        parse(raw)
strict = dict(schema="r54.unified-page-stack.complete-actual-proof-readback.v1",
              source_envelope=dict(**pin(actual["COMPLETE64_MACHINE_STACK_PROOF.envelope.json"]),
                                   git_sha1=ACTUAL["COMPLETE64_MACHINE_STACK_PROOF.envelope.json"][0]),
              compressed=envelope["compressed"], decoded=envelope["decoded"],
              original_fixed_version=version, original_pages=pages, single_stream_EOF=True,
              all_original_pages_exact=True, full_Adler32=True, full_UTF8=True,
              all_JSON_integer_lexemes_preserved=True, JSON_reserialized_for_identity=False,
              all64_units=len(proof["units"]), all65_processes=len(proof["original_processes"]),
              complete8361_paths=len(proof["complete_stack"]["per_function_path_bytes"]))
summary = dict(schema="r54.unified-page-stack.local-genuine-readonly-binding.v1",
               status="PASS_GENUINE_MACHINE_ARCHIVE_BINDING_ONLY", actual_job=JOB,
               actual_artifacts={name: dict(**pin(raw), git_sha1=git(raw)) for name, raw in actual.items()},
               factory_whole_edits=26, factory_actual_edits=2, current_watched_population=792,
               complete_factory_inputs=18, complete_factory_reads=reads,
               actual_factory_local_inputs=local_map, complete_archive_proof=strict,
               whole_AST_and_compile=sorted(syntax),
               installed_files={name: dict(path=N + "/" + name, **pin(raw), git_blob=git(raw))
                                for name, raw in sorted(files.items())},
               readonly_physical_replay_executed=False, H_process_started=False,
               native_executed=False, full_SOURCE_admission=None, original32_qualification=None,
               full3043_qualification=None)
need(not OUT.exists(), "fresh local binding output")
OUT.mkdir()
for name, raw in sorted(files.items()):
    (OUT / name).write_bytes(raw)
(ROOT / "STRICT_ACTUAL_PROOF_READBACK.json").write_bytes(enc(strict))
(ROOT / "LOCAL_ACTUAL_BINDING.json").write_bytes(enc(summary))
(ACT / "COMPLETE64_MACHINE_STACK_PROOF.json.zlib").write_bytes(packed)
print(json.dumps(dict(status=summary["status"], files=len(files), syntax=len(syntax),
      factory_inputs=18, reads=len(reads), original_job=JOB,
      readonly=pin(derived["CURRENT_READONLY_MACHINE_BINDING.py"]),
      request=pin(replay_raw), launch=pin(launch_raw),
      readonly_physical_replay_executed=False), sort_keys=True))

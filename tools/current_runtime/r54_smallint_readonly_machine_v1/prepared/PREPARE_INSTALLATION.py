"""Derive a fresh create-only installer from the actually used bounded installer."""
import ast
import base64
import hashlib
import json
from pathlib import Path
import types
import zlib

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "smallint-machine-v1"
P = HERE / "prepared"
OUT = HERE / "installation"
H = "/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1"
ROOT = H + "/r54-smallint-readonly-machine-controls-v1"

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def git(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()

def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def create(path, raw):
    with path.open("xb") as stream:
        stream.write(raw)
    assert path.read_bytes() == raw

def prepare():
    OUT.mkdir(exist_ok=False)
    previous = types.ModuleType("_original_machine_factory")
    exec(compile((BASE / "prepared-final/MACHINE_BINDING_FACTORY.py").read_bytes(), "machine_factory", "exec"), previous.__dict__)
    sources = {name: P / name for name in [
        "READONLY_BINDING_FACTORY.py", "FACTORY_REQUEST.ready.json", "CURRENT_READONLY_MACHINE_BINDING.py",
        "READONLY_REQUEST.ready.json", "READONLY_WHOLE_INVERSE.json", "READONLY_ACTUAL_ENDPOINT_INVERSE.json",
        "READONLY_REQUEST_WHOLE_INVERSE.json", "BINDING_FACT.json", "RUN_READONLY_MACHINE.py",
        "REPLAY_WRAPPER_WHOLE_INVERSE.json", "REPLAY_REQUEST.ready.json", "REPLAY_LAUNCH.json"]}
    sources.update({"MACHINE_START.raw.json": HERE / "inputs/START.actual.raw.json",
                    "MACHINE_STATUS.raw.json": HERE / "inputs/STATUS.actual.raw.json",
                    "MACHINE_STREAMS.raw.json": HERE / "inputs/STREAMS.actual.raw.json"})
    files = {name: path.read_bytes() for name, path in sources.items()}
    assert len(files) == 15
    bundle = dict(schema="r54.smallint-classify.readonly-machine.installation-bundle.v1",
                  file_count=len(files), total_bytes=sum(map(len, files.values())), readonly_replay_executed=False,
                  original_machine_job="1a2c61087e0-49c7-1f5aa", files=[
                      dict(name=name, path=ROOT + "/" + name, **pin(raw), git_blob=git(raw), whole_utf8=raw.decode())
                      for name, raw in sorted(files.items())])
    bundle_raw = enc(bundle)
    packed = zlib.compress(bundle_raw, 9)
    assert zlib.decompress(packed) == bundle_raw
    transport = dict(schema="r54.smallint-classify.readonly-installation.exact-zlib-transport.v1",
                     compressed=pin(packed), decoded=pin(bundle_raw), base64=base64.b64encode(packed).decode())
    transport_raw = enc(transport)
    assert len(transport_raw) <= 1048576
    original = (BASE / "installation-transport/INSTALL.py").read_bytes()
    old_transport = (BASE / "installation-transport/TRANSPORT.json").read_bytes()
    old_launch_raw = (BASE / "installation-transport/LAUNCH.json").read_bytes()
    fact = json.loads(files["BINDING_FACT.json"])
    fixed = dict(root=ROOT, bundle=pin(bundle_raw), files={name: dict(**pin(raw), git_blob=git(raw)) for name, raw in files.items()},
                 native=fact["native"], source_index=fact["source_index"], limits=fact["original14_limits"],
                 replay_request=pin(files["REPLAY_REQUEST.ready.json"]), replay_launch=pin(files["REPLAY_LAUNCH.json"]),
                 actual_report=fact["complete_report"], actual_proof=fact["complete_machine_proof"],
                 python_count=3, transport=pin(transport_raw), compressed=pin(packed))
    new = original
    edits = []
    def replace(a, b, label):
        nonlocal new
        new, e = previous.replacement(new, a, b, label); edits.append(e)
    replace(b'"""Install25 complete frozen smallint machine controls; execute no verifier."""',
            b'"""Install15 complete genuine-bound readonly controls; execute no verifier."""', "explicit readonly materialization scope")
    line = [s for s in new.splitlines(keepends=True) if s.startswith(b"FIXED=json.loads(")]
    assert len(line) == 1
    replace(line[0], ("FIXED=json.loads(" + repr(json.dumps(fixed, separators=(",", ":"))) + ")\n").encode(),
            "exact15 whole files and frozen transport")
    replace(b'r54.smallint-classify.machine-installation.exact-zlib-transport.v1',
            b'r54.smallint-classify.readonly-installation.exact-zlib-transport.v1', "exact new readonly transport schema")
    replace(b'q=parse(raw);need(q["schema"]=="r54.smallint-classify.machine-readback.installation-bundle.v1"and len(q["files"])==q["file_count"]==25 and q["machine_executed"]is False,"all25 exact unexecuted controls")',
            b'q=parse(raw);need(q["schema"]=="r54.smallint-classify.readonly-machine.installation-bundle.v1"and len(q["files"])==q["file_count"]==15 and q["readonly_replay_executed"]is False,"all15 exact unexecuted readonly controls")',
            "fixed complete15 bundle and unexecuted replay")
    replace(b'len(syntax)==FIXED["python_count"]==7,"closed25 complete controls and7 syntax checks"',
            b'len(syntax)==FIXED["python_count"]==3,"closed15 complete controls and3 syntax checks"', "complete actual Python syntax population")
    left = new.index(b'req=parse(files["REQUEST.ready.json"])')
    right = new.index(b'root=ordinary(FIXED["root"])', left)
    checks = b'''req=parse(files["REPLAY_REQUEST.ready.json"]);launch=parse(files["REPLAY_LAUNCH.json"])
need(pin(files["REPLAY_REQUEST.ready.json"])==FIXED["replay_request"]and pin(files["REPLAY_LAUNCH.json"])==FIXED["replay_launch"],"whole readonly request and launch")
need(launch["stdin"].encode()==files["REPLAY_REQUEST.ready.json"]and launch["args"]==["-I","-S","-B","-c",files["RUN_READONLY_MACHINE.py"].decode()],"exact whole-source readonly replay launch")
fact=parse(files["BINDING_FACT.json"]);factory=parse(files["FACTORY_REQUEST.ready.json"])
need(req["ready"]is True and req["native"]==FIXED["native"]and req["source_index"]==FIXED["source_index"]and fact["original14_limits"]==FIXED["limits"]and len(FIXED["limits"])==14,"all14 original bounds and genuine source/native endpoint")
need(req["native"]["bytes"]==FIXED["limits"]["image_bytes"]==16777216 and req["execution"]==dict(cwd=str(Path(FIXED["root"]).parent),environment=dict(LC_ALL="C",PATH=""),wall_limit_seconds=600),"exact16MiB image and original reader execution profile")
need(launch["timeout_seconds"]==600 and launch["memory_max_bytes"]==4294967296 and launch["nice"]==19 and launch["env"]=={}and launch["cwd"]==str(Path(FIXED["root"]).parent)and "cpu_quota_percent"not in launch,"unchanged600s4GiB readonly replay launch")
need(req["full_SOURCE_admission"]is None and req["numerical_qualification"]is None,"readonly machine-only scope")
for key,name in (("replay_controller","RUN_READONLY_MACHINE.py"),("wrapper_inverse","REPLAY_WRAPPER_WHOLE_INVERSE.json"),("factory","READONLY_BINDING_FACTORY.py"),("factory_request","FACTORY_REQUEST.ready.json"),("readonly","CURRENT_READONLY_MACHINE_BINDING.py"),("readonly_request","READONLY_REQUEST.ready.json")):
 need(req[key]==dict(path=FIXED["root"]+"/"+name,**pin(files[name])),"complete installed readonly dependency")
need(set(req["factory_outputs"])=={"CURRENT_READONLY_MACHINE_BINDING.py","READONLY_REQUEST.ready.json","READONLY_WHOLE_INVERSE.json","READONLY_ACTUAL_ENDPOINT_INVERSE.json","READONLY_REQUEST_WHOLE_INVERSE.json","BINDING_FACT.json"},"all6 original factory outputs")
for name,row in req["factory_outputs"].items():need(row==dict(path=FIXED["root"]+"/"+name,**pin(files[name])),"every factory output installed byte")
for key in ("start","status","streams"):
 name="MACHINE_"+key.upper()+".raw.json";need(factory["inputs"]["actual_"+key]==dict(path=FIXED["root"]+"/"+name,**pin(files[name])),"complete original actual machine receipt")
need(factory["ready"]is True and factory["job_id"]==q["original_machine_job"]=="1a2c61087e0-49c7-1f5aa"and fact["status"]=="PASS_GENUINE_MACHINE_RECORDS_AND_ARCHIVED_PROOF_BINDING_ONLY"and fact["readonly_physical_replay_executed"]is False and fact["full_SOURCE_admission"]is None,"genuine machine authority without readonly replay claim")
readonly=parse(files["READONLY_REQUEST.ready.json"])
need(readonly["actual_report"]==FIXED["actual_report"]and readonly["actual_proof"]==FIXED["actual_proof"]and readonly["native"]==req["native"]and readonly["source_index"]==req["source_index"],"exact new genuine report and whole proof binding")
need(factory["inputs"]["actual_report"]==readonly["actual_report"]and factory["complete_machine_proof"]==readonly["actual_proof"],"same factory and readonly actual proof")
'''
    replace(new[left:right], checks, "complete actual readonly dependency and authority checks")
    replace(b'schema="r54.smallint-classify.machine-control-materialization.v1",status="PASS_EXACT25_CONTROLS_AND7_SYNTAX_ONLY"',
            b'schema="r54.smallint-classify.readonly-control-materialization.v1",status="PASS_EXACT15_READONLY_CONTROLS_AND3_SYNTAX_ONLY"',
            "explicit15 syntax-only actual status")
    replace(b'"closed25 controls plus exact transport, original bundle and report"',
            b'"closed15 readonly controls plus exact transport, original bundle and report"', "exact final closed population label")
    ast.parse(new)
    inverse = previous.source_inverse(original, new, edits,
        "r54.smallint-classify.original-create-only-installer.readonly15.v1")
    helper_start, helper_end = b"def need(x,m):\n", b"resource.setrlimit(resource.RLIMIT_CPU"
    old_helper = original[original.index(helper_start):original.index(helper_end)]
    new_helper = new[new.index(helper_start):new.index(helper_end)]
    assert old_helper == new_helper
    original_resources = original[original.index(helper_end):original.index(b'transport_raw=sys.stdin.buffer.read')]
    assert original_resources in new
    # Execute only the exact pre-write validation prefix with frozen stdin.
    # Resource setup and root creation are outside this local pure check.
    env = {"__name__": "_readonly_installer_prefix"}
    import_end = new.index(b"resource.setrlimit(resource.RLIMIT_CPU")
    exec(compile(new[:import_end], "INSTALL.py#definitions", "exec"), env)
    import io
    env["sys"] = types.SimpleNamespace(stdin=types.SimpleNamespace(buffer=io.BytesIO(transport_raw)))
    check_start = new.index(b'transport_raw=sys.stdin.buffer.read')
    check_end = new.index(b'root=ordinary(FIXED["root"])')
    exec(compile(new[check_start:check_end], "INSTALL.py#complete-pre-write-check", "exec"), env)
    assert env["files"] == files and len(env["syntax"]) == 3
    launch = json.loads(old_launch_raw)
    launch["args"] = ["-I", "-S", "-B", "-c", new.decode()]
    launch["stdin"] = transport_raw.decode()
    launch["idempotency_key"] = "r54-smallint-original64-readonly-controls-install-v1"
    assert launch["timeout_seconds"] == 35 and launch["memory_max_bytes"] == 268435456 and launch["nice"] == 19
    launch_inverse = previous.metadata_inverse(old_launch_raw, enc(launch),
        "r54.smallint-classify.original-install-launch.readonly15.v1")
    assert {tuple(e["path"]) for e in launch_inverse["semantic_edits"]} == {("args",), ("stdin",), ("idempotency_key",)}
    for name, raw in [("BUNDLE.json", bundle_raw), ("TRANSPORT.json", transport_raw), ("INSTALL.py", new),
                      ("WHOLE_INSTALLER_INVERSE.json", enc(inverse)), ("LAUNCH.json", enc(launch)),
                      ("WHOLE_LAUNCH_INVERSE.json", enc(launch_inverse))]:
        create(OUT / name, raw)
    review = dict(schema="r54.smallint-classify.readonly-installation.local-prefix-check.v1",
                  status="PASS_ALL15_COMPLETE_FILES_AND3_AST_BEFORE_ANY_WRITE",
                  file_count=15, file_bytes=bundle["total_bytes"], syntax=env["syntax"],
                  bundle=pin(bundle_raw), transport=pin(transport_raw), installer=pin(new),
                  installer_edits=len(edits), original_helpers=pin(old_helper), helpers_unchanged=True,
                  original_resource_guard=pin(original_resources), resource_guard_unchanged=True,
                  materialization_resource=dict(cpu_seconds=15, alarm_seconds=30, outer_seconds=35, memory_max_bytes=268435456),
                  readonly_resource=dict(cpu_seconds=600, outer_seconds=600, memory_max_bytes=4294967296, nice=19),
                  H_processes_started=0, H_files_written=0, readonly_replay_executed=False)
    create(OUT / "LOCAL_INSTALLATION_PREFIX_CHECK.json", enc(review))
    print(json.dumps({k: review[k] for k in ("status", "file_count", "file_bytes", "installer_edits", "transport")}, sort_keys=True))

if __name__ == "__main__":
    prepare()

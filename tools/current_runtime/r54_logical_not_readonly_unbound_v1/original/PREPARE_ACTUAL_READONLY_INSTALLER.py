"""Exact create-only installer and original-resource launch for the unified replay."""
import ast
import base64
import hashlib
import json
from pathlib import Path
import types
import zlib

ROOT = Path(__file__).resolve().parent
P = ROOT / "prepared-actual"
OUT = ROOT / "installer-actual"
H = "/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1"
N = H + "/r54-unified-page-stack-readonly-machine-controls-v1"


def need(x, text):
    if not x:
        raise AssertionError(text)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def git(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


F = types.ModuleType("_readonly_installer_inverse_helpers")
exec(compile((P / "MACHINE_BINDING_FACTORY.py").read_bytes(), "whole_inverse_helpers", "exec"), F.__dict__)
files = {p.name: p.read_bytes() for p in P.iterdir() if p.is_file()}
need(len(files) == 35, "exact complete readonly control population")
factory_request = json.loads(files["FACTORY_REQUEST.ready.json"])
replay_request = json.loads(files["REPLAY_REQUEST.ready.json"])
fact = json.loads(files["BINDING_FACT.json"])
bundle = dict(schema="r54.unified-page-stack.readonly-machine.installation-bundle.v1",
              file_count=len(files), total_bytes=sum(map(len, files.values())),
              files=[dict(name=name, path=N + "/" + name, **pin(raw), git_blob=git(raw), whole_utf8=raw.decode())
                     for name, raw in sorted(files.items())],
              original_machine_job="1a2c7f6322b-49c7-25351", readonly_replay_executed=False)
bundle_raw = enc(bundle)
packed = zlib.compress(bundle_raw, 9)
transport_raw = enc(dict(schema="r54.unified-page-stack.readonly-installation.exact-zlib-transport.v1",
                         compressed=pin(packed), decoded=pin(bundle_raw),
                         base64=base64.b64encode(packed).decode()))
need(len(transport_raw) <= 1048576, "unchanged1MiB stdin limit")
chains = {}
for name, raw in sorted(files.items()):
    if not name.endswith(".json"):
        continue
    value = json.loads(raw)
    if set(value) >= {"before", "after", "edits", "whole_forward_and_reverse"}:
        before, after = value["before"]["whole_utf8"].encode(), value["after"]["whole_utf8"].encode()
        need(F.source_inverse(before, after, value["edits"], value["schema"]) ==
             {key: value[key] for key in ("schema", "before", "after", "edits", "whole_forward_and_reverse")},
             "complete source inverse before installation")
        if "semantic_edits" in value:
            need(F.metadata_inverse(before, after, value["schema"]) == value,
                 "complete metadata leaf and raw inverse")
        chains[name] = dict(before=pin(before), after=pin(after), edits=len(value["edits"]),
                            semantic_edits=len(value.get("semantic_edits", [])))
need(len(chains) == 14, "all14 whole inverse documents")
original = (ROOT / "original/INSTALL.py").read_bytes()
need(len(original) == 12703 and git(original) == "a5baaf7917da3b73dc13aaa087099c1497bda98b",
     "entire original installed controller")
old_line = next(line for line in original.splitlines(keepends=True) if line.startswith(b"FIXED="))
old_fixed = ast.literal_eval(ast.parse(old_line).body[0].value.args[0])
fixed = json.loads(old_fixed)
fixed.update(root=N, bundle=pin(bundle_raw),
             files={name: dict(**pin(raw), git_blob=git(raw)) for name, raw in sorted(files.items())},
             native=replay_request["native"], source_index=replay_request["source_index"],
             limits=fact["original14_limits"], replay_request=pin(files["REPLAY_REQUEST.ready.json"]),
             replay_launch=pin(files["REPLAY_LAUNCH.json"]),
             actual_report=factory_request["inputs"]["actual_report"],
             actual_proof=factory_request["complete_machine_proof"], python_count=9,
             transport=pin(transport_raw), compressed=pin(packed), inverse_chains=chains)
candidate = original
edits = []


def change(old, new, label):
    global candidate
    candidate, edit = F.replacement(candidate, old, new, label)
    edits.append(edit)


change(old_line, ("FIXED=json.loads(" + repr(json.dumps(fixed, sort_keys=True, separators=(",", ":"))) + ")\n").encode(),
       "all35 exact current controls and actual machine bindings")
change(b'"""Install15 complete genuine-bound readonly controls; execute no verifier."""',
       b'"""Install35 complete genuine-bound readonly controls; execute no verifier."""',
       "precise current inventory documentation")
for before, after in (
    (b"r54.smallint-classify.readonly-installation.exact-zlib-transport.v1", b"r54.unified-page-stack.readonly-installation.exact-zlib-transport.v1"),
    (b"r54.smallint-classify.readonly-machine.installation-bundle.v1", b"r54.unified-page-stack.readonly-machine.installation-bundle.v1"),
    (b'len(q["files"])==q["file_count"]==15', b'len(q["files"])==q["file_count"]==35'),
    (b'"all15 exact unexecuted readonly controls"', b'"all35 exact unexecuted readonly controls"'),
    (b'len(syntax)==FIXED["python_count"]==3', b'len(syntax)==FIXED["python_count"]==9'),
    (b'"closed15 complete controls and3 syntax checks"', b'"closed35 complete controls and9 syntax checks"'),
    (b'req["native"]["bytes"]==FIXED["limits"]["image_bytes"]==16777216',
     b'req["native"]["bytes"]==16773120 and FIXED["limits"]["image_bytes"]==16777216 and FIXED["limits"]["image_bytes"]-req["native"]["bytes"]==4096'),
    (b'"exact16MiB image and original reader execution profile"',
     b'"exact current image under original16MiB bound and reader execution profile"'),
    (b'"1a2c61087e0-49c7-1f5aa"', b'"1a2c7f6322b-49c7-25351"'),
    (b'r54.smallint-classify.readonly-control-materialization.v1', b'r54.unified-page-stack.readonly-control-materialization.v1'),
    (b'PASS_EXACT15_READONLY_CONTROLS_AND3_SYNTAX_ONLY', b'PASS_EXACT35_READONLY_CONTROLS_AND9_SYNTAX_ONLY'),
    (b'"closed15 readonly controls plus exact transport, original bundle and report"',
     b'"closed35 readonly controls plus exact transport, original bundle and report"'),
):
    change(before, after, "explicit current data or scope identity")

inverse_helper = b'''def verify_whole_chain(raw, expected):
 d=parse(raw);a=d["before"]["whole_utf8"].encode();b=d["after"]["whole_utf8"].encode()
 need(pin(a)==expected["before"]=={k:d["before"][k]for k in("bytes","sha256")}and pin(b)==expected["after"]=={k:d["after"][k]for k in("bytes","sha256")},"entire inverse endpoints")
 need(d["whole_forward_and_reverse"]is True and len(d["edits"])==expected["edits"],"entire inverse edit count")
 value=a
 for e in d["edits"]:
  old,new,at=e["before_utf8"].encode(),e["after_utf8"].encode(),e["offset"]
  need(type(at)is int and at>=0 and pin(value)==e["input"]and value[at:at+len(old)]==old,"whole inverse forward input")
  value=value[:at]+new+value[at+len(old):];need(pin(value)==e["output"],"whole inverse forward output")
 need(value==b,"entire inverse forward endpoint")
 for e in reversed(d["edits"]):
  old,new,at=e["before_utf8"].encode(),e["after_utf8"].encode(),e["offset"]
  need(pin(value)==e["output"]and value[at:at+len(new)]==new,"whole inverse reverse input")
  value=value[:at]+old+value[at+len(new):];need(pin(value)==e["input"],"whole inverse reverse output")
 need(value==a,"entire original inverse bytes")
 if "semantic_edits"in d:
  old,new=parse(a),parse(b);changes=[]
  def walk(x,y,path):
   if type(x)is dict and type(y)is dict:
    for k in sorted(set(x)|set(y)):
     if k not in x:changes.append(dict(path=path+[k],operation="add",after=y[k]))
     elif k not in y:changes.append(dict(path=path+[k],operation="remove",before=x[k]))
     else:walk(x[k],y[k],path+[k])
   elif x!=y or type(x)is not type(y):changes.append(dict(path=path,operation="replace",before=x,after=y))
  walk(old,new,[])
  need(changes==d["semantic_edits"]and len(changes)==expected["semantic_edits"]and d["complete_leaf_forward_and_reverse"]is True,"every exact semantic inverse leaf")
 else:need(expected["semantic_edits"]==0,"source inverse has no metadata leaves")
 return dict(before=pin(a),after=pin(b),edits=len(d["edits"]),semantic_edits=expected["semantic_edits"])
'''
marker = b"resource.setrlimit(resource.RLIMIT_CPU,(15,15));"
change(marker, inverse_helper + marker, "prewrite complete14 inverse recheck")
prewrite = b'''inverse_checked={name:verify_whole_chain(files[name],expected)for name,expected in FIXED["inverse_chains"].items()}
need(len(inverse_checked)==14,"all14 complete source and metadata inverse documents")
for name,row in factory["inputs"].items():
 if row["path"].startswith(FIXED["root"]+"/"):
  filename=row["path"][len(FIXED["root"])+1:]
  need(filename in files and row==dict(path=FIXED["root"]+"/"+filename,**pin(files[filename])),"all installed fixed factory dependencies present")
need(fact["actual_watched_input_rows_checked"]==865 and fact["all8361_archived_stack_paths_recomputed"]is True,"genuine current full archive population")
'''
marker = b'root=ordinary(FIXED["root"]);need(not os.path.lexists(root),"fresh create-only root");root.mkdir(mode=0o700)\n'
change(marker, prewrite + marker, "all inverse and dependency checks precede the first filesystem mutation")
change(b"python_AST_and_compile=syntax,machine_resource=", b"python_AST_and_compile=syntax,complete_whole_inverse_checks=inverse_checked,machine_resource=",
       "record actual complete inverse preflight")
ast.parse(candidate);compile(candidate, "INSTALL.py", "exec")
inverse = F.source_inverse(original, candidate, edits,
    "r54.unified-page-stack.readonly-installer.complete-whole-adaptation.v1")
old_tree, new_tree = ast.parse(original), ast.parse(candidate)
def bodies(raw, tree):
    lines=raw.splitlines(keepends=True)
    return {n.name:b"".join(lines[n.lineno-1:n.end_lineno])for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
old_functions,new_functions=bodies(original,old_tree),bodies(candidate,new_tree)
need(set(old_functions)=={"need","pin","unique","parse","ordinary","fsync_dir","put"}
     and all(new_functions[name]==body for name,body in old_functions.items()), "seven complete original installer helpers unchanged")
launch = dict(host="ai395", executable="/usr/bin/python3", args=["-I","-S","-B","-c",candidate.decode()],
              cwd=H,env={},stdin=transport_raw.decode(),timeout_seconds=35,memory_max_bytes=268435456,
              nice=19,idempotency_key="r54-unified-page-stack-readonly-exact35-controls-install-v1")
summary=dict(schema="r54.unified-page-stack.readonly-installer-preparation.v1",
             controller=pin(candidate),original_controller=pin(original),whole_inverse_edits=len(edits),
             original_seven_helpers={name:pin(body)for name,body in old_functions.items()},
             exact_files=len(files),total_bytes=sum(map(len,files.values())),python_count=9,
             entire_inverse_documents=chains,bundle=pin(bundle_raw),compressed=pin(packed),transport=pin(transport_raw),
             installed_root=N,source_index=replay_request["source_index"],native=replay_request["native"],
             original_machine_job=factory_request["job_id"],native_executed=False,H_process_started=False,
             readonly_physical_replay_executed=False,full_SOURCE_admission=None,
             original_installer_resources=dict(cpu_seconds=15,alarm_seconds=30,outer_seconds=35,memory_max_bytes=268435456,nice=19),
             original_replay_resources=dict(cpu_seconds=600,outer_seconds=600,memory_max_bytes=4294967296,nice=19))
need(not OUT.exists(),"fresh local installer preparation")
OUT.mkdir()
for name,raw in {"INSTALL.py":candidate,"INSTALLER_WHOLE_INVERSE.json":enc(inverse),
                 "BUNDLE.json":bundle_raw,"TRANSPORT.json":transport_raw,"INSTALL_LAUNCH.json":enc(launch),
                 "PREPARATION.json":enc(summary)}.items():
    (OUT/name).write_bytes(raw)
print(json.dumps(dict(files=len(files),syntax=9,whole_inverse_edits=len(edits),inverse_documents=14,
      controller=pin(candidate),bundle=pin(bundle_raw),transport=pin(transport_raw),launch=pin(enc(launch))),sort_keys=True))

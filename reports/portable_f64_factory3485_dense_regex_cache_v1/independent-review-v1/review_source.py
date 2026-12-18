"""Independent read-only inspection. Does not import/execute the parser, cache, producer, or controls."""
import ast, hashlib, json, os, stat, sys
from pathlib import Path
ROOT=Path("/dev/shm/heptatorch-dense-regex-cache-c10d-v1")
PKG=ROOT/"repository/tools/current_runtime/portable_f64_factory3485_dense_regex_cache_v1"
OUT=Path(__file__).resolve().parent
LOCK="e60b646c82b2c715ebafb98d6996c453206a2cec64485b3ffa0d70c33b192b80"
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),
            "git_blob_sha1":hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()}
def read(path):
    before=path.lstat()
    assert stat.S_ISREG(before.st_mode) and before.st_nlink==1 and path.resolve(strict=True)==path
    before={k:getattr(before,k) for k in FIELDS}
    with path.open("rb") as f:
        assert {k:getattr(os.fstat(f.fileno()),k) for k in FIELDS}==before
        raw=f.read()
        assert {k:getattr(os.fstat(f.fileno()),k) for k in FIELDS}==before
    assert {k:getattr(path.lstat(),k) for k in FIELDS}==before and len(raw)==before["st_size"]
    return raw,dict(path=str(path),**pin(raw),mode=stat.S_IMODE(before["st_mode"]),physical_identity=before)
def functions(raw):
    lines=raw.splitlines(keepends=True)
    return [(n.name,n.lineno,n.end_lineno,b"".join(lines[n.lineno-1:n.end_lineno]),n)
            for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)]
payload={};before={}
for name in sorted(p.name for p in PKG.iterdir()):
    payload[name],before[name]=read(PKG/name)
assert set(payload)=={"inputs.json","cache.py","derive.py","source.py","fixtures.py","controls.py","README.md","basis-dense-parser.py"}
assert pin(payload["inputs.json"])["sha256"]==LOCK
lock=json.loads(payload["inputs.json"])
assert set(lock["files"])==set(payload)-{"inputs.json"}
for name,want in lock["files"].items():
    assert {k:pin(payload[name])[k] for k in ("bytes","sha256","git_blob_sha1")}=={k:want[k] for k in ("bytes","sha256","git_blob_sha1")}
    assert want["mode"]=="100644" and before[name]["mode"]==0o644
for name,raw in payload.items():
    if name.endswith(".py"): ast.parse(raw)
derive_tree=ast.parse(payload["derive.py"])
edit_node=next(n for n in derive_tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="EDITS" for t in n.targets))
edits=ast.literal_eval(edit_node.value)
assert len(edits)==3 and all(type(a)is bytes and type(b)is bytes and a.count(b"\n")==b.count(b"\n")==1 for a,b in edits)
original=payload["basis-dense-parser.py"]
assert len(original)==18770 and pin(original)["sha256"]=="46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71"
candidate=original;spans=[]
for a,b in edits:
    assert candidate.count(a)==1
    offset=candidate.index(a);spans.append({"offset":offset,"before":a.decode(),"after":b.decode()})
    candidate=candidate[:offset]+b+candidate[offset+len(a):]
restored=candidate
for span in reversed(spans):
    a=span["before"].encode();b=span["after"].encode();i=span["offset"]
    assert restored[i:i+len(b)]==b
    restored=restored[:i]+a+restored[i+len(b):]
assert restored==original
actual,actual_row=read(ROOT/"execution-v1/source/actual/dense-parser.py")
assert actual==candidate and len(candidate)==19184 and pin(candidate)["sha256"]=="6629ac16731d92956afbc3da58eaf16a81f66bf64ec15e43df32dc99b36d26a6"
old,new=functions(original),functions(candidate)
assert [(n,l,e)for n,l,e,b,node in old]==[(n,l,e)for n,l,e,b,node in new]
changed=[a[0] for a,b in zip(old,new) if a[3]!=b[3]]
assert changed==["parse_source"]
pold=next(row[-1] for row in old if row[0]=="parse_source")
pnew=next(row[-1] for row in new if row[0]=="parse_source")
req=lambda t:[ast.dump(n,include_attributes=True)for n in ast.walk(t)if isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id=="require"]
assert req(pold)==req(pnew)
assert ast.dump(pold.args,include_attributes=True)==ast.dump(pnew.args,include_attributes=True)
assert [ast.dump(n,include_attributes=True)for n in ast.walk(pold)if isinstance(n,ast.Return)]==[ast.dump(n,include_attributes=True)for n in ast.walk(pnew)if isinstance(n,ast.Return)]
assert original.count(b"\n")==candidate.count(b"\n")
reports={}
for phase in ("source","controls"):
    terminal,trow=read(ROOT/f"execution-v1/{phase}/terminal.json")
    terminal=json.loads(terminal)
    assert terminal["returncode"]==0 and not terminal["timed_out"] and terminal["stdout_eof"] and terminal["stderr_eof"]
    stderr,srow=read(ROOT/f"execution-v1/{phase}/stderr");assert stderr==b""
    report,rrow=read(ROOT/f"execution-v1/{phase}/actual/report.json")
    data=json.loads(report)
    reports[phase]={"terminal":terminal,"terminal_pin":trow,"stderr_pin":srow,"report_pin":rrow,"status":data["status"],
                    "execution_owned_by":"checkout_ci","reviewer_reexecuted":False}
after={}
for name in payload:
    raw,after[name]=read(PKG/name);assert raw==payload[name]
assert before==after
review={
"schema":"heptatorch.noalias3485.dense-regex-cache-independent-readonly-review.v1",
"status":"PASS_LIMITED_FIXED_SOURCE_READONLY_REVIEW",
"reviewer":"native_frontier","package_lock_sha256":LOCK,
"all_eight_package_files":before,"inputs_after":after,"input_bytes_and_physical_identities_unchanged":True,
"original":pin(original),"candidate":actual_row,"complete_inverse":pin(restored),
"edits":spans,"changed_complete_functions":changed,
"unchanged_complete_functions":{a[0]:pin(a[3]) for a,b in zip(old,new) if a[3]==b[3]},
"all_function_locations":[{"name":n,"first_line":l,"last_line":e}for n,l,e,b,node in old],
"original_require_calls_including_source_locations":len(req(pold)),
"all_original_require_calls_arguments_messages_and_locations_unchanged":True,
"read_findings":[
"The three immutable cached collections are block-header parameter bytes, CALL target bytes, and aggregate block census bytes; each fixed regex emits only bytes in the declared exact-source scope.",
"Keys include the full exact bytes and distinct fixed parser/expression tags. No digest-only lookup and no whole parse_source result graph is cached.",
"Each hit or miss returns a new list. Original dictionaries, signature tuples, exports list, call-target sets, raw bodies, gaps, count checks, all original require calls, limits, and return statements remain freshly evaluated.",
"Maximum charged payload, entries, and records bound retention. Oversized and non-exact-bytes inputs still use the scanner; these bounds do not reject additional HIA inputs.",
"The whole original source is recovered by three explicit complete single-line inverse spans. All function names, order, line/end-line positions, unchanged full definitions, parser signature and original guard source locations match.",
"The loader compiles under the supplied original absolute logical filename and injects a local explicit capability. It does not modify caller-owned physical reads and has not been connected to the running reader.",
"Finite control source includes raw/bytearray changes, returned-container mutation, fresh statistics, LRU and capacity bypass, three-tag separation, original guard decisions, and full miss/hit rejection traces. Existing producer terminals were read, not reexecuted."
],
"scope":{
"assumptions":["single-threaded caller","fixed original NAME, CALL and re globals","ordinary fixed regex results and successful normal cache operations"],
"claims":["match byte values and order","fresh mutable collections","unchanged original guard decisions and source locations within the frozen finite rejection domain"],
"not_claimed":["bytes object identity","generic scanner memoization","arbitrary mutated regex globals","concurrent cache calls","identical MemoryError or asynchronous interruption behavior","identical scanner/helper exception frames","RSS equals charged payload","full-reader report equality","performance saving","native or numerical qualification"]
},
"concrete_blockers_found_in_declared_scope":[],
"existing_execution_observations":reports,
"reviewer_executed_original_parser":False,"reviewer_executed_cache":False,
"reviewer_executed_source_producer_or_controls":False,"full_reader_executed":False,
"compiler_executed":False,"native_executed":False,"Torch_executed":False,
"performance_qualified":False,"runtime_qualified":False}
target=OUT/"review.json"
raw=(json.dumps(review,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
with target.open("xb")as f:f.write(raw)
assert target.read_bytes()==raw
print(json.dumps({"status":review["status"],"review":str(target),**pin(raw),"package_files":len(before),"changed":changed,"original_require_calls":len(req(pold))},sort_keys=True))


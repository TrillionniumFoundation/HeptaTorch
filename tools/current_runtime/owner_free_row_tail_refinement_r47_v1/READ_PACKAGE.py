"""Default verifies complete archived records. --replay-boundaries replays
only the frozen64/6 symbolic and227 original-HIA controls. No constructor,
full196, SOURCE, compiler or native execution."""
import base64,copy,hashlib,json,os,resource,signal,stat,sys,time,types,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(30,30))
resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824))
signal.alarm(45)
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return{k:e[k]for k in("bytes","sha256")}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
root=Path(__file__).resolve().parent;start=time.monotonic();cpu=time.process_time()
def read(name,e=None):
 q=Path(name);need(not q.is_absolute()and q.parts and all(x not in(".","..")for x in q.parts),"safe package path")
 p=root/q;need(not any(x.is_symlink()for x in(p,*p.parents)),"ordinary package file")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single regular file");raw=f.read();z=os.fstat(f.fileno())
 q=p.lstat();need(all(getattr(a,k)==getattr(z,k)==getattr(q,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable complete bytes")
 if e is not None:need(pin(raw)==ident(e),"whole package identity "+name)
 return raw
def unzip(b,e):
 d=zlib.decompressobj();r=d.decompress(b)+d.flush()
 need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(r)==ident(e),"one complete exact zlib stream")
 return r
mr=read("MANIFEST.json");manifest=json.loads(mr);lock=json.loads(read("LOCK.json"));need(pin(mr)==lock["manifest"],"whole manifest lock")
raw={n:read(n,e)for n,e in manifest["files"].items()};need(raw["READ_PACKAGE.py"]==Path(__file__).read_bytes(),"whole reader identity")
need(sys.argv[1:]in([],["--replay-boundaries"]),"explicit optional boundary replay")
inverses=[]
for name in sorted(n for n in raw if n.startswith("controls/")and "INVERSE" in n):
 j=json.loads(raw[name]);s=j["before"]["whole_utf8"];a=s
 need(pin(s.encode())==ident(j["before"]),"complete inverse before")
 for e in j["edits"]:
  at=e["offset"];need(s[at:at+len(e["before_utf8"])]==e["before_utf8"],"forward span")
  s=s[:at]+e["after_utf8"]+s[at+len(e["before_utf8"]):]
 need(s==j["after"]["whole_utf8"]and pin(s.encode())==ident(j["after"]),"complete inverse after")
 for e in reversed(j["edits"]):
  at=e["offset"];need(s[at:at+len(e["after_utf8"])]==e["after_utf8"],"reverse span")
  s=s[:at]+e["before_utf8"]+s[at+len(e["after_utf8"]):]
 need(s==a,"complete code inverse");inverses.append(dict(path=name,edits=len(j["edits"])))
S=json.loads(raw["controls/FREE_TAIL_SPEC.json"]);entry=S["functions"]["so_audit_records"];s=entry["before"]["whole_utf8"]
need(pin(s.encode())==ident(entry["before"]),"whole product before")
for e in entry["exact_edits"]:
 at=e["offset"];need(s[at:at+len(e["before_utf8"])]==e["before_utf8"],"product forward");s=s[:at]+e["after_utf8"]+s[at+len(e["before_utf8"]):]
need(s==entry["after"]["whole_utf8"]and pin(s.encode())==ident(entry["after"]),"whole product after")
for e in reversed(entry["exact_edits"]):
 at=e["offset"];need(s[at:at+len(e["after_utf8"])]==e["after_utf8"],"product reverse");s=s[:at]+e["before_utf8"]+s[at+len(e["after_utf8"]):]
need(s==entry["before"]["whole_utf8"],"whole product inverse")
need(raw["controls/so_audit_records.after.hepta"]==entry["after"]["whole_utf8"].encode(),"whole separately archived product after")
idx=json.loads(raw["proofs/INDEX.json"]);pieces=[];offset=0
for e in idx["parts"]:
 b=base64.b64decode(raw[e["path"]],validate=True);need(pin(b)==e["packed_slice"]and e["packed_offset"]==offset,"every original compressed slice")
 pieces.append(b);offset+=len(b)
packed=b"".join(pieces);need(pin(packed)==ident(idx["original_file"]),"whole original compressed proof")
proof_raw=unzip(packed,idx["decoded"]);P=json.loads(proof_raw)
R=json.loads(raw["records/REPORT.json"]);H=json.loads(raw["records/HANDOFF.json"]);A=json.loads(raw["records/ACTUAL.json"]);Q=json.loads(raw["controls/INPUTS.json"]);request=json.loads(raw["records/REQUEST.json"])
need(R["status"]=="PASS_FREE_TAIL_RELATION_AND_ONE_ORIGINAL_CONSTRUCT_ONLY"and H["status"]==R["status"],"original finite qualification")
need(ident(H["report"])==pin(raw["records/REPORT.json"])and R["proof"]==H["proof"]and R["proof"]["decoded"]==idx["decoded"]and ident(R["proof"]["file"])==pin(packed),"all complete authority pins")
need(A["exit_code"]==0 and not A["outer_timeout"]and A["all_inputs_unchanged"]and R["all_inputs_unchanged"],"original actual exit and watched inputs")
need(ident(A["request"])==pin(raw["records/REQUEST.json"])and ident(A["stdout"])==pin(raw["records/stdout.log"])and ident(A["stderr"])==pin(raw["records/stderr.log"])and not raw["records/stderr.log"],"complete raw request and both streams")
need(Q["limits"]==dict(cpu_seconds=60,alarm_seconds=60,memory_max_bytes=2147483648),"fixed original model limits")
need(R["resource_limits_actual"]==dict(cpu=[60,60],address_space=[2147483648,2147483648],alarm_seconds_declared=60),"observed original POSIX limits")
need(request["child_POSIX_limits"]==dict(cpu_seconds=60,address_space_bytes=2147483648,alarm_seconds=60)and request["outer_wait_seconds"]==65,"unchanged launcher contract")
for n in("full196_executed","SOURCE_executed","compiler_executed","native_executed"):need(R[n]is False,"no qualification inheritance")
sym=P["symbolic_relation"];need(len(sym["relation"]["assignments"])==64 and len(sym["relation"]["trap_prefixes"])==6 and len(sym["negative_controls"])==6,"all original symbolic controls")
need(sym["structure"]["unchanged_whole_blocks"]==68 and max(sym["structure"]["highest_slots"])<=2047,"exact unchanged product blocks and original SSA limit")
phy=P["full_HIA_equivalence"];need(len(phy["controls"])==227 and len(phy["negative_controls"])==5 and phy["primitive_shortcut_calls"]==0,"complete actual whole-HIA boundary population")
for e in phy["controls"]:need(e["before_steps"]-e["after_steps"]==e["case"]["expected_block_reduction"]and e["whole_memory_unchanged"],"every physical boundary refinement")
need(all(e["detected"]for e in phy["negative_controls"]),"all physical mutations retained")
hist=P["historical_lexer_boundary_binding"];need(len(hist["original_controls"])==28 and len(hist["definition_controls"])==3,"original historical28+3 retained, not rerun")
src=P["source_relation"];need(len(src["owners"])==64 and src["all41_feature_postimages_unchanged"]and src["both_orders_equal"]and src["both_full_inverses_equal"]and src["all_ABIs_and_DAG_unchanged"],"whole original source relation records")
cp=P["construction_comparison"];obs=cp["observations"];need(len(obs)==2,"one paired fresh construction")
mem=[];outs=[];reqs=[]
for e in obs:
 need(len(e["strict_original_checks"])==39 and all(x["actual"]==x["expected"]for x in e["strict_original_checks"]),"all39 recorded original assertions")
 m=e["whole_memory"];need(m["encoding"]=="zlib-base64","exact original memory encoding");mem.append(unzip(base64.b64decode(m["data"],validate=True),m))
 o=e["whole_output"];need(o["encoding"]=="hex","exact original output encoding");ob=bytes.fromhex(o["data"]);need(pin(ob)==ident(o),"whole original output");outs.append(ob);reqs.append(bytes.fromhex(e["request_hex"]))
need(mem[0]==mem[1]and outs[0]==outs[1]and reqs[0]==reqs[1]and obs[0]["strict_original_checks"]==obs[1]["strict_original_checks"],"complete paired Owner/output/request/assertions")
need(obs[0]["root_state"]==obs[1]["root_state"]and obs[0]["named_state"]==obs[1]["named_state"],"full intermediate state identities")
old,new=[e["counters"]for e in obs];need(old["steps"]==281359 and new["steps"]==260611,"actual full block counts")
for k in("calls","reads","request_reads","depth","stack","error_word"):need(old[k]==new[k],"unchanged full dynamic diagnostics "+k)
need(old["reads"]==215845,"original complete reads")
diff=cp["exact_block_refinement"];need(diff["reduction"]==20748==14*sum(x["count"]for x in diff["complete_original_Owner_census"]),"full exact free-row contribution")
need(all(x["count"]==len(x["complete_free_rows"])for x in diff["complete_original_Owner_census"]),"every free row retained")
normalized=copy.deepcopy(obs[1]["record"]);normalized["steps"]=obs[0]["record"]["steps"];need(normalized==obs[0]["record"],"only declared step diagnostic changes")
replayed=False
if sys.argv[1:]:
 def module(name,body):
  m=types.ModuleType(name);exec(compile(body,name+".py","exec"),m.__dict__);return m
 V=module("_archived_free_tail_V",raw["controls/INDEPENDENT_VERIFY.py"]);M=module("_archived_free_tail_M",raw["controls/FULL_HIA_MODEL.py"])
 need(enc(V.verify(S))==enc(sym),"complete independent symbolic replay")
 need(enc(M.verify(S,raw["controls/SOURCE_MODEL.original.py"],mem[0]))==enc(phy),"complete original-HIA boundary replay")
 replayed=True
print(json.dumps(dict(status="PASS_COMPLETE_ARCHIVED_RECORDS",files=len(raw)+2,decoded_proof=pin(proof_raw),complete_code_inverses=inverses,physical_boundary_controls=227,symbolic_classes=64,symbolic_trap_prefixes=6,paired_original_assertions=[39,39],boundary_replay=replayed,paired_construct_rerun=False,full196_rerun=False,SOURCE=False,compiler=False,native=False,elapsed_seconds=time.monotonic()-start,CPU_seconds=time.process_time()-cpu),sort_keys=True),flush=True)

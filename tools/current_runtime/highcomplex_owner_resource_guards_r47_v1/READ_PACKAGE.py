"""Default offline reader: complete original record/proof identities only.
No HIA interpretation, construction, SOURCE, compilation or native process is run."""
import base64,hashlib,json,os,resource,signal,stat,sys,time,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(45)
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return{k:e[k]for k in("bytes","sha256")}
def decode_zlib(packed,expected):
 d=zlib.decompressobj();raw=d.decompress(packed)+d.flush()
 need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==ident(expected),"complete single zlib stream identity")
 return raw
root=Path(__file__).resolve().parent;started=time.monotonic();cpu=time.process_time()
def read(name,e=None):
 p=Path(name);need(not p.is_absolute()and p.parts and all(x not in(".","..")for x in p.parts),"safe relative logical path")
 p=root/p;need(not any(x.is_symlink()for x in(p,*p.parents)),"ordinary path")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single regular file");raw=f.read();z=os.fstat(f.fileno())
 t=p.lstat();need(all(getattr(a,k)==getattr(z,k)==getattr(t,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable whole file")
 if e is not None:need(pin(raw)==ident(e),"exact package file "+name)
 return raw
mr=read("MANIFEST.json");M=json.loads(mr);lock=json.loads(read("LOCK.json"));need(pin(mr)==lock["manifest"],"complete manifest lock")
raw={name:read(name,e)for name,e in M["files"].items()}
need(raw["READ_PACKAGE.py"]==Path(__file__).read_bytes(),"reader whole identity")
for name in("controls/ORIGINAL_RUN_INVERSE.json","controls/COUNT_CORRECTION_INVERSE.json","controls/V2_LAUNCH_INVERSE.json","attribution/RUN_INVERSE.json"):
 inv=json.loads(raw[name]);rows=inv.get("files",[inv])
 for row in rows:
  a=row["before"]["whole_utf8"];b=row["after"]["whole_utf8"]
  need(pin(a.encode())==ident(row["before"])and pin(b.encode())==ident(row["after"]),"full code endpoints")
  s=a
  for e in row["exact_edits"]:need(s.count(e["before"])==1,"unique full forward");s=s.replace(e["before"],e["after"],1)
  need(s==b,"full forward result")
  for e in reversed(row["exact_edits"]):need(s.count(e["after"])==1,"unique full inverse");s=s.replace(e["after"],e["before"],1)
  need(s==a,"full inverse result")
I=json.loads(raw["records/proofs/INDEX.json"]);need(set(I["members"])=={"hotspot","guard_v1","guard_v2"},"complete three proof members")
proofs={}
for name,e in I["members"].items():
 pieces=[];offset=0
 for part in e["parts"]:
  text=raw["records/proofs/"+part["path"]];need(pin(text)==ident(part)and text.endswith(b"\n")and text.count(b"\n")==1,"exact single-line base64 part")
  chunk=base64.b64decode(text[:-1],validate=True);need(pin(chunk)==part["decoded"]and part["offset"]==offset,"exact contiguous decoded part")
  pieces.append(chunk);offset+=len(chunk)
 packed=b"".join(pieces);need(pin(packed)==ident(e["original"]["file"]),"complete compressed original identity")
 proofs[name]=json.loads(decode_zlib(packed,e["original"]["decoded"]))
reports={}
for prefix,key,code in(("hotspot","hotspot",0),("v1-failure","guard_v1",1),("v2-pass","guard_v2",0)):
 base="records/"+prefix+"/";R=json.loads(raw[base+"REPORT.json"]);A=json.loads(raw[base+"ACTUAL.json"]);Q=json.loads(raw[base+"REQUEST.json"]);H=json.loads(raw[base+"HANDOFF.json"])
 need(A["exit_code"]==code and A["outer_timeout"]is False and A["all_inputs_unchanged"]and R["all_inputs_unchanged"],"exact actual terminal and unchanged inputs")
 need(A["request"]["sha256"]==pin(raw[base+"REQUEST.json"])["sha256"]and ident(H["report"])==pin(raw[base+"REPORT.json"]),"original request/report crosspins")
 for stream in("stdout","stderr"):need(ident(A[stream])==pin(raw[base+stream+".log"]),"complete original stream")
 need(R["proof"]==I["members"][key]["original"],"exact report original proof pins")
 limits=R.get("resource_limits_actual",R.get("limits_actual"))
 need(limits["cpu"]==[60,60]and limits["address_space"]==[2147483648,2147483648],"original limits recorded")
 need(R["SOURCE_executed"]is False and R["native_executed"]is False,"separate qualifications")
 reports[key]=R
need(reports["guard_v1"]["status"].startswith("FAIL_")and reports["guard_v1"]["error"]["text"]=="exact guard-only static deltas","original V1 failure preserved")
need(reports["guard_v2"]["status"]=="PASS_THREE_GUARD_RELATION_AND_ONE_ORIGINAL_CONSTRUCT_ONLY","actual finite scope")
S=json.loads(raw["source/PATCH_SPEC.json"]);old=json.loads(raw["controls/GUARD_SPEC.v1.json"])
need(S["functions"]==old["functions"]and S["dependencies"]==old["dependencies"],"no HIA change in count correction")
need(sum(e["after"]["whole_utf8"].count(" = ")-e["before"]["whole_utf8"].count(" = ")for e in S["functions"].values())==1==S["expected_static_deltas"]["instructions"],"original assignment-instruction metric")
P=proofs["guard_v2"];need(P["symbolic_relation"]["total_assignments"]==288 and len(P["symbolic_negative_controls"])==6,"complete finite relation")
G=P["full_HIA_equivalence"];need(len(G["controls"])==255 and len(G["negative_controls"])==5 and G["primitive_shortcut_calls"]==0,"complete real-HIA trace boundary records")
need(all(x["detected"]for x in P["symbolic_negative_controls"]+G["negative_controls"]),"all eleven negative controls")
need(G["all_value_error_whole_memory_ordered_calls_and_byte_reads_equal"]and G["original_VM_methods_unchanged"],"declared complete trace and VM boundary")
SR=P["source_relation"];need(len(SR["owners"])==64 and SR["all41_feature_postimages_unchanged"]and SR["all63_other_units_byte_identical"]and SR["all_ABIs_and_DAG_unchanged"]and SR["both_orders_equal"]and SR["both_full_inverses_equal"],"whole source relation scope")
C=P["construction_comparison"];a,b=C["observations"];need(a["variant"]=="original41"and b["variant"]=="original41_plus_three_guard_CFGs","both fresh original variants")
need(a["strict_original_checks"]==b["strict_original_checks"]and len(a["strict_original_checks"])==39 and all(x["actual"]==x["expected"]for x in a["strict_original_checks"]),"all39 original expectations")
def memory(e):return decode_zlib(base64.b64decode(e["data"],validate=True),e)
ma=memory(a["whole_memory"]);mb=memory(b["whole_memory"]);HP=proofs["hotspot"]
need(ma==mb==memory(HP["whole_memory"]),"full actual Owner equality")
for field,whole in(("root_state","whole_root_memory"),("named_state","whole_named_memory")):
 actual=memory(HP[whole]);need(a[field]==b[field]==pin(actual),"complete intermediate memory identity")
need(a["whole_output"]==b["whole_output"]and bytes.fromhex(a["whole_output"]["data"]).hex()==HP["whole_output_hex"],"complete output")
need(pin(bytes.fromhex(a["whole_output"]["data"]))==ident(a["whole_output"])and a["request_hex"]==b["request_hex"]==HP["request_hex"],"whole output/request identity")
ac=a["counters"];bc=b["counters"];need(ac==HP["counters"],"unmodified actual41 baseline")
for name in("calls","reads","request_reads","depth","stack","error_word"):need(ac[name]==bc[name],"all non-step counters")
reduction=sum(ac["calls"][name]*S["expected_same_construct_block_refinement"][name]for name in S["functions"])
need(ac["steps"]==376477 and bc["steps"]==281359==ac["steps"]-reduction,"exact full dynamic block relation")
ar=a["record"];br=dict(b["record"]);br["steps"]=ar["steps"];need(ar==br==HP["record"],"only exact step diagnostic changes")
need(C["original_plan"]==HP["whole_original_plan"]and C["original_reference"]==HP["whole_original_reference"],"original case/reference identity")
need(pin(C["original_plan"]["whole_utf8"].encode())==ident(C["original_plan"]),"full original plan bytes")
need(sum(x["exclusive_blocks"]for x in HP["functions"])==376477 and {x["name"]:x["calls"]for x in HP["functions"]}==ac["calls"],"entire attribution partition")
print(json.dumps(dict(status="PASS_OFFLINE_COMPLETE_ORIGINAL_RECORDS_ONLY",files=len(raw),proofs=3,symbolic_assignments=288,full_HIA_controls=255,negative_controls=11,original_assertions_each=39,before_blocks=ac["steps"],after_blocks=bc["steps"],Owner196_qualification=None,SOURCE_qualification=None,native_qualification=None,elapsed_seconds=time.monotonic()-started,CPU_seconds=time.process_time()-cpu),sort_keys=True))

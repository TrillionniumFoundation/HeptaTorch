"""Read complete hosted SOURCE records and output identities without rerunning SOURCE."""
import sys,os,json,hashlib,stat,zlib,time,resource,signal
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(60)
base=Path(sys.argv[1]);out=base/"independent-read-v2";out.mkdir(exist_ok=False);start=time.monotonic()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return{k:e[k]for k in("bytes","sha256")}
def read(p,e=None):
 p=Path(p);assert p.is_absolute()and not any(q.is_symlink()for q in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;b=f.read();z=os.fstat(f.fileno())
 assert all(getattr(a,k)==getattr(z,k)==getattr(p.stat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
 if e is not None:assert pin(b)==ident(e),str(p)
 return b
def put(n,b):
 if not isinstance(b,bytes):b=(json.dumps(b,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 p=out/n
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(p)==b;return dict(path=str(p),**pin(b))
put("READ_SOURCE_RECORDS.py",sys.argv[3].encode());original=sys.argv[2].encode();assert pin(original)==dict(bytes=38888,sha256="ef9b0c8cc9a6d20bef33ce8efd7723c95d0ce69bede922f3af3e8562e31b4243");put("ORIGINAL_EF9B_INDEX.json",original);E=json.loads(original)
index_raw=read(base/"REPORT.json",dict(bytes=71982,sha256="0b347036428cd2517b918d91b7a6006025a1ab34b135eb5dc698aef3c3109f90"));collection=json.loads(index_raw);files={x["path"]:x for x in collection["files"]}
assert len(files)==collection["file_count"]==350 and sum(x["bytes"]for x in files.values())==108332515
root=base/"files";prefix="/home/runner/work/_temp/integral-source-r47-52267258930-1/"
def local(e):
 path=e["path"];assert path.startswith(prefix);rel=path[len(prefix):];assert rel in files and ident(files[rel])==ident(e)
 return root/rel
def load(e):return json.loads(read(local(e),e))
for n,e in files.items():assert str(Path(n))==n and not Path(n).is_absolute()and ".."not in Path(n).parts;read(root/n,e)
F=json.loads(read(root/"FINAL_REPORT.json",files["FINAL_REPORT.json"]));A=load(F["artifacts"])
assert F["status"]=="PASS_FRESH_PORTABLE_INTEGRAL_SOURCE_ONLY"and F["identity"]==dict(commit="19bb99bc794cd5a4d4d9d3611080e14460039491",repository="TrillionniumFoundation/HeptaTorch",run_attempt="1",run_id="52267258930",workflow="HIA portable integral diagnostics SOURCE")
assert A["file_count"]==len(A["files"])==348
assert set(x["relative_path"]for x in A["files"])==set(files)-{"ARTIFACT_INDEX.json","FINAL_REPORT.json"}
for x in A["files"]:assert local(x)==root/x["relative_path"]
assert len(F["stages"])==2
stages=[]
for stage,budget in zip(F["stages"],(60,180)):
 assert stage["actual_execution"]and stage["status"]=="PASS"and stage["exit_code"]==0 and stage["timeout_seconds"]==budget and stage["memory_max_bytes"]==2147483648
 r=load(stage["receipt"]);o=load(r["observed_cgroup"]);load(r["launch"])
 assert r["new_CI_execution"]and r["exit_code"]==0 and r["output_complete"]and not r["supervisor_timeout"]and r["error"]is None and r["elapsed_seconds"]<budget and r["timeout_seconds"]==budget and r["memory_max_bytes"]==2147483648
 assert int(o["memory_max"])==2147483648 and int(o["runtime_max_seconds"])==budget
 for k in("stdout","stderr"):read(local(r[k]),r[k])
 assert r["stderr"]["bytes"]==0
 stages.append(dict(name=stage["name"],seconds=r["elapsed_seconds"],timeout=budget,memory=2147483648,receipt=stage["receipt"]))
S=F["stages"][1]["integration"];R=load(S["report"]);I=load(S["source_index"]);H=load(S["handoff"]);U=load(S["unit_proof"])
assert R["status"]=="PASS_INTEGRAL_LEAF_DIAGNOSTICS_AND_GRAPH_REQUEST_SOURCE_ONLY"and R["full_SOURCE_admission"]is None and I["actual_source"]is True and F["original_SOURCE_program_unchanged"]and F["all_fixed_inputs_and_original_ci22_unchanged"]
assert all(R[k]for k in("all64_original14_passed","all_functions_and64_native_ssa_passed","all4459_and4487_CFGs_reachable","all_declarations_unique","all4640_getter_states_and_three_mutations_replayed","all160_client_cases_and480_calls_per_role_replayed","graph40_comparisons_and_four_mutations_passed","all_original_owner_and_adjoint_models_replayed"))
assert R["counts_after"]==dict(functions=4459,blocks=44324,instructions=211201,external_calls=25193,unit_count=64)
assert I["limits"]==E["limits"]==R["limits"]and len(I["limits"])==14 and U["all_import_export_ABI_and_DAG_unchanged"]and len(U["units"])==64
assert not any(R[k]for k in("Torch_executed","compiler_executed","native_executed"))and R["actual_cold"]is None and R["actual_native"]is None
for group in("source82","client14","canonical_client14"):
 assert set(I[group])==set(E[group])
 for name,e in I[group].items():assert ident(e)==ident(E[group][name]);read(local(e),e)
packed={}
for path,e in S["packed_proofs"].items():
 raw=read(local(e["file"]),e["file"]);z=zlib.decompressobj();decoded=z.decompress(raw,e["decoded"]["bytes"]+1);assert z.eof and not z.unused_data and not z.unconsumed_tail;decoded+=z.flush();assert pin(decoded)==e["decoded"]
 packed[Path(path).name]=json.loads(decoded)
inverse=packed["COMPLETE_SOURCE82_CLIENT28_INVERSE.json.zlib"];assert inverse["whole_forward_inverse"]and inverse["after_index"]==I
before=json.loads(read(root/"inputs/controls/PARENT_SOURCE_INDEX.json"));assert inverse["before_index"]==before
count=0
for group,directory in(("source82","source82"),("client14","client14"),("canonical_client14","canonical-client14")):
 assert set(inverse["groups"][group])==set(I[group])
 for name,row in inverse["groups"][group].items():
  b=row["before_utf8"].encode();a=row["after_utf8"].encode();assert pin(b)==ident(row["before"])==ident(before[group][name]);assert pin(a)==ident(row["after"])==ident(I[group][name])
  assert b==read(root/"inputs/parent110"/directory/name)and a==read(local(I[group][name]),I[group][name]);count+=1
assert count==110
cfg=packed["COMPLETE_NATIVE_CFG_REACHABILITY.json.zlib"];assert cfg["status"]=="PASS_ALL_NATIVE_CFG_REACHABILITY"and cfg["aggregate_functions"]==4459 and cfg["unit_function_instances"]==4487 and len(cfg["rows"])==8946
for row in cfg["rows"]:assert set(row["reachable"])==set(row["order"])==set(row["block_identities"])and len(row["order"])==row["blocks"]
ssa=packed["ORIGINAL_NATIVE_SSA_ALL_FUNCTIONS.json.zlib"];assert ssa["all_original_checker_and_independent_counts_equal"]and ssa["maximum_highest_slot"]==2046 and ssa["limit_highest_slot"]==2047
getter=packed["COMPLETE_GETTER_MODEL.json.zlib"];assert len(getter["states"])==4640 and len(getter["mutations"])==3 and all(x["rejected"]for x in getter["mutations"])
preserved=packed["COMPLETE_PRESERVED_OWNER_ADJOINT_MODELS.json.zlib"];assert preserved["complete_comparison"]and preserved["owner"]["all_original_tables_and_descriptors_exact"]
report=put("REPORT.json",dict(schema="r47.integral-source-ci.complete-root-read.v1",status="PASS_COMPLETE_HOSTED_SOURCE_RECORD_READBACK_ONLY",files=350,member_bytes=108332515,stages=stages,all110_source_client_bytes_equal_original_ef9b=True,all110_complete_before_after_pairs_read=True,all7_compressed_proofs_completely_decoded=True,all8946_CFG_rows_reachable=True,all14_limits_and64_ABIs_preserved=True,original_source_index=pin(original),actual_source_index=S["source_index"],source_report=S["report"],decoded_proofs={Path(k).name:v["decoded"]for k,v in S["packed_proofs"].items()},elapsed_seconds=time.monotonic()-start,SOURCE_executed=False,compiler_executed=False,native_executed=False))
print(json.dumps(dict(status="PASS_COMPLETE_HOSTED_SOURCE_RECORD_READBACK_ONLY",report=report,elapsed_seconds=time.monotonic()-start)),flush=True)

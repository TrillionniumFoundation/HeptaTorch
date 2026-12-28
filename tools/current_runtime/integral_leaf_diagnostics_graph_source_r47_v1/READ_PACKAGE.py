"""Verify the complete portable parent110, frozen controls and actual SOURCE records."""
import argparse,base64,concurrent.futures,hashlib,json,os,pathlib,stat,sys,zlib
P=pathlib.Path
PARENT={"bytes":37774,"sha256":"0ebe63569723e6590a866461b47af258ae98168d79350a1cdeade2e9ec287b09"}
SOURCE={"bytes":38888,"sha256":"ef9b0c8cc9a6d20bef33ce8efd7723c95d0ce69bede922f3af3e8562e31b4243"}
GROUPS=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return{k:e[k]for k in("bytes","sha256")}
def unique(rows):
 d={}
 for k,v in rows:need(k not in d,"duplicate JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def rel(n):
 p=P(n);need(str(p)==n and n and not p.is_absolute()and ".."not in p.parts,"normalized member");return p
def read(p,e=None):
 p=P(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary absolute input")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single regular file");b=f.read();z=os.fstat(f.fileno())
 need(all(getattr(a,k)==getattr(z,k)==getattr(p.stat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable whole input")
 if e is not None:need(pin(b)==ident(e),"whole member identity "+str(p))
 return b
def put(p,b):
 need(not any(x.is_symlink()for x in(p,*p.parents)),"ordinary output")
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"complete output readback")
 return dict(path=str(p),**pin(b))
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--materialize",type=P);a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"use python -I -S -B")
 root=P(__file__).absolute().parent
 manifest=parse(read(root/"PACKAGE_MANIFEST.json"));raws={n:read(root/rel(n),e)for n,e in manifest["files"].items()}
 need("READ_PACKAGE.py"in raws and raws["READ_PACKAGE.py"]==read(P(__file__).absolute()),"reader identity")
 cm=parse(raws["controls/CONTROL_MANIFEST.json"])
 for n,e in cm["files"].items():need(pin(raws["controls/"+str(rel(n))])==ident(e),"frozen complete control")
 need(pin(raws["controls/PARENT_SOURCE_INDEX.json"])==PARENT,"fixed original parent")
 m=parse(raws["portable-parent/MANIFEST.json"]);need(m["index"]==PARENT and m["member_count"]==110,"complete archive authority")
 need([x["index"]for x in m["parts"]]==list(range(9)),"all nine ordered transport parts")
 parts=[]
 for p in m["parts"]:
  name="portable-parent/"+str(rel(p["member"]));b=raws[name];need(pin(b)==ident(p),"whole transport part");parts.append(b)
 transport=b"".join(parts);need(pin(transport)==m["transport"]and transport.endswith(b"\n")and b"\n"not in transport[:-1]and b"\r"not in transport,"canonical whole transport")
 packed=base64.b64decode(transport[:-1],validate=True);need(base64.b64encode(packed)+b"\n"==transport and pin(packed)==ident(m["archive"]),"complete compressed archive")
 z=zlib.decompressobj();raw=z.decompress(packed,m["decoded"]["bytes"]+1)
 need(not z.unconsumed_tail and z.eof and not z.unused_data,"single complete bounded zlib stream");raw+=z.flush();need(pin(raw)==m["decoded"],"complete decoded archive")
 archive=parse(raw);ib=archive["source_index"]["whole_utf8"].encode();need(pin(ib)==PARENT and ib==raws["controls/PARENT_SOURCE_INDEX.json"],"whole original index bytes")
 I=parse(ib);members={};total=0
 for group,directory,count in GROUPS:
  rows=archive["groups"][group];need(len(rows)==len(I[group])==count and set(rows)==set(I[group]),"all original members")
  for n,row in rows.items():
   b=row["whole_utf8"].encode();need(pin(b)==ident(row)==ident(I[group][n]),"complete original member")
   members[directory+"/"+str(rel(n))]=b;total+=len(b)
 need(len(members)==archive["member_count"]==110 and total==archive["original_member_bytes"]==m["original_member_bytes"],"full original archive population")
 si=raws["actual-source/STATIC_SOURCE_INDEX.json"];need(pin(si)==SOURCE,"actual source index")
 J=parse(si);R=parse(raws["actual-source/REPORT.json"]);A=parse(raws["actual-execution/receipts/integral-leaf-diagnostics-graph-v1/RECEIPT.json"]);O=parse(raws["actual-execution/receipts/integral-leaf-diagnostics-graph-v1/OBSERVED_CGROUP.json"])
 need(R["status"]=="PASS_INTEGRAL_LEAF_DIAGNOSTICS_AND_GRAPH_REQUEST_SOURCE_ONLY"and ident(R["source_index"])==SOURCE,"actual source terminal")
 need(A["exit_code"]==0 and A["output_complete"]and not A["supervisor_timeout"]and A["error"]is None and A["observation_check"]is True,"actual complete source execution")
 need(A["timeout_seconds"]==O["runtime_max_seconds"]==180 and A["memory_max_bytes"]==2147483648 and O["memory_max"]=="2147483648"and A["command"]==O["actual_command"],"original actual SOURCE resource profile")
 need(J["limits"]==I["limits"]and len(J["limits"])==14 and J["unit_count"]==64,"all original64/14")
 need(R["counts_after"]==dict(functions=4459,blocks=44324,instructions=211201,external_calls=25193,unit_count=64),"complete candidate counts")
 for k in("all_original_owner_and_adjoint_models_replayed","owner_and_adjoint_results_identical_except_exact_source_identities","all_complete_model_helpers_bound_to_final_runtime","other26_client_files_unchanged","all64_original14_passed","all_functions_and64_native_ssa_passed","all_declarations_unique","complete82_forward_inverse","complete28_forward_inverse","all4459_and4487_CFGs_reachable","all4640_getter_states_and_three_mutations_replayed","all160_client_cases_and480_calls_per_role_replayed","all_original_client_model_outputs_identical","graph40_comparisons_and_four_mutations_passed","both_client_composition_orders_equal","all_inputs_unchanged"):need(R[k]is True,"recorded complete source predicate "+k)
 need(R["compiler_executed"]is False and R["native_executed"]is False and R["Torch_executed"]is False and R["old_native_qualification_transferred"]is False and J["actual_cold"]is None and J["actual_native"]is None,"source qualification scope")
 output=None;command=None
 if a.materialize is not None:
  out=a.materialize.absolute();need(not out.exists()and root not in out.parents and out not in root.parents,"fresh separate materialization")
  out.mkdir(parents=True);jobs=[]
  for n,b in raws.items():
   if n.startswith("controls/"):jobs.append((out/rel(n),b))
  for n,b in members.items():jobs.append((out/"parent110"/rel(n),b))
  need(len({str(p)for p,b in jobs})==len(jobs),"distinct materialized paths")
  with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:
   futures=[pool.submit(put,p,b)for p,b in jobs]
   written=[f.result()for f in futures]
  output=dict(path=str(out),files=len(written),all_original_bytes_verified=True)
  command=["/usr/bin/python3","-I","-S","-B",str(out/"controls/SOURCE.py"),"--base-assembly",str(out/"parent110"),"--base-index",str(out/"controls/PARENT_SOURCE_INDEX.json"),"--output",str(out/"proposal")]
 print(json.dumps(dict(status="PASS_COMPLETE_PORTABLE_PARENT110_AND_RECORDED_SOURCE",package_files=len(raws),original_members=110,original_member_bytes=total,source_index=SOURCE,materialization=output,fresh_source_cli=command,source_reexecuted=False,native_executed=False,compiler_executed=False,qualification="complete archive and original execution records; a fresh SOURCE CLI execution requires its own resource observation"),sort_keys=True),flush=True)
if __name__=="__main__":raise SystemExit(main())

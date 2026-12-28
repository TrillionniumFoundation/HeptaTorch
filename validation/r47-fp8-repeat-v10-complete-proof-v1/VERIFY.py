"""Strict read-only verification of the original V10 proof. Never executes HIA."""
import argparse,base64,hashlib,json,os,re,stat,sys,zlib
from pathlib import Path
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def unique(rows):
 d={}
 for k,v in rows:need(k not in d,"duplicate JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def read(root,name,expected=None):
 p=Path(name);need(not p.is_absolute()and all(x not in("..",".","")for x in p.parts),"relative member")
 q=root/p;need(all(not x.is_symlink()for x in[q,*q.parents]if x!=root.parent),"no symlink")
 fd=os.open(q,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link member")
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  c=os.fstat(fd);need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(c.st_dev,c.st_ino,c.st_size,c.st_mtime_ns,c.st_ctime_ns),"stable whole member")
 finally:os.close(fd)
 if expected is not None:need(pin(b)=={k:expected[k]for k in("bytes","sha256")},"whole member hash "+name)
 return b
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated strict reader")
 ap=argparse.ArgumentParser();ap.add_argument("--package",type=Path,default=Path(__file__).resolve().parent);args=ap.parse_args();root=args.package.resolve()
 lock=parse(read(root,"LOCK.json"));mr=read(root,"MANIFEST.json",lock["manifest"]);M=parse(mr)
 rows=M["files"];need(len(rows)==len({r["path"]for r in rows}),"unique exact file list")
 expected={r["path"]for r in rows}|{"MANIFEST.json","LOCK.json"};found={str(p.relative_to(root))for p in root.rglob("*")if p.is_file()};need(found==expected,"complete closed membership")
 blobs={r["path"]:read(root,r["path"],r)for r in rows};I=parse(blobs["PROOF_INDEX.json"]);R=parse(blobs["REPORT.raw.json"]);W=parse(blobs["WAIT4.raw.json"])
 need(pin(blobs["REPORT.raw.json"])=={k:I["raw_report"][k]for k in("bytes","sha256")}and pin(blobs["WAIT4.raw.json"])=={k:I["raw_wait4"][k]for k in("bytes","sha256")},"original actual records")
 encoded=b""
 for row in I["parts"]:
  b=blobs[row["path"]];need(pin(b)=={k:row[k]for k in("bytes","sha256")}and b.endswith(b"\n")and b.count(b"\n")==1,"exact one-line archive part")
  encoded+=b[:-1]
 packed=base64.b64decode(encoded,validate=True);need(base64.b64encode(packed)==encoded,"canonical complete base64")
 need(pin(packed)=={k:I["original_proof"]["compressed"][k]for k in("bytes","sha256")},"whole original compressed stream")
 bound=I["original_proof"]["decoded"];need(type(bound["bytes"])is int and 0<bound["bytes"]<=32000000,"fixed bounded proof")
 z=zlib.decompressobj();raw=z.decompress(packed,bound["bytes"]+1)
 need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(raw)==bound,"exact bounded original complete decoded proof")
 P=parse(raw);N=P["model"];want=dict(original_cases=4,original_repeat_steps=8,negative_controls=130,helper_mutations=4,rollback_states=32,rollback_mutations=6)
 need(P["schema"]=="r47.fp8-repeat-owner-followup-complete-proof.v1"and N["schema"]=="r47.fp8-repeat-owner-negative-model.v1"and N["counts"]==R["counts"]==I["counts"]==want,"exact full original model")
 need(R["status"]=="PASS_FULL_HELPER_NEGATIVE_AND_BOUNDED_OWNER_ROLLBACK_MODEL_ONLY"and W["child_exit_code"]==0 and W["signal"]is None,"actual successful original terminal")
 need(W["child_limits"]==dict(cpu_seconds=30,address_space_limit_bytes=1073741824,alarm_seconds=90),"original model budget")
 need(pin(blobs["REPORT.raw.json"])=={k:W["child_artifacts"]["REPORT.json"][k]for k in("bytes","sha256")},"observer exact report binding")
 for v in(P,N,R,W):
  need(v["source_gate_executed"]is False and v["compiler_executed"]is False and v["native_executed"]is False,"no inherited later qualification")
 need([x["case_id"]for x in N["cases"]]==[1386,1584,1782,1980]and all(len(x["repeated"])==2 for x in N["cases"]),"all original cases and repeat steps")
 for row,dtype,typename in zip(N["cases"],(14,15,16,17),("Float8_e4m3fn","Float8_e4m3fnuz","Float8_e5m2","Float8_e5m2fnuz")):
  need(len(row["positive"])==2 and all(x["actual"]==x["expected"]==1 and x["full_memory_unchanged"]is True for x in row["positive"]),"whole positive validators")
  need([x["ordinal"]for x in row["repeated"]]==[2,3],"second and third backward")
  for x in row["repeated"]:
   need(x["result"]==0 and x["status"]==64200+dtype and x["retained"]is False and x["before"]==x["after_rollback"]and x["whole_original_owner_unchanged"]is True,"exact repeated error and whole rollback")
   need(x["original_reference_error"]==dict(type="NotImplementedError",qualified_type="builtins.NotImplementedError",message='"add_stub" not implemented for \''+typename+"'"),"original exact reference error")
 need(len(N["negative_controls"])==130 and all(x["actual"]==x["expected"]==0 and x["full_memory_unchanged"]is True for x in N["negative_controls"]),"all strict negative controls")
 need(len(N["helper_mutations"])==4 and all(x["detected"]is True for x in N["helper_mutations"]),"all actual helper mutants")
 T=N["existing_owner_rollback"];need(len(T["rollback_rows"])==32 and len(T["mutations"])==6 and all(x["detected"]is True for x in T["mutations"]),"all original rollback states and mutations")
 need(T["full_owners_step_impl_executed"]is False and N["full_historical_owner_reconstructed"]is False and N["full_owners_step_impl_executed"]is False,"bounded model scope retained")
 for name,row in N["complete_visited_function_bodies"].items():
  need(name.startswith(("runtime__","owners__","rng03__"))and pin(row["whole_utf8"].encode())==row["pin"],"every complete visited HIA body")
 lp=P["instruction_plan"]["complete_proof"];need(lp["original_VM_executable_never_replaced"]and lp["original_namespace_restored"]and lp["full_instruction_execution_preserved"]and lp["all_original_dynamic_assertions_retained"]and lp["complete_original_reparse"],"complete immutable lexical proof")
 need(len(P["instruction_plan"]["boundary"]["controls"])==42 and len(P["instruction_plan"]["boundary"]["negative_controls"])==6 and len(P["primitive_projection"]["boundary"]["results"])==110 and len(P["primitive_projection"]["boundary"]["negative_controls"])==13,"all original lexical and primitive controls")
 need(len(P["instruction_plan"]["boundary"]["identity_guard"]["mutation_controls"])==18,"all typed code fields")
 result=dict(status="PASS_COMPLETE_ORIGINAL_MODEL_PROOF_READBACK_ONLY",files=len(expected),compressed=pin(packed),decoded=pin(raw),counts=want,visited_bodies=len(N["complete_visited_function_bodies"]),actual_exit_code=W["child_exit_code"],model_rerun=False,source_gate_executed=False,compiler_executed=False,native_executed=False)
 print(json.dumps(result,sort_keys=True));return result
if __name__=="__main__":main()

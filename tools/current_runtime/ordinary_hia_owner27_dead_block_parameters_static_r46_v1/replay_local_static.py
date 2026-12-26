#!/usr/bin/env python3
"""Recheck exact HIA projections and recorded ELF objects. Never invokes a compiler."""
import argparse,ast,base64,hashlib,json,os,stat,struct,sys,types,zlib
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def need(ok,message):
 if not ok:raise ValueError(message)
def safe_read(p):
 p=Path(p)
 need(not any(x.is_symlink()for x in(p,*p.parents)),"symlink input")
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  s=os.fstat(f.fileno());need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"nonregular or hardlinked input")
  b=f.read();e=os.fstat(f.fileno())
 need((s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(e.st_dev,e.st_ino,e.st_size,e.st_mtime_ns,e.st_ctime_ns),"input changed")
 return b
def module(name,raw):
 m=types.ModuleType(name);m.__file__=name;exec(compile(raw,name,"exec"),m.__dict__);return m
def functions(raw):
 ls=raw.decode().splitlines(keepends=True)
 return{n.name:"".join(ls[n.lineno-1:n.end_lineno]).encode()for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--output",required=True);a=ap.parse_args()
 root=Path(__file__).resolve().parent;out=Path(a.output).absolute()
 need(not out.exists(),"output must be absent")
 lock=json.loads(safe_read(root/"LOCK.json"));manraw=safe_read(root/"PACKAGE_MANIFEST.json")
 need(pin(manraw)==lock["manifest"],"manifest pin")
 manifest=json.loads(manraw);expected=set(manifest["files"])|{"LOCK.json","PACKAGE_MANIFEST.json"}
 actual={p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}
 need(actual==expected,"complete physical membership differs")
 raw={}
 for rel,p in manifest["files"].items():
  need(not Path(rel).is_absolute()and".."not in Path(rel).parts,"unsafe member")
  raw[rel]=safe_read(root/rel);need(pin(raw[rel])=={k:p[k]for k in("bytes","sha256")},"member pin "+rel)
 def b(n):return raw[n]
 def j(n):return json.loads(b(n))
 ids=j("ORIGINAL_LOGICAL_IDENTITIES.json")
 for name,p in ids["files"].items():need(pin(b(name))==p["public"],"projected identity "+name)
 C=module("HIA_CFG.py",b("code/HIA_CFG.py"));T=module("TRANSFORM.py",b("code/TRANSFORM.py"));V=module("INDEPENDENT_VERIFIER.py",b("code/INDEPENDENT_VERIFIER.py"));TS=module("STRUCTURAL_TESTS.py",b("code/STRUCTURAL_TESTS.py"))
 before=b("source/owner27.before.hepta");after=b("source/owner27.after.hepta")
 rewritten,plan=T.transform(C,before);need(rewritten==after,"transform whole owner")
 need(T.inverse(after,plan)==before,"transform inverse")
 need(enc(plan)==b("proof/FIXED_POINT_TRANSFORM_CERTIFICATE.json"),"original transform certificate")
 effect=V.verify(C,before,after);need(enc(effect)==b("proof/COMPLETE_ALL_FUNCTION_BLOCK_PROJECTION_PROOF.json"),"full independent proof")
 tests=TS.run(C,T,V);need(enc(tests)==b("proof/STRUCTURAL_TEST_REPORT.json"),"all structural tests")
 fixed,p2=T.transform(C,after);need(fixed==after and p2["removed_parameters"]==0,"fixed-point idempotence")
 need(len(effect["functions"])==116 and effect["blocks"]==1651 and effect["operation_count"]==7316 and effect["deleted_parameters"]==434,"whole projection population")
 need(len(effect["changed_functions"])==62,"changed functions")
 M=module("fixed_original_build.py",b("code/build.py"));aa=M.parse_source(before,unit=True);bb=M.parse_source(after,unit=True)
 contract=j("proof/SOURCE_CONTRACT.json");scope=j("proof/COMPLETE_CONSERVATIVE_SCOPE.json")
 need(M.LIMITS==lock["original14limits"]==contract["limits"],"14 original limits")
 need(M.COMPILER==lock["compiler"]["sha256"],"fixed compiler identity")
 for k in("signatures","imports","exports","calls","functions","blocks","instructions"):need(aa[k]==bb[k],"original ABI/operations "+k)
 need(aa["functions"]==116 and len(aa["signatures"])==244,"definition/signature count")
 need({n for n,x in aa["definitions"].items()if bb["definitions"][n]!=x}==set(contract["changed_functions"]),"changed-body inventory")
 need(not contract["new_functions"]and not contract["new_imports"]and not contract["new_exported_functions"],"unexpected ABI addition")
 for n,p in contract["changed_functions"].items():need(pin(aa["definitions"][n])==p["before"]and pin(bb["definitions"][n])==p["after"],"whole function "+n)
 for side,body,tree in(("before",before,aa),("after",after,bb)):
  need(pin(body)==contract[side]["whole"],"whole source contract")
  counts=dict(functions=tree["functions"],signatures=len(tree["signatures"]),blocks=tree["blocks"],instructions=tree["instructions"],source_bytes=len(body))
  need(counts==contract[side]["counts"],"source counts")
  calls=sum(t.decode()in tree["imports"]for f in tree["definitions"].values()for t in M.CALL.findall(f))
  need(calls==contract["external_call_sites"][side]==981,"external call population")
 pair=j("proof/WHOLE_OWNER_FORWARD_INVERSE.json");need(pair["whole_before"].encode()==before and pair["whole_after"].encode()==after,"complete inverse endpoints")
 tmp=pair["whole_before"]
 for e in pair["edits"]:
  at=e["offset"];need(tmp[at:at+len(e["before"])]==e["before"],"forward edit identity");tmp=tmp[:at]+e["after"]+tmp[at+len(e["before"]):]
 need(tmp==pair["whole_after"],"forward whole inverse")
 for e in reversed(pair["edits"]):
  at=e["offset"];need(tmp[at:at+len(e["after"])]==e["after"],"reverse edit identity");tmp=tmp[:at]+e["before"]+tmp[at+len(e["after"]):]
 need(tmp==pair["whole_before"],"reverse whole inverse")
 for k in("all_function_ABI_import_export_calls_unchanged","all_operation_memory_call_FP_checked_trap_condition_return_bytes_unchanged","all_block_order_and_targets_unchanged","entry_parameters_retained","certificate_verifier_does_not_use_liveness"):need(scope[k]is True,"scope "+k)
 idx=j("provenance/FROZEN_FINAL4415_INDEX.json");members=j("proof/FROZEN_FINAL4415_MEMBER_IDENTITIES.json")
 need(idx["functions"]==4415 and idx["unit_count"]==64 and len(idx["source82"])==82 and len(idx["client14"])==14,"frozen parent membership")
 need(idx["source82"]==members["source82"]and idx["client14"]==members["client14"],"whole parent membership projection")
 key="tools/current_runtime/source/units/scan3920v1_27.hepta"
 need(pin(before)=={k:idx["source82"][key][k]for k in("bytes","sha256")},"actual final4415 before")
 dg=j("proof/PUBLIC_GRAPH_AND_ACTUAL_FINAL4415_DISTINCTION.json");gp=M.parse_source(b("provenance/public_graph_after.hepta"),unit=True)
 need(dg["public_graph_source_is_not_this_baseline"]and dg["no_previous_graph_object_used_as_current_baseline"],"historical graph boundary")
 common=set(gp["definitions"])&set(aa["definitions"])
 same=sorted(n for n in common if gp["definitions"][n]==aa["definitions"][n])
 changes={n:dict(public_graph=pin(gp["definitions"][n]),final4415=pin(aa["definitions"][n]))for n in sorted(common)if gp["definitions"][n]!=aa["definitions"][n]}
 need(same==dg["exact_same_functions"]and changes==dg["changed_function_identities"],"graph/final4415 body distinction")
 need(sorted(set(aa["definitions"])-set(gp["definitions"]))==dg["added_to_graph_baseline"],"graph/final4415 new body distinction")
 inv=j("measurement/MEASUREMENT_CONTROLLER_REQUEST_WHOLE_FORWARD_INVERSE.json")
 old=inv["whole_controller_before"].encode();new=inv["whole_controller_after"].encode()
 need(new==b("measurement/CONTROLLER.py"),"measurement controller")
 tmp=old
 for e in inv["exact_unique_edits"]:
  x=e["before"].encode();y=e["after"].encode();need(tmp.count(x)==1,"unique control forward");tmp=tmp.replace(x,y,1)
 need(tmp==new,"whole measurement control forward")
 for e in reversed(inv["exact_unique_edits"]):
  x=e["after"].encode();y=e["before"].encode();need(tmp.count(x)==1,"unique control reverse");tmp=tmp.replace(x,y,1)
 need(tmp==old,"whole measurement control reverse")
 ff=functions(old);fn=functions(new);need(set(ff)==set(fn)and len(ff)==11,"eleven original control functions")
 for n in ff:need(ff[n]==fn[n]and pin(ff[n])==inv["eleven_control_functions_whole_equal"][n],"original control bytes "+n)
 need(inv["whole_request_after"].encode()==b("measurement/REQUEST.json"),"exact measurement request")
 oldq=json.loads(inv["whole_request_before"]);mq=j("measurement/REQUEST.json")
 dif={k:dict(before=oldq.get(k),after=mq.get(k))for k in sorted(set(oldq)|set(mq))if oldq.get(k)!=mq.get(k)}
 need(dif==inv["field_changes"],"whole request field inverse")
 need(mq["baseline_object"]is None and mq["timeout_seconds_per_tool"]==120,"current baseline and child timeout")
 ml=j("measurement/PREPARED_MEASUREMENT_LAUNCH.json")
 need(json.loads(ml["stdin"])==mq and ml["timeout_seconds"]==330 and ml["memory_max_bytes"]==4294967296 and ml.get("cpu_quota_percent")is None,"outer resource contract")
 report=j("measurement/REPORT.json");need(report["status"]=="PASS_FINAL4415_OWNER27_DEAD_BLOCK_PARAMETERS_ABI_COMPILE_ONLY","actual isolated measurement")
 need(report["original14_limits"]==M.LIMITS,"measured limits")
 helper=module("original_elf_only",b"import struct\n"+ff["elf_section_symbols"])
 objects={};metrics={};relocations={}
 for side in("before","after"):
  e=j("objects/"+side+".elf.json");obj=zlib.decompress(base64.b64decode(e["zlib_base64"],validate=True))
  need(pin(obj)==e["raw"]=={k:report["products"][side]["object"][k]for k in("bytes","sha256")},"actual ELF identity")
  need(len(obj)<=M.LIMITS["object_bytes"]and obj[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<HH",obj,16)==(1,62),"original ELF format/limit")
  metric=helper.elf_section_symbols(obj,contract["symbol_names"]);need(metric==report["products"][side]["elf"],"complete original symbol metrics")
  off=struct.unpack_from("<Q",obj,40)[0];stride,count=struct.unpack_from("<HH",obj,58);nr=0
  for i in range(count):
   h=struct.unpack_from("<IIQQQQIIQQ",obj,off+i*stride)
   if h[1]==4:need(h[9]==24 and h[5]%24==0,"relocation shape");nr+=h[5]//24
  need(nr==report["products"][side]["external_relocations"]==981,"all relocations")
  tree=aa if side=="before"else bb
  need(set(tree["definitions"])<={x["name"]for x in metric["symbols"]if x["section"]},"all defined ELF symbols")
  objects[side]=pin(obj);metrics[side]=metric;relocations[side]=nr
 need(metrics["after"]["text_bytes"]-metrics["before"]["text_bytes"]==report["text_bytes_delta"]==-31298,"measured text delta")
 need(objects["after"]["bytes"]-objects["before"]["bytes"]==report["object_bytes_delta"]==-31304,"measured object delta")
 need(len(report["processes"])==len(report["exact_subprocess_stdin_FIFO_write_opens"])==2,"exact two child/FIFO count")
 for p in report["processes"]:
  need(p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and p["stderr_bytes"]==0,"actual child full0")
  need(p["stdout_sha256"]==objects[p["name"]]["sha256"],"child stdout ELF identity")
 for name,want in(("static",0),("preparation_failed",1),("preparation",0),("measurement",0),("packaging_failed",1)):
  pre="authority/"+name+"/";status=j(pre+"exit.json");started=j(pre+"started.json");w=j(pre+"exit.witness.json")
  need(status["exit_code"]==want and status["output_complete"]and status["output_durable"],"original terminal "+name)
  need(status["job_id"]==started["job_id"]==w["job_id"]and status["launch_nonce"]==started["launch_nonce"]==w["launch_nonce"],"original task identity "+name)
  need(w["exit_sha256"]==ids["files"][pre+"exit.json"]["original"]["sha256"],"original raw witness "+name)
  for stream in("stdout","stderr"):
   r=ids["files"][pre+stream+".log"]["original"];need(status["log_bytes"][stream]["seen"]==status["log_bytes"][stream]["stored"]==r["bytes"]and not status["log_truncated"][stream],"complete original log "+name)
  need(status["log_synced"]["stdout"]and status["log_synced"]["stderr"],"durable original logs")
 sr=j("authority/measurement/stdin.bin");need(sr==mq,"real runtime stdin/request")
 rq=j("authority/measurement/request.json")
 need(rq["executable"]==ml["executable"]and rq["args"]==ml["args"]and rq["timeout_seconds"]==330 and rq["memory_max_bytes"]==4294967296,"real runtime resources")
 result=j("authority/measurement/stdout.log");need(result["status"]==report["status"]and result["products"]==report["products"],"whole actual measurement stdout")
 repair=j("preparation/PREPARATION_SCHEMA_FAILURE_AND_WHOLE_REPAIR.json")
 need(repair["compiler_executed"]is False,"preparation failure did not compile")
 need(j("authority/preparation_failed/exit.json")["exit_code"]==1,"first preparation failure retained")
 syms={}
 for side in("before","after"):syms[side]={r["name"]:r["bytes"]for r in metrics[side]["symbols"]if r["section"]and r["type"]&15==2}
 differences=sorted((dict(function=n,before=v,after=syms["after"][n],delta=syms["after"][n]-v)for n,v in syms["before"].items()if syms["after"][n]!=v),key=lambda v:(v["delta"],v["function"]))
 need(sum(r["delta"]for r in differences)==-31298,"whole symbol text delta")
 result=dict(status="PASS_FINAL4415_OWNER27_DEAD_BLOCK_PARAMETERS_PORTABLE_STATIC_ONLY",package_files=len(expected),functions=116,signatures=244,blocks=1651,operations=7316,removed_parameters=434,changed_functions=62,structural_regressions=tests["count"],all_operations_ABI_imports_exports_unchanged=True,original14limits=M.LIMITS,isolated_objects=objects,text_bytes={k:v["text_bytes"]for k,v in metrics.items()},relocations=relocations,recorded_text_delta=-31298,recorded_object_delta=-31304,symbol_deltas=differences,source_parent_is_final4415_static=True,public_graph_is_distinct=True,source_admission_executed=False,compiler_executed=False,full_cold_executed=False,native_Torch_GC_executed=False,linked_image_saving=None,behavior_qualification=None)
 out.mkdir(parents=True)
 with (out/"REPORT.json").open("xb")as f:f.write(enc(result))
 print(json.dumps(dict(status=result["status"],report=str(out/"REPORT.json"),functions=116,removed_parameters=434,recorded_text_delta=-31298,recorded_object_delta=-31304,compiler_executed=False),sort_keys=True),flush=True)
if __name__=="__main__":main()

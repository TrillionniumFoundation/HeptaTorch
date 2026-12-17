#!/usr/bin/env python3
"""Read-only complete current3147 native dependencies for a new binary-AD layer."""
import hashlib,json,os,re,stat,sys,time,resource
from pathlib import Path
SOURCE=Path("/tmp/HeptaTorch-current-f64-sgd-nan3147-paired-H-v1/paired-cold/build/composed/aggregate.hepta")
EXPECTED={"bytes":10297811,"sha256":"3fa8d7224fb9223b925b8fc4c35cac1fdf33bb5e93d69dfb169f5f6557b93ef0"}
OUT=Path("/tmp/HeptaTorch-f64-binary-ad-current3147-dependencies-v2")
PATTERN=re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",re.M)
CALL=re.compile(rb'\{"function":"(\w+)"\}')
def need(x,m):
 if not x:raise ValueError(m)
def pin(x):return {"bytes":len(x),"sha256":hashlib.sha256(x).hexdigest()}
def save(path,raw):
 fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,"wb") as f:f.write(raw)
def main():
 start=time.monotonic()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,"fixed Python flags")
 need(not OUT.exists(),"fresh source-only output")
 st=SOURCE.lstat();need(stat.S_ISREG(st.st_mode) and st.st_nlink==1 and not SOURCE.is_symlink(),"ordinary whole input")
 raw=SOURCE.read_bytes();need(pin(raw)==EXPECTED,"entire actual current3147 source identity")
 matches=list(PATTERN.finditer(raw));functions={m[1].decode():m[0] for m in matches}
 need(len(matches)==len(functions)==len(re.findall(rb"^fn ",raw,re.M))==3147,"entire unique function population")
 header=b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
 need(raw.startswith(header),"entire exact existing HIA program header")
 cursor=len(header)
 for match in matches:
  need(match.start()==cursor,"every original source byte consumed once");cursor=match.end()
 need(cursor==len(raw),"complete top-level source partition and EOF")
 explicit={"binary","record","mixed_original_record","record_body","view_previous_record","graph_edge_enabled",
 "half_addsub_tensor","half_mul_tensor","f64ad_backward","f64ad_node_valid","f64ad_chain_check","f64ad_step","f64ad_accumulate",
 "f64ad_seed","f64ad_geometry","f64ad_binding_valid","f64ad_saved_valid","graph_saved_check","graph_saved_bind",
 "release_backward_saved","finish_command","gradient_binding","gradient_assign","gradient_new","gradient_clear",
 "tensor_row_release","graph_node_release","dtype_original_graph_node_release","stridedchain2414_incoming_valid",
 "f64inplacead_leaf_valid","typed_autograd217_gradient_structure","backward_command","typed_backward",
 "rankn_f64_binary_admit","rankn_f64_binary_available","opt_in_f64_binary","unified_float_binary","valid","dptr"}
 prefixes=("f64ad_","f64inplacead_","f64elementary3112_","f64savedfix_","f64savedseed_","f64mmad2806_","f64mmunary2845_")
 selected=sorted(n for n in functions if n in explicit or n.endswith("previous_binary") or n.startswith(prefixes) or ("saved3125" in n) or ("f64clone" in n and any(k in n for k in ("gradient","contract","leaf_valid","backward","node_valid"))))
 bodies={n:functions[n] for n in selected}
 total=sum(map(len,bodies.values()));need(total<4<<20,"declared read-only output cap")
 OUT.mkdir();(OUT/"functions").mkdir()
 save(OUT/"all-function-names.txt",("\n".join(sorted(functions))+"\n").encode())
 report={"schema":"heptatorch.f64-binary-ad.current3147.dependencies.v1","status":"PASS_COMPLETE_CURRENT_SOURCE_READ_ONLY",
 "source_path":str(SOURCE),"source":EXPECTED,"functions":3147,"selected_count":len(selected),"selected_bytes":total,
 "selected":{},"declared_explicit_names_missing":sorted(explicit-functions.keys()),
 "complete_function_name_inventory":pin(("\n".join(sorted(functions))+"\n").encode()),"source_only":True,"native_executed":False,"Torch_executed":False}
 for n,b in bodies.items():
  path=OUT/"functions"/(n+".hepta");save(path,b)
  report["selected"][n]={**pin(b),"path":str(path),"calls":sorted({x.decode() for x in CALL.findall(b)})}
 after=SOURCE.lstat()
 need(all(getattr(st,k)==getattr(after,k) for k in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),"whole source physical identity unchanged")
 need(pin(SOURCE.read_bytes())==EXPECTED,"whole source bytes unchanged")
 report["elapsed_seconds"]=time.monotonic()-start
 report["self_maxrss_KiB"]=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
 report["source_unchanged"]=True
 result=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();save(OUT/"report.json",result)
 print(json.dumps({"status":report["status"],"source":EXPECTED,"selected":len(selected),"selected_bytes":total,"report":pin(result),"elapsed_seconds":report["elapsed_seconds"]}),flush=True)
if __name__=="__main__":main()

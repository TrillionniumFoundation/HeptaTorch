"""Build the complete rank-five view audit successor twice with unchanged native validation."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,os,stat,sys,traceback
ROOT=Path("/tmp/HeptaTorch-scan3924-native-H-v2")
SOURCE=Path("/tmp/HeptaTorch-scanad3924-common-graph-H-v2")
BASE=Path("/tmp/HeptaTorch-joint3838-public-entry-H-v2/actual/previous3837/parent/inputs/build-basis")
HERE=Path(__file__).resolve().parent
NEW=HERE.parent
NATIVE_LIMITS={"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096}
PREPARE_STRICT={"bytes":9706,"sha256":"23d62f9b07455622db96c6a7ca36a3d06fb3114ac12c59743dd3af37edc65e3d"}
SOURCE_INDEX=dict(bytes=1385,sha256="eee8668c71263bb4e8d4b24eae0a29191e91ec1e2e5daaa09b78a06eabf96943")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def js(v):return(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def ident(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
inputs={}
def read(path,want=None):
 path=Path(path);s=path.lstat();need(stat.S_ISREG(s.st_mode)and not path.is_symlink()and s.st_nlink==1,"ordinary complete input")
 b=path.read_bytes();need(ident(s)==ident(path.lstat())and len(b)==s.st_size,"stable complete input")
 if want is not None:need(pin(b)==want,"complete pinned input "+str(path))
 row=dict(**pin(b),mode=stat.S_IMODE(s.st_mode),identity=ident(s));need(str(path)not in inputs or inputs[str(path)]==row,"unchanged complete input");inputs[str(path)]=row;return b
def save(path,value):
 with path.open("xb")as f:f.write(js(value))
def mod(path,name):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original checked interpreter");os.umask(0o022)
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--partition",type=Path,required=True);ap.add_argument("--manifest-sha256",required=True);ap.add_argument("--external-calls",type=int,required=True);ap.add_argument("--output",type=Path,required=True);ap.add_argument("--source-lock-sha256",required=True);args=ap.parse_args()
 partition=args.partition.resolve(strict=True);out=args.output.absolute();need(not out.exists()and not out.is_symlink(),"fresh whole paired output")
 need(0<=args.external_calls<=32768,"original external-call budget")
 index_raw=read(HERE/"source-index.json");need(pin(index_raw)["sha256"]==args.source_lock_sha256,"whole exact new source index")
 index=json.loads(index_raw);need(index["schema"]=="heptatorch.scan3924.rank5-view-audit-source.v3","explicit new source package")
 need({p.name for p in HERE.iterdir()}==set(index["files"])|{"source-index.json"},"closed complete new source package")
 for n,w in index["files"].items():read(HERE/n,w)
 source=read(NEW/"generated/aggregate.hepta",dict(bytes=12854503,sha256="41a6dbef4b37d58df498b299510cc48de7046b121919da03e83208aa45092398"))
 need(partition==NEW/"partition","actual isolated successor partition")
 manifest_raw=read(partition/"manifest.json");need(pin(manifest_raw)["sha256"]==args.manifest_sha256,"whole frozen candidate manifest")
 manifest=json.loads(manifest_raw);need(len(manifest["units"])==31,"original31 boundary")
 for row in manifest["units"]:
  raw=read(partition/row["path"]);need(pin(raw)["sha256"]==row["sha256"],"entire candidate unit")
 projected=read(NEW/"reachable/aggregate.hepta");need(read(partition/"runtime.hepta")==projected,"complete unchanged compiler aggregate")
 frozen=BASE/"package/capacity/frozen-builder/tools/current_runtime"
 portable=frozen/"linker_image16_v1/portable.py";read(portable,dict(bytes=3844,sha256="26aa32b28074b19b30a89ab8e529869e9373bb97e70d55c4d1800dc27c44bd0c"))
 compiler=BASE/"inputs/toolchain/stack-module-compiler";read(compiler,dict(bytes=729088,sha256="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"))
 linker=BASE/"inputs/toolchain/stack-linker-session";read(linker,dict(bytes=450560,sha256="63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"))
 supervisor=ROOT/"projection-package/basis-process.py";read(supervisor,dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"));P=mod(supervisor,"scan3924_complete_paired_original_supervisor")
 prepare=ROOT/"control-package/prepare_strict31.py";read(prepare,PREPARE_STRICT)
 read(ROOT/"control-package/basis-independent31-check.py",dict(bytes=9844,sha256="8e9eb32659c0cc7082c9192618b48dfa36370eef9739bff56d199b2c14615f65"))
 out.mkdir(parents=True,exist_ok=False);phases=[];report=dict(schema="heptatorch.scan3924.f64-audit-tail.paired-native.v1",status="CHECKING",source=pin(source),projected_source=pin(projected),candidate_manifest=pin(manifest_raw),source_index=pin(index_raw),parent_manifest_sha256="bbe08b35bb66c1f6700bbe245d42a2201723bba48b48ef1d4bc4efddb8f90b30",original_phase_timeout_seconds=1200,numerical_qualification_granted=False,full_pytorch_rewrite_complete=False)
 def run(name,argv):
  directory=out/(name+"-control");directory.mkdir();command=[sys.executable,"-I","-S","-B",*map(str,argv)]
  save(directory/"request.json",dict(argv=command,timeout_seconds=1200))
  receipt=P.execute(command,directory,1200,cwd=ROOT,mirror_stderr=False);phases.append(dict(name=name,receipt=receipt));save(out/("phases-through-"+name+".json"),phases)
  need(receipt.get("exit_code")==0 and receipt.get("stdout_EOF")and receipt.get("stderr_EOF")and not receipt.get("timed_out")and not receipt.get("forced_cleanup")and not receipt.get("cleanup_errors")and not receipt.get("running_descendants_after_cleanup"),"whole original supervised phase "+name)
 try:
  run("complete-source",[HERE/"check.py","--source-lock-sha256",args.source_lock_sha256,"--output",out/"complete-source.json"])
  gate_raw=read(out/"complete-source.json");gate=json.loads(gate_raw)
  need(gate["status"]=="PASS_COMPLETE_PARENT_AND_RANK5_VIEW_AUDIT_SOURCE_ONLY"and gate["unit_count"]==31 and gate["external_calls"]==args.external_calls and gate["candidate_manifest"]==pin(manifest_raw),"actual complete current31 source admission")
  need(gate["complete_original_parent_gate_executed"]and gate["complete_source_and_projected_inverses"]and gate["all_earlier_audit_checks_and_legacy_fallback_preserved"]and gate["changed_functions"]==["to_view_audit"],"unchanged parent and exact one-body source inverse")
  need(gate["paired_builder_whole_inverse"]["whole_original_inverse"]and gate["paired_builder_whole_inverse"]["unchanged_original_phase_supervisor"]and len(gate["original_namespace_negative_controls"])==4,"entire original paired-native validation and namespace controls retained")
  need(gate["source"]==pin(source)and gate["projected"]==pin(projected)and not gate["native_executed"]and not gate["numerical_qualification"],"exact complete source-only gate binding")
  for name in("native-first","native-second"):
   run(name,[portable,"--manifest",partition/"manifest.json","--source-root",partition,"--compiler",compiler,"--linker",linker,"--output",out/name])
  def products(directory):
   return{p.name:p for p in directory.iterdir()if p.is_file()and(p.suffix in(".o",".hepta")or p.name in("link.request.bin","manifest.json","heptatorch"))}
  first,second=products(out/"native-first"),products(out/"native-second")
  need(set(first)==set(second)and{"heptatorch","link.request.bin","manifest.json"}<=set(first)and len(first)==66,"all original66 complete paired products")
  rows=[]
  for name in sorted(first):
   raw=read(first[name]);other=read(second[name]);mode=stat.S_IMODE(first[name].stat().st_mode)
   need(raw==other and mode==stat.S_IMODE(second[name].stat().st_mode),"entire native product and mode identical "+name)
   rows.append(dict(path=name,mode=mode,**pin(raw)))
  receipts=[];processes=0
  for name in("native-first","native-second"):
   raw=read(out/name/"build.json");b=json.loads(raw)
   need(b["status"]=="PASS_NATIVE_BUILD_ONLY"and b["link_exit"]==0 and b["all_inputs_unchanged"]and not b["objects_reused"],"entire original build result")
   need(b["limits"]==NATIVE_LIMITS and b["units_planned"]==31 and len(b["units"])==31 and len(b["processes"])==32,"original14 limits and31 modules plus linker")
   need(b["native_bytes"]<=16777216 and b["native_sha256"]==pin(read(out/name/"heptatorch"))["sha256"]and b["manifest_sha256"]==args.manifest_sha256,"exact current image and manifest")
   need(b["compiler_sha256"]=="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"and b["linker_sha256"]=="63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68","original compiler and linker")
   need(all(p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]for p in b["processes"]),"all64 whole original tool process receipts")
   processes+=len(b["processes"]);receipts.append(dict(path=name+"/build.json",**pin(raw)))
  need(processes==64,"exact original64 tool executions")
  for path,want in list(inputs.items()):read(path,{k:want[k]for k in("bytes","sha256")})
  report.update(status="PASS_COMPLETE_SOURCE_AND_IDENTICAL_PAIRED_NATIVE_BUILD_ONLY",native=pin(read(out/"native-first/heptatorch")),complete_source_gate=pin(gate_raw),products=rows,products_count=66,build_reports=receipts,tool_processes=64,all_products_whole_bytes_and_modes_identical=True,all_inputs_unchanged=True,unchanged_portable_builders=True,original_limits=NATIVE_LIMITS,original_native_image_limit_bytes=16777216)
 except BaseException as e:report.update(status="FAIL",failure=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()));traceback.print_exc()
 report.update(inputs=inputs,phases=phases);save(out/"paired.json",report)
 print(json.dumps({k:v for k,v in report.items()if k not in("products","inputs","phases")},sort_keys=True),flush=True)
 return 0 if report["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())

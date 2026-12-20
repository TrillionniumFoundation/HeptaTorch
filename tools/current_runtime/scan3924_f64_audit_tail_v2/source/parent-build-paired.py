"""Run the independent original31 gate and two untouched native builds with full equality."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,os,stat,sys,traceback
ROOT=Path("/tmp/HeptaTorch-scan3924-native-H-v2")
SOURCE=Path("/tmp/HeptaTorch-scanad3924-common-graph-H-v2")
BASE=Path("/tmp/HeptaTorch-joint3838-public-entry-H-v2/actual/previous3837/parent/inputs/build-basis")
HERE=Path(__file__).resolve().parent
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
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--partition",type=Path,required=True);ap.add_argument("--manifest-sha256",required=True);ap.add_argument("--external-calls",type=int,required=True);ap.add_argument("--output",type=Path,required=True);args=ap.parse_args()
 partition=args.partition.resolve(strict=True);out=args.output.absolute();need(not out.exists()and not out.is_symlink(),"fresh whole paired output")
 need(0<=args.external_calls<=32768,"original external-call budget")
 source_index_raw=read(SOURCE/"source/source-index.json",SOURCE_INDEX);source_index=json.loads(source_index_raw)
 for n,w in source_index["files"].items():read(SOURCE/"source"/n,w)
 derivation=json.loads(read(ROOT/"projection-derivation.json"));source=read(SOURCE/"generated/aggregate.hepta",derivation["source"])
 source_report=json.loads(read(SOURCE/"generated/report.json"))
 need(source_report["status"]=="PASS_COMPLETE_PUBLIC_GRAPH_SOURCE_ONLY"and source_report["source"]==pin(source)and source_report["functions"]==3924 and source_report["complete_private_math_inverse"],"complete actual integrated source")
 lock_raw=read(ROOT/"projection-package/source-lock.json",derivation["projection_lock"]);lock=json.loads(lock_raw)
 for row in lock["files"]:read(ROOT/"projection-package"/row["path"],{k:row[k]for k in("bytes","sha256")})
 manifest_raw=read(partition/"manifest.json");need(pin(manifest_raw)["sha256"]==args.manifest_sha256,"whole frozen candidate manifest")
 manifest=json.loads(manifest_raw);need(len(manifest["units"])==31,"original31 boundary")
 for row in manifest["units"]:
  raw=read(partition/row["path"]);need(pin(raw)["sha256"]==row["sha256"],"entire candidate unit")
 projected=read(ROOT/"reachable/aggregate.hepta");need(read(partition/"runtime.hepta")==projected,"complete unchanged compiler aggregate")
 frozen=BASE/"package/capacity/frozen-builder/tools/current_runtime"
 portable=frozen/"linker_image16_v1/portable.py";read(portable,dict(bytes=3844,sha256="26aa32b28074b19b30a89ab8e529869e9373bb97e70d55c4d1800dc27c44bd0c"))
 compiler=BASE/"inputs/toolchain/stack-module-compiler";read(compiler,dict(bytes=729088,sha256="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"))
 linker=BASE/"inputs/toolchain/stack-linker-session";read(linker,dict(bytes=450560,sha256="63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"))
 supervisor=ROOT/"projection-package/basis-process.py";read(supervisor,dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"));P=mod(supervisor,"scan3924_complete_paired_original_supervisor")
 prepare=ROOT/"control-package/prepare_strict31.py";read(prepare,PREPARE_STRICT)
 read(ROOT/"control-package/basis-independent31-check.py",dict(bytes=9844,sha256="8e9eb32659c0cc7082c9192618b48dfa36370eef9739bff56d199b2c14615f65"))
 out.mkdir(parents=True,exist_ok=False);phases=[];report=dict(schema="heptatorch.scan3924.strict31.paired-native.v3",status="CHECKING",source=pin(source),projected_source=pin(projected),candidate_manifest=pin(manifest_raw),source_index=SOURCE_INDEX,projection_package=pin(lock_raw),original_phase_timeout_seconds=1200,numerical_qualification_granted=False,full_pytorch_rewrite_complete=False)
 def run(name,argv):
  directory=out/(name+"-control");directory.mkdir();command=[sys.executable,"-I","-S","-B",*map(str,argv)]
  save(directory/"request.json",dict(argv=command,timeout_seconds=1200))
  receipt=P.execute(command,directory,1200,cwd=ROOT,mirror_stderr=False);phases.append(dict(name=name,receipt=receipt));save(out/("phases-through-"+name+".json"),phases)
  need(receipt.get("exit_code")==0 and receipt.get("stdout_EOF")and receipt.get("stderr_EOF")and not receipt.get("timed_out")and not receipt.get("forced_cleanup")and not receipt.get("cleanup_errors")and not receipt.get("running_descendants_after_cleanup"),"whole original supervised phase "+name)
 try:
  run("namespace-controls",[HERE/"namespace_controls.py"])
  inverse_raw=read(ROOT/"strict31-package-v3/whole-inverse.json");inverse=json.loads(inverse_raw)
  need(inverse["status"]=="PREPARED_NAMESPACE_CORRECTION"and inverse["whole_basis_inverse"]and inverse["source"]==pin(source)and inverse["projected"]==pin(projected),"actual exact checker preparation")
  checker=ROOT/"strict31-package-v3/check.py";read(checker,inverse["derived"])
  control_raw=read(HERE/"namespace-source-report.json");control=json.loads(control_raw)
  need(control["status"]=="PASS_ACTUAL_NAMESPACE_SOURCE_CONTROLS_ONLY"and control["checker"]==inverse["derived"]and control["total_qualified_functions"]==3748 and len(control["rejected_controls"])==4 and control["whole_actual_failed_checker_inverse"]and control["whole_original_template_inverse"],"actual complete namespace controls")
  read(HERE/"namespace_controls.py",dict(bytes=5907,sha256="032640cbd8c1623a9d2759f23d988389d207ab0db8d86e2a80c22e39aac837da"))
  read(HERE/"basis-template-inverse.json",inverse["original_template_inverse"]);read(HERE/"checker-delta.json",inverse["checker_delta"])
  run("complete-source",[checker,"--partition",partition,"--manifest-sha256",args.manifest_sha256,"--external-calls",args.external_calls,"--output",out/"complete-source.json"])
  gate_raw=read(out/"complete-source.json");gate=json.loads(gate_raw)
  need(gate["status"]=="PASS_COMPLETE_ORIGINAL_SOURCE_GATES_SCAN3924_V2"and gate["unit_count"]==31 and gate["external_calls"]==args.external_calls and gate["candidate_manifest"]==pin(manifest_raw)and gate["complete3845_parent_inverse"]and gate["complete_private_math_inverse"]and gate["complete_body_inverses"]==40,"actual complete independent31 source admission")
  need(gate["source"]==pin(source)and gate["projected"]==pin(projected)and not gate["native_executed"]and not gate["numerical_qualification"],"exact source-only gate binding")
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

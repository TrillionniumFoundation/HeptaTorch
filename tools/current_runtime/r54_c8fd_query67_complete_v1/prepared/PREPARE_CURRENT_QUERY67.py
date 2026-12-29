"""Prepare current c8fd Query67 inputs with full110 stable reads; never execute a model."""
import argparse,ast,copy,hashlib,json,os,resource,signal,stat,time,types,zlib
from pathlib import Path
def need(value,label):
 if not value:raise AssertionError(label)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(value):return (json.dumps(value,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode()
def pairs(items):
 result={}
 for key,value in items:need(key not in result,"duplicate JSON key");result[key]=value
 return result
def parse(raw):return json.loads(raw,object_pairs_hook=pairs)
def st(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_uid,s.st_gid,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(row):
 p=Path(row["path"]);need(p.is_absolute()and ".."not in p.parts,"absolute non-traversing input")
 parent=os.open("/",os.O_RDONLY|os.O_DIRECTORY|os.O_CLOEXEC)
 try:
  for part in p.parts[1:-1]:
   child=os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW|os.O_CLOEXEC,dir_fd=parent);os.close(parent);parent=child
  fd=os.open(p.name,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC,dir_fd=parent)
  try:
   before=os.fstat(fd);need(stat.S_ISREG(before.st_mode)and before.st_nlink==1,"single regular input")
   chunks=[]
   while True:
    chunk=os.read(fd,1048576)
    if not chunk:break
    chunks.append(chunk)
   raw=b"".join(chunks);after=os.fstat(fd);entry=os.stat(p.name,dir_fd=parent,follow_symlinks=False)
   need(st(before)==st(after)==st(entry),"whole nine-field descriptor and directory entry stability")
  finally:os.close(fd)
 finally:os.close(parent)
 need(pin(raw)=={k:row[k]for k in("bytes","sha256")},"whole input pin: "+str(p))
 return raw,st(before)
def put(path,raw):
 p=Path(path);need(type(raw)is bytes,"output bytes");p.parent.mkdir(parents=True,exist_ok=True)
 fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW|os.O_CLOEXEC,0o600)
 try:
  with os.fdopen(fd,"wb",closefd=False)as stream:stream.write(raw);stream.flush();os.fsync(stream.fileno())
 finally:os.close(fd)
 row=dict(path=str(p),**pin(raw));actual,_=read(row);need(actual==raw,"complete output readback");return row
def module(name,raw,path):
 ast.parse(raw,filename=path);m=types.ModuleType(name);m.__file__=path;exec(compile(raw,path,"exec"),m.__dict__);return m
def main():
 p=argparse.ArgumentParser();p.add_argument("--request",required=True);p.add_argument("--request-sha256",required=True);a=p.parse_args()
 started=time.monotonic();cpu=time.process_time();resource.setrlimit(resource.RLIMIT_CPU,(15,15));signal.alarm(30)
 request_path=Path(a.request);request_raw=request_path.read_bytes();need(hashlib.sha256(request_raw).hexdigest()==a.request_sha256,"request pin")
 q=parse(request_raw);need(q["schema"]=="r54.c8fd.current-query67-preparation.request.v1","schema")
 need(q["resource"]==dict(cpu_seconds=15,timeout_seconds=30,memory_max_bytes=536870912),"fixed preparation resource")
 need(q["model_executed"]is False and q["native_executed"]is False and q["full_SOURCE_admission"]is None,"preparation only")
 out=Path(q["output"]);need(out.is_absolute()and not out.exists(),"create-only output");out.mkdir()
 seen={};raws={};report=dict(schema="r54.c8fd.current-query67-preparation.report.v1",status="RUNNING",model_executed=False,native_executed=False,compiled_native=False,full_SOURCE_admission=None)
 def bind(row):
  raw,stamp=read(row);old=seen.get(row["path"]);need(old is None or old==dict(row=row,stat=stamp),"consistent repeated input");seen[row["path"]]=dict(row=row,stat=stamp);return raw
 try:
  bind(dict(path=str(request_path),**pin(request_raw)))
  need(Path(q["controller"]["path"])==Path(__file__),"preparation controller path");bind(q["controller"])
  ep=q["current_endpoint"]
  need(set(ep)=={"source_index","original_index","member_path_map"},"three canonical endpoint fields")
  expected=[("source_index",41463,"e04b67b7dacf2ccb79d0c651e6be942b0d3a00c0db2690d82da5201fb602a672"),("original_index",41460,"0dd9e43aae796df57d0469b4817ad83385351ab8da82d34f75885e708214273e"),("member_path_map",96385,"60ccb3bdcd74ff4d55f79be3ac76faa6f442eaebb7916162557a890020f6a22d")]
  for key,n,digest in expected:need({k:ep[key][k]for k in("bytes","sha256")}==dict(bytes=n,sha256=digest),"exact endpoint "+key)
  ix=parse(bind(ep["source_index"]));origin=parse(bind(ep["original_index"]));mapping=parse(bind(ep["member_path_map"]))
  need(ix["schema"]=="r54.canonical110.physical-source-input-index.v1"and origin["schema"]=="r54.normalized110.original-source-input-index.v1","exact index schemas")
  need(ix["original_index"]==ep["original_index"]and mapping["original_source_index"]==ep["source_index"]and mapping["original_origin_index"]==ep["original_index"],"full canonical origin rows")
  need(mapping["schema"]=="r54.canonical110.complete-path-identity-map.v1"and len(mapping["members"])==110,"full map schema")
  need(all(ix[k]is None and origin[k]is None for k in("actual_native","full_SOURCE_admission","qualification")),"no inherited qualification")
  members={}
  for row in mapping["members"]:
   key=(row["group"],row["name"]);need(key not in members,"member uniqueness");members[key]=row
  actual={};total=0;runtime_key=("source82","tools/current_runtime/source/runtime.hepta")
  for group,n in(("source82",82),("client14",14),("canonical_client14",14)):
   need(len(ix[group])==len(origin[group])==n and ix[group]==origin[group],"full110 canonical/origin exact members")
   for name,row in sorted(ix[group].items()):
    member=members.pop((group,name));need(member["original"]==row and member["desktop"]==row,"explicit current canonical/local row equality")
    need(member["original_put_fsync_and_full_readback"]is True and member["whole_utf8_roundtrip"]is True,"materialization evidence")
    raw=bind(row);need(raw.decode("utf-8").encode("utf-8")==raw,"whole source UTF8");total+=len(raw)
    actual[(group,name)]=row
    if(group,name)==runtime_key:current_runtime=raw
    if(group,name)==("source82","tools/current_runtime/build.py"):builder_raw=raw
  need(not members and len(actual)==110,"complete110 bijection")
  for key,row in q["controls"].items():raws[key]=bind(row)
  ast_rows=[]
  for key,row in q["controls"].items():
   if row["path"].endswith(".py"):ast.parse(raws[key],filename=row["path"]);ast_rows.append(dict(role=key,row=row))
  builder=module("_current_query_original_builder",builder_raw,actual[("source82","tools/current_runtime/build.py")]["path"])
  need(builder.LIMITS==q["original_14_limits"],"original14 limits")
  parsed=builder.parse_source(current_runtime)
  factory=module("_current_query_factory",raws["factory"],q["controls"]["factory"]["path"])
  graph=parse(raws["graph_rows"])
  spec=parse(raws["component_spec"])
  need(len(spec["functions"])==14,"all14 original query component source bodies")
  for name,row in spec["functions"].items():
   body=row["whole_utf8"].encode();need(pin(body)=={k:row[k]for k in("bytes","sha256")},"complete original component body")
   need(parsed["definitions"][name].splitlines()[0]==body.splitlines()[0],"component full ABI")
   if name!=factory.TARGET:need(parsed["definitions"][name]==body,"all13 current original reader bodies")
   else:need(body==raws["before"]and parsed["definitions"][name]==raws["after"],"complete page cursor component relation")
  args=(raws["original_model"],current_runtime,parsed,raws["before"],raws["after"],raws["derivation"],graph)
  prepared=factory.derive(*args);need(prepared["model_bytes"]==raws["current_model"],"exact frozen derived model")
  inverse=parse(raws["model_inverse"]);need(inverse["before"]["whole_utf8"].encode()==raws["original_model"]and inverse["after"]["whole_utf8"].encode()==prepared["model_bytes"],"full frozen model inverse endpoints")
  replay=raws["original_model"]
  for e in inverse["edits"]:
   replay=factory.exact(replay,e["before_utf8"].encode(),e["after_utf8"].encode(),e["label"])
  need(replay==prepared["model_bytes"],"all original three exact edits")
  for name,body_pin in q["byte_summary_source_pins"].items():need(pin(parsed["definitions"][name])==body_pin,"all original full byte-summary bodies")
  controls=[]
  def rejected(name,changed):
   try:factory.derive(*changed)
   except AssertionError as error:controls.append(dict(name=name,rejected=True,error=str(error)))
   else:raise AssertionError("admitted negative "+name)
  z=list(args);z[0]=z[0]+b"\n";rejected("changed_original_model",z)
  z=list(args);z[1]=z[1][:-1]+bytes([z[1][-1]^1]);rejected("changed_current_full_runtime",z)
  for pos,label in((3,"before"),(4,"after"),(5,"derivation")):
   z=list(args);z[pos]=z[pos]+b"\n";rejected("changed_complete_"+label,z)
  z=list(args);z[6]=dict(graph);z[6].pop(sorted(graph)[0]);rejected("missing_current_closure_member",z)
  z=list(args);z[6]=copy.deepcopy(graph);z[6][sorted(graph)[0]]["body"]["sha256"]="0"*64;rejected("changed_current_closure_body",z)
  z=list(args);z[6]=copy.deepcopy(graph);z[6][sorted(graph)[0]]["header_utf8"]+=" ";rejected("changed_current_closure_ABI",z)
  z=list(args);z[2]=dict(parsed,blocks=parsed["blocks"]+1);rejected("wrong_current_full_shape",z)
  z=list(args);defs=dict(parsed["definitions"]);defs[factory.TARGET]=raws["before"];z[2]=dict(parsed,definitions=defs);rejected("wrong_actual_current_target",z)
  z=list(args);calls=dict(parsed["calls"]);calls[factory.TARGET]=set(calls[factory.TARGET])|{"missing_callee"};z[2]=dict(parsed,calls=calls);rejected("changed_complete_call_graph",z)
  z=list(args);z[6]=dict(graph,unexpected=dict(graph[factory.TARGET]));rejected("extra_current_closure_member",z)
  need(len(controls)==12,"all12 binding controls")
  baseline=put(out/"runtime.before.hepta",prepared["baseline_bytes"])
  actual_controller=put(out/"CURRENT_QUERY_WHOLE_SSA.py",prepared["model_bytes"])
  proof_raw=enc(prepared["proof"]);packed=zlib.compress(proof_raw,1);need(zlib.decompress(packed)==proof_raw,"whole derivation compression")
  proof=put(out/"COMPLETE_CURRENT_QUERY_DERIVATION.json.zlib",packed);proof["decoded"]=pin(proof_raw)
  request=dict(schema="heptatorch.r47.page-cursor.whole-ssa.request.v1",controller=actual_controller,builder=actual[("source82","tools/current_runtime/build.py")],runtime=baseline,before=q["controls"]["before"],after=q["controls"]["after"],derivation=q["controls"]["derivation"],read_chain=q["controls"]["read_chain"],byte_summary_source_pins=q["byte_summary_source_pins"],fixtures=q["fixtures"],original_14_limits=q["original_14_limits"],allow_native_execution=False,allow_compilation=False,output=str(out/"whole-ssa"),full_SOURCE_admission=None,full3043_qualification=None)
  model_request=put(out/"MODEL_REQUEST.json",enc(request))
  for path,entry in sorted(seen.items()):
   raw,stamp=read(entry["row"]);need(stamp==entry["stat"],"all complete input final nine-field read")
  report.update(status="PASS_CURRENT_QUERY67_INPUT_PREPARATION_ONLY",current_endpoint=ep,current_runtime=pin(current_runtime),baseline_runtime=baseline,current_model=actual_controller,model_request=model_request,whole_derivation=proof,all110_source_members=110,all110_source_bytes=total,complete_current_closure=395,whole14_limits=q["original_14_limits"],model_population=dict(cases=67,descriptors=65535,page_tails=256,reader_calibrations=822,dptr_calibrations=117,mutants=6),binding_negative_controls=controls,all_python_AST=ast_rows,all_complete_input_final_reads=True,inputs=list(seen.values()),elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,maximum_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
  row=put(out/"REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],report=row,model_request=model_request,model_executed=False)));return 0
 except BaseException as error:
  report.update(status="FAIL_CURRENT_QUERY67_INPUT_PREPARATION",error=repr(error),inputs=list(seen.values()),elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu)
  put(out/"FAILURE.json",enc(report));raise
if __name__=="__main__":raise SystemExit(main())

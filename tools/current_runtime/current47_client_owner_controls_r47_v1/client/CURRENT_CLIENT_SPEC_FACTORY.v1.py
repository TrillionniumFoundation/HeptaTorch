"""Freeze current complete client method specifications and inspect unchanged original160 fixtures."""
import ast,base64,copy,hashlib,json,resource,signal,time,traceback,types,zlib
from pathlib import Path
Q=json.loads("{\"output\":\"/home/qian-qi/HeptaTorch-work/r47-current47-float8-source-v1/current-client-spec-factory-v1\",\"source\":{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/controls-v5a-prep2/SOURCE.py\",\"bytes\":46957,\"sha256\":\"0c91b110f862e81b87ec960c02059ef1b4fbff6b28c102c0c083c23bd03a40d2\"},\"index\":{\"bytes\":41555,\"path\":\"/home/qian-qi/HeptaTorch-work/r47-current47-float8-source-v1/target110-materialized-v1/ORIGINAL_AI395_SOURCE_INDEX.json\",\"sha256\":\"2a124c73802a32ce90922926358795ef58468190df19a9a2119375935408453b\"},\"map\":{\"bytes\":92900,\"path\":\"/home/qian-qi/HeptaTorch-work/r47-current47-float8-source-v1/target110-materialized-v1/LOCAL_MEMBER_PATH_MAP.json\",\"sha256\":\"c107fd88b8b838cab083ceadf459be3c85e0649bb9ced151181524b632a1816b\"},\"target\":\"/home/qian-qi/HeptaTorch-work/r47-current47-float8-source-v1/target110-materialized-v1/candidate\",\"files\":{\"component/PATCH_SPEC.json\":{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/controls-v5a-prep2/semantic_core/component/PATCH_SPEC.json\",\"bytes\":34374,\"sha256\":\"084f0580f0b2bd163372e95f1ceb6602e69ccc7bebffa8c470b19904c309f7c3\"},\"component/inputs/diagnostics160/REPORT.json\":{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/controls-v5a-prep2/semantic_core/component/inputs/diagnostics160/REPORT.json\",\"bytes\":1546,\"sha256\":\"790df4753de486920decc35abc8c2a5103f4338c2bdf1689d580a2bd009765a1\"},\"component/inputs/diagnostics160/SELECTED_ORIGINAL_RECORDS.json.zlib.b64\":{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/controls-v5a-prep2/semantic_core/component/inputs/diagnostics160/SELECTED_ORIGINAL_RECORDS.json.zlib.b64\",\"bytes\":556309,\"sha256\":\"ae21ae48e9f335348fe882eb5c07c7e32da8444e784f3f472c54b34a92a98991\"},\"component/inputs/diagnostics160/ORIGINAL_1428_FIELDS.json.zlib.b64\":{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/controls-v5a-prep2/semantic_core/component/inputs/diagnostics160/ORIGINAL_1428_FIELDS.json.zlib.b64\",\"bytes\":50889,\"sha256\":\"2b5c2fa6cfb58d15298b6007253315e040ac6148abb9a18de33bcd0d70ba2816\"},\"CLIENT_SEMANTICS.py\":{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/controls-v5a-prep2/semantic_core/CLIENT_SEMANTICS.py\",\"bytes\":14723,\"sha256\":\"058e932a08f77c257a491f6ae8b158e68a0c826dc384bf20d23a670f425199c3\"}}}")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(p):return {k:p[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def load_module(name,b,path):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(b,str(path),"exec"),m.__dict__);return m
def packed(path,v):
 raw=enc(v);data=zlib.compress(raw,6);need(zlib.decompress(data)==raw,"complete compressed inverse");return dict(compressed=S.put(path,data),decoded=pin(raw))
def transport(b,compressed,decoded):
 need(b.endswith(b"\n")and b"\n"not in b[:-1],"complete original base64 transport");p=base64.b64decode(b[:-1],validate=True);need(pin(p)==ident(compressed),"whole compressed source")
 z=zlib.decompressobj();raw=z.decompress(p,decoded["bytes"]+1);need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(raw)==ident(decoded),"complete original decoded fixture");return raw
def span(raw,helper):
 t=ast.parse(raw);nodes=[n for n in t.body if isinstance(n,ast.FunctionDef)and n.name=="_physical_backward_metadata"]if helper else[n for c in t.body if isinstance(c,ast.ClassDef)and c.name=="Tensor"for n in c.body if isinstance(n,ast.FunctionDef)and n.name=="backward"]
 need(len(nodes)==1,"unique complete actual client method");n=nodes[0];return b"".join(raw.splitlines(keepends=True)[n.lineno-1:n.end_lineno])
resource.setrlimit(resource.RLIMIT_CPU,(20,20));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(45)
clock=time.monotonic_ns();cpu=time.process_time_ns();out=Path(Q["output"]);out.mkdir(parents=True,exist_ok=False)
sraw=Path(Q["source"]["path"]).read_bytes();need(pin(sraw)==ident(Q["source"]),"whole original SOURCE reader");S=load_module("_original_source",sraw,Q["source"]["path"]);self_raw=S.read(Path(__file__))
inputs={n:S.read(p["path"],p)for n,p in Q["files"].items()};ixraw=S.read(Q["index"]["path"],Q["index"]);index=json.loads(ixraw);mapraw=S.read(Q["map"]["path"],Q["map"]);mapping=json.loads(mapraw)
R=dict(schema="r47.current47.complete-current-client-spec-factory.v1",status="FAIL_CURRENT_CLIENT_SPEC_FACTORY",controller=dict(path=str(Path(__file__).absolute()),**pin(self_raw)),original_index=Q["index"],map=Q["map"],original_controls=Q["files"],model_executed=False,SOURCE_executed=False,native_executed=False,full_SOURCE_admission=None,cold_qualification=None,native_qualification=None)
try:
 groups=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14));physical={};local=copy.deepcopy(index);locators=[];raws={}
 for g,d,count in groups:
  need(len(index[g])==count,"all original110 members");physical[g]={}
  for n,row in index[g].items():
   p=Path(Q["target"])/d/n;b=S.read(p,row);physical[g][n]=b;raws[str(p)]=b;local[g][n]=dict(path=str(p),**pin(b));locators.append(dict(group=g,name=n,original=row,local=local[g][n]))
   matches=[r for r in mapping["members"]if r["group"]==g and r["name"]==n]
   need(len(matches)==1 and matches[0]["original"]==row and matches[0]["desktop"]==local[g][n],"complete stable original-index to desktop bijection")
 local.update(schema="r47.current47.original110-path-mapped-client-model-support.v1",original_ai395_index=Q["index"],desktop_path_map=Q["map"],actual_source=None,actual_model=None,actual_cold=None,actual_native=None,full_SOURCE_admission=None)
 local_pin=S.put(out/"CURRENT_MODEL_SUPPORT_INDEX.json",local)
 original=json.loads(inputs["component/PATCH_SPEC.json"]);spec=copy.deepcopy(original);spec["parent_source_index"]=local_pin;spec["scope"]="Exact current complete backward and physical-metadata methods on current complete14 support; original before methods and original160 population unchanged."
 relations=[]
 for g,d,count in groups:
  if g=="source82":continue
  body=physical[g]["heptatorch/_tensor.py"];baseline=body;methods={}
  for name,helper in(("backward",False),("physical_backward_metadata",True)):
   after=span(body,helper);before=spec["clients"][g][name]["before"]["whole_utf8"].encode()
   need(pin(before)==ident(spec["clients"][g][name]["before"])and baseline.count(after)==1,"complete exact original before and actual current method")
   spec["clients"][g][name]["after"]=dict(whole_utf8=after.decode(),**pin(after));baseline=baseline.replace(after,before,1);methods[name]=dict(before=pin(before),after=pin(after))
  replay=baseline
  for name in("backward","physical_backward_metadata"):
   a=spec["clients"][g][name]["before"]["whole_utf8"].encode();b=spec["clients"][g][name]["after"]["whole_utf8"].encode();need(replay.count(a)==1,"one current baseline method");replay=replay.replace(a,b,1)
  need(replay==body,"whole exact physical client reconstructed from original pair")
  ast.parse(baseline);compile(baseline,str(out/g/"BASELINE_tensor.py"),"exec")
  spec["clients"][g]["source_file"]=S.put(out/g/"BASELINE_tensor.py",baseline)
  spec["clients"][g]["whole_parent_file_identity"]=pin(baseline)
  relations.append(dict(role=g,before=dict(whole_utf8=baseline.decode(),**pin(baseline)),after=dict(whole_utf8=body.decode(),**pin(body)),original_methods=methods,all14_current_support=local[g],actual_warning_helper_unmodified=True,original_before_methods_unchanged=True,whole_forward_inverse=True))
 R["current_client_spec"]=S.put(out/"CURRENT_CLIENT_SPEC.json",spec);R["complete_two_client_inverse"]=packed(out/"COMPLETE_TWO_CLIENT_INVERSE.json.zlib",dict(original_spec=dict(whole_utf8=inputs["component/PATCH_SPEC.json"].decode(),**pin(inputs["component/PATCH_SPEC.json"])),current_spec=dict(whole_utf8=enc(spec).decode(),**pin(enc(spec))),relations=relations,all110_current_input=local_pin))
 prep=json.loads(inputs["component/inputs/diagnostics160/REPORT.json"])
 selected=transport(inputs["component/inputs/diagnostics160/SELECTED_ORIGINAL_RECORDS.json.zlib.b64"],prep["SELECTED_ORIGINAL_RECORDS.json"]["compressed"],prep["records"])
 fields=transport(inputs["component/inputs/diagnostics160/ORIGINAL_1428_FIELDS.json.zlib.b64"],prep["ORIGINAL_1428_FIELDS.json"]["compressed"],prep["fields"])
 R["selected"]=S.put(out/"SELECTED_ORIGINAL_RECORDS.json",selected);R["fields"]=S.put(out/"ORIGINAL_1428_FIELDS.json",fields)
 wanted={r["case_id"]for r in json.loads(fields)["cases"]};need(len(wanted)==160,"original exact160 identities")
 observations=[];kinds={}
 for row in json.loads(selected)["rows"]:
  if row["case_id"]not in wanted:continue
  decoded={n:json.loads(row[n]["whole_utf8"])for n in("plan","reference","observed")}
  for n in("plan","reference","observed"):need(pin(row[n]["whole_utf8"].encode())==ident(row[n]),"whole original per-case record")
  observed=decoded["observed"];reference=decoded["reference"]
  need(len(observed["backward"])==len(reference["backward"])==len(decoded["plan"]["backward"])==3,"original complete three backward calls")
  item=dict(case_id=row["case_id"],plan=decoded["plan"],backward=[])
  for i,(a,b)in enumerate(zip(observed["backward"],reference["backward"])):
   snapshot=a["before"]["output"]["value"];seed=a["seed"]["value"]
   key=(snapshot["dtype"],snapshot["requires_grad"],snapshot["is_leaf"]);kinds[str(key)]=kinds.get(str(key),0)+1
   item["backward"].append(dict(index=i,output_snapshot=snapshot,seed_snapshot=seed,observed=a["result"],expected=b["result"]))
  observations.append(item)
 need(len(observations)==160,"all original cases inspected")
 R["original_fixture_observation"]=packed(out/"ALL160_ORIGINAL_FIXTURE_OBSERVATIONS.json.zlib",dict(original_selected=R["selected"],original_fields=R["fields"],all160=observations))
 R["sample_original_fixtures"]=S.put(out/"FIXTURE_SUMMARY.json",dict(counts_by_dtype_requires_leaf=kinds,selected_cases=observations[:2]+[r for r in observations if r["case_id"]in(2377,2786,2787)],all160_retained=True,original480_retained=True))
 R.update(status="PASS_CURRENT_COMPLETE_CLIENT_SPEC_FACTORY_ONLY",all110_bijection=True,all28_current_support_retained=True,current_rankn_files={g:local[g]["heptatorch/_rankn.py"]for g in("client14","canonical_client14")},original_before_methods_byte_identical=True,current_after_methods_byte_identical=True,model_support_index=local_pin)
except BaseException as e:R.update(error=type(e).__name__+": "+str(e),traceback=traceback.format_exc())
for p,b in raws.items():need(S.read(p,pin(b))==b,"all current110 complete final read")
for n,b in inputs.items():need(S.read(Q["files"][n]["path"],Q["files"][n])==b,"all original input unchanged")
need(S.read(Q["index"]["path"],Q["index"])==ixraw and S.read(Q["map"]["path"],Q["map"])==mapraw and S.read(Path(__file__),pin(self_raw))==self_raw,"entire identities and controller unchanged")
R.update(elapsed_ns=time.monotonic_ns()-clock,cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,resources=dict(cpu_seconds=20,wall_alarm_seconds=45,memory_max_bytes=1073741824))
rp=S.put(out/"REPORT.json",R);print(json.dumps(dict(status=R["status"],report=rp),sort_keys=True),flush=True);signal.alarm(0)
raise SystemExit(0 if R["status"].startswith("PASS_")else 1)

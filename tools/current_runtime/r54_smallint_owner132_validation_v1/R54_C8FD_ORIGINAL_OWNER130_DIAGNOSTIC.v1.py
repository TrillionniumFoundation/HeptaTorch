"""Original complete Owner verifier on exact current130+14 union; diagnostic only."""
import copy,hashlib,json,os,resource,signal,sys,time,traceback,types,zlib
from pathlib import Path
Q=json.loads("{\"schema\":\"r54.c8fd.original-owner-current130-diagnostic-input.v1\",\"output\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-original-owner-complete-v1\",\"files\":{\"source\":{\"bytes\":46957,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/ai-current-static-inputs-v1/files/control00.bin\",\"sha256\":\"0c91b110f862e81b87ec960c02059ef1b4fbff6b28c102c0c083c23bd03a40d2\"},\"baseline\":{\"bytes\":15614669,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/source-reference-recovery-v1/owner_baseline.hepta\",\"sha256\":\"b519dc44011f46cf2e56893835eabc5ccc9d35619be43bc5bcd95fd32a546e8a\"},\"union\":{\"bytes\":4818497,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-complete-semantic-union-inputs-v1/OWNER_CURRENT_UNION_SPEC.json\",\"sha256\":\"4e0d8a46df1a40740c6559a3cfd10afd36eaff06434f4aeec4589c3fafd8779a\"},\"semantic\":{\"bytes\":15728856,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-complete-semantic-union-inputs-v1/CURRENT_SEMANTIC_VIEW.hepta\",\"sha256\":\"901c73a26cd66327b16b2ca4f32d5ae9879d3f28e977ae5eb28c782777e75998\"},\"delta\":{\"bytes\":877294,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-complete-semantic-union-inputs-v1/COMPLETE_CURRENT_SOURCE_RELATION.json.zlib\",\"sha256\":\"e5c90c82f614e1cf6288d3dd87d56cbd2262e3a5067506d5780ef268e6fa455d\"},\"projection\":{\"bytes\":75067,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/source-reference-recovery-v1/projection.json\",\"sha256\":\"31eca3aad42eab57fa1f98fcdcfe38659c6d9744e05850c810d7a8ef3ccb1103\"},\"report\":{\"bytes\":162663,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-complete-semantic-union-inputs-v1/REPORT.json\",\"sha256\":\"bfe2775f4c82b8137162e235a21a923aa42118eb64007fa92294640981e734f0\"},\"factory\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/R54_C8FD_COMPLETE_SEMANTIC_UNION_FACTORY.v1.py\",\"bytes\":26755,\"sha256\":\"8bbb3e0d7d30a474de9c5caa98d294fbaf0ee5f868c34f78e8e80ba85052f6ee\"},\"OWNER_MODEL.py\":{\"bytes\":30908,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/legacy-fixed-input-recovery-v1/restored/input225.bin\",\"sha256\":\"65b1966bdea5866418c5951aba632a742f7312b1d0372722d763cc56faff5b3e\"},\"SOURCE_MODEL.original.py\":{\"bytes\":16098,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/legacy-fixed-input-recovery-v1/restored/input025.bin\",\"sha256\":\"cb9740d5d275e52399b8c7a82809b6069138617bfca3acf2ab336f02f04fccf3\"},\"ACTUAL_CASE991_SNAPSHOT.json\":{\"bytes\":24010,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/legacy-fixed-input-recovery-v1/restored/input111.bin\",\"sha256\":\"9940a27088e92f5a6f087e4b54c5bfa2bc77ceb42d8b03fa1577e5e44bfe9a56\"},\"ACTUAL_CASE991_WIRE.json\":{\"bytes\":29797,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/legacy-fixed-input-recovery-v1/restored/input112.bin\",\"sha256\":\"ddfba64799abf0472113308b43e52bf20fa7f9861cb19e9786dd9650c550c239\"},\"ACTUAL_NAMED_CASES.json\":{\"bytes\":55359,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/legacy-fixed-input-recovery-v1/restored/input113.bin\",\"sha256\":\"d918a259f761a121951d768cab2c01c9a6a47caeede532c7b2417c45c1f2a214\"},\"old_owner\":{\"bytes\":444179,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/ai-current-source-inputs-v1/logical/home/qian-qi/HeptaTorch-work/r47-current47-float8-source-v1/owner-union-diagnostic-v1/COMPLETE_CURRENT_OWNER.json.zlib\",\"sha256\":\"4244b0ecf901913b6de89f9d4065c755e2ae1c43f4377f702ad79f502c1cb15e\",\"decoded\":{\"bytes\":2995626,\"sha256\":\"52031b35d963afd06e0135a4a5c01eb5cf43e6a48e72983f85b3aa0d899e1654\"}},\"factory_request\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/R54_C8FD_COMPLETE_SEMANTIC_UNION_FACTORY_REQUEST.v1.json\",\"bytes\":3948,\"sha256\":\"aa9c8fca6e9f1ec9415a561311817b6bd4de19a254d8221fae44134c56b0451a\"}},\"resources\":{\"wall_alarm_seconds\":120,\"cpu_seconds\":115,\"memory_max_bytes\":2147483648},\"original_owner_verifier_retained\":true,\"source_qualification\":null,\"delta_decoded\":{\"bytes\":9786722,\"sha256\":\"0ab1aacd5651bf8c40a4325dccdfe0a3204b1fdd3546ed73da559ecd66b6c7ad\"},\"current_endpoint\":{\"source_index\":{\"bytes\":41463,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-canonical16-source-v2/CANONICAL_SOURCE_INDEX.json\",\"sha256\":\"e04b67b7dacf2ccb79d0c651e6be942b0d3a00c0db2690d82da5201fb602a672\"},\"original_index\":{\"bytes\":41460,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-canonical16-source-v2/ORIGIN_SOURCE_INDEX.json\",\"sha256\":\"0dd9e43aae796df57d0469b4817ad83385351ab8da82d34f75885e708214273e\"},\"member_path_map\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-canonical16-source-v2/MEMBER_PATH_MAP.json\",\"bytes\":96385,\"sha256\":\"60ccb3bdcd74ff4d55f79be3ac76faa6f442eaebb7916162557a890020f6a22d\"}},\"current_union_counts\":{\"functions\":130,\"helpers\":14},\"original_population_and_resource_unchanged\":true}")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def module(name,b,path):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(b,str(path),"exec"),m.__dict__);return m
def bounded(raw,p):
 z=zlib.decompressobj();b=z.decompress(raw,p["bytes"]+1);need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(b)==ident(p),"complete bounded decompression");return b
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(115,115));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(120)
 started=time.time_ns();clock=time.monotonic_ns();cpu=time.process_time_ns();out=Path(Q["output"]);out.mkdir(parents=True,exist_ok=False)
 sr=Path(Q["files"]["source"]["path"]).read_bytes();need(pin(sr)==ident(Q["files"]["source"]),"whole frozen SOURCE reader")
 S=module("_frozen_original_source",sr,Q["files"]["source"]["path"]);read=S.read;put=S.put
 need(read(Q["files"]["source"]["path"],Q["files"]["source"])==sr,"stable exact SOURCE controller")
 self_raw=read(Path(__file__));inputs={n:read(p["path"],p)for n,p in Q["files"].items()}
 result=dict(schema="r47.current47.exact-original-owner-union-diagnostic.v1",status="FAIL_CURRENT_OWNER_DIAGNOSTIC",started_ns=started,controller=dict(path=str(Path(__file__).absolute()),**pin(self_raw)),inputs=Q["files"],original_resource=Q["resources"],original_owner_callable_unmodified=True,original_model_population_unmodified=True,SOURCE_executed=False,compiler_executed=False,native_executed=False,full_SOURCE_admission=None,cold_qualification=None,native_qualification=None)
 current_reader=None
 try:
  F=module("_actual_current130_factory",inputs["factory"],Q["files"]["factory"]["path"]);current_reader=F.Reader()
  fq=json.loads(inputs["factory_request"]);fr=json.loads(inputs["report"])
  need(fq["controller"]==Q["files"]["factory"]==fr["controller"]and fq["current_endpoint"]==Q["current_endpoint"]==fr["current_endpoint"],"complete actual factory endpoint")
  need(fr["status"]=="PASS_CURRENT4470_COMPLETE_SOURCE_RELATION_INPUTS_ONLY"and fr["counts"]["owner_functions"]==130 and fr["counts"]["owner_helpers"]==14,"exact actual130+14 input result")
  for n,row in Q["files"].items():need(current_reader(row)==inputs[n],"complete current source construction input")
  builder=current_reader(fq["builder"]);need(pin(builder)==dict(bytes=18797,sha256="7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"),"whole original HIA parser")
  M=module("_original_current_parser",builder,fq["builder"]["path"])
  I=json.loads(current_reader(fq["current_endpoint"]["source_index"]));PI=json.loads(current_reader(fq["prior_index"]))
  for key in("original_index","member_path_map"):current_reader(fq["current_endpoint"][key])
  current_reader(fq["selected_index"])
  need(I["functions"]==4470 and PI["functions"]==4461 and I["limits"]==PI["limits"]==M.LIMITS,"all current/source populations and original limits")
  CG=F.load_groups(I,current_reader);PG=F.load_groups(PI,current_reader);fixed={n:current_reader(row)for n,row in fq["fixed"].items()}
  prepared=F.derive(M,fixed["baseline"],PG["source82"][F.RP],fixed["prior_semantic"],CG["source82"][F.RP],fixed["prior_union"],fixed["original19"],fixed["projection"],fixed["query_after"])
  need(prepared["semantic"]==inputs["semantic"]and F.enc(prepared["union"])==inputs["union"]and F.enc(prepared["proof"])==bounded(inputs["delta"],Q["delta_decoded"]),"whole current semantic,130+14 union and9.78MB original source relation recomputed")
  actual_definitions=prepared["parsed"]["definitions"]
  result["current_source_binding"]=dict(current_endpoint=Q["current_endpoint"],semantic=pin(inputs["semantic"]),union=pin(inputs["union"]),complete_relation=Q["delta_decoded"],physical_function_count=4470,semantic_function_count=4470,owner_functions=130,owner_helpers=14,all220_prior_and_current_members_read=True,original70_and19_complete_prefixes_retained=True,whole_positioned_inverse=True)
  del prepared,CG,PG,fixed,I,PI
  transport=dict(schema="r54.c8fd.complete-current130-union-utf8-transport.v1",files={n:dict(pin=Q["files"][n],utf8=inputs[n].decode())for n in("union","projection","report","factory")})
  transport["files"]["delta"]=dict(compressed=Q["files"]["delta"],decoded=Q["delta_decoded"],utf8=bounded(inputs["delta"],Q["delta_decoded"]).decode())
  traw=enc(transport);packed=zlib.compress(traw,6);need(zlib.decompress(packed)==traw,"whole transport inverse")
  result["union_transport"]=dict(compressed=put(out/"COMPLETE_UNION.json.zlib",packed),decoded=pin(traw))
  put(out/"UNION_TRANSPORT_HANDOFF.json",result["union_transport"])
  previous=json.loads(bounded(inputs["old_owner"],Q["files"]["old_owner"]["decoded"]))
  owner=module("_unchanged_original_owner",inputs["OWNER_MODEL.py"],Q["files"]["OWNER_MODEL.py"]["path"])
  model_clock=time.monotonic_ns();model_cpu=time.process_time_ns()
  current=owner.verify(inputs["baseline"],inputs["union"],inputs["SOURCE_MODEL.original.py"],inputs["ACTUAL_CASE991_SNAPSHOT.json"],inputs["ACTUAL_CASE991_WIRE.json"],inputs["ACTUAL_NAMED_CASES.json"])
  result["owner_wall_ns"]=time.monotonic_ns()-model_clock;result["owner_cpu_ns"]=time.process_time_ns()-model_cpu
  returned=enc(current);rp=zlib.compress(returned,1);need(zlib.decompress(rp)==returned,"whole returned Owner record even on model failure")
  result["returned_owner"]=dict(compressed=put(out/"COMPLETE_OWNER_RETURNED_RESULT.json.zlib",rp),decoded=pin(returned))
  need(current["status"]=="PASS_TRACKED_COMPLEX_OWNER_MODEL_DRAFT","original complete Owner status")
  for name,row in current["complete_real_helpers"].items():
   need(row["whole_utf8"].encode()==actual_definitions[name]and ident(row)==pin(actual_definitions[name]),"every executed helper equals full current semantic body")
  U=json.loads(inputs["union"])
  need(current["full_function_inverses"]=={n:dict(before=ident(r["before"]),after=ident(r["after"]),whole_inverse=True)for n,r in U["functions"].items()}and current["new_helpers"]=={n:ident(r)for n,r in U["new_helpers"].items()},"all130 complete inverse and14 helper identities")
  result["actual_executed_helper_count"]=len(current["complete_real_helpers"])
  cr=enc(current);cp=zlib.compress(cr,1);need(zlib.decompress(cp)==cr,"whole current Owner compression inverse")
  result["current_owner"]=dict(compressed=put(out/"COMPLETE_CURRENT_OWNER.json.zlib",cp),decoded=pin(cr))
  diffs=[]
  def compare(a,b,path):
   if type(a)is dict and type(b)is dict:
    ka={str(k):k for k in a};kb={str(k):k for k in b};need(len(ka)==len(a)and len(kb)==len(b),"unambiguous JSON key normalization")
    for k in sorted(set(ka)|set(kb)):
     if k not in ka:diffs.append(dict(path=path+"/"+k,kind="added",after=b[kb[k]]))
     elif k not in kb:diffs.append(dict(path=path+"/"+k,kind="removed",before=a[ka[k]]))
     else:compare(a[ka[k]],b[kb[k]],path+"/"+k)
   elif type(a)is list and type(b)is list and len(a)==len(b):
    for i,(x,y)in enumerate(zip(a,b)):compare(x,y,path+"/"+str(i))
   elif type(a)is not type(b)or a!=b:diffs.append(dict(path=path,kind="changed",before=a,after=b))
  compare(previous,current,"")
  dr=enc(dict(schema="r47.current47.complete-old-new-owner-field-difference.v1",old=Q["files"]["old_owner"],new=result["current_owner"],all_fields_recursively_compared=True,only_json_integer_key_serialization_normalized=True,differences=diffs))
  dp=zlib.compress(dr,6);need(zlib.decompress(dp)==dr,"whole difference compression inverse")
  result["complete_difference"]=dict(compressed=put(out/"COMPLETE_OWNER_DIFFERENCE.json.zlib",dp),decoded=pin(dr))
  result["difference_count"]=len(diffs);result["difference_paths"]=[d["path"]for d in diffs]
  result["status"]="PASS_ORIGINAL_COMPLETE_OWNER_CURRENT_UNION_DIAGNOSTIC_ONLY"
 except BaseException as error:
  result["error"]=type(error).__name__+": "+str(error);result["traceback"]=traceback.format_exc()
 finally:
  if current_reader is not None:result["current_source_input_readback"]=put(out/"COMPLETE_CURRENT_SOURCE_INPUT_READBACK.json",current_reader.finish())
  unchanged=[]
  for n,b in inputs.items():need(read(Q["files"][n]["path"],Q["files"][n])==b,"complete final unchanged diagnostic input "+n);unchanged.append(n)
  need(read(Path(__file__),pin(self_raw))==self_raw,"complete controller unchanged");result["final_unchanged_inputs"]=unchanged
  result["elapsed_ns"]=time.monotonic_ns()-clock;result["cpu_ns"]=time.process_time_ns()-cpu;result["maxrss_kib"]=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
  receipt=put(out/"REPORT.json",result);print(json.dumps(dict(status=result["status"],report=receipt),sort_keys=True),flush=True);signal.alarm(0)
 return 0 if result["status"]=="PASS_ORIGINAL_COMPLETE_OWNER_CURRENT_UNION_DIAGNOSTIC_ONLY"else 1
if __name__=="__main__":raise SystemExit(main())

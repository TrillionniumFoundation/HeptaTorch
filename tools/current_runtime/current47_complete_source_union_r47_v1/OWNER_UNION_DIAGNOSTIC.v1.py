"""Original complete Owner verifier on exact current 70-row/5-helper union; diagnostic only."""
import copy,hashlib,json,os,resource,signal,sys,time,traceback,types,zlib
from pathlib import Path
Q=json.loads("{\"schema\":\"r47.current47.exact-owner-union-diagnostic-input.v1\",\"output\":\"/home/qian-qi/HeptaTorch-work/r47-current47-float8-source-v1/owner-union-diagnostic-v1\",\"files\":{\"source\":{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/controls-v5a-prep2/SOURCE.py\",\"bytes\":46957,\"sha256\":\"0c91b110f862e81b87ec960c02059ef1b4fbff6b28c102c0c083c23bd03a40d2\"},\"baseline\":{\"bytes\":15614669,\"path\":\"/home/qian-qi/HeptaTorch-work/r47-current47-float8-source-v1/semantic-union-factory-v1/OWNER_BASELINE.original.hepta\",\"sha256\":\"b519dc44011f46cf2e56893835eabc5ccc9d35619be43bc5bcd95fd32a546e8a\"},\"union\":{\"bytes\":2868798,\"path\":\"/home/qian-qi/HeptaTorch-work/r47-current47-float8-source-v1/semantic-union-factory-v1/OWNER_CURRENT_UNION_SPEC.json\",\"sha256\":\"aefd490a7ece665a32a89d56ad0771e4adf98ca902de5c8dcd44ae79c991a855\"},\"semantic\":{\"bytes\":15708918,\"path\":\"/home/qian-qi/HeptaTorch-work/r47-current47-float8-source-v1/semantic-union-factory-v1/CURRENT_SEMANTIC_VIEW.hepta\",\"sha256\":\"d259a9809f0d54988447bddcc6201d174a8b9d59226eda97e713bcf59051557c\"},\"delta\":{\"bytes\":1578963,\"path\":\"/home/qian-qi/HeptaTorch-work/r47-current47-float8-source-v1/semantic-union-factory-v1/COMPLETE_E09_TO_CURRENT_FUNCTION_DELTA.json\",\"sha256\":\"2cf391aebe36ba382e3a1846ac80cd4237c624bdfe9ce9dbb6837b2a4481191f\"},\"projection\":{\"bytes\":75067,\"path\":\"/home/qian-qi/HeptaTorch-work/r47-current47-float8-source-v1/semantic-union-factory-v1/EXACT_CURRENT_QUERY_GETTER_PROJECTION.json\",\"sha256\":\"31eca3aad42eab57fa1f98fcdcfe38659c6d9744e05850c810d7a8ef3ccb1103\"},\"report\":{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-current47-float8-source-v1/semantic-union-factory-v1/REPORT.json\",\"bytes\":10019,\"sha256\":\"d59e70205bb28d7eb0b56dfc79bc2df66616b889bc04511dc0e71dacb4a3b0d4\"},\"factory\":{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-current47-float8-source-v1.SEMANTIC_UNION_FACTORY.v1.py\",\"bytes\":23582,\"sha256\":\"da36ad21790187c6705fc35c72c3872fce82499f383211dbf8998b5a0c39b336\"},\"OWNER_MODEL.py\":{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/controls-v5a-prep2/semantic_core/OWNER_MODEL.py\",\"bytes\":30908,\"sha256\":\"65b1966bdea5866418c5951aba632a742f7312b1d0372722d763cc56faff5b3e\"},\"SOURCE_MODEL.original.py\":{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/controls-v5a-prep2/semantic_core/SOURCE_MODEL.original.py\",\"bytes\":16098,\"sha256\":\"cb9740d5d275e52399b8c7a82809b6069138617bfca3acf2ab336f02f04fccf3\"},\"ACTUAL_CASE991_SNAPSHOT.json\":{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/controls-v5a-prep2/semantic_core/ACTUAL_CASE991_SNAPSHOT.json\",\"bytes\":24010,\"sha256\":\"9940a27088e92f5a6f087e4b54c5bfa2bc77ceb42d8b03fa1577e5e44bfe9a56\"},\"ACTUAL_CASE991_WIRE.json\":{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/controls-v5a-prep2/semantic_core/ACTUAL_CASE991_WIRE.json\",\"bytes\":29797,\"sha256\":\"ddfba64799abf0472113308b43e52bf20fa7f9861cb19e9786dd9650c550c239\"},\"ACTUAL_NAMED_CASES.json\":{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/controls-v5a-prep2/semantic_core/ACTUAL_NAMED_CASES.json\",\"bytes\":55359,\"sha256\":\"d918a259f761a121951d768cab2c01c9a6a47caeede532c7b2417c45c1f2a214\"},\"old_owner\":{\"bytes\":431640,\"decoded\":{\"bytes\":2956886,\"sha256\":\"c485f12f14bc7aeb70a55168af5b6c1a9d6e542fb8116eb86478313a8a96342d\"},\"path\":\"/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/proposal-v5a/full-semantic-core/COMPLETE_ORIGINAL_OWNER_CURRENT_RESULT.json.zlib\",\"relative\":\"proposal-v5a/full-semantic-core/COMPLETE_ORIGINAL_OWNER_CURRENT_RESULT.json.zlib\",\"sha256\":\"701cf9d41852c033591c79bece87bf1530596a7d4613c2e3abba3a82398587b2\"}},\"resources\":{\"wall_alarm_seconds\":120,\"cpu_seconds\":115,\"memory_max_bytes\":2147483648},\"original_owner_verifier_retained\":true,\"source_qualification\":null}")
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
 try:
  transport=dict(schema="r47.current47.complete-union-utf8-transport.v1",files={n:dict(pin=Q["files"][n],utf8=inputs[n].decode())for n in("union","delta","projection","report","factory")})
  traw=enc(transport);packed=zlib.compress(traw,6);need(zlib.decompress(packed)==traw,"whole transport inverse")
  result["union_transport"]=dict(compressed=put(out/"COMPLETE_UNION.json.zlib",packed),decoded=pin(traw))
  put(out/"UNION_TRANSPORT_HANDOFF.json",result["union_transport"])
  previous=json.loads(bounded(inputs["old_owner"],Q["files"]["old_owner"]["decoded"]))
  owner=module("_unchanged_original_owner",inputs["OWNER_MODEL.py"],Q["files"]["OWNER_MODEL.py"]["path"])
  model_clock=time.monotonic_ns();model_cpu=time.process_time_ns()
  current=owner.verify(inputs["baseline"],inputs["union"],inputs["SOURCE_MODEL.original.py"],inputs["ACTUAL_CASE991_SNAPSHOT.json"],inputs["ACTUAL_CASE991_WIRE.json"],inputs["ACTUAL_NAMED_CASES.json"])
  result["owner_wall_ns"]=time.monotonic_ns()-model_clock;result["owner_cpu_ns"]=time.process_time_ns()-model_cpu
  need(current["status"]=="PASS_TRACKED_COMPLEX_OWNER_MODEL_DRAFT","original complete Owner status")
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
  unchanged=[]
  for n,b in inputs.items():need(read(Q["files"][n]["path"],Q["files"][n])==b,"complete final unchanged diagnostic input "+n);unchanged.append(n)
  need(read(Path(__file__),pin(self_raw))==self_raw,"complete controller unchanged");result["final_unchanged_inputs"]=unchanged
  result["elapsed_ns"]=time.monotonic_ns()-clock;result["cpu_ns"]=time.process_time_ns()-cpu;result["maxrss_kib"]=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
  receipt=put(out/"REPORT.json",result);print(json.dumps(dict(status=result["status"],report=receipt),sort_keys=True),flush=True);signal.alarm(0)
 return 0 if result["status"]=="PASS_ORIGINAL_COMPLETE_OWNER_CURRENT_UNION_DIAGNOSTIC_ONLY"else 1
if __name__=="__main__":raise SystemExit(main())

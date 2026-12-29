"""Independent complete Owner relation and concrete source/counter/population negatives; no model rerun."""
import ast,copy,hashlib,json,resource,signal,sys,time,traceback,types,zlib
from pathlib import Path
Q=json.loads("{\"output\":\"/home/qian-qi/HeptaTorch-work/r47-current47-float8-source-v1/owner-relation-controls-v2\",\"files\":{\"source\":{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/controls-v5a-prep2/SOURCE.py\",\"bytes\":46957,\"sha256\":\"0c91b110f862e81b87ec960c02059ef1b4fbff6b28c102c0c083c23bd03a40d2\"},\"relation\":{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-current47-float8-source-v1.CURRENT_OWNER_RELATION.v2.py\",\"bytes\":10445,\"sha256\":\"cbdffdde23118c7a241d5342f8d99a23f72c937b438141a1f7cb3a00555a746c\"},\"baseline\":{\"bytes\":15614669,\"path\":\"/home/qian-qi/HeptaTorch-work/r47-current47-float8-source-v1/semantic-union-factory-v1/OWNER_BASELINE.original.hepta\",\"sha256\":\"b519dc44011f46cf2e56893835eabc5ccc9d35619be43bc5bcd95fd32a546e8a\"},\"semantic\":{\"bytes\":15708918,\"path\":\"/home/qian-qi/HeptaTorch-work/r47-current47-float8-source-v1/semantic-union-factory-v1/CURRENT_SEMANTIC_VIEW.hepta\",\"sha256\":\"d259a9809f0d54988447bddcc6201d174a8b9d59226eda97e713bcf59051557c\"},\"union\":{\"bytes\":2868798,\"path\":\"/home/qian-qi/HeptaTorch-work/r47-current47-float8-source-v1/semantic-union-factory-v1/OWNER_CURRENT_UNION_SPEC.json\",\"sha256\":\"aefd490a7ece665a32a89d56ad0771e4adf98ca902de5c8dcd44ae79c991a855\"},\"old_spec\":{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/wait-overlap-preparation-v2/result/OWNER19_FACTORY_SPEC.json\",\"bytes\":574748,\"sha256\":\"18a0690d40af9f1f5f548c773cdf1355508164c7d56e3b670ecfeab08f96ddad\"},\"builder\":{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-current47-float8-source-v1/target110-materialized-v1/candidate/source82/tools/current_runtime/build.py\",\"bytes\":18797,\"sha256\":\"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46\"},\"current\":{\"bytes\":444179,\"path\":\"/home/qian-qi/HeptaTorch-work/r47-current47-float8-source-v1/owner-union-diagnostic-v1/COMPLETE_CURRENT_OWNER.json.zlib\",\"sha256\":\"4244b0ecf901913b6de89f9d4065c755e2ae1c43f4377f702ad79f502c1cb15e\"},\"old\":{\"bytes\":431640,\"decoded\":{\"bytes\":2956886,\"sha256\":\"c485f12f14bc7aeb70a55168af5b6c1a9d6e542fb8116eb86478313a8a96342d\"},\"path\":\"/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/proposal-v5a/full-semantic-core/COMPLETE_ORIGINAL_OWNER_CURRENT_RESULT.json.zlib\",\"relative\":\"proposal-v5a/full-semantic-core/COMPLETE_ORIGINAL_OWNER_CURRENT_RESULT.json.zlib\",\"sha256\":\"701cf9d41852c033591c79bece87bf1530596a7d4613c2e3abba3a82398587b2\"},\"difference\":{\"bytes\":112476,\"path\":\"/home/qian-qi/HeptaTorch-work/r47-current47-float8-source-v1/owner-union-diagnostic-v1/COMPLETE_OWNER_DIFFERENCE.json.zlib\",\"sha256\":\"2b2f1c7f53e86a43471db4ddd6236d90187b1606b1d5832a6c43fe96587014ee\"}},\"decoded\":{\"current\":{\"bytes\":2995626,\"sha256\":\"52031b35d963afd06e0135a4a5c01eb5cf43e6a48e72983f85b3aa0d899e1654\"},\"old\":{\"bytes\":2956886,\"sha256\":\"c485f12f14bc7aeb70a55168af5b6c1a9d6e542fb8116eb86478313a8a96342d\"},\"difference\":{\"bytes\":835708,\"sha256\":\"a26223cb10334a68cc774e8139a0c602d9eea44ea1f2dcaacd6d17e11c84e6e0\"}}}")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def need(v,m):
 if not v:raise AssertionError(m)
def module(name,b,path):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(b,str(path),"exec"),m.__dict__);return m
def decode(raw,p):
 z=zlib.decompressobj();b=z.decompress(raw,p["bytes"]+1);need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(b)==p,"complete bounded input");return b
resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(60)
clock=time.monotonic_ns();cpu=time.process_time_ns();out=Path(Q["output"]);out.mkdir(parents=True,exist_ok=False)
sraw=Path(Q["files"]["source"]["path"]).read_bytes();need(pin(sraw)==ident(Q["files"]["source"]),"complete original SOURCE")
S=module("_original_source",sraw,Q["files"]["source"]["path"]);inputs={k:S.read(v["path"],v)for k,v in Q["files"].items()};self_raw=S.read(Path(__file__))
R=dict(schema="r47.current47.complete-owner-relation-controls.v1",status="FAIL_CURRENT_OWNER_RELATION_CONTROLS",controller=dict(path=str(Path(__file__).absolute()),**pin(self_raw)),inputs=Q["files"],model_executed=False,SOURCE_executed=False,native_executed=False,full_SOURCE_admission=None,cold_qualification=None,native_qualification=None)
try:
 V=module("_current_owner_relation",inputs["relation"],Q["files"]["relation"]["path"]);M=module("_original_builder",inputs["builder"],Q["files"]["builder"]["path"])
 baseline=M.parse_source(inputs["baseline"]);semantic=M.parse_source(inputs["semantic"]);oldspec=json.loads(inputs["old_spec"]);olddefs=dict(baseline["definitions"])
 for n,row in oldspec["functions"].items():
  before=row["before"]["text"].encode();after=row["after"]["text"].encode();need(olddefs[n]==before and pin(before)==ident(row["before"])and pin(after)==ident(row["after"]),"original19 complete source")
  b=before
  for edit in row["exact_edits"]:
   a=edit["before"].encode();z=edit["after"].encode();need(b.count(a)==1,"original unique edit");b=b.replace(a,z,1)
  need(b==after,"original complete forward");olddefs[n]=b
 for n,row in oldspec["new_helpers"].items():need(n not in olddefs and pin(row["text"].encode())==ident(row),"original4 helpers");olddefs[n]=row["text"].encode()
 current_raw=decode(inputs["current"],Q["decoded"]["current"]);old_raw=decode(inputs["old"],Q["decoded"]["old"]);difference_raw=decode(inputs["difference"],Q["decoded"]["difference"])
 current=json.loads(current_raw)
 args=[current,current_raw,old_raw,difference_raw,inputs["union"],inputs["old_spec"],olddefs,semantic["definitions"]]
 old,proof=V.verify(*args);need(V.enc(old)==old_raw,"complete canonical old model returned")
 proof_raw=V.enc(proof);packed=zlib.compress(proof_raw,6);need(zlib.decompress(packed)==proof_raw,"whole relation proof inverse")
 R["complete_relation_proof"]=dict(compressed=S.put(out/"COMPLETE_RELATION_PROOF.json.zlib",packed),decoded=pin(proof_raw));R["relation_counts"]=proof["counts"]
 negatives=[]
 def rejects(name,changed):
  try:V.verify(*changed)
  except AssertionError as e:negatives.append(dict(name=name,rejected=True,error=str(e)));return
  raise AssertionError("negative escaped: "+name)
 def model_mutant(name,change):
  a=list(args);a[0]=copy.deepcopy(current);change(a[0]);rejects(name,a)
 model_mutant("one_call_increment",lambda v:v["constructor"]["calls"].__setitem__("getw",v["constructor"]["calls"]["getw"]+1))
 model_mutant("one_call_removed",lambda v:v["constructor"]["calls"].pop("typedinline2757_header"))
 model_mutant("one_unexpected_call",lambda v:v["constructor"]["calls"].__setitem__("unexpected_unexecuted_function",1))
 model_mutant("one_step_increment",lambda v:v["constructor"].__setitem__("steps",v["constructor"]["steps"]+1))
 model_mutant("one_constructor_result",lambda v:v.__setitem__("constructor_result","altered"))
 model_mutant("one_original_named_case_removed",lambda v:v["named_cases"].pop())
 model_mutant("one_current_helper_removed",lambda v:v["new_helpers"].pop("normalization_cast_complex32_leaf_r47_v1"))
 model_mutant("one_current_inverse_removed",lambda v:v["full_function_inverses"].pop("backward_command"))
 model_mutant("one_original_runtime_identity",lambda v:v["runtime"].__setitem__("bytes",v["runtime"]["bytes"]+1))
 model_mutant("one_current_spec_identity",lambda v:v["spec"].__setitem__("sha256","0"*64))
 a=list(args);a[7]=dict(a[7]);a[7]["normalization_cast_complex32_leaf_r47_v1"]+=b"\n";rejects("one_actual_helper_body",a)
 a=list(args);a[7]=dict(a[7]);a[7].pop("normalization_cast_complex32_leaf_r47_v1");rejects("one_actual_definition_missing",a)
 a=list(args);v=json.loads(difference_raw);v["differences"].pop();a[3]=V.enc(v);rejects("one_recorded_counter_or_source_difference_missing",a)
 a=list(args);v=json.loads(old_raw);v["constructor"]["calls"]["getw"]+=1;a[2]=V.enc(v);rejects("one_original_observation_counter",a)
 a=list(args);v=json.loads(inputs["union"]);v["functions"].pop("backward_command");a[4]=V.enc(v);rejects("one_union_source_row_missing",a)
 need(len(negatives)==15,"all15 concrete source/result/population negatives")
 R.update(status="PASS_COMPLETE_OWNER_RELATION_AND15_NEGATIVES_ONLY",negative_controls=negatives,all_original_fields_compared=True,all143_source267_call108_step_relations_preserved=True,current_complete=Q["decoded"]["current"],old_complete=Q["decoded"]["old"],original_full_owner_population_will_be_reexecuted_in_SOURCE=True)
except BaseException as e:R.update(error=type(e).__name__+": "+str(e),traceback=traceback.format_exc())
for n,b in inputs.items():need(S.read(Q["files"][n]["path"],Q["files"][n])==b,"complete control input unchanged "+n)
need(S.read(Path(__file__),pin(self_raw))==self_raw,"whole controller unchanged")
R.update(elapsed_ns=time.monotonic_ns()-clock,cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,resource=dict(cpu_seconds=30,alarm_seconds=60,memory_max_bytes=2147483648))
rp=S.put(out/"REPORT.json",R);print(json.dumps(dict(status=R["status"],report=rp),sort_keys=True),flush=True);signal.alarm(0)
raise SystemExit(0 if R["status"].startswith("PASS_")else 1)

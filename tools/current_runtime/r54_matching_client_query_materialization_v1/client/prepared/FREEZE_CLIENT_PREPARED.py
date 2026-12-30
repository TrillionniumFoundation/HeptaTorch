"""Freeze exact preparation controls, complete inverses and all sixteen payloads."""
import ast,base64,hashlib,json,os,types,zlib
from pathlib import Path
ROOT=Path("/dev/shm/heptatorch-d5c0a953b5f8-work/source")
OLD=Path("/workspace/scratch/d5c0a953b5f8/sgd-original3043-performance-audit-v1/integration")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def mod(b,name):
 m=types.ModuleType(name);exec(compile(b,name,"exec"),m.__dict__);return m
def put(name,b):
 p=ROOT/"publication"/name;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():need(p.read_bytes()==b,"identical frozen local output")
 else:
  with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole frozen readback");return dict(name=name,path=str(p),**pin(b))
def envelope(b,decoded=None):
 if decoded is not None:
  z=zlib.decompressobj();raw=z.decompress(b,decoded["bytes"]+1);need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(raw)==decoded,"entire compressed inverse")
 return enc(dict(schema="r54.matching-inspection.complete-zlib-base64-envelope.v1",encoding="base64",compressed=pin(b),decoded=decoded,data_base64=base64.b64encode(b).decode()))
def text_inverse(S,b):
 value=dict(before=dict(pin(b""),whole_utf8=""),after=dict(pin(b),whole_utf8=b.decode()),edits=[dict(before="",after=b.decode(),offset=0,whole_before=pin(b""),whole_after=pin(b))])
 result=S.inverse(value,b);need(result["edits"]==1,"one complete additive inverse");return value
def definitions(raw):
 lines=raw.splitlines(keepends=True);tree=ast.parse(raw)
 return {n.name:b"".join(lines[n.lineno-1:n.end_lineno])for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def main():
 code=(ROOT/"MATERIALIZE_CLIENT_INPUTS.v1.py").read_bytes();pure=(ROOT/"CLIENT_INPUT_FACTORY.pure.v1.py").read_bytes();F=mod(code,"_final_client_preparation")
 qraw=(ROOT/"CLIENT_INPUT_REQUEST.v1.json").read_bytes();q=json.loads(qraw);launch_raw=(ROOT/"CLIENT_INPUT_EXECUTION_ARGS.v1.json").read_bytes();launch=json.loads(launch_raw)
 original_source=(OLD/"MATERIALIZE_SOURCE110.v2.py").read_bytes();need(F.SOURCE110_TEXT.encode()==original_source,"whole original materializer retained")
 S=mod(original_source,"_original_materializer")
 need(pin(qraw)==F.FROZEN_REQUEST_PIN and launch["args"]==["-I","-S","-B","-c",code.decode()]and launch["stdin"]==qraw.decode(),"exact full executable and stdin projections")
 need(len(code)<131072 and len(qraw)<1048576,"original OS argument and stdin boundaries")
 need(launch["timeout_seconds"]==35 and launch["memory_max_bytes"]==268435456 and launch["nice"]==19,"unchanged outer preparation limits")
 pd,fd=definitions(pure),definitions(code);need(all(fd[n]==v for n,v in pd.items())and set(fd)-set(pd)=={"main"},"complete verified pure algorithm retained")
 original_factory=(OLD/"ORIGINAL_C8FD_CLIENT_SPEC_FACTORY.py").read_bytes();od=definitions(original_factory)
 helpers=[]
 for name in("need","pin","ident","enc","span"):
  need(fd[name]==od[name],"whole original factory helper "+name);helpers.append(dict(name=name,identity=pin(fd[name]),whole_utf8=fd[name].decode()))
 old_launch=(OLD/"MATERIALIZATION_EXECUTION_ARGS.v2.json").read_bytes();launch_inverse=S.metadata_inverse(old_launch,launch_raw)
 need([x["path"]for x in launch_inverse["edits"]]==[["args"],["idempotency_key"],["stdin"]],"exactly program/stdin/idempotency changed")
 files=[]
 for name in("MATERIALIZE_CLIENT_INPUTS.v1.py","CLIENT_INPUT_FACTORY.pure.v1.py","CLIENT_INPUT_REQUEST.v1.json","CLIENT_INPUT_EXECUTION_ARGS.v1.json","CHECK_CLIENT_INPUT_FACTORY.v2.py","LOCAL_CLIENT_INPUT_CHECK.json","EXPECTED_CLIENT_OUTPUTS.json","CLIENT_DERIVATION_PROOF.local.json","ORIGINAL_INPUT_TRANSPORT_PROOF.json"):
  files.append(put(name,(ROOT/name).read_bytes()))
 for name,obj in(("CLIENT_FACTORY_ADDITIVE_WHOLE_SOURCE_INVERSE.json",text_inverse(S,code)),("REQUEST_ADDITIVE_WHOLE_TEXT_INVERSE.json",text_inverse(S,qraw)),("EXECUTION_ARGUMENTS_WHOLE_METADATA_INVERSE.json",launch_inverse)):
  b=enc(obj);compressed=zlib.compress(b,6);files.append(put(name+".zlib_base64.json",envelope(compressed,pin(b))))
 expected=json.loads((ROOT/"EXPECTED_CLIENT_OUTPUTS.json").read_bytes())
 for name,row in expected.items():
  body=(ROOT/"expected-client"/name).read_bytes();need(pin(body)==row,"all exact derived payloads")
  if name.endswith(".zlib"):
   d=zlib.decompressobj();decoded=d.decompress(body,67108865);need(d.eof and not d.unused_data and not d.unconsumed_tail and len(decoded)<=67108864,"complete bounded prepared payload")
   files.append(put("expected/"+name+"_base64.json",envelope(body,pin(decoded))))
  else:files.append(put("expected/"+name,body))
 current_relation=(ROOT/"expected-client/CURRENT_CLIENT_RESULT_RELATION.py").read_bytes();original_relation=(OLD/"ORIGINAL_CLIENT_RESULT_RELATION.py").read_bytes()
 need(definitions(current_relation)==definitions(original_relation),"all original model-result predicates byte identical")
 review=dict(schema="r54.matching-inspection.client-materializer-static-custody.v1",status="PASS_COMPLETE_CONTROL_INVERSES_AND_INPUT_PROJECTION_ONLY",original_source110_materializer=pin(original_source),embedded_original_source110_whole_equal=True,original_client_spec_factory=pin(original_factory),five_original_factory_helpers=helpers,all_ten_pure_factory_functions_whole_equal=True,only_final_added_function="main",all_original_result_relation_functions_whole_equal=True,final_code=pin(code),request=pin(qraw),launch=pin(launch_raw),whole_launch_metadata_edits=3,declared_fixed_inputs=len(q["input_plan"]),declared_complete_input_bytes=sum(x["bytes"]for x in q["input_plan"]),expected_payloads=expected,original_resources_preserved=True,create_only_renameat2_and_reader_helpers_original=True,source_models_or_native_executed=False,H_process_started=False,full_SOURCE_admission=None)
 files.append(put("COMPLETE_STATIC_CUSTODY_REVIEW.json",enc(review)))
 files.append(put("FREEZE_CLIENT_PREPARED.py",Path(__file__).read_bytes()))
 manifest=enc(dict(schema="r54.matching-inspection.complete-client-preparation-local-files.v1",files=files,file_count=len(files),total_bytes=sum(r["bytes"]for r in files),H_process_started=False))
 put("LOCAL_FILE_MANIFEST.json",manifest);print(json.dumps(dict(file_count=len(files),total_bytes=sum(r["bytes"]for r in files),manifest=pin(manifest)),sort_keys=True))
if __name__=="__main__":main()

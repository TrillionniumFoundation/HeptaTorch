"""Reconstruct every immutable original Client input from published whole bytes; no H."""
import base64,hashlib,json,pathlib,types,zlib
P=pathlib.Path(__file__).resolve().parent;B=P/"client-inputs-parent";D=B/"reconstructed"
I=pathlib.Path("/workspace/scratch/d5c0a953b5f8/sgd-original3043-performance-audit-v1/integration")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(name,b):
 p=D/name;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.read_bytes()==b,str(p)
 else:p.write_bytes(b)
 assert p.read_bytes()==b;return p
def main():
 qraw=(B/"prepared/CLIENT_INPUT_REQUEST.v1.json").read_bytes();q=json.loads(qraw)
 raw=(B/"prepared/CLIENT_INPUT_FACTORY.pure.v1.py").read_bytes();F=types.ModuleType("_frozen_client_parent");exec(compile(raw,"original_factory","exec"),F.__dict__)
 S=types.ModuleType("_frozen_source_parent");exec(compile(F.SOURCE110_TEXT,"original_source","exec"),S.__dict__)
 registry={};data={};cache={}
 def add(row,path):
  path=pathlib.Path(path)
  if str(path)not in cache:cache[str(path)]=path.read_bytes()
  b=cache[str(path)];assert pin(b)=={k:row[k]for k in("bytes","sha256")},row["path"]
  if row["path"]in data:assert data[row["path"]]==b
  else:registry[row["path"]]=dict(input=row,local_path=str(path));data[row["path"]]=b
 for name,key in(("SOURCE_INDEX","source_index"),("ORIGIN_SOURCE_INDEX","origin_index"),("MEMBER_PATH_MAP","member_map")):
  v=json.loads((I/"expected"/(name+"_WHOLE_METADATA_INVERSE.json")).read_bytes());b=v["before"]["whole_utf8"].encode();assert pin(b)=={k:v["before"][k]for k in("bytes","sha256")}
  add(S.FROZEN[key],put("source-original/"+name+".json",b))
 old=json.loads(data[S.FROZEN["source_index"]["path"]])
 for group,folder,count in S.GROUPS:
  assert len(old[group])==count
  for name,row in old[group].items():add(row,P/"original110-package/candidate"/folder/name)
 packet=(I/"PACKET.json").read_bytes();assert pin(packet)==S.PACKET_PIN
 guard={};exec(compile((B/"prepared/originals/NO_EFFECTS.py").read_bytes(),"original_guard","exec"),guard);effects=guard["NoEffects"]()
 with effects:files,proof=S.derive(lambda row:data[row["path"]],json.loads(packet))
 assert effects.events==[]and effects.stdout.getvalue()==effects.stderr.getvalue()==""
 assert {n:pin(b)for n,b in files.items()}==S.EXPECTED_OUTPUTS
 by_digest={pin(body)["sha256"]:pathlib.Path(registry[p]["local_path"])for p,body in data.items()}
 for name,body in files.items():
  target=by_digest.get(pin(body)["sha256"])
  if target is None:target=put("source-derived/"+name,body)
  add(dict(path=S.FROZEN["output"]+"/"+name,**pin(body)),target)
 add(q["inputs"]["source110_packet"],I/"PACKET.json")
 add(q["inputs"]["source110_report"],B/"prepared/inputs/SOURCE110_MATERIALIZATION_REPORT.actual.json")
 add(q["inputs"]["source110_handoff"],B/"prepared/inputs/SOURCE110_MATERIALIZATION_HANDOFF.actual.json")
 original={"factory":"ORIGINAL_CLIENT_SPEC_FACTORY.py","factory_report":"ORIGINAL_SPEC_FACTORY_REPORT.json","patch_spec":"ORIGINAL_DIAGNOSTIC_SOURCE.py","result_relation":"ORIGINAL_RESULT_RELATION.py","spec":"CURRENT_CLIENT_SPEC.json","support":"CURRENT_MODEL_SUPPORT_INDEX.json"}
 for key,name in original.items():add(q["inputs"][key],B/"prepared/originals"/name)
 transport=B/"prepared/originals/transport";captures=[]
 def reconstruct(prefix,key,encoded=False):
  before_raw=(transport/(prefix+".before.raw.json")).read_bytes();after_raw=(transport/(prefix+".after.raw.json")).read_bytes();before=json.loads(before_raw);after=json.loads(after_raw);assert before==after
  paths=[p for p in transport.glob(prefix+".*.raw.json")if p.name not in(prefix+".before.raw.json",prefix+".after.raw.json")]
  chunks=[]
  for p in paths:
   r=json.loads(p.read_bytes());chunk=base64.b64decode(r["data_base64"],validate=True)
   assert r["path"]==before["path"]and r["version"]==before["version"]and r["size"]==before["size"]
   assert r["chunk_sha256"]==pin(chunk)["sha256"]and r["next_offset"]==r["offset"]+len(chunk)
   chunks.append((r,p,chunk))
  chunks.sort(key=lambda x:x[0]["offset"]);offset=0;parts=[]
  for n,(r,p,b)in enumerate(chunks):
   assert r["offset"]==offset and r["eof"]is(n==len(chunks)-1);offset+=len(b);parts.append(b)
  full=b"".join(parts);assert len(full)==before["size"]and pin(full)["sha256"]==before["sha256"]
  result=full
  if encoded:
   assert full.endswith(b"\n")and b"\n"not in full[:-1]
   z=base64.b64decode(full[:-1],validate=True);d=zlib.decompressobj();result=d.decompress(z,q["inputs"][key]["bytes"]+1)
   assert d.eof and not d.unused_data and not d.unconsumed_tail
  add(q["inputs"][key],put("original-inputs/"+key+(".json"if encoded else".zlib"),result))
  captures.append(dict(key=key,before=pin(before_raw),after=pin(after_raw),original_file=dict(path=before["path"],bytes=before["size"],sha256=before["sha256"],version=before["version"]),chunks=[dict(original_raw=pin(p.read_bytes()),offset=r["offset"],next_offset=r["next_offset"],eof=r["eof"],body=pin(b))for r,p,b in chunks],decoded=pin(result),transformation="original base64 and complete zlib decode"if encoded else"none"))
 for prefix,key,encoded in(("SELECTED.base64","selected",True),("FIELDS.base64","fields",True),("FIXTURE.zlib","original_fixture",False),("TWO_CLIENT_INVERSE.zlib","two_client_inverse",False),("EXPECTED_MODEL.zlib","expected_model",False),("CURRENT28_SOURCE_RELATION","source_relation",False)):reconstruct(prefix,key,encoded)
 assert {r["path"]:r for r in q["input_plan"]}=={p:r["input"]for p,r in registry.items()}
 effects=guard["NoEffects"]()
 with effects:out,verification=F.derive(lambda row:data[row["path"]],q)
 assert effects.events==[]and effects.stdout.getvalue()==effects.stderr.getvalue()==""
 actual=json.loads((B/"actual-readback/REPORT.json").read_bytes())
 assert all(actual[k]==v for k,v in verification.items())and actual["all_outputs_whole_readback"]is True
 assert actual["output_rows"]=={n:dict(path=q["output"]+"/"+n,**pin(b))for n,b in sorted(out.items())}
 assert len(out)==16 and verification["whole_reads"]==610
 for n,b in out.items():put("client-derived/"+n,b)
 report=dict(schema="r54.unified.original-client-input-reconstruction.v1",status="PASS_ALL248_ORIGINAL_INPUTS_AND_ALL16_OUTPUTS",complete_fixed_inputs=len(registry),fixed_input_bytes=sum(r["input"]["bytes"]for r in registry.values()),all_original_actual_proof_fields_equal=True,actual_report=pin((B/"actual-readback/REPORT.json").read_bytes()),pure_derive_reads=610,complete_outputs={n:pin(b)for n,b in out.items()},original_binary_captures=captures,source_pure_derive_reads=proof["whole_reads"],original_NoEffects_events=[],H_operations=0,qualification=None)
 put("INPUT_REGISTRY.json",enc(registry));put("RECONSTRUCTION_REPORT.json",enc(report));print(json.dumps(dict(input_count=len(registry),report=pin(enc(report)),output_count=len(out)),sort_keys=True))
if __name__=="__main__":main()


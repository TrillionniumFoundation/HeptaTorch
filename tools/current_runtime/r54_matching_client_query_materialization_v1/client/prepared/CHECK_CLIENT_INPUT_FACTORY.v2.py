"""Whole-byte local preparation check for the frozen Client input factory."""
import base64,copy,hashlib,io,json,os,tarfile,types,zlib
from pathlib import Path
ROOT=Path("/dev/shm/heptatorch-d5c0a953b5f8-work/source")
OLD=Path("/workspace/scratch/d5c0a953b5f8/sgd-original3043-performance-audit-v1/integration")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(name,b):
 p=ROOT/name;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():need(p.read_bytes()==b,"same immutable local artifact")
 else:
  with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole local artifact readback")
 return dict(path=str(p),**pin(b))
def module(name,b,path):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(b,str(path),"exec"),m.__dict__);return m
def main():
 code=(ROOT/"CLIENT_INPUT_FACTORY.pure.v1.py").read_bytes();F=module("_new_client_factory",code,"<frozen-client-input-factory>")
 qraw=(ROOT/"CLIENT_INPUT_REQUEST.v1.json").read_bytes();q=json.loads(qraw)
 need(pin(qraw)==F.FROZEN_REQUEST_PIN,"whole exact request")
 Source=module("_source110_original",F.SOURCE110_TEXT.encode(),"<frozen-source110>")
 inputs={}
 def add(row,b):
  need(pin(b)=={k:row[k]for k in("bytes","sha256")},"whole local original input "+row["path"])
  need(row["path"]not in inputs or inputs[row["path"]]==b,"one exact local input identity");inputs[row["path"]]=b
 for role,name in(("source_index","ORIGINAL_canonical_index.json"),("origin_index","ORIGINAL_origin_index.json"),("member_map","ORIGINAL_member_map.json")):
  add(Source.FROZEN[role],(OLD/name).read_bytes())
 index=json.loads(inputs[Source.FROZEN["source_index"]["path"]])
 archive=(OLD.parent.parent/"type54-static/SOURCE.tar.xz").read_bytes()
 need(pin(archive)==dict(bytes=2585348,sha256="4017b0ce64d6187a5ff9fc9dba042a908d838475c43d044232e66c63083fa8c9"),"whole original portable source110")
 source_members={}
 with tarfile.open(fileobj=io.BytesIO(archive),mode="r|xz")as stream:
  for item in stream:
   need(item.isfile()and not item.issym()and not item.islnk()and item.name not in source_members,"unique regular original archive member")
   source_members[item.name]=stream.extractfile(item).read()
 need(len(source_members)==110,"complete archive population")
 for g,d,count in F.GROUPS:
  for name,row in index[g].items():add(row,source_members[d+"/"+name])
 def read(row):
  need(row["path"]in inputs,"complete local input provided");b=inputs[row["path"]];need(pin(b)==F.ident(row),"complete requested local identity");return b
 packet=(OLD/"PACKET.json").read_bytes();prepared,proof=Source.derive(read,json.loads(packet))
 actual=(ROOT/"original-inputs/SOURCE110_MATERIALIZATION_REPORT.json").read_bytes();report=json.loads(actual)
 for name,body in prepared.items():add(report["output_rows"][name],body)
 add(q["inputs"]["source110_packet"],packet);add(q["inputs"]["source110_report"],actual);add(q["inputs"]["source110_handoff"],(ROOT/"original-inputs/SOURCE110_HANDOFF.json").read_bytes())
 for key,name in(("spec","ORIGINAL_CURRENT_CLIENT_SPEC.json"),("support","ORIGINAL_CURRENT_MODEL_SUPPORT_INDEX.json"),("factory_report","ORIGINAL_CLIENT_SPEC_FACTORY_REPORT.json"),("factory","ORIGINAL_C8FD_CLIENT_SPEC_FACTORY.py"),("patch_spec","ORIGINAL_PATCH_SPEC.json"),("result_relation","ORIGINAL_CLIENT_RESULT_RELATION.py")):
  add(q["inputs"][key],(OLD/name).read_bytes())
 add(q["inputs"]["source_relation"],(OLD/"source-inputs/CURRENT28_SOURCE_RELATION.original.json.zlib").read_bytes())
 transports={};transport_proof=[]
 for name in("SELECTED.base64","FIELDS.base64","FIXTURE.zlib","TWO_CLIENT_INVERSE.zlib","EXPECTED_MODEL.zlib"):
  before_raw=(ROOT/"original-inputs/transport"/(name+".before.raw.json")).read_bytes();after_raw=(ROOT/"original-inputs/transport"/(name+".after.raw.json")).read_bytes();before,after=json.loads(before_raw),json.loads(after_raw)
  need(before==after,"unchanged complete H original metadata");chunks=[];offset=0;rows=[]
  while offset<before["size"]:
   raw=(ROOT/"original-inputs/transport"/(name+"."+str(offset)+".raw.json")).read_bytes();r=json.loads(raw);b=base64.b64decode(r["data_base64"],validate=True)
   need(r["path"]==before["path"]and r["version"]==before["version"]and r["size"]==before["size"]and r["offset"]==offset,"same original H file and offset")
   need(r["chunk_sha256"]==pin(b)["sha256"]and r["next_offset"]==offset+len(b)and r["eof"]is(r["next_offset"]==before["size"]),"every complete bounded chunk and EOF")
   rows.append(dict(raw_mcp=pin(raw),offset=offset,chunk=pin(b)));offset=r["next_offset"];chunks.append(b)
  body=b"".join(chunks);need(pin(body)==dict(bytes=before["size"],sha256=before["sha256"]),"entire original compressed/encoded file")
  transports[name]=body;transport_proof.append(dict(name=name,before=pin(before_raw),after=pin(after_raw),whole=pin(body),chunks=rows))
 for key,name in(("expected_model","EXPECTED_MODEL.zlib"),("two_client_inverse","TWO_CLIENT_INVERSE.zlib"),("original_fixture","FIXTURE.zlib")):add(q["inputs"][key],transports[name])
 for key,name in(("selected","SELECTED.base64"),("fields","FIELDS.base64")):
  b=transports[name];need(b.endswith(b"\n")and b"\n"not in b[:-1],"original complete canonical base64")
  packed=base64.b64decode(b[:-1],validate=True);decoded=F.unpack(packed,q["inputs"][key]);add(q["inputs"][key],decoded)
 need(set(inputs)=={r["path"]for r in q["input_plan"]},"all248 full local byte inputs available")
 guard_raw=(OLD.parent/"ORIGINAL_NO_EFFECTS.py").read_bytes()
 need(pin(guard_raw)==dict(bytes=2346,sha256="54d6a17ddb6eb8eecb42214a22210879580892cd471206210059ac0ecd998ca9"),"whole original NoEffects")
 Guard=module("_original_noeffects",guard_raw,"<original-noeffects>")
 with Guard.NoEffects()as guard:files,result=F.derive(read,q)
 need(not guard.events and guard.stdout.getvalue()==guard.stderr.getvalue()=="","pure full derivation")
 need(result["whole_input_rows"]==q["input_plan"]and result["model_executed"]is False and result["SOURCE_executed"]is False and result["native_executed"]is False,"complete local check scope")
 output_rows={n:put("expected-client/"+n,b)for n,b in sorted(files.items())}
 expected={n:pin(b)for n,b in sorted(files.items())};put("EXPECTED_CLIENT_OUTPUTS.json",enc(expected))
 put("CLIENT_DERIVATION_PROOF.local.json",enc(result));put("ORIGINAL_INPUT_TRANSPORT_PROOF.json",enc(dict(schema="r54.matching-inspection.client-original-input-transport.v1",files=transport_proof,all18_chunks_full_SHA256=True,all_versions_stable=True,H_process_started=False)))
 negatives=[]
 for name,mutate in(("changed_memory",lambda x:x["resources"].update(memory_max_bytes=268435457)),("changed_output",lambda x:x.update(output=x["output"]+"-other")),("missing_input",lambda x:x["input_plan"].pop())):
  other=copy.deepcopy(q);mutate(other);calls=[]
  def negative_read(row):calls.append(row);return read(row)
  with Guard.NoEffects()as denied:
   try:F.derive(negative_read,other)
   except AssertionError:pass
   else:raise AssertionError("unfrozen request accepted")
  need(not calls and not denied.events,"request refused before reads/effects");negatives.append(dict(name=name,rejected=True,before_reads=True))
 for name,path in(("modified_candidate",report["output_rows"]["candidate/client14/heptatorch/_tensor.py"]["path"]),("modified_expected_record",q["inputs"]["expected_model"]["path"]),("modified_materialization_report",q["inputs"]["source110_report"]["path"])):
  def bad_read(row):
   b=read(row);return b[:-1]+bytes([b[-1]^1])if row["path"]==path else b
  with Guard.NoEffects()as denied:
   try:F.derive(bad_read,q)
   except AssertionError:pass
   else:raise AssertionError("changed whole input accepted")
  need(not denied.events,"changed whole input refused without effects");negatives.append(dict(name=name,rejected=True))
 final=dict(schema="r54.matching-inspection.complete-client-preparation-check.v1",status="PASS_LOCAL_FULL_BYTE_DERIVATION_AND_SIX_REFUSALS",factory=pin(code),request=pin(qraw),fixed_inputs=len(q["input_plan"]),fixed_input_bytes=sum(r["bytes"]for r in q["input_plan"]),ordered_reads=result["whole_reads"],outputs=len(files),output_bytes=sum(len(b)for b in files.values()),full_outputs=output_rows,complete_transport_files=len(transport_proof),complete_transport_chunks=sum(len(x["chunks"])for x in transport_proof),original_NoEffects=pin(guard_raw),side_effect_events=[],negatives=negatives,original_record_bytes_whole_checked=True,model_executed=False,SOURCE_executed=False,native_executed=False,H_process_started=False,full_SOURCE_admission=None)
 print(json.dumps(put("LOCAL_CLIENT_INPUT_CHECK.json",enc(final)),sort_keys=True))
if __name__=="__main__":main()

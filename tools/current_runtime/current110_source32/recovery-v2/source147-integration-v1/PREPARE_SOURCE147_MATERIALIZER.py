#!/usr/bin/env python3
"""Freeze one bounded, create-only SOURCE147 materialization and exact CLI."""
import ast,base64,copy,hashlib,io,json,tarfile,zlib
from pathlib import Path
ROOT=Path(__file__).parent;OUT=ROOT/"prepared";TRANS=ROOT/"transport"
H="/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1"
STAGE=H+"/r56-current110-source147-controls-v1"
INPUTROOT=H+"/r56-current110-source147-inputs-v1"
AUDIT=H+"/r56-current110-source147-materialization-v1"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(n):return(ROOT/n).read_bytes()
def obj(n):return json.loads(read(n))
def row(p,b):return dict(path=p,**pin(b))
def main():
 original=read("original-v2/installer/MATERIALIZE_QUERY147.original.py")
 names=["need","pin","enc","pairs","parse","st","read","put"];tree=ast.parse(original)
 helpers="\n\n".join(ast.get_source_segment(original.decode(),next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name==name))for name in names)
 controller=('"""Materialize complete SOURCE147 inputs and controls under original installation limits."""\nimport argparse,ast,base64,copy,hashlib,json,os,resource,signal,stat,time,types,zlib\nfrom pathlib import Path\n'+helpers+"\n").encode()+read("MATERIALIZE_SOURCE147_ADDITION.py")
 ast.parse(controller);compile(controller,"MATERIALIZE_SOURCE147.py","exec")
 (OUT/"MATERIALIZE_SOURCE147.py").write_bytes(controller)
 proof=dict(schema="heptatorch.source147.materializer-whole-original-helpers.v1",original=pin(original),current=pin(controller),helpers=names,all_full_helper_bodies_identical=True,SOURCE_executed=False)
 (OUT/"MATERIALIZER_HELPER_PROOF.json").write_bytes(enc(proof))
 closure=obj("prepared/INPUT_CLOSURE.json");manifest=obj("prepared/CONTROL_MANIFEST.json")
 original_q=obj("original-v2/installer/ORIGINAL_PACKET.json")["request"]
 previous_q=obj("original-v2/installer/REQUEST.ready.json")["request"]
 qb=obj("query147/materializer/EXPECTED_QUERY_ASSET_UNIT_BINDING.json")
 contract=obj("query147/materializer/PRODUCER_CONTRACT.json")
 files={};outputs={}
 for n in sorted(set(manifest["files"])|{"CONTROL_MANIFEST.json"}):
  b=read("prepared/"+n);key="stage/"+n;files[key]=b;outputs[key]=row(STAGE+"/"+n,b)
 for item in closure["new_local_payloads"]:
  relative=str(Path(item["output"]["path"]).relative_to(INPUTROOT));key="inputs/"+relative;b=read(item["local_name"])
  assert pin(b)=={k:item["output"][k]for k in("bytes","sha256")}and key not in files
  files[key]=b;outputs[key]=item["output"]
 files["inputs/CURRENT_LOCATION_ALIASES.json"]=read("prepared/CURRENT_LOCATION_ALIASES.json")
 outputs["inputs/CURRENT_LOCATION_ALIASES.json"]=closure["alias_document"]
 copies=[dict(source=c["source"],output=c["output"])for c in closure["new_exact_copies"]]
 for n in("SOURCE_CURRENT.py.whole_inverse.json","RUN_SOURCE_CURRENT.py.whole_inverse.json","CURRENT_SOURCE_SUPPORT.py.whole_inverse.json",
  "AI_SOURCE_IO.py.whole_inverse.json","STATIC_HELPER_WHOLE_INVERSE.json","IO_BINDINGS.json.whole_inverse.json","CURRENT_INPUTS.json.whole_inverse.json",
  "RUN_SOURCE_INPUTS.json.whole_inverse.json","CONTROL_MANIFEST.json.whole_inverse.json","STATIC_REQUEST_ENDPOINT_INVERSE.json",
  "LOCAL_CONTROL_CHECKS.json","MATERIALIZER_HELPER_PROOF.json","INPUT_CLOSURE.json"):
  files["proofs/"+n]=read("prepared/"+n)
 files["metadata/ORIGINAL_PACKET.json"]=read("original-v2/installer/ORIGINAL_PACKET.json")
 files["metadata/ORIGINAL_IO_BINDINGS.json"]=read("original-v2/stage/IO_BINDINGS.json")
 files["metadata/SOURCE_EXECUTION_ARGS.json"]=read("prepared/SOURCE_EXECUTION_ARGS.json")
 fixed={r["path"]:r for r in closure["fixed_existing_inputs"]}
 def add(r):
  assert r["path"]not in fixed or fixed[r["path"]]==r;fixed[r["path"]]=r
 add(closure["query_materialization_report"])
 for k in("source_failure_report","source_failure_handoff"):add(previous_q["actual_evidence"][k])
 directories=copy.deepcopy(closure["original26_closed_directories"])
 query_names=sorted(list(contract["all27_rows"])+["QUERY_ASSET_UNIT_BINDING.json","MATERIALIZATION_REPORT.json"])
 assert len(query_names)==29;directories[contract["query_output"]]=query_names
 source=obj("query147/metadata/SOURCE_INDEX.json")
 current_root=source["source82"]["tools/current_runtime/source/runtime.hepta"]["path"].split("/source82/")[0]
 directories[current_root]=sorted(str(Path(r["path"]).relative_to(current_root))for g in("source82","client14","canonical_client14")for r in source[g].values())
 assert len(directories[current_root])==110
 spec=dict(schema="heptatorch.current110.source147.complete-install-spec.v1",resource=dict(cpu_seconds=15,alarm_seconds=30,timeout_seconds=35,memory_max_bytes=268435456),
  stage=STAGE,input_root=INPUTROOT,audit=AUDIT,proposal=H+"/r56-current110-source147-proposal-v1",actual=H+"/r56-current110-source147-actual-v1",
  current_endpoint=contract["current_endpoint"],fixed_inputs=[fixed[p]for p in sorted(fixed)],
  original_fixed_input_count=1833,original_closed_directory_count=26,
  closed_directories={p:directories[p]for p in sorted(directories)},outputs={p:outputs[p]for p in sorted(outputs)},copies=copies,
  query_materialization_report=closure["query_materialization_report"],query_binding=contract["expected_binding"],
  prior_actual_source_failure={k:previous_q["actual_evidence"][k]for k in("source_failure_report","source_failure_handoff")},
  source_execution_args=obj("prepared/SOURCE_EXECUTION_ARGS.json"),full_SOURCE_admission=None,original32_admission=None)
 files["metadata/INSTALL_SPEC.json"]=enc(spec)
 stream=io.BytesIO()
 with tarfile.open(fileobj=stream,mode="w",format=tarfile.USTAR_FORMAT)as archive:
  for n,b in sorted(files.items()):
   item=tarfile.TarInfo(n);item.size=len(b);item.mode=0o600;item.uid=item.gid=item.mtime=0;item.uname=item.gname="";archive.addfile(item,io.BytesIO(b))
 decoded=stream.getvalue();compressed=zlib.compress(decoded,9);TRANS.mkdir(exist_ok=True)
 (TRANS/"COMPLETE_BUNDLE.tar.zlib").write_bytes(compressed)
 parts=[];envelopes=[]
 for i,at in enumerate(range(0,len(compressed),524288)):
  b=compressed[at:at+524288];n="BUNDLE.part%03d.bin"%i;target=H+"/r56-current110-source147."+n
  r=row(target,b);parts.append(r);(TRANS/n).write_bytes(b)
  e=dict(schema="heptatorch.exact-binary-part.v1",part=i,offset=at,source=r,encoding="base64",data_base64=base64.b64encode(b).decode())
  en=enc(e);name=n+".envelope.json";(TRANS/name).write_bytes(en);envelopes.append(dict(name=name,**pin(en),decoded=r,offset=at))
 controller_row=row(H+"/r56-current110-source147.MATERIALIZE.py",controller)
 q=dict(schema="heptatorch.current110.source147.materialization-request.v1",resource=spec["resource"],controller=controller_row,
  bundle_parts=parts,compressed_bundle=pin(compressed),decoded_bundle=pin(decoded),bundle_members={n:pin(b)for n,b in sorted(files.items())},
  spec=pin(files["metadata/INSTALL_SPEC.json"]),full_SOURCE_admission=None,original32_admission=None)
 qr=enc(q);(OUT/"MATERIALIZATION_REQUEST.json").write_bytes(qr);request_row=row(H+"/r56-current110-source147.REQUEST.json",qr)
 launch=dict(host="ai395",executable="/usr/bin/python3",args=["-I","-S","-B",controller_row["path"],"--request",request_row["path"],"--request-sha256",request_row["sha256"]],
  cwd=H,env=dict(PYTHONHASHSEED="0"),idempotency_key="heptatorch-r56-current110-source147-materialize-v1",timeout_seconds=35,memory_max_bytes=268435456,nice=19)
 (OUT/"MATERIALIZATION_LAUNCH.json").write_bytes(enc(launch))
 (TRANS/"TRANSPORT_MANIFEST.json").write_bytes(enc(dict(schema="heptatorch.current110.source147.complete-transport.v1",compressed=pin(compressed),decoded=pin(decoded),
  parts=envelopes,controller=controller_row,request=request_row,launch=pin(enc(launch)),source_launch=pin(files["metadata/SOURCE_EXECUTION_ARGS.json"]))))
 # Execute the actual frozen decoder and complete pure preflight over all real payloads.
 ns={"__name__":"_source147_actual_preflight","__file__":controller_row["path"]};exec(compile(controller,ns["__file__"],"exec"),ns)
 values=ns["decode_bundle"]([(TRANS/("BUNDLE.part%03d.bin"%i)).read_bytes()for i in range(len(parts))],q)
 actual_spec,review=ns["preflight"](values,q)
 assert actual_spec==spec and all(values[k]==b for k,b in files.items())
 (OUT/"COMPLETE_MATERIALIZER_PREFLIGHT.json").write_bytes(enc(dict(schema="heptatorch.source147.actual-local-payload-preflight.v1",
  status="PASS_ALL_COMPLETE_PAYLOADS_AND_ORIGINAL_GATES_BEFORE_H_IO",review=review,bundle_members=len(files),decoded_tar=pin(decoded),
  compressed=pin(compressed),fixed_existing_inputs=len(fixed),closed_directories=len(directories),all_original1833_and26_preserved=True,H_executed=False,model_executed=False,full_SOURCE_admission=None)))
 print(json.dumps(dict(controller=pin(controller),request=pin(qr),bundle=pin(compressed),parts=len(parts),members=len(files),outputs=len(outputs)+len(copies),fixed=len(fixed),closed=len(directories)),sort_keys=True))
if __name__=="__main__":main()

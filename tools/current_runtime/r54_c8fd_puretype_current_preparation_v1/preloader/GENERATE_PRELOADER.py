import ast,base64,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
H="/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1"
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def inverse(before,changes,schema):
 current=before;edits=[]
 for reason,old,new in changes:
  old=old.encode();new=new.encode();need(current.count(old)==1,"unique complete edit "+reason);offset=current.index(old)
  after=current[:offset]+new+current[offset+len(old):]
  edits.append(dict(reason=reason,before=old.decode(),after=new.decode(),offset=offset,whole_before=pin(current),whole_after=pin(after)));current=after
 last=current
 for e in edits[::-1]:
  need(pin(last)==e["whole_after"],"reverse whole after");offset=e["offset"];new=e["after"].encode();old=e["before"].encode()
  need(last[offset:offset+len(new)]==new,"reverse exact span");last=last[:offset]+old+last[offset+len(new):];need(pin(last)==e["whole_before"],"reverse whole before")
 need(last==before,"whole reverse original")
 return current,dict(schema=schema,before=dict(**pin(before),whole_utf8=before.decode()),after=dict(**pin(current),whole_utf8=current.decode()),edits=edits,whole_forward_equal=True,whole_reverse_equal=True,H_executed=False)
def main():
 payload=json.loads((HERE/"PAYLOAD_CHECK.json").read_bytes());encoded=(HERE/"PAYLOAD.base64").read_bytes()
 need(pin(encoded)==payload["base64"]and len(base64.b64decode(encoded,validate=True))==368988,"whole frozen payload")
 resource=dict(cpu_seconds=15,alarm_seconds=30,outer_timeout_seconds=35,memory_bytes=268435456,nice=19)
 groups={name:dict(**row,file_count=99 if name=="NATIVE_ASSETS"else 29)for name,row in payload["original_documents"].items()}
 fixed=dict(parent=H,root=H+"/r54-c8fd-puretype-install-controls-v1",output=H+"/r54-c8fd-puretype-preloader-actual-v1",contract_root=H+"/r54-c8fd-puretype-contract-v1",
  request_schema="r54.c8fd.puretype-exact-input-preloader-request.v1",manifest_schema="r54.c8fd.puretype-exact-installation-inputs.v1",
  maximum_request_bytes=1048576,xz_memory_limit_bytes=67108864,resource=resource,compressed=payload["compressed"],decoded=payload["decoded"],base64=payload["base64"],
  names=[r["name"]for r in payload["files"]],files={r["name"]:{k:r[k]for k in("bytes","sha256")}for r in payload["files"]},groups=groups,total_original_file_bytes=8383512)
 original=(HERE/"ORIGINAL_MATERIALIZER.py").read_bytes()
 need(pin(original)==dict(bytes=4492,sha256="2a1bdfd5b7c6968e0e12b54e7420c9ed51de98494d710220ea2b9330e60a0e7e"),"entire original materializer")
 raw=original.decode();old_tail=raw[raw.index("resource.setrlimit(resource.RLIMIT_CPU,"):]
 new_tail="FIXED=json.loads("+repr(json.dumps(fixed,sort_keys=True,separators=(",",":")))+")\n\n"+(HERE/"PRELOADER_BODY.py").read_text()
 code,proof=inverse(original,[
  ("Explicit nineteen-file compressed input-only scope",'"""Create only byte-exact frozen control inputs; AST/compile only, never exec their code."""','"""Preload nineteen exact original installation inputs; never run INSTALL, HIA, models, or native code."""'),
  ("Add bounded base64/XZ and syntax libraries",'from pathlib import Path\n','from pathlib import Path\nimport ast,base64,lzma\n'),
  ("Fixed bounded nineteen-file create-only preparation",old_tail,new_tail)
 ],"r54.c8fd.puretype-exact-preloader-whole-source-inverse.v1")
 before_defs={n.name:ast.get_source_segment(raw,n).encode()for n in ast.parse(original).body if isinstance(n,ast.FunctionDef)}
 after_defs={n.name:ast.get_source_segment(code.decode(),n).encode()for n in ast.parse(code).body if isinstance(n,ast.FunctionDef)}
 preserved=[]
 for name,b in before_defs.items():need(after_defs.get(name)==b,"original helper "+name);preserved.append(dict(name=name,**pin(b),whole_body_equal=True))
 need(len(preserved)==9,"all nine original helpers retained");proof["preserved_original_helpers"]=preserved
 q=dict(schema=fixed["request_schema"],ready=True,controller=pin(code),root=fixed["root"],output=fixed["output"],resource=resource,payload=dict(encoding="base64/xz",base64=encoded.decode("ascii"),compressed=fixed["compressed"],decoded=fixed["decoded"]))
 request=enc(q);need(len(request)<=1048576,"full request fits H stdin")
 launch=dict(host="ai395",executable="/usr/bin/python3",args=["-I","-S","-B","-c",code.decode()],cwd=H,env={},idempotency_key="r54-c8fd-puretype-exact19-input-preload-1",memory_max_bytes=268435456,nice=19,timeout_seconds=35,stdin=request.decode())
 for name,b in[("PRELOAD_EXACT19.py",code),("PRELOADER_WHOLE_INVERSE.json",enc(proof)),("PRELOAD_REQUEST.ready.json",request),("PRELOAD_LAUNCH.ready.json",enc(launch))]:(HERE/name).write_bytes(b)
 manifest=dict(schema="r54.c8fd.puretype-preloader-prepared-control-contract.v1",controller=pin(code),request=pin(request),launch=pin(enc(launch)),whole_inverse=pin(enc(proof)),source_original_git="59293b2d919008da6b1e9ae726b21639b3f4b199",original_controller=pin(original),original_helpers=preserved,exact_original_payload={k:payload[k]for k in("compressed","decoded","base64","file_count","total_original_file_bytes","files","original_documents")},fixed=fixed,launch_stdin_equals_complete_request=True,only_create_exact_input_root_and_separate_evidence=True,INSTALL_executed=False,H_process_executed=False,main_ref_changed=False)
 (HERE/"PREPARED_CONTRACT.json").write_bytes(enc(manifest));print(json.dumps({k:manifest[k]for k in("controller","request","launch","whole_inverse","launch_stdin_equals_complete_request")},sort_keys=True))
if __name__=="__main__":main()

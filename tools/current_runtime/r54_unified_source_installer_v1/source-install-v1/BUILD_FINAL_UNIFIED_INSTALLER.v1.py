from pathlib import Path
import ast,base64,hashlib,json,types,zlib,sys
P=Path(sys.argv[1])if len(sys.argv)>1 else Path("/tmp/heptatorch-d5c0a953b5f8-unified-source-bridge")
OUT=P/"source-install-v1"
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def save(name,b):
 b=b if type(b)is bytes else enc(b);p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():need(p.read_bytes()==b,"complete existing local output "+name)
 else:
  with p.open("xb")as f:f.write(b)
 need(p.read_bytes()==b,"complete local output");return b
old=(P/"source-parent-v5/MATERIALIZE_SOURCE27.v5.py").read_bytes();addition=(P/"UNIFIED_INSTALLER_ADDITION.v4.py").read_bytes()
packet=(OUT/"REQUEST.ready.json").read_bytes();q=json.loads(packet)["request"];need(q["ready"]is True and len(packet)<1048576,"whole ready actual-predecessor request")
value=old;edits=[]
def edit(a,b):
 global value
 need(value.count(a)==1,"one exact source edit");offset=value.index(a);before=value;value=value[:offset]+b+value[offset+len(a):]
 edits.append(dict(offset=offset,before=a.decode(),after=b.decode(),input=pin(before),output=pin(value)))
edit(b'if __name__=="__main__":install_main()',b'if False and __name__=="__main__":install_main()')
suffix=b"\n"+addition+b"\nINSTALL_SPEC_PIN="+repr(pin(enc(q))).encode()+b"\nINSTALL_PACKET_PIN="+repr(pin(packet)).encode()+b'\nif __name__=="__main__":install_main()\n'
before=value;value+=suffix;edits.append(dict(offset=len(before),before="",after=suffix.decode(),input=pin(before),output=pin(value)))
source=value;compile(source,"<unified_source27_install>","exec")
inverse=dict(schema="r54.unified.source27.complete-original-installer-prefix-extension.v1",before=dict(**pin(old),whole_utf8=old.decode()),after=dict(**pin(source),whole_utf8=source.decode()),edits=edits)
M=types.ModuleType("_original_installer_inverse");exec(compile(old,"<original_installer>","exec"),M.__dict__);M.install_inverse(inverse,old,source)
original_tree=ast.parse(old);current_tree=ast.parse(source);unchanged=[]
for n in original_tree.body:
 if isinstance(n,(ast.FunctionDef,ast.ClassDef)):
  other=[x for x in current_tree.body if type(x)is type(n)and x.name==n.name][0]
  a=ast.get_source_segment(old.decode(),n);b=ast.get_source_segment(source.decode(),other);need(a==b,"entire original definition retained "+n.name);unchanged.append(dict(name=n.name,**pin(a.encode())))
need(any(r["name"]=="install_main"for r in unchanged)and any(r["name"]=="Reader"for r in unchanged),"complete original execution and readback boundary retained")
packed=zlib.compress(source,9);encoded=base64.b64encode(packed).decode();expected=pin(source)
wrapper="import base64,hashlib,zlib\n_p=base64.b64decode("+repr(encoded)+",validate=True)\n_d=zlib.decompressobj()\n_s=_d.decompress(_p,"+str(len(source)+1)+")\nif not (_d.eof and not _d.unused_data and not _d.unconsumed_tail and len(_s)=="+str(len(source))+" and hashlib.sha256(_s).hexdigest()=="+repr(expected["sha256"])+"):raise ValueError('entire frozen original-resource SOURCE installer')\nexec(compile(_s,'<frozen-unified-source27-installer>','exec'),globals())\n"
need(len(wrapper.encode())<131072,"complete -c argument below Linux single-argument limit")
launch=dict(host="ai395",executable="/usr/bin/python3",args=["-I","-S","-B","-c",wrapper],cwd=q["parent"],env=dict(PATH="/usr/bin:/bin",LC_ALL="C.UTF-8"),
 stdin=packet.decode(),timeout_seconds=35,memory_max_bytes=268435456,nice=19,cpu_quota_percent=None,idempotency_key="r54-unified-matching-copy-phase64-source27-install-v1-exact1833-atomic")
projection=dict(schema="r54.unified.source27.exact-bounded-launch-projection.v1",controller=pin(source),request=pin(packet),wrapper=pin(wrapper.encode()),compressed_controller=pin(packed),
 args_prefix=["-I","-S","-B","-c"],whole_decompression_equal=zlib.decompress(packed)==source,stdin_whole_equal=True,stdin_schema_field="stdin",single_argument_limit=131072,stdin_limit=1048576,
 original_installation_resource=q["resource"],outer_tool_resource={k:launch[k]for k in("timeout_seconds","memory_max_bytes","nice","cpu_quota_percent")},full_SOURCE_admission=None,H_executed=False)
save("MATERIALIZE_UNIFIED_SOURCE27.v1.py",source);save("WHOLE_INSTALLER_INVERSE.json",inverse);save("LAUNCH.json",launch);save("LAUNCH_PROJECTION.json",projection)
save("ORIGINAL_COMPLETE_DEFINITIONS_UNCHANGED.json",dict(definitions=unchanged,count=len(unchanged),overridden_public_pure_entrypoints=["install_expand","derive_install"],
 original_install_main_and_failure_path_unchanged=True,original_Reader_full_before_after_unchanged=True,original_atomic_create_only_filesystem_helpers_unchanged=True))
new=types.ModuleType("_exact_current_installer");exec(compile(source,"<exact_current_installer>","exec"),new.__dict__)
local=json.loads((OUT/"LOCAL_CACHE_BINDINGS.ready.json").read_bytes());local_raw={path:Path(v["local_path"]).read_bytes()for path,v in local.items()}
def take(r):
 need(r["path"]in local_raw and pin(local_raw[r["path"]])=={k:r[k]for k in("bytes","sha256")},"real fixed whole local metadata");return local_raw[r["path"]]
qq,files,bundle=new.install_expand(json.loads(packet),take)
need(qq==q and all(pin(b)==q["output_pins"][n]for n,b in files.items()),"actual full five-part bounded decode,27 outputs")
checks=dict(stage=new.unified_validate_stage(q,files,bundle,local_raw),aliases=new.unified_validate_aliases(q,files,local_raw),actual=new.unified_validate_actual(q,files,local_raw),preloads=new.unified_validate_preloads(q,local_raw))
refusals=[]
def rejected(name,fn):
 try:fn()
 except (ValueError,KeyError,TypeError)as e:refusals.append(dict(name=name,error_type=type(e).__name__,error=str(e)));return
 raise ValueError("unexpected accepted negative "+name)
for index,part in enumerate(q["bundle_parts"]):
 def wrong(r,p=part):
  b=take(r)
  return(b"A"if b[:1]!=b"A"else b"B")+b[1:]if r==p else b
 rejected("part%02d_changed_complete_byte"%index,lambda wrong=wrong:new.install_expand(json.loads(packet),wrong))
import copy
for name,mutate in [
 ("SOURCE_population",lambda x:x["output_pins"].pop("SOURCE_CURRENT.py")),
 ("SOURCE_budget",lambda x:x["SOURCE_resource"].__setitem__("timeout_seconds",181)),
 ("materialization_budget",lambda x:x["resource"].__setitem__("cpu_seconds",16)),
 ("unbound",lambda x:x.__setitem__("ready",False)),
 ("dropped_original_input",lambda x:x["fixed_inputs"].pop()),
 ("changed_current_endpoint",lambda x:x["current_endpoint"]["source_index"].__setitem__("bytes",1))]:
 x=copy.deepcopy(q);mutate(x);rejected(name,lambda x=x:new.install_expand(dict(request=x),take))
old_pin=new.INSTALL_SPEC_PIN
x=copy.deepcopy(q);x["ready"]=False;new.INSTALL_SPEC_PIN=pin(enc(x));rejected("unbound_even_with_full_request_pin",lambda:new.install_expand(dict(request=x),take));new.INSTALL_SPEC_PIN=old_pin
review=dict(schema="r54.unified.source27.exact-executable-local-check.v1",status="PASS_EXACT_EXECUTABLE_BUNDLE_AND_ALL_METADATA_CHECKS",
 source=pin(source),request=pin(packet),complete_original_definitions=len(unchanged),whole_installer_inverse_steps=2,complete_controls=checks,
 refusals=refusals,full_physical_input_read_loop_locally_executed=False,missing_local_original_inputs=json.loads((OUT/"LOCAL_FULL_INPUT_AVAILABILITY.json").read_bytes())["missing_rows"],
 H_executed=False,model_executed=False,full_SOURCE_admission=None)
save("LOCAL_EXECUTABLE_CHECK.json",review)
print(json.dumps(dict(status=review["status"],controller=pin(source),request=pin(packet),launch=pin(enc(launch)),wrapper_bytes=len(wrapper.encode()),original_definitions=len(unchanged),refusals=len(refusals),fixed_inputs=q["fixed_input_count"],fixed_bytes=q["fixed_input_bytes"]),sort_keys=True))

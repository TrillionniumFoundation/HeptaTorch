#!/usr/bin/env python3
"""Prepare a new offline emitter CLI fixture from exact original result files."""
import ast,hashlib,json,pathlib
D=pathlib.Path("/workspace/library-files/heptatorch-execution-cp175/root-log-emitter-main-v2")
R=pathlib.Path("/workspace/library-files/heptatorch-execution-cp175/root-ci53202693692-original-v1/decoded-log-v2/originals")
PREFIX="tools/current_runtime/composed_public_optimizers_alpha_ci_v1"
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+bytes([0])+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"whole create")
 need(p.read_bytes()==b,"whole readback")
source=(D/"frozen/EMIT_RESULT_LOG.py").read_bytes()
need(pin(source)==dict(bytes=13214,sha256="7cfe51adb880a14f04dcdcd736eccf49130cfc0e5a330a814498362ce44b8c24",git_blob_sha="ca2742dc3f3f0ae9834759a67ecc227226ddc406"),"exact prepared emitter")
raw=(D/"frozen/CHECKOUT_INPUTS.original.json").read_bytes();need(len(raw)==47055 and pin(raw)["sha256"]=="25b0fba1085d992637c458dfd5aae174282b27faddde38b3a7ca9a59b6d29fd4","exact original164 manifest")
text=raw.decode();before=json.loads(raw);own=[x for x in before["files"]if x["path"]==PREFIX+"/EMIT_RESULT_LOG.py"];need(len(own)==1,"one original emitter role")
pos=text.index('"path": "'+PREFIX+'/EMIT_RESULT_LOG.py"');start=text.rfind("{",0,pos);end=text.index("}",pos)+1;old=text[start:end];need(json.loads(old)==own[0],"whole exact role")
new=old
for key in("bytes","sha256","git_blob_sha"):
 oldvalue=json.dumps(own[0][key]);newvalue=json.dumps(pin(source)[key]);needle='"'+key+'": '+oldvalue
 need(new.count(needle)==1,"one exact role field");new=new.replace(needle,'"'+key+'": '+newvalue)
changed=text[:start]+new+text[end:];after=json.loads(changed)
need(len(before["files"])==len(after["files"])==164,"all manifest roles")
for a,b in zip(before["files"],after["files"]):
 need(a["path"]==b["path"],"unchanged order")
 if a["path"]!=PREFIX+"/EMIT_RESULT_LOG.py":need(a==b,"all other163 roles unchanged")
need(changed[:start]+old+changed[start+len(new):]==text,"whole manifest inverse")
repo=D/"detached-repo";root=D/"original-result-fixture-v1";need(not repo.exists()and not root.exists(),"fresh detached fixture")
put(repo/PREFIX/"EMIT_RESULT_LOG.py",source);put(repo/PREFIX/"CHECKOUT_INPUTS.json",changed.encode())
tree=ast.parse(source);allowed=None
for n in tree.body:
 if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=="ALLOWLIST"for t in n.targets):allowed=ast.literal_eval(n.value)
need(type(allowed)is tuple and len(allowed)==len(set(allowed))==66,"fixed66 literal roles")
files=[]
for name in allowed:
 raw=(R/name).read_bytes();put(root/name,raw);files.append(dict(path=name,content=pin(raw)))
need(not(root/"log-transport/CENSUS.json").exists(),"new census must not overwrite original")
relation=dict(schema="heptatorch_offline_log_main_one_role_manifest_relation_v1",before=pin(text.encode()),after=pin(changed.encode()),before_utf8=text,after_utf8=changed,old_role=own[0],new_role=json.loads(new),other163_roles_unchanged=True,complete_inverse=True)
put(D/"MANIFEST_ONE_ROLE_RELATION.json",enc(relation))
request=dict(schema="heptatorch_offline_log_main_new_fixture_v1",repo=str(repo),root=str(root),manifest=pin(changed.encode()),emitter=pin(source),files=files,originals=66,decoded_original_bytes=sum(x["content"]["bytes"]for x in files),original_execution_head="9dde01267b9c5d6d016340736dabc80d80d4f67a",original_run_id="53202693692",transport_execution="NEW_LOCAL_EMITTER_MAIN_ON_COPIED_ORIGINAL66_FILES",original_CI_reexecuted=False,native_executed=False,old_checkout_and_TRIGGER_unchanged=True,other163_checkout_files_materialized=False)
put(D/"PREPARED_FIXTURE.json",enc(request));print(json.dumps(dict(status="PASS_NEW_OFFLINE_FULL_EMITTER_MAIN_FIXTURE",manifest=request["manifest"],originals=66,decoded_original_bytes=request["decoded_original_bytes"],old_TRIGGER_changed=False),sort_keys=True))

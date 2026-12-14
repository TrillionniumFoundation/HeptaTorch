#!/usr/bin/env python3
"""Root whole-byte review of corrected1524 admission; no compiler or native run."""
import ast, base64, collections, hashlib, json, pathlib, stat
B=pathlib.Path("/dev/shm/heptatorch-runtime-validation-96be4b2d")
V1=B/"unified1524_source_final_v1"
V2=B/"unified1524_source_v2_review_v1"
HERE=pathlib.Path("/workspace/scratch/96be4b2d4f31/root_resume_v196")
def need(x,m):
    if not x: raise AssertionError(m)
def pin(b):
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def check(b,p):
    q=pin(b)
    need(all(q[k]==p[k] for k in ("bytes","sha256","git_blob_sha1")), "complete bytes/SHA/Git")
def read(p,pinned=None):
    p=pathlib.Path(p)
    for parent in (p,*p.parents): need(not parent.is_symlink(),"no source symlink")
    s=p.lstat(); need(stat.S_ISREG(s.st_mode) and s.st_nlink==1,"regular single link")
    b=p.read_bytes(); z=p.lstat()
    identity=lambda a:(a.st_dev,a.st_ino,a.st_mode,a.st_size,a.st_mtime_ns,a.st_ctime_ns,a.st_nlink)
    need(identity(s)==identity(z),"unchanged identity while reading")
    if pinned: check(b,pinned)
    return b
def canon(x): return json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(",",":"))
v1b=read(V1/"complete-review.json",dict(bytes=2430019,sha256="01a4d36291a4925827eb0774ef6bce9066bdb9a5183636bcc468b3562f56f031",git_blob_sha1="22d8c4f36d32a5bdc3e282e993bc8d45ba3a3642"))
v2b=read(V2/"complete-final-review.json",dict(bytes=4152542,sha256="46b7978d99ce51f599f031ec4a19637debca2e8aae64eb7c647d4ae7fda47837",git_blob_sha1="92d42cd77edd7772070cfbee78f4578484feca60"))
o=json.loads(v1b); n=json.loads(v2b)
mat=json.loads(read(V2/"materialization.json",n["materialization"]))
extra=json.loads(read(HERE/"unified1524-v2-review-inputs.json")); manifest=extra["manifest"]
need(o["copy_sources"]==n["copy_sources"] and len(n["copy_sources"])==14,"all14 immutable copy declarations unchanged")
def bodies(r,folder):
    for key in ("source_payload","source_config","source_intent"): check(r[key]["text"].encode(),r[key])
    p=json.loads(r["source_payload"]["text"]); src=dict(p["inline_files"])
    need(len(src)==82 and len(p["auxiliary_files"])==9,"82 inline plus9 auxiliary")
    for name,row in r["copy_sources"].items():
        need(name not in src,"disjoint copied files")
        b=read(V1/"copies"/row["git_blob_sha1"],row); src[name]=dict(row,text=b.decode())
    need(len(src)==96,"all96 files")
    for name,row in src.items():
        check(row["text"].encode(),row)
        need(row["mode"]==420 and not pathlib.PurePosixPath(name).is_absolute() and ".." not in pathlib.PurePosixPath(name).parts,"exact source relative mode")
        b=read(folder/name,row); need(b==row["text"].encode() and stat.S_IMODE((folder/name).stat().st_mode)==420,"whole local source equality")
    need({p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file()}==set(src),"complete physical96 census")
    for row in p["auxiliary_files"].values(): check(row["text"].encode(),row); need(row["mode"]==420,"aux mode")
    return src,p["auxiliary_files"]
s1,a1=bodies(o,V2/"local-v1");s2,a2=bodies(n,V2/"local-v2")
changed_source={k for k in s1 if s1[k]["text"]!=s2[k]["text"]}
changed_aux={k for k in a1 if a1[k]["text"]!=a2[k]["text"]}
need(changed_source=={"project.py","project-complete-derivation.json","README.md","source-contract.json"},"only4 source files")
need(changed_aux=={"source-build-contract.json","source-controller.py","source-controller-derivation.json"},"only3 auxiliary files")
need(len(s1)-len(changed_source)==92 and len(a1)-len(changed_aux)==6,"98 unchanged whole bodies")
for e in n["semantic_source_change"]["complete_changed_files"]:
    left=s1 if e["location"]=="Q" else a1
    right=s2 if e["location"]=="Q" else a2
    need(e["before"]["text"]==left[e["name"]]["text"] and e["after"]["text"]==right[e["name"]]["text"],"declared complete before/after")
    check(e["before"]["text"].encode(),e["before"]);check(e["after"]["text"].encode(),e["after"])
need(len(n["semantic_source_change"]["complete_changed_files"])==7,"all7 complete bodies")
def inverse(before,after,edits):
    work=before
    for e in edits:
        need(work.count(e["before"])==1,"unique full forward edit")
        work=work.replace(e["before"],e["after"],1)
    need(work==after,"whole forward equality")
    for e in reversed(edits):
        need(work.count(e["after"])==1,"unique full inverse edit")
        work=work.replace(e["after"],e["before"],1)
    need(work==before,"whole inverse equality")
inverse(s1["project.py"]["text"],s2["project.py"]["text"],n["semantic_source_change"]["project_edits"])
inverse(a1["source-controller.py"]["text"],a2["source-controller.py"]["text"],n["semantic_source_change"]["controller_binding_edits"])
need(len(n["semantic_source_change"]["project_edits"])==2 and len(n["semantic_source_change"]["controller_binding_edits"])==5,"one guard plus namespace and five bindings")
guard=n["semantic_source_change"]["project_edits"][0]
need(guard["before"]==' need([name for name in old if old[name]!=new[name]]==CONFIG["changed"],"only11 complete common bodies changed")',"original failed exact guard")
need(guard["after"]==' need(type(CONFIG["changed"])is list and len(CONFIG["changed"])==len(set(CONFIG["changed"]))==11 and set(CONFIG["changed"])<=set(old),"all11 declared changed common names unique and present")\n need([name for name in old if old[name]!=new[name]]==[name for name in old if name in CONFIG["changed"]],"only11 complete common bodies changed")',"strict exact corrected guard")
def project_config(t):
    tree=ast.parse(t)
    hits=[node.value.args[0].value for node in tree.body if isinstance(node,ast.Assign) and any(isinstance(k,ast.Name) and k.id=="CONFIG" for k in node.targets)]
    need(len(hits)==1,"single exact CONFIG")
    return json.loads(hits[0])
c1=project_config(s1["project.py"]["text"]);c2=project_config(s2["project.py"]["text"])
newc=dict(c2)
for key in ("planned_namespace","planned_output"):newc[key]=c1[key]
need(newc==c1,"entire project configuration except isolated Q/O unchanged")
deriv_counts=[]
for text,left,right in (
    (a2["source-controller-derivation.json"]["text"],a2["source-controller-origin.py"]["text"],a2["source-controller.py"]["text"]),
    (s2["project-complete-derivation.json"]["text"],s2["origins/fill1493-project.py"]["text"],s2["project.py"]["text"]),
    (s2["source-controls-complete-derivation.json"]["text"],s2["origins/fill1493-source-controls.py"]["text"],s2["source_controls_complete.py"]["text"])):
    d=json.loads(text);need(d["before_text"]==left and d["after_text"]==right,"whole ancestral derivation endpoints")
    inverse(left,right,d["edits"]);deriv_counts.append(len(d["edits"]))
need(deriv_counts==[7,10,2],"all19 full ancestral edits")
need(s1["source_controls_complete.py"]==s2["source_controls_complete.py"] and s1["mutation-catalog.json"]==s2["mutation-catalog.json"],"all controls unchanged")
atoms=[x for x in s2 if x.startswith(("before/","after/","added/"))]
need(len(atoms)==53 and all(s1[k]==s2[k] for k in atoms),"all53 full HIA atoms unchanged")
parent=s2["origin/common0433.hepta"]["text"].encode()
def compose(changed,added):
    b=parent
    for name in changed:
        before=s2["before/"+name+".hepta"]["text"].encode();after=s2["after/"+name+".hepta"]["text"].encode()
        need(b.count(before)==1,"one complete parent body")
        b=b.replace(before,after,1)
    return b+b"".join(s2["added/"+name+".hepta"]["text"].encode() for name in added)
candidate=compose(c2["changed"],c2["added"]);check(candidate,n["candidate"])
check(compose(c2["leaf_changed"],c2["leaf_added"]),c2["leaf"]);check(compose(c2["where_changed"],c2["where_added"]),c2["where"])
need(n["candidate"]==o["candidate"] and len(candidate)==4991576,"same entire HIA candidate")
families=collections.Counter()
mut=json.loads(s2["mutation-catalog.json"]["text"])["mutations"]
for m in mut:
    original=s2[m["path"]]["text"];changed=original.replace(m["before"],m["after"],1)
    need(len(original.encode())==m["before_bytes"] and hashlib.sha256(original.encode()).hexdigest()==m["before_sha256"] and original.count(m["before"])==1 and candidate.count(original.encode())==1,"whole original mutation body")
    need(len(changed.encode())==m["after_bytes"] and hashlib.sha256(changed.encode()).hexdigest()==m["after_sha256"] and changed.count(m["after"])==1 and changed.replace(m["after"],m["before"],1)==original,"entire mutation inverse")
    families[m["family"]]+=1
need(dict(families)=={"retained_fill32":32,"new_strict_leaf17":17,"new_where21":21} and len(mut)==len({x["name"] for x in mut})==70,"all70 exact mutations")
contract=json.loads(s2["source-contract.json"]["text"]); build=json.loads(a2["source-build-contract.json"]["text"])
need(set(contract["local_inputs"])==set(contract["local_modes"])==set(s2)-{"source-contract.json"},"all95 exact local inputs")
for k,row in s2.items():
    if k!="source-contract.json":need(contract["local_inputs"][k]==row["sha256"] and contract["local_modes"][k]==420,"complete local row")
oldcontract=json.loads(s1["source-contract.json"]["text"]);reverted=json.loads(canon(contract))
for key in ("planned_namespace","planned_output"):reverted[key]=oldcontract[key]
for key in ("project.py","project-complete-derivation.json","README.md"):reverted["local_inputs"][key]=oldcontract["local_inputs"][key]
need(reverted==oldcontract,"only5 contract changes")
oldbuild=json.loads(a1["source-build-contract.json"]["text"]);reverted=dict(build)
for key in ("source_contract_sha256","planned_source_namespace","planned_source_output"):reverted[key]=oldbuild[key]
need(reverted==oldbuild,"only3 build contract changes")
need((contract["total_source_variants"],contract["total_source_identity_refusals"],contract["complete_typed_diagnostic_roundtrips"],contract["units_planned"],build["own_fresh_object_count"],build["own_tool_processes"])==(97,194,71,29,29,30),"all unchanged gate denominators")
cfg=json.loads(n["source_config"]["text"]);intent=json.loads(n["source_intent"]["text"]);req=intent["request"];oldreq=json.loads(o["source_intent"]["text"])["request"]
need(req["args"][4]==a2["source-controller.py"]["text"] and req["args"][5]==n["source_config"]["sha256"] and req["stdin"]==n["source_config"]["text"],"entire exact request")
need(hashlib.sha256(canon(req).encode()).hexdigest()==intent["request_canonical_sha256"]=="8e3b61e229a5244ba24cbbc59d9386eaa6b4d8c4141d64052c0551bbc088566c","exact canonical request")
for inverse_record,original in ((n["failed_request_inverse"],oldreq),(n["request_inverse"],json.loads(s2["evidence/parent0433/original-authority.json"]["text"])["request"])):
    need(inverse_record["original_request"]==original and inverse_record["request"]==req,"exact original inverse request endpoints")
    restored=json.loads(canon(original))
    need([tuple(e["path"]) for e in inverse_record["edits"]]==[("args",4),("args",5),("stdin",),("idempotency_key",)],"only4 exact request fields")
    for e in inverse_record["edits"]:
        target=restored
        for k in e["path"][:-1]:target=target[k]
        key=e["path"][-1];need(target[key]==e["before"],"whole prior request field");target[key]=e["after"]
    need(restored==req,"whole request inverse")
need(req["timeout_seconds"]==600 and req["cpu_quota_percent"]==100 and req["memory_max_bytes"]==4294967296 and req["env"]=={} and intent["session_timeout_seconds"]==120,"original bounded resources")
need(cfg["source_contract_sha256"]==s2["source-contract.json"]["sha256"] and cfg["source_build_contract_sha256"]==a2["source-build-contract.json"]["sha256"] and cfg["materialization"]["sha256"]==n["source_payload"]["sha256"],"all exact config bindings")
need(cfg["package_directory"].endswith("tensor_unified_leaf_where1524_source_v2") and cfg["output"].endswith("/source-v2"),"independent source namespace/output")
joined=bytearray();upload=None
for r in mat["payload"]["chunks"]:
    b=base64.b64decode(r["data_base64"],validate=True)
    need(r["host"]=="ai395" and r["path"]==n["source_payload"]["path"] and r["size"]==n["source_payload"]["bytes"] and r["sha256"]==n["source_payload"]["sha256"] and r["action"]=="chunk" and r["expected_version"]=="absent" and r["offset"]==len(joined) and len(b)<=262144,"exact bounded chunk")
    if upload is None:upload=r["upload_id"]
    need(upload==r["upload_id"],"one upload identity");joined.extend(b)
need(len(mat["payload"]["chunks"])==6 and bytes(joined)==n["source_payload"]["text"].encode(),"all6 entire source payload chunks")
for part in ("payload","intent"):need(mat[part]["required_mode"]==384 and mat[part]["required_nlink"]==1,"0600 single link")
commit=mat["payload"]["commit_request"]
need(commit==dict(host="ai395",path=n["source_payload"]["path"],size=len(joined),sha256=n["source_payload"]["sha256"],upload_id=upload,expected_version="absent",action="commit"),"exact one payload commit")
ir=mat["intent"]["request"];need(set(ir)=={"host","path","expected_version","data_base64"} and ir["host"]=="ai395" and ir["expected_version"]=="absent" and ir["path"]==n["source_intent"]["path"] and base64.b64decode(ir["data_base64"],validate=True)==n["source_intent"]["text"].encode(),"entire exact create-only intent")
lv=n["local_validation"]
check(lv["checker"]["text"].encode(),lv["checker"]["pin"]);need(read(V2/"verify_real_project_v2.py")==lv["checker"]["text"].encode(),"complete actual local checker")
check(lv["complete_physical_report"]["text"].encode(),lv["complete_physical_report"]["pin"]);need(read(V2/"real-project-validation-report.json")==lv["complete_physical_report"]["text"].encode(),"complete actual local report")
lp=json.loads(lv["complete_physical_report"]["text"])
need(lp["original_v1_failure"]["message"]=="only11 complete common bodies changed" and lp["candidate"]==pin(candidate) and lp["all192_source_identities_unchanged"] is True and lp["expected_remote_counts"]==[97,194,71],"actual failure reproduction and v2 full success report")
need([r["name"] for r in lp["actual_entrypoints"]]==["_collect","verify_inputs","compose","verify_source","recover_parent"] and all(v==0 for v in lp["audit"].values()),"all five real local entrypoints/no prohibited execution")
need(lp["declared_edit_order"]==c2["changed"] and lp["actual_parent_order"]==lp["strict_parent_projection"] and set(lp["actual_parent_order"])==set(c2["changed"]) and len(set(c2["changed"]))==11,"strict changed names")
need(all(lp[k] is False for k in ("remote_SOURCE_executed","cold_executed","native_executed","Torch_executed","HIA_interpreted","qualification_transfer")),"actual local boundary")
pycount=0
for name,row in list(s2.items())+list(a2.items()):
    if name.endswith(".py"):ast.parse(row["text"],filename=name);compile(row["text"],name,"exec",dont_inherit=True,optimize=0);pycount+=1
need(pycount==13,"13 complete Python AST/compile units")
need(len(manifest["files"])==105 and len({r["path"] for r in manifest["files"]})==105,"all105 manifest rows")
for row in manifest["files"]:
    domain=s2 if row["kind"]=="source" else a2
    actual=domain[row["relative_path"]]
    need(all(row[k]==actual[k] for k in ("bytes","sha256","git_blob_sha1")) and row["mode"]=="100644" and row["source_mode"]==420,"whole105 metadata binding")
    if row["kind"]=="source":need(row["repo_path"]=="tools/current_runtime/tensor_unified_leaf_where1524_source_v2/"+row["relative_path"] and row["source_path"]==cfg["package_directory"]+"/"+row["relative_path"],"exact planned source paths")
need(sum(r["bytes"] for r in manifest["files"])==21503415 and len({r["git_blob_sha1"] for r in manifest["files"]})==103,"all105 bytes/103 objects")
records=extra["new7_original_Git_receipts"]["records"];need(len(records)==7,"all7 original SDK pairs")
for row in records:
    actual=(s2 if row["kind"]=="source" else a2)[row["relative_path"]]
    need(row["original_create_SDK"]["structuredContent"]["sha"]==actual["git_blob_sha1"] and row["original_fetch_SDK"]["structuredContent"]["content"]==actual["text"] and row["full_text_equality"] is True,"whole new actual Git create/readback")
previous=extra["previous_published_plan"]["entries"]
published={(r["git_blob_sha1"],r["bytes"],r["sha256"]) for r in previous}
unchanged=[r for r in manifest["files"] if r["relative_path"] not in (changed_source if r["kind"]=="source" else changed_aux)]
need(len(unchanged)==98 and all((r["git_blob_sha1"],r["bytes"],r["sha256"]) in published for r in unchanged),"98 exact unchanged published prior objects")
result=dict(schema="heptatorch.root.unified1524-corrected-source-full-review.v2",status="PASS_ROOT_FULL96_9_BYTES_7_CHANGES_INVERSES_REQUEST_AND_LOCAL_ACTUAL_PROOF",candidate=pin(candidate),source_files=96,auxiliary_files=9,total_bytes=21503415,whole_copy_sources=14,complete_changed_source_files=sorted(changed_source),complete_changed_auxiliary_files=sorted(changed_aux),unchanged_whole_files=98,whole_project_delta_edits=2,whole_controller_delta_edits=5,whole_ancestral_module_edits=deriv_counts,whole_HIA_atoms_unchanged=53,whole_mutation_inverses=70,mutation_families=dict(families),Python_AST_compile_units=pycount,request_canonical_sha256=intent["request_canonical_sha256"],materialization_payload_chunks=6,actual_local_original_failure_reproduced=True,actual_local_entrypoints=[r["name"] for r in lp["actual_entrypoints"]],actual_local_execution_provenance="Original SDK response fields explicitly recovered from conversation after V8 replacement; full original checker and physical report reread at exact identities. This root execution independently reviews bytes and proof, without claiming to be that earlier execution.",all105_publication_rows_verified=True,new7_actual_create_and_full_readback_verified=True,unchanged98_prior_publication_bindings_verified=True,own_remote_SOURCE_executed=False,own_cold_or_native_executed=False,planned_SOURCE_counts=[97,194,71],planned_cold_objects=29,planned_cold_processes=30,default800_unchanged=True,AD_view_cases_unimplemented=[36,37,38,39],full_upstream_contract_qualified=False)
out=(json.dumps(result,sort_keys=True,indent=2)+"\n").encode()
(HERE/"unified1524-v2-root-review-report.json").write_bytes(out)
print(json.dumps(dict(status=result["status"],report=pin(out),source_files=96,total_bytes=21503415,candidate=pin(candidate),planned_counts=[97,194,71],whole_module_edits=deriv_counts),sort_keys=True))

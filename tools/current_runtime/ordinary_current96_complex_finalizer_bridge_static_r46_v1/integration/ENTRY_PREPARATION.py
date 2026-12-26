"""Derive the current96 client-only entry; no assembly or subprocess is run here."""
import copy,difflib,hashlib,json,pathlib
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def delta(name,b,a):
    bl=b.decode().splitlines(keepends=True);al=a.decode().splitlines(keepends=True);edits=[]
    for tag,x,y,c,d in difflib.SequenceMatcher(a=bl,b=al,autojunk=False).get_opcodes():
        if tag!="equal":edits.append(dict(before_offset=len("".join(bl[:x]).encode()),after_offset=len("".join(al[:c]).encode()),whole_before="".join(bl[x:y]),whole_after="".join(al[c:d])))
    cur=b
    for e in reversed(edits):
        at=e["before_offset"];v=e["whole_before"].encode();need(cur[at:at+len(v)]==v,"entry forward span");cur=cur[:at]+e["whole_after"].encode()+cur[at+len(v):]
    need(cur==a,"entry whole forward")
    for e in reversed(edits):
        at=e["after_offset"];v=e["whole_after"].encode();need(cur[at:at+len(v)]==v,"entry inverse span");cur=cur[:at]+e["whole_before"].encode()+cur[at+len(v):]
    need(cur==b,"entry whole inverse")
    return dict(name=name,before=pin(b),after=pin(a),whole_before=b.decode(),whole_after=a.decode(),exact_edits=edits)
def derive(root):
    root=pathlib.Path(root);B=root/"integration/current96-before"
    before={p.name:p.read_bytes() for p in B.iterdir() if p.is_file()}
    oldlock=json.loads(before["LOCK.json"]);oldmf=json.loads(before["PACKAGE_MANIFEST.json"])
    need(pin(before["PACKAGE_MANIFEST.json"])==oldlock["manifest"] and set(before)==set(oldmf["files"])|{"LOCK.json","PACKAGE_MANIFEST.json"},"exact eight original entry files")
    for n,p in oldmf["files"].items():need(pin(before[n])==p,"original entry identity "+n)
    after=dict(before);code=before["assemble_current.py"]
    edits=json.loads((root/"integration/ENTRY_CODE_EDITS.json").read_bytes())
    for old,new in edits:
        need(code.count(old.encode())==1,"single existing entry span");code=code.replace(old.encode(),new.encode(),1)
    compile(code,"assemble_current.py","exec");after["assemble_current.py"]=code
    inputs=json.loads(before["INPUTS.json"])
    inputs["dependencies"]["bridge"]={"directory":"ordinary_current96_complex_finalizer_bridge_static_r46_v1","expected_status":"PASS_CURRENT96_FINALIZER_BRIDGE_PORTABLE_STATIC_AND_RECORDED_EVIDENCE","timeout_seconds":1200,"files":{n:pin((root/n).read_bytes()) for n in ("LOCK.json","MANIFEST.json","replay_local_static.py","APPLY_CLIENT_BRIDGE.py")}}
    after["INPUTS.json"]=enc(inputs)
    expected=json.loads(before["FINAL96.json"]);iv=json.loads((root/"static/COMPLETE14_FORWARD_INVERSE.json").read_bytes())
    need(expected["client14"]=={n:{k:p[k] for k in ("bytes","sha256")}for n,p in iv["before"].items()},"actual SOURCE client matches original entry")
    expected["client14"]={n:{k:p[k] for k in ("bytes","sha256")}for n,p in iv["after"].items()}
    after["FINAL96.json"]=enc(expected)
    declaration=json.loads(before["DECLARED_CLI.json"]);declaration["finalizer_client_bridge_applied"]=True
    declaration["entry_prepared_only"]=True;declaration["actual_entry_assembly_run"]=None
    after["DECLARED_CLI.json"]=enc(declaration)
    after["README.md"]=before["README.md"]+b"\n## Finalizer client bridge candidate\n\nThis entry adds the exact current96 finalizer client bridge after the original Mean marker. The original 82 HIA files, 14 limits, compiler/linker pins and expected native image are unchanged. The bridge dependency runs only its offline static replay. This derived entry has not been run as a whole; its actual SOURCE, cold and behavior bindings remain separate.\n"
    after["PACKAGE_MANIFEST.json"]=enc(dict(schema=oldmf.get("schema","heptatorch.current96-entry-files"),files={n:pin(b)for n,b in after.items() if n not in ("LOCK.json","PACKAGE_MANIFEST.json")}))
    lock=copy.deepcopy(oldlock);lock["manifest"]=pin(after["PACKAGE_MANIFEST.json"]);after["LOCK.json"]=enc(lock)
    need(json.loads(after["FINAL96.json"])["source82"]==json.loads(before["FINAL96.json"])["source82"],"all82 original identities")
    need(inputs["toolchain"]==json.loads(before["INPUTS.json"])["toolchain"] and inputs["expected_native"]==json.loads(before["INPUTS.json"])["expected_native"],"same native and tools")
    out=dict(status="PREPARED_CURRENT96_FINALIZER_BRIDGE_ENTRY_NOT_EXECUTED",original14_limits=expected["original14_limits"],source82_unchanged=True,original_resources_unchanged=True,source_execution=None,cold_execution=None,whole_entry_execution=None,files=[delta(n,before[n],after[n])for n in sorted(before)])
    return after,out

import ast,hashlib,json
from pathlib import Path

ROOT=Path('/tmp/HeptaTorch-I64-full35-next-v1')
REPO=ROOT/'repository'
REL='tools/current_runtime/training_fma3395_int64_full35_tags_v1'
P=REPO/REL
E=P/'evidence/H-consumer-preparation-request-v7'
E.mkdir(parents=True,exist_ok=True)
sha=lambda b:hashlib.sha256(b).hexdigest()
pin=lambda b:dict(bytes=len(b),sha256=sha(b))
enc=lambda o:(json.dumps(o,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def write(path,raw):
    if path.exists():assert path.read_bytes()==raw,str(path)
    else:path.write_bytes(raw)
    path.chmod(0o644)
readme='''# Actual state-header format delegation

The preceding original33 run completed 32 passes and one source failure. The original source_tag reader searches the public checker body for the exact producer magic; current state_header delegates every call to the complete ua2019_state_header before applying additional family rejection. This package proves that exact real delegation and calls the unchanged original tag reader on that actual callee. It does not change an HIA function, magic value, decoder, Owner equation, numerical assertion, or existing failed result.

The proof pins the complete actual 3395-function physical image, both producer bodies, and all 11 transitive checker bodies. The real 995-byte wrapper is interpreted over all 16 equality-complete u64 classes, including symbolic arbitrary nonzero old returns and arbitrary other families. Every old rejection is returned unchanged, and every current success requires old success. All callee instructions are checked read-only. Eight damaged-source controls are rejected.

Three entire observer edits restore all 17827 original bytes; two preparer edits restore all 58005 prior bytes. The unchanged original206 derivation verifier records this additional complete observer stage. All cold, physical-input, FE97, source33, F64 and original35 gates remain mandatory. Local source proof gives no numerical qualification. H preparation v7 has independent output paths and leaves every previous attempt unchanged.
'''
write(P/'README.md',readme.encode())
write(P/'derive.py',(ROOT/'build_owner_tag_adapter.py').read_bytes())
lock=dict(schema='heptatorch.actual-state-header-complete-source-lock.v1',files={})
for f in sorted(P.iterdir()):
    if f.is_file() and f.name!='source-lock.json':lock['files'][f.name]=dict(**pin(f.read_bytes()),mode=0o644)
write(P/'source-lock.json',enc(lock))
base_path=REPO/'tools/current_runtime/training_fma3395_int64_full35_tools_v1/evidence/H-consumer-preparation-request-v6/request.json'
req=json.loads(base_path.read_bytes());base=req['args'][4].encode();text=base.decode();payload=json.loads(req['stdin']);edits=[]
def change(label,a,b):
    global text
    assert a!=b and text.count(a)==1 and b not in text,label
    text=text.replace(a,b,1);edits.append(dict(label=label,before=a,after=b,count=1))
change('independent new preparation output','OUT=Path("/tmp/HeptaTorch-I64-full35-consumer-preparation-v6")','OUT=Path("/tmp/HeptaTorch-I64-full35-consumer-preparation-v7")')
change('independent complete206 prepared tree','PREPARED=Path("/tmp/HeptaTorch-I64-full35-consumer-prepared-v6")','PREPARED=Path("/tmp/HeptaTorch-I64-full35-consumer-prepared-v7")')
change('new explicit whole source request schema','payload["schema"]=="heptatorch.actual3395fma-I64.complete-original206-consumer-request.v6"','payload["schema"]=="heptatorch.actual3395fma-I64.complete-original206-consumer-request.v7"')
files={}
for f in sorted(P.iterdir()):
    if f.is_file():files[f.relative_to(REPO).as_posix()]=dict(**pin(f.read_bytes()),mode=0o644,content=f.read_text())
payload['TAG_sources']=files
payload['schema']='heptatorch.actual3395fma-I64.complete-original206-consumer-request.v7'
payload['profile_arguments']=[x.replace('/tmp/HeptaTorch-I64-full35-consumer-preparation-v6/','/tmp/HeptaTorch-I64-full35-consumer-preparation-v7/')for x in payload['profile_arguments']]
add='''        TAG_sources=payload["TAG_sources"]
        need(sorted(TAG_sources)==NAMES,"complete actual state-header source closure")
        tag_copies={}
        for relative,want in sorted(TAG_sources.items()):
            rel=Path(relative);need(not rel.is_absolute() and ".." not in rel.parts and want["mode"]==0o644,"declared relative tag helper and original mode")
            raw=want["content"].encode();need(pin(raw)=={k:want[k]for k in ("bytes","sha256")},"complete tag helper source")
            path=ROOT/rel;row=write(path,raw,existing=True);inputs[str(path)]=row;tag_copies[relative]=row
            if relative.endswith(".py"):compile(raw,str(path),"exec",dont_inherit=True,optimize=0)
        report["complete_actual_state_header_sources"]=tag_copies;save()
'''.replace('NAMES',repr(sorted(files)))
anchor='        report["complete_original_Generator_tool_sources"]=tool_copies;save()\n'
change('append fixed complete tag sources without changing any original source',anchor,anchor+add)
stage='''        tag_package=ROOT/"PACKAGE"
        stage("complete-original-owner-tag-source",[sys.executable,"-I","-S","-B",str(tag_package/"check_source.py"),
              "--expected-source-lock-sha256","LOCK","--output",str(OUT/"Owner-tag-source-proof")],60)
        for name in ("prepare_execution.py","check_source.py"):
            stage("help-original-owner-tag-"+name[:-3],[sys.executable,"-I","-S","-B",str(tag_package/name),"--help"],30)
'''.replace('PACKAGE',REL).replace('LOCK',sha((P/'source-lock.json').read_bytes()))
change('run full current source domain and original whole-file inverses before unchanged cold/preparation','        cold_entry=ROOT/CURRENT_PACKAGE/"profile.py"\n',stage+'        cold_entry=ROOT/CURRENT_PACKAGE/"profile.py"\n')
change('new preparer appends full original206 ledger; all previous stages remain','stage("prepare-original206",[sys.executable,"-I","-S","-B",str(tool_package/"prepare_execution.py"),','stage("prepare-original206",[sys.executable,"-I","-S","-B",str(tag_package/"prepare_execution.py"),')
anchor='        report.update(preparation=row,complete_original_Generator_tool_observer_inverse=p["complete_independent_generator_tool_source_inverse"]);save()\n'
change('retain complete additional observer inverse in existing outer receipt',anchor,
       '        need(p["complete_actual_state_header_observer_inverse"]["derived_sha256"]=="e28b23cb1c1cfb6644b19b63ba5fef192cac19af7fa22063e115f0258f594da2","complete current observer tag inverse in original206 ledger")\n'+anchor)
reverse=text
for e in reversed(edits):assert reverse.count(e['after'])==1;reverse=reverse.replace(e['after'],e['before'],1)
assert reverse.encode()==base
old={n.name:ast.get_source_segment(base.decode(),n)for n in ast.parse(base).body if isinstance(n,ast.FunctionDef)}
new={n.name:ast.get_source_segment(text,n)for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)}
assert old.keys()==new.keys() and [k for k in old if old[k]!=new[k]]==['main']
def substage(raw):
    n,=[n for n in ast.walk(ast.parse(raw))if isinstance(n,ast.FunctionDef)and n.name=='stage'];return ast.get_source_segment(raw,n)
assert substage(base.decode())==substage(text)
compile(text,'controller-v7.py','exec',dont_inherit=True,optimize=0)
req['args'][4]=text;req['stdin']=enc(payload).decode();req['idempotency_key']='heptatorch-I64-full35-complete-consumer-preparation-v7-20261216'
assert len(req['stdin'].encode())<1<<20,len(req['stdin'].encode())
assert (req['timeout_seconds'],req['memory_max_bytes'],req['cpu_quota_percent'],req['nice'])==(5700,3221225472,200,10)
proof=dict(schema='heptatorch.complete-original206-owner-tags-controller-inverse.v1',original=pin(base),derived=pin(text.encode()),edits=edits,whole_original_recovered=True,all_original_top_helpers_and_complete_stage_unchanged=True,all_original_resource_guards_unchanged=True,native_or_Torch_execution=False)
for name,raw in [('basis-controller-v6.py',base),('controller.py',text.encode()),('request.json',enc(req)),('source-payload.json',enc(payload)),('whole-controller-inverse.json',enc(proof)),('derive.py',Path(__file__).read_bytes())]:write(E/name,raw)
print(json.dumps(dict(files=len(files),stdin_bytes=len(req['stdin'].encode()),request=pin(enc(req)),controller=pin(text.encode()),source_lock=pin(enc(lock))),sort_keys=True))

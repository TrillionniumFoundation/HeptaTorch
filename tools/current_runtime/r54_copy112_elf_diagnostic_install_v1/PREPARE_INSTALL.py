from pathlib import Path
import ast, hashlib, json

B=Path(__file__).resolve().parent
D=Path('/tmp/heptatorch-copy112-elf-size-v1/prepared')
P=B/'prepared';P.mkdir(exist_ok=True)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def gp(b):return dict(pin(b),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(j):return (json.dumps(j,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n').encode()
def put(p,b):
 if p.exists():assert p.read_bytes()==b,p
 else:p.write_bytes(b)
delivery=json.loads((D/'CREATE_ONLY_DELIVERY.json').read_bytes())
root=delivery['control_root']
payload=[]
for r in delivery['files']:
 name=Path(r['path']).name;b=(D/name).read_bytes()
 assert gp(b)=={k:r[k]for k in ('bytes','sha256','git_blob_sha1')}
 payload.append(dict(name=name,path=r['path'],**pin(b),git_blob=r['git_blob_sha1'],whole_utf8=b.decode()))
assert len(payload)==2 and sum(r['bytes']for r in payload)==84886
execution=(D/'LAUNCH.json').read_bytes()
assert gp(execution)=={k:delivery['exact_execution_launch'][k]for k in ('bytes','sha256','git_blob_sha1')}
bundle=enc(dict(schema='r54.copy112.autograd.complete128.installation-bundle.v1',file_count=2,total_bytes=84886,files=payload,execution_launch_whole_utf8=execution.decode(),compiler_executed=False,linker_executed=False,native_executed=False,diagnostic_executed=False))
fixed=dict(root=root,bundle=pin(bundle),files={r['name']:{k:r[k]for k in ('bytes','sha256','git_blob')}for r in payload},execution_launch=pin(execution),execution_output=json.loads((D/'REQUEST.json').read_bytes())['output'])
old=(B/'original/INSTALL.py').read_bytes();value=old;edits=[]
def edit(a,b,label):
 global value
 a=a.encode();b=b.encode();assert a!=b and value.count(a)==1,(label,value.count(a));at=value.index(a);before=value;value=value[:at]+b+value[at+len(a):]
 edits.append(dict(label=label,offset=at,before_utf8=a.decode(),after_utf8=b.decode(),input=pin(before),output=pin(value)))
edit(old.splitlines(keepends=True)[0].decode(),'"""Create two exact readonly ELF diagnostic controls; execute no diagnostic."""\n','scope description')
line=next(x for x in value.decode().splitlines(keepends=True) if x.startswith('FIXED='))
edit(line,'FIXED=json.loads('+repr(json.dumps(fixed,sort_keys=True,separators=(',',':')))+')\n','exact two-file fixed bundle and paths')
edit('resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))','resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))','explicit requested installer memory512MiB')
edit('q=parse(raw);need(len(q["files"])==3,"all six")','q=parse(raw);need(set(q)=={"schema","file_count","total_bytes","files","execution_launch_whole_utf8","compiler_executed","linker_executed","native_executed","diagnostic_executed"} and q["schema"]=="r54.copy112.autograd.complete128.installation-bundle.v1" and len(q["files"])==q["file_count"]==2 and q["total_bytes"]==84886 and all(q[k]is False for k in("compiler_executed","linker_executed","native_executed","diagnostic_executed")),"exact two-file unexecuted bundle")','closed two-file bundle schema')
edit('need(set(files)==set(FIXED["files"]),"closed six files")','need(set(files)==set(FIXED["files"]) and sum(map(len,files.values()))==84886 and syntax==["DIAGNOSE_COMPLETE128.py"],"closed two controls and one complete Python syntax")','complete two payloads and one AST')
begin=value.index(b'req=parse(files[');end=value.index(b'root=ordinary(FIXED["root"])')
checks='''req=parse(files["REQUEST.json"]);launch_raw=q["execution_launch_whole_utf8"].encode("utf-8");need(pin(launch_raw)==FIXED["execution_launch"],"entire unchanged execution launch")
launch=parse(launch_raw)
need(req["schema"]=="r54.copy112.autograd.complete128-readonly-link-diagnosis.request.v1" and req["resource"]==dict(cpu_seconds=15,alarm_seconds=30,outer_seconds=35,memory_bytes=536870912),"unchanged readonly diagnosis schema and resource")
need(req["output"]==FIXED["execution_output"] and len(req["limits"])==14 and req["limits"]["image_bytes"]==16777216 and req["limits"]["objects"]==64,"same explicit output and all14 original limits")
need(launch["stdin"].encode("utf-8")==files["REQUEST.json"] and launch["args"]==["-I","-S","-B",FIXED["root"]+"/DIAGNOSE_COMPLETE128.py"],"exact unchanged diagnosis request and executable path")
need(launch["executable"]=="/usr/bin/python3" and launch["host"]=="ai395" and launch["cwd"]==str(Path(FIXED["root"]).parent) and launch["env"]=={} and launch["timeout_seconds"]==35 and launch["memory_max_bytes"]==536870912 and launch["nice"]==19 and "cpu_quota_percent"not in launch,"unchanged readonly diagnosis outer budget and environment")
'''
edit(value[begin:end].decode(),checks,'replace conversion-only interface with exact unchanged readonly diagnostic interface')
begin=value.index(b'report=dict(');end=value.index(b'\nreport_raw=',begin)
report='''report=dict(schema="r54.copy112.autograd.complete128.control-materialization.v1",status="PASS_EXACT_TWO_CONTROLS_AND_ONE_SYNTAX_ONLY",files=written,original_bundle=bundle,python_AST_and_compile=syntax,unchanged_execution_launch=FIXED["execution_launch"],diagnostic_resource=req["resource"],materialization_resource=dict(cpu_seconds=15,alarm_seconds=30,outer_timeout_seconds=35,memory_max_bytes=536870912),compiler_executed=False,linker_executed=False,native_executed=False,source_binding_executed=False,diagnostic_executed=False)'''
edit(value[begin:end].decode(),report,'installer-only truthful result and explicit512MiB resource')
edit('"closed eight-file root"','"closed two controls plus original bundle and report"','exact final directory population message')
ast.parse(value);assert len(edits)==8
before_tree=ast.parse(old);after_tree=ast.parse(value)
def functions(src,tree):
 lines=src.splitlines(keepends=True)
 return {n.name:b''.join(lines[n.lineno-1:n.end_lineno])for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
a=functions(old,before_tree);z=functions(value,after_tree);assert a==z and len(a)==7
reverse=value
for e in reversed(edits):
 aa=e['before_utf8'].encode();bb=e['after_utf8'].encode();at=e['offset'];assert pin(reverse)==e['output'] and reverse[at:at+len(bb)]==bb
 reverse=reverse[:at]+aa+reverse[at+len(bb):];assert pin(reverse)==e['input']
assert reverse==old
inverse=dict(schema='complete-positioned-source-inverse.v1',before=dict(gp(old),whole_utf8=old.decode()),after=dict(gp(value),whole_utf8=value.decode()),edits=edits,preserved_complete_helpers={k:pin(v)for k,v in a.items()})
launch=dict(host='ai395',executable='/usr/bin/python3',args=['-I','-S','-B','-c',value.decode()],stdin=bundle.decode(),cwd=str(Path(root).parent),env={},timeout_seconds=35,memory_max_bytes=536870912,nice=19,idempotency_key='r54-copy112-autograd-complete128-controls-install-v1')
for name,b in [('INSTALL.py',value),('INSTALL_BUNDLE.json',bundle),('INSTALL_LAUNCH.json',enc(launch)),('WHOLE_INSTALLER_INVERSE.json',enc(inverse)),('FIXED.json',enc(fixed)),('UNCHANGED_EXECUTION_LAUNCH.json',execution)]:put(P/name,b)
print(json.dumps(dict(status='PREPARED_ONLY',files=2,payload_bytes=84886,installer=gp(value),launch=gp(enc(launch)),edits=8,preserved_helpers=7),sort_keys=True))

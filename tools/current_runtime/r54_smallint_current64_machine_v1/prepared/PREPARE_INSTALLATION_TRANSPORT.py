"""Keep the25 exact controls while fitting H's one-MiB stdin bound."""
import ast,base64,hashlib,json,pathlib,types,zlib
R=pathlib.Path(__file__).resolve().parent;I=R/'installation';D=R/'installation-transport';D.mkdir(exist_ok=False)
F=types.ModuleType('smallint_factory');exec(compile((R/'prepared-final/MACHINE_BINDING_FACTORY.py').read_bytes(),'<factory-pure>','exec'),F.__dict__)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(n,v):
 b=v if type(v)is bytes else enc(v)
 with(D/n).open('xb')as f:f.write(b)
 assert(D/n).read_bytes()==b
 return dict(name=n,**pin(b))
raw=(I/'BUNDLE.json').read_bytes();packed=zlib.compress(raw,1);assert zlib.decompress(packed)==raw
transport=dict(schema='r54.smallint-classify.machine-installation.exact-zlib-transport.v1',compressed=pin(packed),decoded=pin(raw),base64=base64.b64encode(packed).decode('ascii'))
transport_raw=enc(transport);assert len(transport_raw)<=1048576
put('TRANSPORT.json',transport_raw)
old=(I/'INSTALL.py').read_bytes();current=old;edits=[]
def replace(a,b,label):
 global current
 current,e=F.replacement(current,a,b,label);edits.append(e)
replace(b'import ast,hashlib,json,os,resource,signal,stat,sys\n',b'import ast,base64,hashlib,json,os,resource,signal,stat,sys,zlib\n','explicit strict transport decoders')
line=next(x for x in current.splitlines(keepends=True)if x.startswith(b'FIXED='))
fixed=json.loads(ast.literal_eval(line.decode().strip()[len('FIXED=json.loads('):-1]));fixed.update(transport=pin(transport_raw),compressed=pin(packed))
replace(line,('FIXED=json.loads('+repr(json.dumps(fixed,separators=(',',':')))+')\n').encode(),'exact compressed and original bundle identities')
line=next(x for x in current.splitlines(keepends=True)if x.startswith(b'raw=sys.stdin.buffer.read('))
after=b'''transport_raw=sys.stdin.buffer.read(FIXED["transport"]["bytes"]+1)
need(pin(transport_raw)==FIXED["transport"]and len(transport_raw)<=1048576,"entire fixed H stdin transport")
t=parse(transport_raw)
need(type(t)is dict and set(t)=={"schema","compressed","decoded","base64"}and t["schema"]=="r54.smallint-classify.machine-installation.exact-zlib-transport.v1"and t["compressed"]==FIXED["compressed"]and t["decoded"]==FIXED["bundle"]and type(t["base64"])is str,"exact bounded transport schema and endpoints")
packed=base64.b64decode(t["base64"],validate=True)
need(pin(packed)==FIXED["compressed"],"all compressed input bytes")
decoder=zlib.decompressobj();raw=decoder.decompress(packed,FIXED["bundle"]["bytes"]+1)
need(len(raw)<=FIXED["bundle"]["bytes"]and decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,"one bounded complete zlib stream")
raw+=decoder.flush()
need(pin(raw)==FIXED["bundle"],"every exact original bundle byte")
'''
replace(line,after,'strict bounded reversible transport before all unchanged original checks')
line=next(x for x in current.splitlines(keepends=True)if x.startswith(b'written={n:put('))
replace(line,line.rstrip(b'\n')+b';original_transport=put(root,"ORIGINAL_TRANSPORT.json",transport_raw)\n','retain complete actual stdin beside restored original bundle')
line=next(x for x in current.splitlines(keepends=True)if x.startswith(b'report=dict('))
replace(line,line.replace(b'original_bundle=bundle,',b'original_bundle=bundle,original_transport=original_transport,',1),'report both full raw custody endpoints')
replace(b'set(files)|{"ORIGINAL_BUNDLE.json","MATERIALIZATION_REPORT.json"}',b'set(files)|{"ORIGINAL_BUNDLE.json","ORIGINAL_TRANSPORT.json","MATERIALIZATION_REPORT.json"}','exact28-file create-only directory closure')
replace(b'"closed25 controls plus original bundle and materialization report"',b'"closed25 controls plus exact transport, original bundle and report"','exact final directory description')
assert len(edits)==7;ast.parse(current);compile(current,'INSTALL.py','exec')
direct=F.source_inverse(old,current,edits,'r54.smallint-classify.machine-installation.complete-transport-inverse.v1')
prior=F.parse((I/'WHOLE_INSTALLER_INVERSE.json').read_bytes());original=prior['before']['whole_utf8'].encode()
whole=F.source_inverse(original,current,prior['edits']+edits,'r54.smallint-classify.machine-installation.complete-fifteen-edit-inverse.v1')
put('INSTALL.py',current);put('WHOLE_TRANSPORT_INVERSE.json',direct);put('WHOLE_INSTALLER_INVERSE.json',whole)
launch=F.parse((I/'LAUNCH.json').read_bytes());launch['args'][-1]=current.decode();launch['stdin']=transport_raw.decode()
put('LAUNCH.json',launch);put('LAUNCH_WHOLE_INVERSE.json',F.metadata_inverse((I/'LAUNCH.json').read_bytes(),enc(launch),'r54.smallint-classify.machine-installation-transport-launch.complete-inverse.v1'))
cut=current.index(b'root=ordinary(FIXED["root"]);')
prefix=current[:cut]+b'print(json.dumps(dict(status="PASS_COMPLETE_INSTALLATION_TRANSPORT_AND25_INPUTS7_AST_ONLY",file_count=len(files),file_bytes=sum(map(len,files.values())),python_files=syntax,original_bundle=pin(raw),actual_transport=pin(transport_raw),output_created=False),sort_keys=True))\nsignal.alarm(0)\n'
put('VERIFY_INSTALLATION_PREFIX_ONLY.py',prefix)
assert current[current.index(b'def need(x,m):\n'):current.index(b'resource.setrlimit(')]==original[original.index(b'def need(x,m):\n'):original.index(b'resource.setrlimit(')]
result=dict(schema='r54.smallint-classify.machine-installation.strict-transport-prepared.v1',decoded=pin(raw),compressed=pin(packed),stdin=pin(transport_raw),stdin_limit_bytes=1048576,
 file_count=25,python_AST_count=7,installer=pin(current),direct_transport_steps=7,cumulative_original_steps=15,original_create_only_helpers_unchanged=True,
 resource=dict(cpu_seconds=15,alarm_seconds=30,outer_timeout_seconds=35,memory_max_bytes=268435456),all_original_file_bytes_restored=True,H_started=False)
put('PREPARED_REVIEW.json',result);print(json.dumps(result,sort_keys=True))

"""Derive fixed create-only controls from the complete actual unified65 installer."""
import ast,base64,hashlib,json,runpy,zlib
from pathlib import Path
W=Path(__file__).resolve().parent;O=W/'original';P=W/'prepared';U=W.parent/'unified-acceptance-next-v1'
M=runpy.run_path(str(W/'PREPARE_LOGICAL_NOT65.py'));enc=M['enc'];pin=M['pin'];C=M['C'];H=M['H']
names=['BUILDER_WHOLE_INVERSE.json','CHECK_COMPLETE_ORIGINAL_HEADER.py','COMPLETE_CONTROLLER_INVERSE.json','COMPOSITION_INDEX.json','COMPOSITION_WHOLE_INVERSE.json','H_LINKER_START.raw.json','H_LINKER_STATUS.raw.json','H_LINKER_STREAMS.raw.json','LAUNCH.ready.json','LAUNCH_WHOLE_INVERSE.json','LOGICAL_NOT_MATERIALIZER_PACKET.json','LOGICAL_NOT_SOURCE_BINDING.py','MATERIALIZE_LOGICAL_NOT_SOURCE110.py','ORIGINAL_PAGE_CURSOR_SUPERVISED65.py','PARENT_COMPLETE_CONTROLLER_INVERSE.json','PARENT_SOURCE_BINDING.py','PARENT_SUPERVISED_ORIGINAL65.py','PARENT_TOOL_AUTHORITY.py','PREPARED_CONTRACT.json','REQUEST.ready.json','REQUEST_WHOLE_INVERSE.json','SOURCE_BINDING_WHOLE_INVERSE.json','SUPERVISED65_LOGICAL_NOT_WHOLE_INVERSE.json','SUPERVISED_ORIGINAL65.py','TOOL_AUTHORITY.py','TOOL_AUTHORITY_WHOLE_INVERSE.json','tools/current_runtime/build.py','tools/stack_budget/inspect_stack.py']
assert len(names)==len(set(names))==28
files={n:(P/n).read_bytes()for n in names}
exact={n:dict(**pin(b),git_blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())for n,b in files.items()}
raw=enc(dict(schema='r54.logical-not.supervised65-exact-controls.v1',files={n:dict(**pin(b),whole_utf8=b.decode())for n,b in files.items()}));compressed=zlib.compress(raw,9)
assert zlib.decompress(compressed)==raw and len(raw)<16<<20 and len(compressed)<1<<20
q=dict(schema='r54.logical-not.supervised65-create-only-installation.v1',root=C,package=dict(compressed=pin(compressed),decoded=pin(raw),data_base64=base64.b64encode(compressed).decode()),resources=dict(cpu_seconds=15,alarm_seconds=30,outer_seconds=35,memory_max_bytes=256<<20,nice=19))
qr=enc(q);old=M['save_original']('ORIGINAL_INSTALL.py',(U/'prepared/INSTALL.py').read_bytes())
start=old.index(b'REQUEST_PIN=');end=old.index(b'\nresource.setrlimit',start)
header='REQUEST_PIN='+repr(pin(qr))+'\nOUTPUT_ROOT='+repr(C)+'\nEXACT_FILES=json.loads('+repr(json.dumps(exact,sort_keys=True,separators=(',',':')))+')'
new,inverse=M['edits_inverse'](old,[('exact logical_not28 installed controls and fixed request/root',old[start:end],header.encode()),('retain full actual tool authority and all new source identities before create-only publication',old[old.index(b'def decode_payload(q):'):],(W/'LOGICAL_NOT65_INSTALL.tail.py').read_bytes())])
a,b=M['functions'](old),M['functions'](new);helpers=['alarm','need','pin','enc','read','put','tree','finish_watch','allowed_path','audit','inverse_whole']
assert all(a[n]==b[n]for n in helpers)
inverse['unchanged_helpers']={n:pin(a[n])for n in helpers};inverse['schema']='r54.logical-not.installer-two-edit-whole-inverse.v1'
launch=dict(host='ai395',executable='/usr/bin/python3',args=['-I','-S','-B','-c',new.decode()],cwd=H,env={},stdin=qr.decode(),timeout_seconds=35,memory_max_bytes=256<<20,nice=19,idempotency_key='r54-logical-not-supervised65-controls-install-v1')
for n,b in {'INSTALL.py':new,'INSTALL_REQUEST.json':qr,'INSTALL_LAUNCH.json':enc(launch),'INSTALL_WHOLE_INVERSE.json':enc(inverse),'ALL_INSTALLED_FILES.json':enc(exact),'INSTALL_FILES.json':enc(names)}.items():(P/n).write_bytes(b)
oldlaunch=M['save_original']('ORIGINAL_INSTALL_LAUNCH.json',(U/'prepared/INSTALL_LAUNCH.json').read_bytes());(P/'INSTALL_LAUNCH_WHOLE_INVERSE.json').write_bytes(enc(M['object_inverse'](oldlaunch,enc(launch))))
ast.parse(new);compile(new,'INSTALL.py','exec',dont_inherit=True,optimize=0)
print(json.dumps(dict(status='PREPARED_CREATE_ONLY_UNEXECUTED',files=len(names),file_bytes=sum(map(len,files.values())),payload=pin(raw),compressed=pin(compressed),installer=pin(new),launch=pin(enc(launch)),installer_edits=2,original_helpers=len(helpers)),sort_keys=True))

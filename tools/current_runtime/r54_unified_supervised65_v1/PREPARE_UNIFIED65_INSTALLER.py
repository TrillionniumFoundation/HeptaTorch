"""Derive create-only installation from the complete successful original installer."""
import ast,base64,hashlib,json,runpy,zlib
from pathlib import Path
W=Path(__file__).resolve().parent;O=W/'original';P=W/'prepared'
M=runpy.run_path(str(W/'PREPARE_UNIFIED65.py'));enc=M['enc'];pin=M['pin'];C=M['C'];H=M['H']
names=['BUILDER_WHOLE_INVERSE.json','COMPLETE_CONTROLLER_INVERSE.json','COMPOSITION_INDEX.json','COMPOSITION_WHOLE_INVERSE.json','H_LINKER_START.raw.json','H_LINKER_STATUS.raw.json','H_LINKER_STREAMS.raw.json','LAUNCH.ready.json','LAUNCH_WHOLE_INVERSE.json','MATERIALIZE_UNIFIED_SOURCE110.py','ORIGINAL_NUMERIC_SOURCE_BINDING.py','ORIGINAL_PAGE_CURSOR_SUPERVISED65.py','ORIGINAL_TOOL_AUTHORITY.py','PARENT_PAGE_STACK_SUPERVISED65.py','PREPARED_CONTRACT.json','REQUEST.ready.json','REQUEST_WHOLE_INVERSE.json','SOURCE_BINDING_WHOLE_INVERSE.json','SUPERVISED65_UNIFIED_WHOLE_INVERSE.json','SUPERVISED_ORIGINAL65.py','TOOL_AUTHORITY.py','TOOL_AUTHORITY_WHOLE_INVERSE.json','UNIFIED_MATERIALIZER_PACKET.json','UNIFIED_SOURCE_BINDING.py','tools/current_runtime/build.py','tools/stack_budget/inspect_stack.py']
assert len(names)==len(set(names))==26
files={n:(P/n).read_bytes()for n in names}
exact={n:dict(**pin(b),git_blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())for n,b in files.items()}
raw=enc(dict(schema='r54.unified-page-stack.supervised65-exact-controls.v1',files={n:dict(**pin(b),whole_utf8=b.decode())for n,b in files.items()}));compressed=zlib.compress(raw,9)
assert zlib.decompress(compressed)==raw and len(raw)<16<<20 and len(compressed)<1<<20
q=dict(schema='r54.unified-page-stack.supervised65-create-only-installation.v1',root=C,package=dict(compressed=pin(compressed),decoded=pin(raw),data_base64=base64.b64encode(compressed).decode()),resources=dict(cpu_seconds=15,alarm_seconds=30,outer_seconds=35,memory_max_bytes=256<<20,nice=19))
qr=enc(q);old=(O/'INSTALL.py').read_bytes()
start=old.index(b'REQUEST_PIN=');end=old.index(b'\nresource.setrlimit',start)
header='REQUEST_PIN='+repr(pin(qr))+'\nOUTPUT_ROOT='+repr(C)+'\nEXACT_FILES=json.loads('+repr(json.dumps(exact,sort_keys=True,separators=(',',':')))+')'
new,inverse=M['edits_inverse'](old,[('exact unified26 installed controls and fixed request/root',old[start:end],header.encode()),('retain source/tool gates and closed new publication',old[old.index(b'def payload(q):'):],(W/'UNIFIED65_INSTALL.tail.py').read_bytes())])
def functions(b):
 lines=b.splitlines(keepends=True);return{n.name:b''.join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(b).body if isinstance(n,ast.FunctionDef)}
a,b=functions(old),functions(new);helpers=['alarm','need','pin','enc','read','put','tree','finish_watch','allowed_path','audit','inverse_whole']
assert all(a[n]==b[n]for n in helpers)
inverse['unchanged_helpers']={n:pin(a[n])for n in helpers};inverse['schema']='r54.unified-page-stack.installer-two-edit-whole-inverse.v1'
launch=dict(host='ai395',executable='/usr/bin/python3',args=['-I','-S','-B','-c',new.decode()],cwd=H,env={},stdin=qr.decode(),timeout_seconds=35,memory_max_bytes=256<<20,nice=19,idempotency_key='r54-unified-page-stack-supervised65-controls-install-v1')
for n,b in {'INSTALL.py':new,'INSTALL_REQUEST.json':qr,'INSTALL_LAUNCH.json':enc(launch),'INSTALL_WHOLE_INVERSE.json':enc(inverse),'ALL_INSTALLED_FILES.json':enc(exact),'INSTALL_FILES.json':enc(names),'ORIGINAL_INSTALL.py':old}.items():(P/n).write_bytes(b)
oldlaunch=(O/'INSTALL_LAUNCH.json').read_bytes();(P/'INSTALL_LAUNCH_WHOLE_INVERSE.json').write_bytes(enc(M['object_inverse'](oldlaunch,enc(launch))))
ast.parse(new);compile(new,'INSTALL.py','exec',dont_inherit=True,optimize=0)
print(json.dumps(dict(status='PREPARED_CREATE_ONLY_UNEXECUTED',files=26,file_bytes=sum(map(len,files.values())),payload=pin(raw),compressed=pin(compressed),installer=pin(new),launch=pin(enc(launch)),installer_edits=2,original_helpers=len(helpers)),sort_keys=True))

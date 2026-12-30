"""Create the bounded exact12 installer; no H or machine execution.

The preceding closed installer retains all seven I/O helper bodies and its
original 15 CPU / 30 alarm / 35 outer / 256 MiB limits.
"""
import ast,base64,hashlib,json,types,zlib
from pathlib import Path
W=Path('/workspace/scratch/d5c0a953b5f8/numeric-recovery-v2')
B=Path('/tmp/heptatorch-copy-phase64-machine-prepared-v2')
P=Path('/tmp/heptatorch-page-stack-machine-prepared-v1')
CONTROL='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-page-stack-machine-readback-controls-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def main():
 source=W/'machine-original/prepared/prepared-final/MACHINE_BINDING_FACTORY.py';raw=source.read_bytes()
 assert pin(raw)==dict(bytes=19499,sha256='f19588d1384eef9e3cfa4265aa85faacbd428237d05d611ccc8904da2ed3be81')
 F=types.ModuleType('_unchanged_page_stack_inverse_helpers');exec(compile(raw,str(source),'exec'),F.__dict__)
 prepared=json.loads((P/'PREPARATION.json').read_bytes());names=sorted(list(prepared['outputs'])+['PREPARATION.json']);assert len(names)==12
 files={n:(P/n).read_bytes()for n in names};request=json.loads(files['REQUEST.ready.json'])
 assert prepared['current_target_edits']==17 and prepared['cumulative_original_machine_edits']==78
 rows=[dict(name=n,path=CONTROL+'/'+n,**pin(b),git_blob=git(b),whole_utf8=b.decode())for n,b in files.items()]
 bundle=enc(dict(schema='r54.page-stack.machine-readback.installation-bundle.v1',file_count=len(rows),total_bytes=sum(map(len,files.values())),machine_executed=False,files=rows));packed=zlib.compress(bundle,9)
 transport=enc(dict(schema='r54.page-stack.machine-installation.exact-zlib-transport.v1',compressed=pin(packed),decoded=pin(bundle),base64=base64.b64encode(packed).decode()))
 assert len(transport)<1048576 and zlib.decompress(packed)==bundle
 fixed=dict(root=CONTROL,bundle=pin(bundle),files={n:dict(**pin(b),git_blob=git(b))for n,b in files.items()},native=request['native'],source_index=request['source_index'],limits=request['limits'],machine_request=pin(files['REQUEST.ready.json']),machine_launch=pin(files['LAUNCH.ready.json']),python_count=2,transport=pin(transport),compressed=pin(packed))
 before=(B/'INSTALL.py').read_bytes();current=before;edits=[]
 def change(a,b,label):
  nonlocal current
  if isinstance(a,str):a=a.encode()
  if isinstance(b,str):b=b.encode()
  current,e=F.replacement(current,a,b,label);edits.append(e)
 change('Install12 complete frozen copy/phase64 machine controls','Install12 complete frozen page-stack machine controls','explicit current physical machine endpoint')
 line=[x for x in current.splitlines(keepends=True)if x.startswith(b'FIXED=')];assert len(line)==1
 change(line[0],('FIXED=json.loads('+repr(json.dumps(fixed,separators=(',',':')))+')\n').encode(),'exact12 new source/native/receipt manifest; closed population unchanged')
 change('r54.copy-phase64.machine-installation.exact-zlib-transport.v1','r54.page-stack.machine-installation.exact-zlib-transport.v1','fresh fixed transport scope')
 change('r54.copy-phase64.machine-readback.installation-bundle.v1','r54.page-stack.machine-readback.installation-bundle.v1','fresh full installation bundle scope')
 change('len(adaptation["replacements"])==61,"entire original61 machine adaptation chain"','len(adaptation["replacements"])==78,"entire original78 machine adaptation chain"','all61 preceding plus17 actual page-stack source edits')
 change('("WHOLE_TARGET_INVERSE.json","CURRENT_MACHINE_READBACK.py",23)','("WHOLE_TARGET_INVERSE.json","CURRENT_MACHINE_READBACK.py",17)','all17 new target edits explicitly replayed')
 change('r54.copy-phase64.machine-control-materialization.v1','r54.page-stack.machine-control-materialization.v1','new actual installation report scope')
 assert len(edits)==7;ast.parse(current);compile(current,'INSTALL.py','exec')
 inverse=F.source_inverse(before,current,edits,'r54.page-stack.machine-installer.direct-whole-inverse.v1')
 previous=json.loads((B/'INSTALLER_WHOLE_INVERSE.json').read_bytes());original=previous['before']['whole_utf8'].encode()
 assert previous['after']['whole_utf8'].encode()==before and len(previous['edits'])==11
 cumulative=F.source_inverse(original,current,previous['edits']+edits,'r54.page-stack.machine-installer.original-whole-inverse.v1')
 old_functions={x.name:ast.get_source_segment(before.decode(),x)for x in ast.parse(before).body if isinstance(x,ast.FunctionDef)}
 new_functions={x.name:ast.get_source_segment(current.decode(),x)for x in ast.parse(current).body if isinstance(x,ast.FunctionDef)}
 assert old_functions==new_functions and len(old_functions)==7
 launch_before=(B/'INSTALL_LAUNCH.json').read_bytes();launch=json.loads(launch_before)
 assert launch['args'][:4]==['-I','-S','-B','-c']and launch['timeout_seconds']==35 and launch['memory_max_bytes']==268435456 and launch['nice']==19 and 'cpu_quota_percent'not in launch
 launch['args'][-1]=current.decode();launch['stdin']=transport.decode();launch['idempotency_key']='r54-page-stack-machine-controls-install-v1';launch_raw=enc(launch)
 launch_inverse=F.metadata_inverse(launch_before,launch_raw,'r54.page-stack.machine-installer-launch.whole-inverse.v1')
 output={'INSTALL.py':current,'BUNDLE.json':bundle,'TRANSPORT.json':transport,'INSTALL_LAUNCH.json':launch_raw,'INSTALLER_WHOLE_INVERSE.json':enc(inverse),'ORIGINAL_INSTALLER_WHOLE_INVERSE.json':enc(cumulative),'INSTALL_LAUNCH_WHOLE_INVERSE.json':enc(launch_inverse),'PREVIOUS_INSTALL.py':before,'PREVIOUS_INSTALL_LAUNCH.json':launch_before}
 for n,b in output.items():
  with(P/n).open('xb')as f:f.write(b)
  assert(P/n).read_bytes()==b
 report=dict(schema='r54.page-stack.machine-installation.prepared.v1',status='PREPARED_NOT_INSTALLED',file_count=12,file_total_bytes=sum(map(len,files.values())),python_AST_and_compile=2,installer_direct_edits=len(edits),installer_cumulative_edits=len(cumulative['edits']),original_helper_functions_unchanged=sorted(old_functions),machine_cumulative_edits=78,machine_current_edits=17,whole_original_computational_blocks=4,resources=dict(install=dict(cpu=15,alarm=30,outer=35,memory=268435456,nice=19),machine=dict(cpu=600,outer=600,memory=4294967296,nice=19)),output={n:pin(b)for n,b in output.items()},H_execution=None,machine_execution=None,numerical_qualification=None)
 (P/'INSTALL_PREPARATION.json').write_bytes(enc(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()

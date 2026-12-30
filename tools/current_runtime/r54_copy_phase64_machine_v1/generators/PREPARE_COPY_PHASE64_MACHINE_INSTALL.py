"""Prepare bounded exact transport and create-only installation for the full64 reader."""
import ast,base64,hashlib,json,types,zlib
from pathlib import Path
W=Path('/workspace/scratch/d5c0a953b5f8/numeric-recovery-v2')
P=Path('/tmp/heptatorch-copy-phase64-machine-prepared-v2')
CONTROL='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-copy-phase64-machine-readback-controls-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def main():
 source=W/'machine-original/prepared/prepared-final/MACHINE_BINDING_FACTORY.py';F=types.ModuleType('_preserved_preparation_helpers');exec(compile(source.read_bytes(),str(source),'exec'),F.__dict__)
 fact=json.loads((P/'PREPARATION.json').read_bytes());names=sorted(list(fact['outputs'])+['PREPARATION.json']);assert len(names)==12
 files={n:(P/n).read_bytes()for n in names};request=json.loads(files['REQUEST.ready.json']);rows=[dict(name=n,path=CONTROL+'/'+n,**pin(b),git_blob=git(b),whole_utf8=b.decode())for n,b in files.items()]
 bundle=enc(dict(schema='r54.copy-phase64.machine-readback.installation-bundle.v1',file_count=len(rows),total_bytes=sum(map(len,files.values())),machine_executed=False,files=rows));packed=zlib.compress(bundle,9)
 transport=enc(dict(schema='r54.copy-phase64.machine-installation.exact-zlib-transport.v1',compressed=pin(packed),decoded=pin(bundle),base64=base64.b64encode(packed).decode()))
 assert len(transport)<1048576 and zlib.decompress(packed)==bundle
 fixed=dict(root=CONTROL,bundle=pin(bundle),files={n:dict(**pin(b),git_blob=git(b))for n,b in files.items()},native=request['native'],source_index=request['source_index'],limits=request['limits'],machine_request=pin(files['REQUEST.ready.json']),machine_launch=pin(files['LAUNCH.ready.json']),python_count=2,transport=pin(transport),compressed=pin(packed))
 before=(W/'machine-original/INSTALL_TRANSPORT.py').read_bytes();current=before;edits=[]
 def change(a,b,label):
  nonlocal current
  if isinstance(a,str):a=a.encode()
  if isinstance(b,str):b=b.encode()
  current,e=F.replacement(current,a,b,label);edits.append(e)
 change('Install25 complete frozen smallint machine controls','Install12 complete frozen copy/phase64 machine controls','explicit exact installation scope')
 line=[x for x in current.splitlines(keepends=True)if x.startswith(b'FIXED=')];assert len(line)==1
 change(line[0],('FIXED=json.loads('+repr(json.dumps(fixed,separators=(',',':')))+')\n').encode(),'entire exact12 closed file manifest')
 change('r54.smallint-classify.machine-installation.exact-zlib-transport.v1','r54.copy-phase64.machine-installation.exact-zlib-transport.v1','new fixed transport identity')
 change('q["schema"]=="r54.smallint-classify.machine-readback.installation-bundle.v1"and len(q["files"])==q["file_count"]==25','q["schema"]=="r54.copy-phase64.machine-readback.installation-bundle.v1"and len(q["files"])==q["file_count"]==12','exact12 members')
 change('"all25 exact unexecuted controls"','"all12 exact unexecuted controls"','closed population message')
 change('len(syntax)==FIXED["python_count"]==7,"closed25 complete controls and7 syntax checks"','len(syntax)==FIXED["python_count"]==2,"closed12 complete controls and2 syntax checks"','both complete Python AST and compile')
 change('req["native"]["bytes"]==req["limits"]["image_bytes"]==16777216','req["native"]["bytes"]==FIXED["native"]["bytes"]<=req["limits"]["image_bytes"]==16777216','actual native row within unchanged16MiB')
 start=current.index(b'factory=parse(files["FACTORY_REQUEST.ready.json"])');end=current.index(b'root=ordinary(FIXED["root"])',start)
 replacement=b'''adaptation=parse(files["MACHINE_ADAPTATION.json"]);original=files["ORIGINAL_MACHINE_READBACK.py"];candidate=files["CURRENT_MACHINE_READBACK.py"]
need(adaptation["before"]==pin(original)and adaptation["after"]==pin(candidate)and len(adaptation["replacements"])==61,"entire original61 machine adaptation chain")
value=original
for e in adaptation["replacements"]:
 a,b=e["before_utf8"].encode(),e["after_utf8"].encode();need(a and b and a!=b and value.count(a)==1,"unique whole forward machine edit");value=value.replace(a,b,1)
need(value==candidate,"all candidate machine bytes reconstructed")
for e in reversed(adaptation["replacements"]):
 a,b=e["before_utf8"].encode(),e["after_utf8"].encode();need(value.count(b)==1,"unique complete reverse machine edit");value=value.replace(b,a,1)
need(value==original,"all original23945 machine bytes restored")
for item in adaptation["preserved_blocks"]:
 a,b=item["start_utf8"].encode(),item["end_utf8"].encode();need(original.count(a)==original.count(b)==candidate.count(a)==candidate.count(b)==1,"unique complete computational boundaries")
 x=original[original.index(a):original.index(b)];y=candidate[candidate.index(a):candidate.index(b)];need(x==y and pin(x)==item["identity"],"complete original computational block retained")
need(len(adaptation["preserved_blocks"])==4,"all four original machine algorithms")
for inverse_name,after_name,count in(("WHOLE_TARGET_INVERSE.json","CURRENT_MACHINE_READBACK.py",23),("REQUEST_WHOLE_INVERSE.json","REQUEST.ready.json",1),("LAUNCH_WHOLE_INVERSE.json","LAUNCH.ready.json",1)):
 v=parse(files[inverse_name]);old=v["before"]["whole_utf8"].encode();new=v["after"]["whole_utf8"].encode();need(new==files[after_name]and pin(old)=={k:v["before"][k]for k in("bytes","sha256")}and pin(new)=={k:v["after"][k]for k in("bytes","sha256")}and len(v["edits"])==count,"whole exact inverse endpoints and population")
 value=old
 for e in v["edits"]:
  a,b=e["before_utf8"].encode(),e["after_utf8"].encode();at=e["offset"];need(pin(value)==e["input"]and value[at:at+len(a)]==a,"complete inverse forward input");value=value[:at]+b+value[at+len(a):];need(pin(value)==e["output"],"complete inverse forward output")
 need(value==new,"entire forward result")
 for e in reversed(v["edits"]):
  a,b=e["before_utf8"].encode(),e["after_utf8"].encode();at=e["offset"];need(pin(value)==e["output"]and value[at:at+len(b)]==b,"complete inverse reverse input");value=value[:at]+a+value[at+len(b):];need(pin(value)==e["input"],"complete inverse reverse output")
 need(value==old,"entire original endpoint recovered")
prepared=parse(files["PREPARATION.json"])
need(prepared["status"]=="PREPARED_GENUINE_COLD_BOUND_MACHINE_NOT_EXECUTED"and prepared["native"]==req["native"]and prepared["source_index"]==req["source_index"]and prepared["machine_execution"]is None and prepared["native_execution"]is None and prepared["full_SOURCE"]is None,"unexecuted machine and numerical qualifications remain null")
'''
 change(current[start:end],replacement,'complete61 machine inverse andthree whole current inverses replace previous factory endpoint population')
 change('r54.smallint-classify.machine-control-materialization.v1','r54.copy-phase64.machine-control-materialization.v1','new materialization report scope')
 change('PASS_EXACT25_CONTROLS_AND7_SYNTAX_ONLY','PASS_EXACT12_CONTROLS_AND2_SYNTAX_ONLY','exact actual installed census')
 change('"closed25 controls plus exact transport, original bundle and report"','"closed12 controls plus exact transport, original bundle and report"','closed complete final directory')
 ast.parse(current);inverse=F.source_inverse(before,current,edits,'r54.copy-phase64.machine-installer.whole-inverse.v1')
 old_functions={x.name:ast.get_source_segment(before.decode(),x)for x in ast.parse(before).body if isinstance(x,ast.FunctionDef)};new_functions={x.name:ast.get_source_segment(current.decode(),x)for x in ast.parse(current).body if isinstance(x,ast.FunctionDef)};assert old_functions==new_functions and len(old_functions)==7
 original_launch=(W/'machine-original/INSTALL_LAUNCH.json').read_bytes();launch=json.loads(original_launch)
 assert launch['args'][:4]==['-I','-S','-B','-c'] and launch['timeout_seconds']==35 and launch['memory_max_bytes']==268435456 and launch['nice']==19
 launch['args'][-1]=current.decode();launch['stdin']=transport.decode();launch['idempotency_key']='r54-smallint-copy-phase64-machine-controls-install-v1'
 launch_raw=enc(launch);launch_inverse=F.metadata_inverse(original_launch,launch_raw,'r54.copy-phase64.machine-installer-launch.whole-inverse.v1')
 for n,b in [('INSTALL.py',current),('BUNDLE.json',bundle),('TRANSPORT.json',transport),('INSTALL_LAUNCH.json',launch_raw),('INSTALLER_WHOLE_INVERSE.json',enc(inverse)),('INSTALL_LAUNCH_WHOLE_INVERSE.json',enc(launch_inverse))]:
  with (P/n).open('xb')as stream:stream.write(b)
 print(json.dumps(dict(install=pin(current),bundle=pin(bundle),transport=pin(transport),launch=pin(launch_raw),installer_edits=len(edits),original_functions_unchanged=sorted(old_functions)),sort_keys=True))
if __name__=='__main__':main()

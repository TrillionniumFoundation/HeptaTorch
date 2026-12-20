"""Complete new scan3924 source chain and the whole original physical native reader."""
from pathlib import Path
import argparse,ast,hashlib,importlib.util,json,os,stat,sys
HERE=Path(__file__).resolve().parent
AUDIT=dict(process_attempts=0,Torch_import_attempts=0)
def audit(event,args):
 if event in('subprocess.Popen','os.system','os.fork','os.forkpty','os.posix_spawn','os.exec'):
  AUDIT['process_attempts']+=1;raise RuntimeError('read-only public admission forbids processes')
 if event=='import'and str(args[0]).split('.')[0]=='torch':
  AUDIT['Torch_import_attempts']+=1;raise RuntimeError('read-only public admission forbids Torch')
sys.addaudithook(audit)
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def ident(s):return[s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
def verify_driver(O):
 basis_index=O.read(HERE/'basis-v3/source-lock.json',dict(bytes=943,sha256='b64fb02fae0fd449d633fb90e0291004178fd1aa727a65aec3d84f9277727e8c'))
 for name,want in json.loads(basis_index)['files'].items():O.read(HERE/'basis-v3'/name,want)
 before=O.read(HERE/'basis-v3/read_native.py');after=O.read(HERE/'read_native.py');proof=json.loads(O.read(HERE/'driver-inverse.json'))
 need(pin(before)==proof['basis']and pin(after)==proof['derived'],'entire driver identities');text=before.decode()
 for row in proof['edits']:
  need(text.count(row['before'])==row['count'],'whole counted driver forward');text=text.replace(row['before'],row['after'],row['count'])
 need(text.encode()==after,'whole driver forward equality')
 for row in reversed(proof['edits']):
  need(text.count(row['after'])==row['count'],'whole counted driver reverse');text=text.replace(row['after'],row['before'],row['count'])
 need(text.encode()==before,'whole original physical driver recovered')
 trees=[ast.parse(raw)for raw in(before,after)]
 for name in('audit','need','pin','encode','ident','load','R','module'):
  nodes=[next(n for n in ast.walk(t)if isinstance(n,ast.FunctionDef)and n.name==name)for t in trees]
  need(ast.dump(nodes[0],include_attributes=False)==ast.dump(nodes[1],include_attributes=False),'entire unchanged physical helper '+name)

def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--suite-root',type=Path,required=True);ap.add_argument('--suite-source-sha256',required=True);ap.add_argument('--source-lock-sha256',required=True);ap.add_argument('--source-root',type=Path,required=True);ap.add_argument('--build-basis',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated checked interpreter');os.umask(0o022)
 suite=a.suite_root.resolve(strict=True);controller=suite/'controller';lockraw=(controller/'source-lock.json').read_bytes();need(pin(lockraw)['sha256']==a.suite_source_sha256,'whole explicit26 controller identity')
 O=load(controller/'run.py','public3924_actual_portable480_controller');need(O.ROOT==suite,'exact qualified suite root')
 out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);O.OUTPUT=out/'source-admission';O.OUTPUT.mkdir();(O.OUTPUT/'original').mkdir()
 ownraw=O.read(HERE/'source-lock.json');need(pin(ownraw)['sha256']==a.source_lock_sha256,'whole explicit native reader source package')
 own=json.loads(ownraw);need(own['schema']=='scan3924.tracked-leaf-complete-native-reader.v4'and len(own['files'])==14,'complete original reader closure')
 need({p.relative_to(HERE).as_posix()for p in HERE.rglob('*')if p.is_file()}==set(own['files'])|{'source-lock.json'} and not any(p.is_symlink()for p in HERE.rglob('*')),'closed15 complete native reader source')
 for name,want in own['files'].items():O.read(HERE/name,want)
 verify_driver(O)
 gate=O.module('public3924_full_actual_source_admission',controller/'admission.py');buildraw,proofraw,pairraw=gate.admit(vars(O))
 source_root=a.source_root.resolve(strict=True)
 need(source_root.is_dir()and not source_root.is_symlink(),'ordinary actual formal source root')
 before=O.read(HERE/'basis-source-evidence3844.py');after=O.read(HERE/'source-evidence3924.py');inverse=json.loads(O.read(HERE/'reader-inverse.json'))
 need(pin(before)==inverse['basis']and pin(after)==inverse['derived']and len(inverse['edits'])==2,'both whole original and current reader sources')
 text=before.decode()
 for edit in inverse['edits']:
  need(text.count(edit['before'])==edit['count']==1,'one exact forward native binding');text=text.replace(edit['before'],edit['after'],1)
 need(text.encode()==after,'whole original native reader forward')
 for edit in reversed(inverse['edits']):
  need(text.count(edit['after'])==edit['count']==1,'one exact inverse native binding');text=text.replace(edit['after'],edit['before'],1)
 need(text.encode()==before,'whole original native reader recovered')
 old_admission=O.read(HERE/'basis-admission3844.py');need(pin(old_admission)==inverse['original_physical_reader'],'whole original complete3844 physical reader basis')
 old_R=next(n for n in ast.walk(ast.parse(old_admission))if isinstance(n,ast.FunctionDef)and n.name=='R')
 new_R=next(n for n in ast.walk(ast.parse(O.read(HERE/'read_native.py')))if isinstance(n,ast.FunctionDef)and n.name=='R')
 need(ast.dump(old_R,include_attributes=False)==ast.dump(new_R,include_attributes=False),'entire unchanged original physical mode/identity/byte reader')
 ledger={};cache={};contents={};read=O.read
 def R(path,want=None,mode=0o644):
  path=Path(path);s=path.lstat();need(stat.S_ISREG(s.st_mode)and not path.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==mode,'ordinary exact-mode complete input '+str(path))
  raw=read(path);need(type(raw)is bytes and ident(s)==ident(path.lstat())and len(raw)==s.st_size,'stable complete physical read')
  if isinstance(want,str):need(pin(raw)['sha256']==want,'entire expected SHA')
  elif want is not None:need(pin(raw)=={k:want[k]for k in('bytes','sha256')},'entire expected source '+str(path))
  row=dict(**pin(raw),mode=mode,physical=ident(s));key=str(path.resolve())
  need(key not in ledger or(ledger[key]==row and cache[key]==raw),'whole physical identity and bytes unchanged')
  content_key=(len(raw),row['sha256'])
  if content_key in contents:need(contents[content_key]==raw,'whole equality before immutable sharing');raw=contents[content_key]
  else:contents[content_key]=raw
  ledger[key]=row;cache[key]=raw;return raw
 def module(path,name,want=None):R(path,want);return load(path,name)
 E=module(HERE/'source-evidence3924.py','public3924_original_native_products_reader',inverse['derived'])
 basis=a.build_basis.resolve(strict=True)
 frozen=basis/'package/capacity/frozen-builder/tools/current_runtime';compiler=basis/'inputs/toolchain/stack-module-compiler';linker=basis/'inputs/toolchain/stack-linker-session'
 partition=source_root/'partition';manifest_raw=R(partition/'manifest.json');manifest=json.loads(manifest_raw);projected=R(source_root/'reachable/aggregate.hepta',O.PROJECTED);pair=json.loads(pairraw);proof=json.loads(proofraw)
 need(pin(manifest_raw)==pair['candidate_manifest']==proof['candidate_manifest']and len(manifest['units'])==31,'whole actual final31 compiler manifest')
 native=E.native_products(R,module,projected,O.CURRENT_PAIR_ROOT,partition,manifest_raw,manifest,pair,compiler,linker,basis,frozen)
 for path,row in list(ledger.items()):R(Path(path),row,row['mode'])
 for path,row in list(O.INPUTS.items()):O.read(path,row)
 need(AUDIT==dict(process_attempts=0,Torch_import_attempts=0),'actual read-only physical admission')
 source_admission_raw=(O.OUTPUT/'current-physical-admission.json').read_bytes()
 report=dict(schema='scan3924.tracked-leaf.complete-public-native-admission.v4',status='PASS_COMPLETE_SCAN3924_TRACKED_LEAF_SOURCE_AND_ORIGINAL_NATIVE_PHYSICAL_ADMISSION',scope='PRIMARY_TRACKED_LEAF_CURRENT_PAIRED_IMAGE',source=O.SOURCE,projected_source=O.PROJECTED,native=O.IMAGE,
  units=31,products_per_side=66,processes=64,external_call_sites=proof['external_calls'],original_global_patch_capacity=32768,original_limits=E.LIMITS,
  all_inputs_whole_bytes_and_identity_rechecked=True,all_actual_modes_and_executable_bits_verified=True,full_original_linker_frames_reconstructed=True,whole_object_stack_recomputed=True,
  complete_native=native,complete_seven_report_source_admission=pin(source_admission_raw),formal_source_root=str(source_root),formal_build_basis=str(basis),paired=O.PAIR,source_gate=O.PROOF,source_inputs=O.INPUTS,inputs=ledger,reader_source_index=pin(ownraw),reader_inverse=pin((HERE/'reader-inverse.json').read_bytes()),driver_inverse=pin((HERE/'driver-inverse.json').read_bytes()),
  audit=AUDIT,new_native_executed=False,Torch_executed=False,numerical_qualification_granted=False,old_physical_qualification_transferred=False,original35_qualified=False,full_PyTorch_rewrite_complete=False)
 (out/'admission.json').write_bytes(encode(report));print(json.dumps({k:report[k]for k in('status','source','native','units','products_per_side','processes','external_call_sites','full_original_linker_frames_reconstructed','whole_object_stack_recomputed','audit')},sort_keys=True),flush=True)
 return 0
if __name__=='__main__':raise SystemExit(main())

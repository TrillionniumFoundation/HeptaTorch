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
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--suite-root',type=Path,required=True);ap.add_argument('--suite-source-sha256',required=True);ap.add_argument('--source-lock-sha256',required=True);ap.add_argument('--entry-report',type=Path,required=True);ap.add_argument('--entry-sha256',required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated checked interpreter');os.umask(0o022)
 suite=a.suite_root.resolve(strict=True);controller=suite/'controller';lockraw=(controller/'source-lock.json').read_bytes();need(pin(lockraw)['sha256']==a.suite_source_sha256,'whole explicit26 controller identity')
 O=load(controller/'run.py','public3924_actual_portable480_controller');need(O.ROOT==suite,'exact qualified suite root')
 out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);O.OUTPUT=out/'source-admission';O.OUTPUT.mkdir();(O.OUTPUT/'original').mkdir()
 ownraw=O.read(HERE/'source-lock.json');need(pin(ownraw)['sha256']==a.source_lock_sha256,'whole explicit native reader source package')
 own=json.loads(ownraw);need(own['schema']=='scan3924.public-complete-native-reader.v3'and len(own['files'])==6,'complete original reader closure')
 need({p.name for p in HERE.iterdir()}==set(own['files'])|{'source-lock.json'},'closed7 complete native reader source')
 for name,want in own['files'].items():O.read(HERE/name,want)
 gate=O.module('public3924_full_actual_source_admission',controller/'admission.py');buildraw,proofraw,pairraw=gate.admit(vars(O))
 entryraw=O.read(a.entry_report);need(pin(entryraw)['sha256']==a.entry_sha256,'whole separately frozen actual unified entry report');entry=json.loads(entryraw)
 need(entry['status']=='PASS_COMPLETE_PORTABLE_V3_PAIRED_BUILD_ONLY'and entry['source']==O.SOURCE and entry['projected']==O.PROJECTED and entry['native']==O.IMAGE and entry['paired_report']==O.PAIR
      and entry['tool_processes']==64 and entry['paired_products']==66 and entry['immutable_inputs']==177 and entry['unique_immutable_objects']==167 and entry['all_entry_inputs_unchanged']
      and not entry['old_physical_qualification_transferred']and not entry['numerical_qualification_granted']and not entry['Torch_executed'],'whole actual fresh entry and complete current report join')
 need(Path(entry['binary'])==O.CURRENT_PAIR_ROOT/'native-first/heptatorch','exact new actual native pathname')
 for path,want in entry['inputs'].items():O.recorded_input(path,want)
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
 entryroot=a.entry_report.resolve(strict=True).parent;tree=entryroot/'inputs/tree'
 basis=tree/'tmp/HeptaTorch-joint3838-public-entry-H-v2/actual/previous3837/parent/inputs/build-basis'
 frozen=basis/'package/capacity/frozen-builder/tools/current_runtime';compiler=basis/'inputs/toolchain/stack-module-compiler';linker=basis/'inputs/toolchain/stack-linker-session'
 partition=entryroot/'rank5-v3/partition';manifest_raw=R(partition/'manifest.json');manifest=json.loads(manifest_raw);projected=R(entryroot/'rank5-v3/reachable/aggregate.hepta',O.PROJECTED);pair=json.loads(pairraw);proof=json.loads(proofraw)
 need(pin(manifest_raw)==pair['candidate_manifest']==proof['candidate_manifest']and len(manifest['units'])==31,'whole actual final31 compiler manifest')
 native=E.native_products(R,module,projected,O.CURRENT_PAIR_ROOT,partition,manifest_raw,manifest,pair,compiler,linker,basis,frozen)
 for path,row in list(ledger.items()):R(Path(path),row,row['mode'])
 for path,row in list(O.INPUTS.items()):O.read(path,row)
 need(AUDIT==dict(process_attempts=0,Torch_import_attempts=0),'actual read-only physical admission')
 source_admission_raw=(O.OUTPUT/'current-physical-admission.json').read_bytes()
 report=dict(schema='scan3924.portable.complete-public-native-admission.v3',status='PASS_COMPLETE_SCAN3924_PORTABLE_SOURCE_AND_ORIGINAL_NATIVE_PHYSICAL_ADMISSION',scope='PRIMARY_PORTABLE_CURRENT_PAIRED_IMAGE',source=O.SOURCE,projected_source=O.PROJECTED,native=O.IMAGE,
  units=31,products_per_side=66,processes=64,external_call_sites=proof['external_calls'],original_global_patch_capacity=32768,original_limits=E.LIMITS,
  all_inputs_whole_bytes_and_identity_rechecked=True,all_actual_modes_and_executable_bits_verified=True,full_original_linker_frames_reconstructed=True,whole_object_stack_recomputed=True,
  complete_native=native,complete_six_report_source_admission=pin(source_admission_raw),actual_entry=pin(entryraw),paired=O.PAIR,source_gate=O.PROOF,source_inputs=O.INPUTS,inputs=ledger,reader_source_index=pin(ownraw),reader_inverse=pin((HERE/'reader-inverse.json').read_bytes()),
  audit=AUDIT,new_native_executed=False,Torch_executed=False,numerical_qualification_granted=False,old_physical_qualification_transferred=False,original35_qualified=False,full_PyTorch_rewrite_complete=False)
 (out/'admission.json').write_bytes(encode(report));print(json.dumps({k:report[k]for k in('status','source','native','units','products_per_side','processes','external_call_sites','full_original_linker_frames_reconstructed','whole_object_stack_recomputed','audit')},sort_keys=True),flush=True)
 return 0
if __name__=='__main__':raise SystemExit(main())

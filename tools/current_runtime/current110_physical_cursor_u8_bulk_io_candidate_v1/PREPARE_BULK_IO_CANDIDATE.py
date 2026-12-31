"""Bind complete current source and objects, then compose one exact historical bulk tail."""
from pathlib import Path
import hashlib,json,os,re,stat,time
ROOT=Path(__file__).resolve().parent
PARENT=Path('/dev/shm/heptatorch-physical-cursor-u8-increments-v1')
OLD=Path('/workspace/heptatorch-root-owner-journal-bulk-io-recovered-v1/restored/native-build')
READS=[]
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def version(s):return{k:getattr(s,'st_'+k)for k in('dev','ino','mode','nlink','uid','gid','size','mtime_ns','ctime_ns')}
def read(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode),'ordinary fixed input '+str(p))
 with p.open('rb')as f:
  pre=os.fstat(f.fileno());b=f.read();post=os.fstat(f.fileno())
 need(version(a)==version(pre)==version(post)==version(p.lstat())and len(b)==a.st_size,'whole stable physical read')
 READS.append(dict(path=str(p),**pin(b),git_blob_sha=git(b),version_before=version(pre),version_after=version(post)));return b
def fixed(p,e):
 b=read(p);need(pin(b)==e,'complete fixed identity '+str(p));return b
def put(p,b):
 with p.open('xb')as f:f.write(b)
 need(p.read_bytes()==b,'entire create-only output')
def parse(b):
 a=list(re.finditer(rb'^fn ([A-Za-z_][A-Za-z_0-9]*)\(',b,re.M));v={}
 for i,m in enumerate(a):
  n=m.group(1).decode();need(n not in v,'unique complete declaration');v[n]=b[m.start():a[i+1].start()if i+1<len(a)else len(b)]
 return v
def main():
 started=time.monotonic()
 source_report_raw=fixed(PARENT/'source/REPORT.json',dict(bytes=48967,sha256='d1c7313618bbac50a82b8af6fad00ab23ba6f1c339f5a5c03eeb40a05aa317d2'));sr=json.loads(source_report_raw)
 originals={}
 for n,e in sr['all113_prepared_files'].items():originals[n]=fixed(PARENT/'source/package'/n,e)
 need(len(originals)==113,'all113 current source package files')
 rel='source82/tools/current_runtime/source/';manifest=json.loads(originals[rel+'manifest.json'])
 current=originals[rel+'units/owners.hepta'];historical=fixed(OLD/'compiler.input',dict(bytes=47552,sha256='fa5a4ec0f4f5912ed5957544bc0ca0e3a4c2761458a5fce9ef0f61253327e3cb'))
 need(pin(current)==dict(bytes=52179,sha256='91f22118959724176c6fef534b6b2e933e272df09c55d362bd33a4618af1f58c'),'current complete Owner unit')
 old_report=json.loads(read(OLD/'REPORT.json'));current_report=json.loads(fixed(PARENT/'native-build/REPORT.json',dict(bytes=389986,sha256='8c1dff815ba035ea949a33462c44ba12ff2edbd74aa1d884a8cc775f605b4c08')))
 physical_report=json.loads(read(PARENT/'parent/native/REPORT.json'))
 current_rows={r['name']:r for r in current_report['complete64_objects']};old_rows={r['name']:r for r in old_report['complete64_objects']};physical_rows={r['name']:r for r in physical_report['complete64_objects']}
 need(len(current_rows)==len(old_rows)==len(physical_rows)==64 and set(current_rows)==set(old_rows)==set(physical_rows),'complete same64 module population')
 units={r['name']:r for r in manifest['units']};object_checks=[]
 for n,row in current_rows.items():
  source=originals[rel+units[n]['path']];need(pin(source)==row['source'],'whole current source to actual object binding '+n)
  obj=fixed(PARENT/'native-build/objects'/(n+'.o'),row['object']);object_checks.append(dict(name=n,source=pin(source),object=pin(obj),historical_source=old_rows[n]['source'],historical_object=old_rows[n]['object'],physical_source=physical_rows[n]['source'],physical_object=physical_rows[n]['object']))
 need(current_rows['owners']['source']==physical_rows['owners']['source']==pin(current)and current_rows['owners']['object']==physical_rows['owners']['object'],'same actual current physical and u8 Owner provider')
 fixed(OLD/'compiler.stdout',old_rows['owners']['object'])
 physical_owner=fixed(PARENT/'parent/native/objects/owners.o',physical_rows['owners']['object'])
 need(physical_owner==(PARENT/'native-build/objects/owners.o').read_bytes(),'whole current physical and u8 Owner object byte equality')
 images=[]
 for label,p,e in [('old-bulk',OLD/'heptatorch',dict(bytes=16773120,sha256='7c60440b5b1fb8fba57a57e2da13eba49ed725a7c178dc9f0a7b0693213246fc')),('current-physical',PARENT/'parent/native/heptatorch',dict(bytes=16777216,sha256='8992ede2a71c390e582773548f406d3feaa490eaf3ec8d8b7d9842acf986d241')),('current-u8',PARENT/'native-build/heptatorch',dict(bytes=16777216,sha256='2c635b544f7ff86483b6e11435abf0b0d7eac0021550ad10f013cff535e19211'))]:
  fixed(p,e);images.append(dict(name=label,**e))
 old,current_functions=parse(historical),parse(current);need(set(old)==set(current_functions)and len(old)==35,'all35 complete function declarations')
 changed=[n for n in old if old[n]!=current_functions[n]];need(changed==['owner_inspect_journal_transfer'],'one exact differing function')
 name=changed[0];before=current_functions[name];after=old[name]
 need(pin(before)==dict(bytes=16847,sha256='a6da3c8e045e7f0faa9d7611b6c68aed2838ef01028528bacd4cfd1b2f800fac')and pin(after)==dict(bytes=12220,sha256='617a8ae852cc4e27ecb779ccec930b0cb8cbd80a068595739c4e390ea4765e6e'),'both entire actual journal bodies')
 cut=b'  oj8_io_start__base:u64 = int.add.wrap(oj8_io_start__head,oj8_io_start__delta)\n'
 need(before.count(cut)==after.count(cut)==1,'single exact IO boundary');prefix=before[:before.index(cut)+len(cut)];need(after.startswith(prefix),'all9 headers and complete descriptor sequence identical')
 need(current.count(before)==1 and historical.count(after)==1,'single full body occurrence')
 candidate=current.replace(before,after);need(candidate==historical and candidate.replace(after,before)==current,'whole one-function module inverse')
 functions=[dict(name=n,current=pin(current_functions[n]),candidate=pin(old[n]),whole_unchanged=n!=name)for n in sorted(old)]
 relation=dict(schema='heptatorch.physical-u8.bulk-io.complete-owner-module-inverse.v1',before=dict(pin(current),whole_utf8=current.decode()),after=dict(pin(candidate),whole_utf8=candidate.decode()),complete_transfer_before=dict(pin(before),whole_utf8=before.decode()),complete_transfer_after=dict(pin(after),whole_utf8=after.decode()),all35_functions=functions,unchanged_functions=34,unchanged_header_and_descriptor_prefix=pin(prefix),whole_inverse_equal=True,historical_bulk_tail_reused_exactly=True,current_runtime_aggregate_changed=False,qualification_not_inherited=True)
 put(ROOT/'OWNERS.hepta',candidate);put(ROOT/'CANDIDATE_TRANSFER.hepta',after);put(ROOT/'COMPLETE_OWNER_MODULE_INVERSE.json',enc(relation))
 report=dict(schema='heptatorch.physical-u8.bulk-io.complete-source-object-composition.v1',status='PASS_COMPLETE35_SOURCE_AND64_OBJECT_BINDINGS_ONLY',inputs=READS,all113_source_files_verified=True,all64_complete_object_bindings=object_checks,all_three_actual_images=images,current_owner_bulk_tail_present_before_composition=False,all35_function_declarations=functions,all_other34_declarations_unchanged=True,whole_candidate_owner=pin(candidate),whole_transfer_candidate=pin(after),whole_module_inverse=pin(enc(relation)),original_header_descriptor_prefix=pin(prefix),native_or_compiler_executed=False,model_qualification=None,new_image_qualification=None,original3043_qualification=None,elapsed_seconds=time.monotonic()-started)
 put(ROOT/'PREPARATION_REPORT.json',enc(report));print(json.dumps(dict(status=report['status'],candidate=pin(candidate),inverse=pin(enc(relation)),report=pin(enc(report)),elapsed_seconds=report['elapsed_seconds']),sort_keys=True))
if __name__=='__main__':main()

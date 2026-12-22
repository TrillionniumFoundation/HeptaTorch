"""Assemble the complete immutable public activation/mode saved-record entry."""
import ast,difflib,hashlib,json,os,stat,sys
from pathlib import Path
P=Path("/var/tmp/HeptaTorch-activation-mode-joint-publication-v1");Q=P/'repository-v1/tools/current_runtime/nn_softsign_tanhshrink_session_mode_v1'
FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns','st_uid','st_gid')
seen={}
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def read(p,want=None):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink();ph={k:str(getattr(s,k))for k in FIELDS};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in FIELDS}
 if want:assert pin(b)=={k:want[k]for k in('bytes','sha256')},str(p)
 row={'physical':ph,**pin(b)};assert str(p)not in seen or seen[str(p)]==row;seen[str(p)]=row;return b
def save(p,v):
 b=v if isinstance(v,bytes)else(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode();p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 return pin(b)
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
spec=json.loads(read(P/'source/packet-build-input-v1.json'));assert spec['schema']=='heptatorch.activation-mode.packet-assembly-input.v1'
selection=json.loads(read(P/'scientific-final-v1/report.json'));manifest=json.loads(read(P/'scientific-final-v1/manifest.json',selection['manifest']))
assert (selection['files'],selection['bytes'])==(32420,1012632448)
transport=json.loads(read(Q/'transport.json'));assert transport['manifest.json']==selection['manifest']
def derive(label,spec,target):
 before=read(spec['basis']['path'],spec['basis']).decode();assert before==spec['before_utf8'];after=before
 for r in spec['replacements']:assert after.count(r['before'])==1;after=after.replace(r['before'],r['after'])
 assert after==spec['after_utf8'];reverse=after
 for r in reversed(spec['replacements']):assert reverse.count(r['after'])==1;reverse=reverse.replace(r['after'],r['before'])
 assert reverse==before
 def nonmain(s):return {n.name:ast.get_source_segment(s,n)for n in ast.parse(s).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))and n.name!='main'}
 assert nonmain(before)==nonmain(after)
 D=Q/'source'/label
 save(D/'before.py',before.encode());save(D/'after.py',after.encode());save(D/'replacements.json',spec['replacements'])
 save(D/'whole-file.patch',''.join(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile='before.py',tofile='after.py')).encode())
 report={'before':pin(before.encode()),'after':pin(after.encode()),'replacement_count':len(spec['replacements']),'whole_file_forward_inverse':True,'all_nonmain_functions_identical':True}
 save(D/'report.json',report);save(Q/target,after.encode());return report
entry=derive('entry-driver',spec['entry'],'run.py');restore=derive('restore-script',spec['restore'],'restore.py')
for p in sorted((P/'readers-v1').rglob('*')):
 if p.is_dir():continue
 assert not p.name.startswith('.hepta-lock-');save(Q/p.relative_to(P/'readers-v1'),read(p))
q=spec['qualification'];q['regression_current_profiles']=[p for p in manifest['profile_closures']if p.startswith('/var/tmp/HeptaTorch-mode-tanh-regression308-successor-v2/regression308-v1/profiles/')]
assert len(q['regression_current_profiles'])>0
save(Q/'qualification.json',q);save(Q/'README.md',spec['readme'].encode())
for p in sorted((P/'source').iterdir()):
 if p.is_file()and not p.name.startswith('.hepta-lock-'):save(Q/'source/assembly'/p.name,read(p))
records=[
(P/'scientific-final-v1/report.json','scientific-selection.json'),
(P/'transport-assembly-v1/report.json','transport-assembly.json'),
(P/'source/history-plan-report.json','history-plan.json'),
(P/'readers-v1/assembly-report.json','readers-assembly.json')]
for source,target in records:save(Q/'records'/target,read(source))
files=[]
for p in sorted(Q.rglob('*')):
 if p.is_dir():assert not p.is_symlink();continue
 b=read(p);name=p.relative_to(Q).as_posix();files.append({'path':name,**pin(b),'git_oid':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()})
index={'schema':'heptatorch.activation-mode.public-execution-inputs.v1','files':files,'exact_complete_public_files_except_this_index':True,'private_operator_SDK_included':False}
index_pin=save(Q/'EXECUTION_INPUTS.json',index)
for path,old in list(seen.items()):read(path);assert seen[path]==old
report={'status':'PASS_COMPLETE_PUBLIC_ACTIVATION_MODE_PACKET_ASSEMBLY','public_files':len(files)+1,'public_bytes':sum(r['bytes']for r in files)+index_pin['bytes'],'entry':entry,'restore':restore,'EXECUTION_INPUTS':index_pin,'scientific_files':selection['files'],'scientific_bytes':selection['bytes'],'regression_current_profiles':len(q['regression_current_profiles']),'source_inputs':len(seen),'all_source_and_packet_bytes_and_physical9_unchanged':True,'new_native_Torch_compiler_execution':False}
save(P/'packet-assembly-v1/report.json',report);print(json.dumps(report,sort_keys=True))

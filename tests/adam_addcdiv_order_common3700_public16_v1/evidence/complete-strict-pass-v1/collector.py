import gzip,hashlib,io,json,stat,sys,tarfile
from pathlib import Path
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
SOURCE=Path('/tmp/HeptaTorch-adam-addcdiv-order-common3700-public16-H-v3/native-sampled-v2')
STRICT=Path('/tmp/HeptaTorch-adam-addcdiv-order-common3700-public16-H-v3/strict-comparison-v1/report.json')
COLD=Path('/tmp/HeptaTorch-combined-core3700-adam-order-native-H-v1/native-sampled-v1/build/source')
COLD_PHYSICAL=COLD.parent/'complete-source-admission.json'
OUTPUT=Path('/tmp/HeptaTorch-adam-order3700-public16-complete-originals-H-v1')
STRICT_PIN=dict(bytes=338640,sha256='350b5f1ae712daae46366deec485c6aafd5eb4a9ca608a0ca9f006bd8b417da6')
NATIVE_PIN=dict(bytes=2226067,sha256='96f5a0454a5a41b863cd0fb694a13b10e7d801007f8d598be984a66a2929832c')
OUTER_PIN=dict(bytes=13869,sha256='d875b38f1db5d1fa829346db266da7e98b4a36bd5ad8a38c69a8f57e408ffff4')
COLD_SOURCE_PIN=dict(bytes=1854312,sha256='f16a20cccf0bb5061425f7213031d20d7c5386f3c4c6c37ddfcb384f9b45b5dc')
COLD_PHYSICAL_PIN=dict(bytes=581958,sha256='5c4f74d1213e69ae0cb3cdd5ed351fb72a50a3f0e151f865407210299e23d943')
CHILDREN=(('mse_partition','previous3700/mse3697/partition/partition.json'),('common_partition','previous3700/partition/partition.json'),('new_partition','partition/partition.json'),('mse_source','previous3700/mse3697/source-admission.json'),('common_source','previous3700/source-admission.json'),('common_physical','previous3700-complete-admission.json'),('new_source','source-admission.json'))
KEYS=('st_dev','st_ino','st_size','st_mode','st_nlink','st_mtime_ns','st_ctime_ns')
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path,wanted=None):
 a=path.lstat();raw=path.read_bytes();z=path.lstat()
 need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink() and len(raw)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in KEYS),'complete stable ordinary original '+str(path))
 if wanted is not None:need(pin(raw)=={k:wanted[k] for k in ('bytes','sha256')},'whole original pin '+str(path))
 return raw,{k:getattr(a,k) for k in KEYS}
strict_raw,_=read(STRICT,STRICT_PIN);strict=json.loads(strict_raw)
need(strict['status']=='PASS_ADAM16_EXACT_PUBLIC_FIELDS_AND_COMPLETE_TRAFFIC' and strict['difference_count']==0 and strict['differences']==[] and strict['cases']==16 and strict['cycles']==128,'actual complete original16 exact comparison')
need(strict['counters']==dict(snapshots=3104,field_comparisons=37248,float32_words=6608,exact_float32_words=6608,float64_words=256,exact_float64_words=256,replayed_frames=12512,replayed_snapshots=3104),'whole strict population')
need(strict['audit']==dict(process_attempts=0,Torch_import_attempts=0) and not strict['native_executed_here'] and not strict['Torch_executed_here'] and not strict['whole_PyTorch_rewrite_complete'] and not strict['true_F64_parameter_scope_qualified'] and not strict['nonexact_bias_and_full_precision_hyperparameter_scope_qualified'],'preserve exact executed scope')
need(strict['native_observation']==NATIVE_PIN and strict['fixed_reference']==dict(bytes=2234928,sha256='afa35abf595e9ad5589265211a93e7f75bfc0891a93f1a2802fc986ebd5923b1'),'same full original native and fixed reference')
native_raw,_=read(SOURCE/'native/report.json',NATIVE_PIN);native=json.loads(native_raw)
outer_raw,_=read(SOURCE/'report.json',OUTER_PIN);outer=json.loads(outer_raw)
need(native['status']=='PASS_ALL_PUBLIC_NATIVE_OBSERVATIONS' and native['failed_cases']==[] and native['snapshots']==3104 and native['frames']==12512,'entire actual native population')
need(outer['native_report']==NATIVE_PIN and outer['status']=='PASS_RESOURCE_OBSERVED_PUBLIC_NATIVE_ONLY' and outer['sample_count']==258 and outer['process']['exit_code']==0 and outer['process']['timeout_seconds']==1200 and not outer['process']['forced_cleanup'] and not outer['process']['running_descendants_after_cleanup'],'actual original resource terminal')
admission_raw,_=read(SOURCE/'native/production-admission.json',native['production_admission']);admission=json.loads(admission_raw)
rebinding_raw,_=read(SOURCE/'native/complete-source-rebinding.json',admission['complete_source_rebinding']);rebinding=json.loads(rebinding_raw)
need(rebinding['status']=='PASS_COMPLETE_ACTUAL_RAW_CHILD_BINDINGS_AND_FULL_REPORT_INVERSES' and rebinding['original_root']==str(COLD) and rebinding['reproduction_root']==str(SOURCE/'native/complete-production-source-reproduction'),'actual two source trees')
need(rebinding['original_source_proof']==COLD_SOURCE_PIN and rebinding['original_physical_admission']==COLD_PHYSICAL_PIN,'frozen actual cold source and physical identity')
need(all(rebinding[k] is True for k in ('complete_source_forward_equal','complete_source_inverse_equal','complete_physical_forward_equal','complete_physical_inverse_equal','all_undeclared_values_unchanged','all_source_object_image_pins_and_modes_unchanged')) and not rebinding['source_proof_raw_bytes_equal'] and not rebinding['physical_admission_raw_bytes_equal'],'full actual report inversion without false raw equality')
need([(r['name'],str(Path(r['path']).relative_to(COLD))) for r in rebinding['complete_original_child_files']]==list(CHILDREN),'exact seven actual cold raw child names')
wanted={Path(p).relative_to(SOURCE).as_posix():v for p,v in strict['inputs'].items() if p.startswith(str(SOURCE)+'/')}
all_paths=list(SOURCE.rglob('*'));need(all(not p.is_symlink() and (p.is_file() or p.is_dir()) for p in all_paths),'closed ordinary native output tree')
inventory={p.relative_to(SOURCE).as_posix():p for p in all_paths if p.is_file()}
need(set(wanted)<=set(inventory),'all strict-bound native output originals present')
selected={};omitted={};records={};raw_total=0
for name,path in sorted(inventory.items()):
 if name.endswith('.hepta'):
  raw,physical=read(path,wanted.get(name));omitted[name]={**pin(raw),'actual_source_path':str(path),'original_identity':physical,'original_mode':stat.S_IMODE(physical['st_mode']),'strict_input_bound':name in wanted}
 else:selected['native-output/'+name]=(path,wanted.get(name),'native-output',name in wanted)
selected['strict/report.json']=(STRICT,STRICT_PIN,'strict',True)
for row in rebinding['complete_original_child_files']:
 relative=Path(row['path']).relative_to(COLD).as_posix();selected['original-cold-source/'+relative]=(Path(row['path']),row,'actual-original-cold-child',str(row['path']) in strict['inputs'])
selected['original-cold-physical/complete-source-admission.json']=(COLD_PHYSICAL,COLD_PHYSICAL_PIN,'actual-original-cold-physical',str(COLD_PHYSICAL) in strict['inputs'])
OUTPUT.mkdir(parents=True,exist_ok=False);archive=OUTPUT/'complete-original-native-records.tar.gz'
with archive.open('xb') as stream:
 with gzip.GzipFile(filename='',mode='wb',fileobj=stream,mtime=0,compresslevel=9) as compressed:
  with tarfile.open(fileobj=compressed,mode='w|',format=tarfile.USTAR_FORMAT) as tar:
   for name,(path,want,kind,bound) in sorted(selected.items()):
    raw,identity=read(path,want);item=tarfile.TarInfo(name);item.size=len(raw);item.mode=stat.S_IMODE(identity['st_mode']);item.mtime=0;item.uid=0;item.gid=0
    raw_total+=len(raw);need(raw_total<32*1024*1024,'bounded complete-record transport')
    tar.addfile(item,io.BytesIO(raw));records[name]={**pin(raw),'actual_source_path':str(path),'original_identity':identity,'original_mode':item.mode,'kind':kind,'strict_input_bound':bound}
archive.chmod(0o644)
need({p.relative_to(SOURCE).as_posix() for p in SOURCE.rglob('*') if p.is_file()}==set(inventory),'entire native output population unchanged')
for row in list(records.values())+list(omitted.values()):
 raw,physical=read(Path(row['actual_source_path']),row);need(physical==row['original_identity'],'every original complete byte mode and physical identity unchanged')
decoded={}
with tarfile.open(archive,'r:gz') as tar:
 for item in tar:
  need(item.isfile() and item.name in records and item.name not in decoded,'one declared ordinary complete archived member')
  body=tar.extractfile(item).read();row=records[item.name]
  need(pin(body)=={k:row[k] for k in ('bytes','sha256')} and item.mode==row['original_mode'],'whole member bytes and original mode')
  decoded[item.name]=pin(body)
need(set(decoded)==set(records),'all original archive members fully decoded')
report=dict(schema='heptatorch.adam-order3700.original16-complete-actual-records.v1',status='PASS_COMPLETE_ORIGINAL_NATIVE_STRICT_AND_BOTH_RAW_SOURCE_TREES_RETAINED',
 source_root=str(SOURCE),strict_path=str(STRICT),original_cold_source_root=str(COLD),original_cold_physical_path=str(COLD_PHYSICAL),
 original_strict_report=STRICT_PIN,original_native_report=NATIVE_PIN,original_native_outer=OUTER_PIN,original_fixed_reference=strict['fixed_reference'],
 complete_native_file_count=len(inventory),strict_native_input_count=len(wanted),archived_file_count=len(records),original_member_bytes=raw_total,archive=pin(archive.read_bytes()),
 members=records,whole_HIA_sources_omitted_only_from_transport=omitted,all_omitted_complete_source_bytes_actually_reread=True,
 all_original_full_bytes_modes_and_physical_identities_unchanged=True,archive_fully_decoded_and_all_members_verified=True,
 actual_cold_child_count=7,actual_reproduced_child_count=7,strict_counters=strict['counters'],difference_count=0,
 native_executed=False,Torch_executed=False,reference_resampled=False,original16_exact_comparison_retained=True,
 true_F64_parameter_scope_qualified=False,full_precision_hyperparameter_scope_qualified=False,full_PyTorch_rewrite_complete=False)
body=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
with (OUTPUT/'report.json').open('xb') as stream:stream.write(body)
(OUTPUT/'report.json').chmod(0o644)
print(json.dumps(dict(status=report['status'],archive=report['archive'],files=len(records),omitted=len(omitted),original_bytes=raw_total,report=pin(body))),flush=True)

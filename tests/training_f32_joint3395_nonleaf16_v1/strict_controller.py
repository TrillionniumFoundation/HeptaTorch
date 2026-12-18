import hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
os.umask(0o022)
data=json.loads(sys.stdin.read())
R=Path('/tmp/HeptaTorch-training-f32-joint3395-nonleaf16-strict-v1');R.mkdir(exist_ok=False)
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'ordinary complete input')
 b=p.read_bytes();z=p.lstat();need(all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_size','st_mtime_ns','st_ctime_ns')),'stable complete input');return b
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
original=data['basis'];derived=data['code'];restored=derived
consumer=Path(__file__).resolve().parent
need(read(consumer/'basis-compare.py')==original.encode() and read(consumer/'compare.py')==derived.encode(),'whole frozen current comparator and entire original3348 comparator')
need(json.loads(read(consumer/'comparator-inverse.json'))['edits']==data['edits'],'all and only frozen current comparator edits')
for edit in reversed(data['edits']):
 need(restored.count(edit['after'])==edit['count'],'whole original strict inverse occurrence')
 restored=restored.replace(edit['after'],edit['before'])
need(restored==original,'all original strict comparator bytes')
(R/'basis-compare.py').write_text(original);(R/'compare.py').write_text(derived)
save(R/'whole-comparator-inverse.json',dict(original=pin(original.encode()),derived=pin(derived.encode()),edits=data['edits'],whole_original_comparator_inverse=True,unchanged_tensor_fields=14))
SUP=Path('/data/heptatorch-native-gap-r5-suffix3238-r126-v2/source/tests/rankn_nonleaf_f64_probe_v1/observer-basis/process.py')
need(pin(read(SUP))==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'whole original unchanged process supervisor')
spec=importlib.util.spec_from_file_location('f32_baseline_original_process',SUP);M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M)
D=R/'process';D.mkdir()
argv=[sys.executable,'-I','-S','-B',str(R/'compare.py'),
 '--native','/tmp/HeptaTorch-training-f32-joint3395-nonleaf16-native-v1',
 '--reference','/data/heptatorch-native-gap-r5-f32-nonleaf16-fixed-actual-r137-v3',
 '--reference-source','/data/heptatorch-native-gap-r5-f32-reference-dtype-source-r137-v3/reference',
 '--output',str(R/'strict'),
 '--consumer-source',str(consumer),
 '--source-sha256','fc490a6d79ef389fb86b2fa4ba7a398589ef7931a8bfe0477a0bd8403ea86795',
 '--native-sha256','7addbce8a9aab618099a6296349b13db87f8b352fec634f57cddbac648b90d52',
 '--reference-sha256','4b5360eda9efd086159b16f6d0a16f90130c847a538183c7b0c150a3a259c970',
 '--functions','3395','--build-label','/tmp/HeptaTorch-training-f32-joint3395-paired-H-v1/build']
save(R/'request.json',dict(argv=argv,cwd=str(R),timeout_seconds=900,expected_compatibility_result='all16_complete_and_exact_all14_fields_or_explicit_failure'))
t=M.execute(argv,D,900,cwd=R,mirror_stderr=False);save(R/'terminal.json',t)
need(t['exit_code'] in (0,1) and t['stdout_EOF'] and t['stderr_EOF'] and t['stderr_bytes']==0 and not t['running_descendants_after_cleanup'] and not t.get('timed_out'),'actual complete strict comparison with original process custody')
raw=read(R/'strict/report.json');r=json.loads(raw)
need(r['tensor_snapshots']==192 and r['field_comparisons']==2688 and len(r['comparison_fields'])==14,'all192 snapshots and all2688 original strict comparisons')
need(r['status'] in ('PASS_EXACT_F32_NONLEAF16','FAIL_STRICT_NUMERICS') and r['completed_cases']==16 and not r['functionality_incomplete'] and t['exit_code']==int(bool(r['differences'])),'all16 complete cases and truthful strict result without changing any comparison')
summary=dict(schema='heptatorch.f32-nonleaf16.actual-candidate3395-strict.v1',status=r['status'],cases_observed=16,functionality_complete_cases=16,numerically_qualified_cases=r['numerically_qualified_cases'],unsupported_cases=r['functionality_incomplete'],tensor_snapshots=r['tensor_snapshots'],field_comparisons=r['field_comparisons'],differences=r['differences'],strict_report=pin(raw),actual_process=t,full_fixed_custody_checked=True,all_original_Owner_assertions_retained=True,source_and_both_cold_images_bound=True,full_pytorch_rewrite_complete=False)
save(R/'differences.json',r['differences']);save(R/'summary.json',summary);print(json.dumps(summary,sort_keys=True),flush=True)
raise SystemExit(int(bool(r['differences'])))

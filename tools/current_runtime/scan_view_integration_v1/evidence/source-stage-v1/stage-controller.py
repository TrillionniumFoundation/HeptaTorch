"""Stage the exact admitted lifecycle source as a separate public Make entry."""
from pathlib import Path
import hashlib,json,os,re,stat

ROOT=Path('/workspace/scratch/d5c0a953b5f8')
W=ROOT/'HeptaTorch-root-recovery-v1'
I=W/'scan-view-integration-v1'
OUT=W/'public-lifecycle-build-v1'
REPO=OUT/'repository'
ENTRY=Path('tools/current_runtime/scan_view_integration_v1')
BASIS=ROOT/'HeptaTorch-tracked-leaf-v4b-paired-native/native-first'

def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p,want=None):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1
 before=(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode)
 b=p.read_bytes();t=p.lstat()
 assert before==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns,t.st_mode)
 if want is not None:assert pin(b)=={k:want[k]for k in('bytes','sha256')},str(p)
 return b
def write(p,b):
 if not isinstance(b,bytes):b=(json.dumps(b,sort_keys=True,indent=2)+'\n').encode()
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(p)==b
 return pin(b)

def main():
 assert not OUT.exists()
 source_path=I/'prepared-lifecycle-v1/source-report.json'
 build_path=Path('/run/heptatorch-lifecycle-recovery-v1/native-first/report.json')
 source_raw=read(source_path,dict(bytes=58498,sha256='985476b0fa0b2376040719b27dfb38081e57308f28364f729d50c99a931efff2'))
 build_raw=read(build_path)
 source=json.loads(source_raw);build=json.loads(build_raw)
 assert source['status']=='PASS_COMPLETE_SOURCE_INVERSES_AND_31_UNIT_ADMISSION'
 assert source['source']==dict(bytes=11828699,sha256='2248d9d06784e5daadbfb277581bb7aaa69c43b48c8b0cbb0dfad83d4cf4449e')
 assert source['full_source']==dict(bytes=12969678,sha256='cee4f3851d6425adc3700f7d3e7a14e37414409ee941192eddbf31c3beb9c2bb')
 assert build['native']==dict(bytes=13742080,sha256='61ee5e72dd842d913c52c66713c55aad7087332fb7d53702005ec91f0f7cad03')
 assert source['full_functions']==3940 and source['current_unit_count']==31
 REPO.mkdir(parents=True)
 mappings=[];external=[];generated=[];targets={}
 maps=[(W/n,Path('.'))for n in('concurrent-leaf-source-v1','concurrent-alias-source-v1','concurrent-f64-sum-source-v1')]
 maps +=[(ROOT/'compatibility776_scan_delta_v2',Path('tools/current_runtime/f32_scan_generic_vjp_v1/source-package-v2')),
         (ROOT/'compatibility776_recovered_lifecycle_source_v1',Path('tools/current_runtime/f32_scan_generic_vjp_v1/recovered-lifecycle-source-v1')),
         (I/'lifecycle-successor-source-v3',ENTRY/'lifecycle-source')]
 explicit={I/'prepare-recovered-lifecycle.py':ENTRY/'prepare.py',I/'build.py':ENTRY/'build.py'}
 all_inputs={}
 for report in(source,build):
  for p,row in report['inputs'].items():
   want={k:row[k]for k in('bytes','sha256')}
   assert p not in all_inputs or all_inputs[p]==want
   all_inputs[p]=want
 def copy(p,relative,want=None,origin='actual-source-input'):
  assert not relative.is_absolute()and '..'not in relative.parts
  b=read(p,want);key=relative.as_posix()
  if key in targets:assert targets[key]==pin(b);return
  write(REPO/relative,b);targets[key]=pin(b)
  mappings.append(dict(source=str(p),path=key,origin=origin,**pin(b)))
 for text,want in sorted(all_inputs.items()):
  p=Path(text)
  if p.is_relative_to(BASIS)or p==I/'baseline-full.hepta':
   read(p,want);external.append(dict(source=text,**want));continue
  if p.is_relative_to(I/'prepared-lifecycle-v1')or p.is_relative_to(Path('/run/heptatorch-lifecycle-recovery-v1/native-first/toolchain')):
   read(p,want);generated.append(dict(source=text,**want));continue
  relative=explicit.get(p)
  if relative is None:
   matches=[dst/p.relative_to(src)for src,dst in maps if p.is_relative_to(src)]
   assert len(matches)==1,(text,matches)
   relative=matches[0]
  copy(p,relative,want)
 for name,target in(('check_pair.py','check_pair.py'),('original-supervisor.py','supervisor.py')):
  copy(I/name,ENTRY/target,origin='public-entry-program')
 for name in('run.py','Makefile.inc'):
  copy(W/'integration-publication-v1'/name,ENTRY/name,origin='public-entry-program')
 copy(I/'lifecycle-successor-source-v3/provenance.json',ENTRY/'lifecycle-source/provenance.json',origin='complete-whole-source-inverse-provenance')
 make_root=W/'current-make-for-lifecycle-v1'
 old_make=read(make_root/'Makefile')
 old_includes=re.findall(rb'^include\s+(\S+)\s*$',old_make,re.M)
 assert len(old_includes)==8
 for inc in old_includes:copy(make_root/inc.decode(),Path(inc.decode()),origin='existing-main-make-include')
 tail=b'\n# Integrated lifecycle scan/view candidate, with explicit frozen basis inputs.\ninclude tools/current_runtime/scan_view_integration_v1/Makefile.inc\n'
 new_make=old_make+tail
 assert new_make[:-len(tail)]==old_make and new_make.count(tail)==1
 write(REPO/'Makefile',new_make);targets['Makefile']=pin(new_make)
 write(OUT/'preserved-main-Makefile',old_make)
 write(OUT/'makefile-source-inverse.json',dict(original=pin(old_make),replacement=pin(new_make),appended_text=tail.decode(),whole_source_inverse=True,existing_includes_preserved=[i.decode()for i in old_includes]))
 readme='''# Integrated HIA scan/view lifecycle build

This explicit CPU profile composes 19 complete function replacements and
16 new HIA helpers on the pinned 3924-function c0 basis. The aggregate contains
3940 functions; its reachable runtime contains 3736 functions. The preparer
verifies complete source inverses and the original 31 compilation units under
all original compiler, linker and stack limits.

## Public build

Use `make native-scan-view-build` with explicit absolute values for
`HT_SCAN_VIEW_BASIS`, `HT_SCAN_VIEW_AGGREGATE`, and a new `HT_SCAN_VIEW_OUTPUT`.
The basis is the completed parent paired-native/native-first directory; the
aggregate is its tracked-leaf-v4/generated/aggregate.hepta. These sources and
the original toolchain remain external inputs. Every repository source
dependency is fully pinned by profile.json. HT_SCAN_VIEW_PYTHON selects Python;
HT_SCAN_VIEW_WORKERS allows 1 through 4 parallel compilers, defaulting to 4.

The public entry admits all sources, performs two independent cold builds,
and compares all 34 native products and both complete link requests. Neither
build reuses compiled objects. Each build retains the original 1200-second
total and 120-second per-tool limits; its outer supervisor allows 60 seconds
for cleanup. Source admission and pair readback each retain 1200 seconds.
An outer controller may allow 4980 seconds for the complete sequence.
Build qualification and numerical qualification are recorded separately.

## Frozen candidate

The runtime is 11828699 bytes, SHA-256
2248d9d06784e5daadbfb277581bb7aaa69c43b48c8b0cbb0dfad83d4cf4449e.
The aggregate is 12969678 bytes, SHA-256
cee4f3851d6425adc3700f7d3e7a14e37414409ee941192eddbf31c3beb9c2bb.
The expected native image is 13742080 bytes, SHA-256
61ee5e72dd842d913c52c66713c55aad7087332fb7d53702005ec91f0f7cad03.

This composes the generic F32 scan VJP, scoped completed-epoch and retained-view
census checks, existing validated rank-N binding fallback for fill, F64 sum
differentiation, and six F64 view/lifetime successors. Existing Saved, ownership
and resource checks remain. Earlier speculative scangrad helpers are absent.

A separate diagnostic image with the expected hash passed the unchanged 22-case
scan lifecycle runner and four reconstructed F64 retained-sum/Saved controls.
Those tests do not qualify a new public physical output. The original four-case
source and some older failing physical artifacts were lost during an execution
environment restart; reconstructed controls have a new explicit source identity.
Recovered source bodies and receipts do not restore missing historical artifacts.

The complete existing Makefile and all eight prior includes are preserved.
The native-scan-view-build target is added. Full PyTorch parity is incomplete.
'''
 readme_raw=readme.encode();write(REPO/ENTRY/'README.md',readme_raw)
 targets[(ENTRY/'README.md').as_posix()]=pin(readme_raw)
 contract=json.loads(read(REPO/'tools/current_runtime/f64_detach_owner_v1/baseline-contract.json'))
 read(BASIS/'heptatorch',contract['native'])
 scan_rel=Path('tools/current_runtime/f32_scan_generic_vjp_v1/source-package-v2/candidate-source-v2/source-report.json')
 successor_rel=ENTRY/'lifecycle-source/source-change.json'
 profile=dict(schema='heptatorch.integrated-view-build.profile.v1',
  basis_full_source=source['full_previous'],basis_projected_source=source['previous_source'],basis_native=contract['native'],
  scan_source_report=pin(read(REPO/scan_rel)),successor_source_spec=pin(read(REPO/successor_rel)),
  projected_source=source['source'],full_source=source['full_source'],full_functions=3940,native=build['native'],
  files=[dict(path=p,**v)for p,v in sorted(targets.items())],
  historical_native_qualification_transferred=False,numerical_qualification=False,full_pytorch_rewrite_complete=False)
 write(REPO/ENTRY/'profile.json',profile)
 write(OUT/'source-report.original.json',source_raw);write(OUT/'native-build-report.original.json',build_raw)
 report=dict(schema='heptatorch.public-lifecycle-stage.v1',status='PASS_COMPLETE_INPUT_MAPPING_AND_BYTE_READBACK',
  repository=str(REPO),basis=str(BASIS),aggregate=str(I/'baseline-full.hepta'),
  source_report=pin(source_raw),native_build_report=pin(build_raw),
  profile=pin(read(REPO/ENTRY/'profile.json')),copied_source_inputs=mappings,
  external_inputs=external,generated_inputs=generated,all_actual_inputs_accounted_for=len(all_inputs),
  preserved_existing_includes=8,makefile_whole_source_inverse=True,
  source=source['source'],full_source=source['full_source'],native=build['native'],
  source_execution=False,native_execution=False,numerical_qualification=False)
 write(OUT/'staging-report.json',report)
 print(json.dumps({k:v for k,v in report.items()if k not in('copied_source_inputs','external_inputs','generated_inputs')},sort_keys=True))

if __name__=='__main__':main()

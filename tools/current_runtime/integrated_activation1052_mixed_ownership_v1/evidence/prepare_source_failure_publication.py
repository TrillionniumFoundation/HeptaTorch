#!/usr/bin/env python3
"""Publishable source/failure evidence; no mixed-native qualification is inferred."""
from pathlib import Path
import hashlib,io,json,lzma,stat,tarfile
ROOT=Path(__file__).resolve().parents[4]
BASE=ROOT.parent/'mixed1052'
OWN=ROOT/'tools/current_runtime/integrated_activation1052_mixed_ownership_v1'
RESOURCE=ROOT/'tools/current_runtime/integrated_activation1052_mixed_resource'
DEST=OWN/'evidence/diagnostic244-v1'
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path):
 before=path.lstat();assert stat.S_ISREG(before.st_mode) and not path.is_symlink() and before.st_nlink==1
 raw=path.read_bytes();after=path.lstat()
 key=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode)
 assert key(before)==key(after) and len(raw)==before.st_size
 return raw,stat.S_IMODE(before.st_mode)
def dump(path,value):
 raw=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 with path.open('xb') as f:f.write(raw)
 return raw
def main():
 DEST.mkdir(exist_ok=False)
 scan=BASE/'ownership-v1-diagnostic244'
 report=json.loads((scan/'report.json').read_bytes())
 summary_raw=(BASE/'ownership-v1-diagnostic-analysis-summary.json').read_bytes()
 assert sha(summary_raw)=='59570d4740e2370ddc56e256f0b723244aa0a41ab9eeebb1edb9a2575b6400e9'
 summary=json.loads(summary_raw)
 assert (report['cases'],report['passed'],report['failed'])==(244,174,70)
 assert report['source_sha256']=='4e90277f79d542603318eaf54e72b8604b60ff724763d9c5388b4d268657ac8b'
 assert report['native_sha256']=='3212c426eafeaf72ff20a0782d23d484f710d4dbc6ca7229544c8afd106309a3'
 assert len(report['native_processes'])==244
 assert all(p['exit_code']==0 and p['stdout_EOF'] and p['stderr_EOF'] for p in report['native_processes'])
 failures=summary['failing_cases']
 version=[r for r in failures if 'version' in r['metadata_differences']]
 strides=[r for r in failures if 'strides' in r['metadata_differences']]
 assert len(version)==22 and len(strides)==48
 assert all(r['metadata_differences']['version']['actual']==0 for r in version)
 assert all(r['metadata_differences']['strides']==dict(actual=[3,3,1],expected=[3,6,1]) for r in strides)
 assert summary['logical_numeric_failures']==summary['physical_numeric_failures']==0
 topology_raw=(BASE/'ownership-v1-case8-owner-topology.json').read_bytes()
 assert sha(topology_raw)=='51539035a56f19ecb54a9c15b19efcefb2aed8bffc9691dbda96f56f63021afc'
 topology=json.loads(topology_raw)
 assert topology['intermediate_incoming_counts_observed'] is False
 a,b=(topology['observations'][key] for key in ('original','ownership_v1'))
 assert a['before_backward']==b['before_backward'] and a['after_failed_metadata']==b['after_failed_metadata']
 (DEST/'failure-analysis-summary.json').write_bytes(summary_raw)
 boundary=dict(schema='heptatorch.mixed-ownership-v1.case8-boundary-summary.v1',
  status='RECORDED_BOUNDARIES_IDENTICAL',labels=a['labels'],
  before_backward_owner_sha256=a['before_backward']['owner_sha256'],
  after_failed_metadata_owner_sha256=a['after_failed_metadata']['owner_sha256'],
  entire_before_and_after_owner_identical_between_candidates=True,
  intermediate_incoming_counts_observed=False,
  original_full_report_sha256=sha(topology_raw),original_full_report_bytes=len(topology_raw),
  meaning='Snapshots are after wire commands and cleanup; they cannot prove intermediate source holds or Storage reference counts.')
 dump(DEST/'owner-boundary-summary.json',boundary)
 sources={
  'diagnostic-report.json':scan/'report.json',
  'native-processes.json':scan/'native-processes.json',
  'outcomes.jsonl':scan/'outcomes.jsonl',
  'reference.jsonl':scan/'reference.jsonl',
  'source-input-manifest.json':scan/'source-input-manifest.json',
  'failure-analysis.json':BASE/'ownership-v1-diagnostic-analysis.json',
  'case8-complete-owner-topology.json':BASE/'ownership-v1-case8-owner-topology.json'}
 manifest={}
 for name,path in sources.items():
  raw,mode=read(path);manifest[name]=dict(original_path=str(path),bytes=len(raw),sha256=sha(raw),mode=mode)
 manifest_raw=dump(DEST/'metadata-members.json',manifest)
 archive=DEST/'original-diagnostic-metadata.tar.xz'
 with tarfile.open(archive,'x:xz',preset=6) as out:
  for name,path in sources.items():
   raw,mode=read(path);row=manifest[name]
   assert len(raw)==row['bytes'] and sha(raw)==row['sha256'] and mode==row['mode']
   info=tarfile.TarInfo(name);info.size=len(raw);info.mode=mode;info.mtime=0
   out.addfile(info,io.BytesIO(raw))
  info=tarfile.TarInfo('metadata-members.json');info.size=len(manifest_raw);info.mode=0o644;info.mtime=0
  out.addfile(info,io.BytesIO(manifest_raw))
 seen=set()
 with tarfile.open(archive,'r:xz') as check:
  for member in check:
   assert member.isfile() and member.name not in seen;seen.add(member.name)
   raw=check.extractfile(member).read()
   if member.name=='metadata-members.json':assert raw==manifest_raw and member.mode==0o644
   else:
    row=manifest[member.name];assert len(raw)==member.size==row['bytes'] and sha(raw)==row['sha256'] and member.mode==row['mode']
 assert seen==set(manifest)|{'metadata-members.json'}
 for name,path in sources.items():
  raw,mode=read(path);row=manifest[name];assert len(raw)==row['bytes'] and sha(raw)==row['sha256'] and mode==row['mode']
 packed=archive.read_bytes()
 bundle=dict(schema='heptatorch.mixed-ownership-v1.diagnostic-metadata-archive.v1',
  status='COMPLETE_SELECTED_METADATA_ROUNDTRIP',archive=dict(path=str(archive.relative_to(ROOT)),bytes=len(packed),sha256=sha(packed)),
  manifest_sha256=sha(manifest_raw),original_files=len(sources),original_bytes=sum(x['bytes'] for x in manifest.values()),
  bytes_modes_sizes_sha256_roundtrip=True,source_unchanged_after_roundtrip=True,
  full_native_streams_and_owner_archive_claimed=False,
  complete_raw_execution_directory=str(scan),native_qualification='FAIL',full1092_qualification=False)
 dump(DEST/'bundle.json',bundle)
 scope=dict(schema='heptatorch.mixed-ownership-v1.source-and-failure-publication.v1',
  status='DIAGNOSTIC_COMPLETED_NATIVE_GATE_STILL_FAILS',source_sha256=report['source_sha256'],
  native_sha256=report['native_sha256'],actual_cases=244,individual_full_case_passes=174,full_case_failures=70,
  root_version_failures=22,root_version_failures_fixed=0,retained_second_round_stride_failures=48,
  metadata_error_distribution=summary['metadata_classes'],
  failed_observation_logical_numeric_failures=0,failed_observation_physical_numeric_failures=0,
  all244_backward_assertions_passed=False,original1092_qualified=False,
  diagnostic_process_exit0_is_not_native_gate_PASS=True,
  intermediate_reference_counts_observed=False,
  actual_reference_rows_identical_to_original=True,
  native_execution_directory=str(scan),full_pytorch_rewrite_complete=False)
 dump(DEST/'qualification-scope.json',scope)
 resource_status=dict(schema='heptatorch.mixed-resource.premeasurement-status.v1',
  status='SOURCES_AND_15_RECORDED_OS_NEGATIVE_CONTROLS_ONLY',
  resource_candidate_not_yet_sealed=True,resource_native_execution_performed=False,
  resource_numeric_or_OOM_qualification=False,original1092_qualification_transferred=False,
  controls_report_sha256='1c99ed179fd2ddf5feba4795bc2d581a32a2a085ad9b89a3662088f162d66214',
  prior_FileNotFoundError_preserved=True,
  pressure_requires_successful_real_allocations_and_status3=True,full_pytorch_rewrite_complete=False)
 dump(RESOURCE/'evidence/PREMEASUREMENT_STATUS.json',resource_status)
 (OWN/'RESULTS_V1.md').write_text(
  '# Ownership v1: unchanged mixed diagnostic failures\n\n'
  'The actual 244-case scan completed, with 174 complete individual cases passing and 70 cases failing the unchanged original metadata predicates. This is a diagnostic completion, not a successful native qualification and not a completed 1,092-case gate.\n\n'
  'All 22 first-root-gradient Version failures remain: native Version 0 versus reference 1 in eight cases, 2 in five, 3 in eight, and 4 in one. Zero of these 22 failures were closed. The other 48 failures remain second-round retained-gradient strides [3, 3, 1] versus reference [3, 6, 1].\n\n'
  'The recorded failed observations separately passed the original logical and physical numerical comparator. That does not establish later, unexecuted assertions in those cases. The original reference rows are byte-identical across the old and ownership-v1 scans.\n\n'
  'Complete case8 Owner snapshots at public wire boundaries are byte-identical before and after backward across the candidates. The topology is root node2, Tanhshrink node6 with two root edges, and Softsign node7 with two node6 edges. Final cleanup has cleared incoming and private caches. No intermediate incoming holds or Storage refcounts were observed, and no such claim is made.\n\n'
  'The complete original producer/reader byte inverse and explicit candidate identity are retained in candidate-derivation.json. The selected full diagnostic metadata, full failure analysis and complete boundary-topology report are preserved byte-for-byte in evidence/diagnostic244-v1/original-diagnostic-metadata.tar.xz, with each original size, mode and SHA recorded and verified after extraction. Full native streams and Owner archives remain in the actual remote execution directory named in the bundle.\n\n'
  'The separate mixed_resource package is published as source and recorded-OS preflight work only. Its 15 refusal controls are not native OOM qualification. Actual candidate binding, complete 1,092-case qualification, real added OOM execution and independent replay remain separate gates.\n')
 paths=[]
 for base in (OWN,RESOURCE):
  for path in sorted(base.rglob('*')):
   if path.is_file():paths.append(path)
 paths.append(ROOT/'tools/current_runtime/integrated_activation1052_mixed/evidence/rebind_candidate.py')
 for path in [OWN/'evidence/publication-submission-v1.json']:
  assert path not in paths and not path.exists()
 records=[]
 for path in paths:
  raw,mode=read(path);records.append(dict(path=str(path.relative_to(ROOT)),bytes=len(raw),sha256=sha(raw),mode=mode,
   git_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()))
 submission=dict(schema='heptatorch.mixed-ownership-v1.source-failure-submission.v1',files=records,
  source_and_failed_evidence_only=True,native_qualification_transferred=False)
 raw=dump(OWN/'evidence/publication-submission-v1.json',submission)
 print(json.dumps(dict(files=len(records),bytes=sum(r['bytes'] for r in records),
  submission_sha256=sha(raw),submission_path=str(OWN/'evidence/publication-submission-v1.json'),
  metadata_archive=bundle['archive'],scope=scope),sort_keys=True),flush=True)
if __name__=='__main__':main()

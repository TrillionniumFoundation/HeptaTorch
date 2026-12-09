from pathlib import Path
import base64,hashlib,json,lzma,subprocess,sys,time
B=Path('/home/qq/heptatorch-cbbf7222-20261208');D=B/'development/tools/current_runtime/hard_sigmoid_swish_layout_f32';P=B/'hard-activation-layout-f32-source-publication-v1';a=json.load(sys.stdin);P.mkdir(exist_ok=False)
sha=lambda b:hashlib.sha256(b).hexdigest();files=[];prefix='tools/current_runtime/hard_sigmoid_swish_layout_f32/';evidence=prefix+'evidence/layout-v1-20261209/'
def put(relative,raw,repository_path=None):
 p=P/relative;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(raw)
 files.append(dict(path=relative,repository_path=repository_path or evidence+relative,bytes=len(raw),sha256=sha(raw),git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest(),mode='100644'))
def jsonbytes(v):return (json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
for row in a['source_files']:
 p=D/row['path'];raw=p.read_bytes();assert not p.is_symlink() and len(raw)==row['bytes'] and sha(raw)==row['sha256'];put('sources/'+row['path'],raw,prefix+row['path'])
reports=[]
def capsule(name,path,media='application/json'):
 raw=path.read_bytes();assert len(raw)==path.stat().st_size and sha(raw)==sha(path.read_bytes())
 z=lzma.compress(raw,format=lzma.FORMAT_XZ,check=lzma.CHECK_SHA256,preset=6);encoded=base64.b64encode(z);parts=[]
 for i,start in enumerate(range(0,len(encoded),49152)):
  rel='payloads/'+name+'.part-%03d.b64'%i;part=encoded[start:start+49152];put(rel,part);parts.append(dict(path=rel,bytes=len(part),sha256=sha(part)))
 value=json.loads(raw) if media=='application/json' else {}
 reports.append(dict(name=name,media_type=media,raw_bytes=len(raw),raw_sha256=sha(raw),original_status=value.get('status') if isinstance(value,dict) else None,xz_bytes=len(z),xz_sha256=sha(z),base64_bytes=len(encoded),base64_sha256=sha(encoded),parts=parts,original_path=str(path)))
S=B/'hard-activation-layout-f32-source-v1'
capsule('complete-source-projection.json',S/'projection.json');capsule('complete-source-manifest.json',S/'source/manifest.json');capsule('complete-aggregate.hepta',S/'aggregate.hepta','text/x-hepta-hia')
for row in json.loads((S/'source/manifest.json').read_bytes())['units']:capsule('complete-unit-'+row['name'].replace('_','-')+'.hepta',S/'source'/row['path'],'text/x-hepta-hia')
capsule('complete-first-cold-build.json',B/'hard-activation-layout-f32-build-v1-cold1/native/build.json');capsule('complete-second-cold-build.json',B/'hard-activation-layout-f32-build-v1-cold2/native/build.json');capsule('complete-physical-two-cold-readback.json',B/'hard-activation-layout-f32-two-cold-readback-v1/report.json')
for label,path in [('source-build-v1',B/'hard-activation-layout-f32-source-build-v1'),('two-cold-readback-v1',B/'hard-activation-layout-f32-two-cold-readback-v1')]:
 for p in sorted(path.iterdir()):
  if p.is_file() and p.name!='report.json':put('process-records/'+label+'/'+p.name,p.read_bytes())
manifest=dict(schema='heptatorch.lossless-build-source-capsule.v1',reports=reports,qualification_performed_by_capsule_reader=False,full_native_raw_included=False);raw=jsonbytes(manifest);put('artifact-capsule.json',raw);pin=sha(raw)
put('readback_artifacts.py',a['reader'].encode());put('terminal-jobs.json',jsonbytes(a['statuses']));put('package_sources.py',a['recipe'].encode());put('package-input.json',jsonbytes({k:v for k,v in a.items() if k!='recipe'}))
scope=dict(schema='heptatorch.hard-activation-layout-source-build-publication.v1',status='PASS_SOURCE_AND_TWO_COLD_PHYSICAL_BUILD_ADMISSION_ONLY',functions=979,units=21,wire_codes=[65543,65544],graph_codes=[64,65],source_sha256='96df054b083da006fee88bf0a81d9d5f02c2171b8583c12a788ec489826453d8',native_sha256='2ddf095f67e6b4986d8a4cb4d97d93f26658dcb5ad13917345fac142b5258103',original972_functions_unchanged=967,whole979_to978_and972_source_inverse_verified=True,full_aggregate_and_all21_unit_source_bytes_included=True,complete_cold_build_reports_included=True,complete_physical_two_cold_readback_included=True,all44_physical_output_bytes_equal_and_independent=True,numerical_qualification_performed=False,full_pytorch_rewrite_complete=False,original978_full1044_actual_status='FAILED_NATIVE_STRIDE_MISMATCH',original978_failed_case='kind-00000000-layout-22-grad-0',original978_shape=[2,1,3],original978_actual_strides=[3,1,1],original_Torch_strides=[3,3,1],original_failed_process_and_stderr_preserved=True,original_failed_prefix_complete_raw_not_included=True,successor_live_1044_status='LAUNCHED_NOT_CLAIMED_PASS',successor_live_job_id='1a25985d58f-e37d-21266',original67_assert_ASTs_unchanged=True,original38_controls_retained=True,arithmetic_capture_added=5,complete_predicate_replay_implemented=False,omitted_raw_artifacts=['compiled object bodies','ELF executable bodies','compiler and linker executable bodies','external unchanged original393 source input snapshots','full failed978 and active979 numerical process records'],actual_reference_commit='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e',declaration_target_commit='31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457')
put('scope.json',jsonbytes(scope))
put('README.md',("""# Native Hard activations: TensorIterator layout successor

The original978 HIA image actually failed the live1044 qualification at `kind-00000000-layout-22-grad-0`: shape `[2,1,3]` produced native strides `[3,1,1]` while the pinned real Torch returned `[3,3,1]`. The original process exited1 normally after33.207959 seconds; it was not a timeout. Its source, complete process report and stderr remain unchanged in history. The aborted observation did not produce a complete capture manifest or complete1044 report.

This independent979 source retains the original967 unaffected972 functions byte for byte. Relative to the original978 component it adds one HIA layout function and changes one forward call. Complete979-to978 and979-to972 source inverses are verified. No shared numerical helper changes. The source follows the pinned real TensorIterator allocation priority: contiguous, rank4 Channels Last, nonoverlapping dense input strides, then general signed wrapped F32 byte-stride ordering. The full official TensorIterator.cpp and Activation meta source are included with the original license.

Two independent21-object cold builds and the complete original generic physical build reader succeeded. All44 aggregate/source/object/ELF output files were read in full, compared byte for byte and checked for independent physical identity. This publication includes the full aggregate and21 source units, complete source projection and manifest, both full build reports and the full independent two-cold report. Objects, native/tool executables and the external393 predecessor input snapshots are not embedded.

The1044-case observer successor preserves all67 original assertion ASTs, all38 original controls and the exact matrix. It captures the original four real add_(1.0) mutations and one real fanout addition, and can retain an explicitly FAILED_CAPTURE_PREFIX after an exception. The actual979 live qualification was launched separately; no numerical PASS or complete predicate replay is claimed here. The existing serialized-record reader still states its narrower verification scope.

Restore every complete stored source/report entity without executing Torch, a compiler or native code:

    python -I -S -B readback_artifacts.py --directory . --expected-manifest-sha256 """+pin+""" --output restored

The portable reader checks one complete XZ stream per entity and restores exact original bytes. Full PyTorch closure remains HOLD.
""").encode())
argv=[sys.executable,'-I','-S','-B',str(P/'readback_artifacts.py'),'--directory',str(P),'--expected-manifest-sha256',pin];t=time.monotonic();r=subprocess.run(argv,capture_output=True);put('portable-readback.stdout',r.stdout);put('portable-readback.stderr',r.stderr);process=dict(argv=argv,exit_code=r.returncode,elapsed_seconds=time.monotonic()-t,stdout_EOF=True,stderr_EOF=True,stdout_bytes=len(r.stdout),stderr_bytes=len(r.stderr),stdout_sha256=sha(r.stdout),stderr_sha256=sha(r.stderr));put('portable-readback-process.json',jsonbytes(process));assert r.returncode==0 and not r.stderr
for row in a['source_files']:assert sha((D/row['path']).read_bytes())==row['sha256']
index=dict(source_root=str(P),files=files,scope=scope,artifact_manifest_sha256=pin,restored_entities=len(reports),restored_bytes=sum(x['raw_bytes'] for x in reports),portable_readback_process=process);raw=jsonbytes(index);(B/'hard-activation-layout-f32-source-publication-v1-index.json').write_bytes(raw)
print(json.dumps(dict(status='PASS_COMPLETE_SOURCE_REPORT_PACKAGE_ONLY',files=len(files),bytes=sum(x['bytes'] for x in files),index_bytes=len(raw),index_sha256=sha(raw),entities=len(reports),restored_bytes=index['restored_bytes'],output=str(P)),sort_keys=True),flush=True)

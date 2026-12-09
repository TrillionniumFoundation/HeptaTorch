from pathlib import Path
import base64,hashlib,json,lzma,subprocess,sys,time
B=Path('/home/qq/heptatorch-cbbf7222-20261208');D=B/'development/tools/current_runtime/shrink_activations_f32';P=B/'shrink-activations-f32-source-publication-v1';a=json.load(sys.stdin);P.mkdir(exist_ok=False)
sha=lambda b:hashlib.sha256(b).hexdigest();files=[];prefix='tools/current_runtime/shrink_activations_f32/';evidence=prefix+'evidence/native-v2-20261209/'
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
S=B/'shrink-activations-f32-source-v2'
capsule('complete-source-projection.json',S/'projection.json');capsule('complete-source-manifest.json',S/'source/manifest.json');capsule('complete-aggregate.hepta',S/'aggregate.hepta','text/x-hepta-hia')
for row in json.loads((S/'source/manifest.json').read_bytes())['units']:capsule('complete-unit-'+row['name'].replace('_','-')+'.hepta',S/'source'/row['path'],'text/x-hepta-hia')
capsule('complete-first-cold-build.json',B/'shrink-activations-f32-build-v2-cold1/native/build.json');capsule('complete-second-cold-build.json',B/'shrink-activations-f32-build-v2-cold2/native/build.json');capsule('complete-physical-two-cold-readback.json',B/'shrink-activations-f32-two-cold-readback-v1/report.json')
for label,path in [('source-build-v2',B/'shrink-activations-f32-source-build-v2'),('two-cold-readback-v1',B/'shrink-activations-f32-two-cold-readback-v1')]:
 for p in sorted(path.iterdir()):
  if p.is_file() and p.name!='report.json':put('process-records/'+label+'/'+p.name,p.read_bytes())
manifest=dict(schema='heptatorch.lossless-build-source-capsule.v1',reports=reports,qualification_performed_by_capsule_reader=False,full_native_raw_included=False);raw=jsonbytes(manifest);put('artifact-capsule.json',raw);pin=sha(raw)
put('readback_artifacts.py',a['reader'].encode());put('terminal-jobs.json',jsonbytes(a['statuses']));put('package_sources.py',a['recipe'].encode());put('package-input.json',jsonbytes({k:v for k,v in a.items() if k!='recipe'}))
scope=dict(schema='heptatorch.shrink-activation-source-build-publication.v1',status='PASS_SOURCE_AND_TWO_COLD_PHYSICAL_BUILD_ADMISSION_ONLY',functions=978,units=21,wire_codes=[65546,65547],graph_codes=[67,68],source_sha256='3eaee2fc7653afa2b36b67a8cfd90c1b98d1324074dbadd8b05fc9966f9a4d54',native_sha256='23257b8d53a6e8d94a282636d859539ab815746ca0e9814c8a3d05adb5a2f5db',original972_functions_unchanged=967,whole_source_inverse_verified=True,full_aggregate_and_all21_unit_source_bytes_included=True,complete_cold_build_reports_included=True,complete_physical_two_cold_readback_included=True,all44_physical_output_bytes_equal_and_independent=True,numerical_qualification_performed=False,full_pytorch_rewrite_complete=False,omitted_raw_artifacts=['compiled object bodies','ELF executable bodies','compiler and linker executable bodies','external unchanged original393 source input snapshots'],initial_unexecuted_source_revision_preserved=True,actual_reference_commit='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e',declaration_target_commit='31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457',upstream_CPU_and_meta_Activation_identical_at_both_pins=True)
put('scope.json',jsonbytes(scope))
put('README.md',('''# Native F32 Hardshrink and Softshrink: source and two cold builds

The HIA implementation adds public command-3 selectors 65546/65547 and graph operations 67/68 over the exact frozen972 runtime. The parameter is the original binary64 lambda word in `(3, selector, input_handle, lambda_word)`. The complete978 source changes five existing functions and retains all other967 byte for byte. New runtime arithmetic, dispatch, parameter admission and backward paths execute native HIA; they do not call Python or Torch.

Hardshrink keeps the checked original binary64-to-F32 parameter conversion. Softshrink checks the original binary64 lambda against [0,F32max], accepts negative zero, and rejects negative nonzero values even when conversion would underflow to zero. The kernels explicitly preserve fixed upstream scalar/vector distinctions for negative zero, raw NaN forward selection and masked backward NaNs. The reference CPU and meta Activation sources are complete, byte-identical at the distinct target/oracle commits, and accompanied by their license. Numerical equivalence still requires actual execution; this publication does not grant it.

Two actual independent21-object cold builds succeeded. The original generic complete-build reader is unchanged. Its explicit successor checked all44 complete source/object/ELF files for equality and independent physical identity, both full22-process records, all original inputs, and the complete978-to972-to800 source inverse. The full physical reader also completed under its own authoritative durable job.

This portion includes the complete aggregate, all21 source units, full projection, full manifest, two full build reports, complete physical two-cold report, source/reader derivations and process records. Compiled objects, native ELF/tool executables and external unchanged original393 snapshots are not embedded. The initial unexecuted boolean-source revision remains in history and receives no build or numerical credit.

Verify exact stored source/report bytes without native or Torch execution:

    python -I -S -B readback_artifacts.py --directory . --expected-manifest-sha256 '''+pin+''' --output restored

This portable reader verifies one complete XZ stream per entity and restores exact original bytes and status fields. It is source/report integrity verification, with no numerical qualification or full PyTorch completion claim.
''').encode())
argv=[sys.executable,'-I','-S','-B',str(P/'readback_artifacts.py'),'--directory',str(P),'--expected-manifest-sha256',pin];t=time.monotonic();r=subprocess.run(argv,capture_output=True);put('portable-readback.stdout',r.stdout);put('portable-readback.stderr',r.stderr);process=dict(argv=argv,exit_code=r.returncode,elapsed_seconds=time.monotonic()-t,stdout_EOF=True,stderr_EOF=True,stdout_bytes=len(r.stdout),stderr_bytes=len(r.stderr),stdout_sha256=sha(r.stdout),stderr_sha256=sha(r.stderr));put('portable-readback-process.json',jsonbytes(process));assert r.returncode==0 and not r.stderr
for row in a['source_files']:assert sha((D/row['path']).read_bytes())==row['sha256']
index=dict(source_root=str(P),files=files,scope=scope,artifact_manifest_sha256=pin,restored_entities=len(reports),restored_bytes=sum(x['raw_bytes'] for x in reports),portable_readback_process=process);raw=jsonbytes(index);(B/'shrink-activations-f32-source-publication-v1-index.json').write_bytes(raw)
print(json.dumps(dict(status='PASS_COMPLETE_SOURCE_REPORT_PACKAGE_ONLY',files=len(files),bytes=sum(x['bytes'] for x in files),index_bytes=len(raw),index_sha256=sha(raw),entities=len(reports),restored_bytes=index['restored_bytes'],output=str(P)),sort_keys=True),flush=True)

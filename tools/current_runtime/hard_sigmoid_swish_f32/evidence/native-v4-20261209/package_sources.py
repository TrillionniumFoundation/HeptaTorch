from pathlib import Path
import base64,hashlib,json,lzma,sys,subprocess,time
B=Path('/home/qq/heptatorch-cbbf7222-20261208');D=B/'development/tools/current_runtime/hard_sigmoid_swish_f32';P=B/'hard-sigmoid-swish-f32-source-publication-v1';a=json.load(sys.stdin);P.mkdir(exist_ok=False);sha=lambda b:hashlib.sha256(b).hexdigest();files=[]
prefix='tools/current_runtime/hard_sigmoid_swish_f32/'
def put(relative,raw,repository_path=None):
 p=P/relative;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(raw)
 files.append(dict(path=relative,repository_path=repository_path or prefix+'evidence/native-v4-20261209/'+relative,bytes=len(raw),sha256=sha(raw)))
def jsonbytes(value):return (json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
for p in sorted(D.rglob('*')):
 if not p.is_file():continue
 assert not p.is_symlink()
 rel=p.relative_to(D).as_posix()
 if '__pycache__' in p.parts:continue
 raw=p.read_bytes();put('sources/'+rel,raw,prefix+rel)
reports=[]
def capsule(name,path,media='application/json'):
 raw=path.read_bytes();before=path.stat();assert sha(raw)==sha(path.read_bytes()) and len(raw)==before.st_size
 compressed=lzma.compress(raw,format=lzma.FORMAT_XZ,check=lzma.CHECK_SHA256,preset=6);encoded=base64.b64encode(compressed);parts=[]
 for index,start in enumerate(range(0,len(encoded),49152)):
  rel='payloads/'+name+'.part-%03d.b64'%index;part=encoded[start:start+49152];put(rel,part);parts.append(dict(path=rel,bytes=len(part),sha256=sha(part)))
 value=json.loads(raw) if media=='application/json' else {}
 reports.append(dict(name=name,media_type=media,raw_bytes=len(raw),raw_sha256=sha(raw),original_status=value.get('status') if isinstance(value,dict) else None,xz_bytes=len(compressed),xz_sha256=sha(compressed),base64_bytes=len(encoded),base64_sha256=sha(encoded),parts=parts,original_path=str(path)))
S=B/'hard-sigmoid-swish-f32-source-v4'
capsule('complete-source-projection.json',S/'projection.json')
capsule('complete-source-manifest.json',S/'source/manifest.json')
capsule('complete-aggregate.hepta',S/'aggregate.hepta','text/x-hepta-hia')
for row in json.loads((S/'source/manifest.json').read_bytes())['units']:
 capsule('complete-unit-'+row['name'].replace('_','-')+'.hepta',S/'source'/row['path'],'text/x-hepta-hia')
capsule('complete-first-cold-build.json',B/'hard-sigmoid-swish-f32-build-v4-cold1/native/build.json')
capsule('complete-second-cold-build.json',B/'hard-sigmoid-swish-f32-build-v4-cold2/native/build.json')
capsule('complete-physical-two-cold-readback.json',B/'hard-sigmoid-swish-f32-two-cold-readback-v1/report.json')
capsule('initial-known-payload-gap-build.json',B/'hard-sigmoid-swish-f32-build-v1/native/build.json')
capsule('historical-ssa-compiler-failure-build.json',B/'hard-sigmoid-swish-f32-build-v3-cold1/native/build.json')
for label,path in [('source-preflight-v1',B/'hard-sigmoid-swish-f32-source-preflight-v1'),('source-build-v3',B/'hard-sigmoid-swish-f32-source-build-v3'),('source-build-v4',B/'hard-sigmoid-swish-f32-source-build-v4'),('two-cold-readback-v1',B/'hard-sigmoid-swish-f32-two-cold-readback-v1')]:
 for p in sorted(path.iterdir()):
  if p.is_file() and p.name!='report.json':
   put('process-records/'+label+'/'+p.name,p.read_bytes())
for label,path in [('source-interface-v1',B/'hard-sigmoid-swish-f32-source-history-v1'),('math-before-payload-fix-v1',B/'hard-sigmoid-swish-f32-math-history-v1'),('math-compiler-failure-v3',B/'hard-sigmoid-swish-f32-math-history-v3-compiler-failure')]:
 for p in sorted(path.rglob('*')):
  if p.is_file():put('history/'+label+'/'+p.relative_to(path).as_posix(),p.read_bytes())
manifest=dict(schema='heptatorch.lossless-build-source-capsule.v1',reports=reports,qualification_performed_by_capsule_reader=False,full_native_raw_included=False)
raw=jsonbytes(manifest);put('artifact-capsule.json',raw);pin=sha(raw)
put('readback_artifacts.py',a['reader'].encode());put('terminal-jobs.json',jsonbytes(a['statuses']))
scope=dict(schema='heptatorch.hard-activation-source-build-publication.v1',status='PASS_SOURCE_AND_TWO_COLD_PHYSICAL_BUILD_ADMISSION_ONLY',functions=978,units=21,wire_codes=[65543,65544],graph_codes=[64,65],source_sha256='c0321ac4e9c03f3bd9be5b36c454b4fa94d7cbe15137e3f9fb67d9480e339cfe',native_sha256='de31d30035417d8800f3f327d1fac8db23c421d485b884e6f710a07fbe1f539a',original972_functions_unchanged=967,whole_source_inverse_verified=True,full_aggregate_and_all21_unit_source_bytes_included=True,complete_cold_build_reports_included=True,complete_physical_two_cold_readback_included=True,all44_physical_output_bytes_equal_and_independent=True,numerical_qualification_performed=False,full_pytorch_rewrite_complete=False,omitted_raw_artifacts=['compiled object bodies','ELF executable bodies','compiler and linker executable bodies','external unchanged original393 source input snapshots'],historical_failures_preserved=['incorrect initial expected-build source admission','SSA duplicate name compiler refusal'],initial_native_build_known_nan_payload_gaps_preserved=True,actual_reference_commit='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e',declaration_target_commit='31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457')
put('scope.json',jsonbytes(scope))
put('README.md',('''# Native F32 Hardsigmoid and Hardswish: source and two cold builds

The native implementation adds wire selectors 65543/65544 and graph operations 64/65 over the exact frozen972 runtime. The complete978 source changes five existing function bodies and retains the other967 byte for byte. All new operation logic is HIA; no Torch or Python numeric implementation is called by the native runtime.

Two actual independent21-object cold builds succeeded. The original generic complete-build reader was reused unchanged, and the additional reader checked44 complete source/object/ELF files for byte equality and independent file identity, both full22-process records, and the full978-to972-to800 source inverse. This publication grants source/build credit only; no Hardsigmoid/Hardswish numerical qualification has run yet.

The complete aggregate, all21 emitted source units, both full build reports, full physical two-cold admission report, actual process records, current source and preserved failed source/build histories are included. Compiled objects, ELF/tool executables and external unchanged original source snapshots are not embedded; their exact identities remain recorded. The first compiled candidate had known NaN payload gaps; the later SSA compiler refusal and all failed process records remain historical failures.

The fixed installed Torch build is d0f2af8b66b20da4baa50644c0cd3f887a2eae2e; the declaration target is31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457. Their complete upstream Activation.cpp bytes are identical, and the original license is retained.

Verify exact stored source/report bytes without native or Torch execution:

    python -I -S -B readback_artifacts.py --directory . --expected-manifest-sha256 '''+pin+''' --output restored

This portable verification checks exact bytes and preserves original status words. It does not rerun numerical qualification.
''').encode())
argv=[sys.executable,'-I','-S','-B',str(P/'readback_artifacts.py'),'--directory',str(P),'--expected-manifest-sha256',pin];start=time.monotonic();r=subprocess.run(argv,capture_output=True);put('portable-readback.stdout',r.stdout);put('portable-readback.stderr',r.stderr);receipt=dict(argv=argv,exit_code=r.returncode,elapsed_seconds=time.monotonic()-start,stdout_EOF=True,stderr_EOF=True,stdout_bytes=len(r.stdout),stderr_bytes=len(r.stderr),stdout_sha256=sha(r.stdout),stderr_sha256=sha(r.stderr));put('portable-readback-process.json',jsonbytes(receipt));assert r.returncode==0 and not r.stderr
index=dict(source_root=str(P),files=files,scope=scope,artifact_manifest_sha256=pin,restored_entities=len(reports),restored_bytes=sum(x['raw_bytes'] for x in reports),portable_readback_process=receipt)
index_raw=jsonbytes(index);(B/'hard-sigmoid-swish-f32-source-publication-v1-index.json').write_bytes(index_raw)
print(json.dumps(dict(status='PASS_COMPLETE_SOURCE_REPORT_PACKAGE_ONLY',files=len(files),bytes=sum(x['bytes'] for x in files),index_bytes=len(index_raw),index_sha256=sha(index_raw),entities=len(reports),restored_bytes=index['restored_bytes'],output=str(P)),sort_keys=True),flush=True)

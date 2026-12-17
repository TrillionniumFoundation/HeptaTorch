#!/usr/bin/env python3
"""Independent source-only review of the retained-bootstrap linker CI."""
import ast,gzip,hashlib,io,json,lzma,os,stat,tarfile,types,zlib
from pathlib import Path,PurePosixPath
ROOT=Path('/dev/shm/root-heptatorch-recovery-c10d-v5')
REPO=ROOT/'ci-repo'
CI='tools/ci/linker_lookup_hoist_v1/'
OUT=Path(__file__).resolve().parent/'actual-v1'
PINS={
 'bootstrap.py':(3585,'8624652b36f60ebd9bcdcccf490af3a8c6520fcf3c78a39aeba08d0aa9d0dac6'),
 'build.py':(10308,'df924af0293345980ea81716f7b250a1859f6b0c6eb86bd88e0f3a249fc6d3ac'),
 'build_bootstrap.py':(10665,'dba1d43785da7b8a923b743e100958618a4b5dceb410a9f43f0cced842e8d5d9'),
 'derive_bootstrap_builder.py':(4173,'773f5c02b0282ffb37a3bc398b75a8e0659e5a5944f7ceb5577e78eb8e68dbff'),
 'ci-inputs.json':(4095,'5a5d46326c022a56af331f23c8966a20e8f92550c952a9f719f00274bc6b3724'),
 'run.py':(11407,'38ab74bfba353d50280434efd7965d052bcfdb7282da94373f4a8f2dd3373403'),
}
FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
def need(ok,why):
 if not ok:raise AssertionError(why)
def ident(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(path):
 path=Path(path);before=path.lstat();raw=path.read_bytes();after=path.lstat()
 need(stat.S_ISREG(before.st_mode)and all(getattr(before,k)==getattr(after,k)for k in FIELDS),'complete stable regular source')
 return raw,dict(**ident(raw),physical={k:getattr(after,k)for k in FIELDS})
def module(label,raw,path):
 m=types.ModuleType(label);m.__file__=str(path);exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
def save(path,value):path.write_text(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n')
def main():
 OUT.mkdir(parents=True,exist_ok=False);sources={};physical={}
 for n,pin in PINS.items():
  raw,fact=read(REPO/CI/n);need((len(raw),ident(raw)['sha256'])==pin,'complete independent primary pin '+n)
  sources[CI+n]=raw;physical[str(REPO/CI/n)]=fact
 lock=json.loads(sources[CI+'ci-inputs.json']);need(len(lock['files'])==21,'complete fixed input census')
 for n,pin in lock['files'].items():
  rel=PurePosixPath(n);need(str(rel)==n and not rel.is_absolute()and '..'not in rel.parts,'canonical source path')
  raw,fact=read(REPO/n);need(ident(raw)==pin,'whole locked source '+n);sources[n]=raw;physical[str(REPO/n)]=fact
 for n,b in sources.items():
  if n.endswith('.py'):ast.parse(b,filename=n)
 derive=module('independent_hoist_derivation',sources[CI+'derive_bootstrap_builder.py'],REPO/CI/'derive_bootstrap_builder.py')
 new,proof=derive.derive(sources[CI+'build.py']);need(new==sources[CI+'build_bootstrap.py'],'whole actual derived builder equality')
 need(proof==json.loads(sources[CI+'builder-derivation.json']),'whole stored derivation equality')
 restored=new
 for e in reversed(proof['changes']):
  a,b=e['before'].encode(),e['after'].encode();need(restored.count(b)==1,'unique independent inverse adaptation');restored=restored.replace(b,a,1)
 need(restored==sources[CI+'build.py'],'entire independent original-builder inverse')
 oldblock=sources[CI+'build.py'].split(b'        products = {}',1)[1].split(b'        report.update(',1)[0]
 newblock=new.split(b'        products = {}',1)[1].split(b'        report.update(',1)[0]
 need(newblock==oldblock,'entire native loop exact')
 need(oldblock.count(b'audit.native(')==2 and oldblock.count(b', 120)')==2,'two original compile/link calls per two-source loop')
 need(b'for name, source in (("parent", parent), ("candidate", candidate)):'in oldblock,'exact four-native process population')
 capsule=sources[CI+'inputs/bootstrap/bootstrap.tar.xz'];reader=lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
 unpacked=reader.decompress(capsule,max_length=8<<20);need(reader.eof and not reader.unused_data,'full bounded one XZ stream')
 members={};tar_rows=[]
 with tarfile.open(fileobj=io.BytesIO(unpacked),mode='r:')as t:
  rows=t.getmembers();need(len(rows)==12,'all twelve bootstrap members')
  for r in rows:
   n=PurePosixPath(r.name);need(str(n)==r.name and not n.is_absolute()and '..'not in n.parts and '\\'not in r.name and r.isfile()and r.mode==0o400 and r.name not in members,'full canonical regular bootstrap namespace')
   b=t.extractfile(r).read();need(len(b)==r.size,'full tar member');members[r.name]=b;tar_rows.append(dict(path=r.name,mode=r.mode,**ident(b)))
 manifest=json.loads(members['manifest.json']);need(members['manifest.json']==sources[CI+'inputs/bootstrap/manifest.json'],'internal external manifest bytes exact')
 need(set(manifest['files'])|{'manifest.json'}==set(members),'no missing or extra capsule files')
 historic=json.loads(members['provenance/archive-readback.json']);inv=historic['inventory']
 need(len(inv)==582 and historic['status']=='PASS_ALL_582_ORIGINAL_MEMBERS'and historic['new_native_processes']==0 and historic['historical_execution_qualification_transferred']is False,'historical full-archive observation scope')
 source_matches=[]
 for n,pin in manifest['files'].items():
  need(ident(members[n])=={k:pin[k]for k in ('bytes','sha256')}and pin['mode']==0o400,'each fixed bootstrap file')
  ancestor=pin['original_member']
  if ancestor is not None:
   need({k:inv[ancestor][k]for k in ('bytes','sha256')}==ident(members[n]),'every original-member exact recorded content')
   source_matches.append(dict(capsule=n,original_member=ancestor,original_mode=inv[ancestor]['mode'],retained_mode=0o400,**ident(members[n])))
 custody=json.loads(members['provenance/original-custody.json'])
 need(set(custody['files'])|{'custody.json'}==set(inv),'all historical custody paths match complete 582 inventory')
 for n,pin in custody['files'].items():
  need(all(pin[k]==inv[n][k]for k in ('bytes','sha256','mode')),'whole historical recorded custody identity')
 aliases={'compiler':['inputs/stack-build/native/stack-module-compiler','cold-a/processes/05-compile-runtime-image16/actual-exe.bin'],
          'bridge':['cold-a/processes/04-link-bootstrap/tool','cold-b/processes/04-link-bootstrap/tool','cold-a/processes/06-link-runtime-image16/actual-exe.bin']}
 for name,paths in aliases.items():
  for p in paths:need({k:inv[p][k]for k in ('bytes','sha256')}==ident(members[name]),'historical complete executable alias '+p)
 need(manifest['compiler_rebuilt']is False and manifest['bridge_rebuilt']is False and manifest['old_physical_execution_not_relabelled']is True,'explicit retained-bootstrap scope')
 runner=module('independent_hoist_ci',sources[CI+'run.py'],REPO/CI/'run.py')
 plan,records,request=runner.source_plan(REPO)
 need(plan['status']=='PASS_FIXED_SOURCE_PLAN_NO_NATIVE_EXECUTION'and plan['fixed_files']==21 and plan['bootstrap_members']==12,'actual source-only plan')
 oldrunner,oldfact=read(ROOT/'run-before-bound-audit.py');physical[str(ROOT/'run-before-bound-audit.py')]=oldfact
 need(ident(oldrunner)==dict(bytes=11418,sha256='d9f3ce94cdddc6289def5977b5d296ffab516350bbee927431e770d4fb23100d'),'exact observed prior runner source')
 before=b'    raw=(repo/CI/"audit.py").read_bytes()';after=b'    raw=records[CI+"audit.py"]'
 need(oldrunner.count(before)==1 and sources[CI+'run.py'].count(after)==1,'one actual audit source-load adjustment')
 need(oldrunner.replace(before,after,1)==sources[CI+'run.py']and sources[CI+'run.py'].replace(after,before,1)==oldrunner,'complete runner one-line forward/inverse')
 request_manifest=json.loads(sources[CI+'inputs/exact-request/manifest.json'])
 compressed=b''.join(sources[CI+'inputs/exact-request/'+r['name']]for r in request_manifest['parts'])
 zr=zlib.decompressobj(16+zlib.MAX_WBITS);independent_request=zr.decompress(compressed,13600077)
 need(zr.eof and not zr.unused_data and not zr.unconsumed_tail,'bounded whole request gzip CRC and EOF')
 independent_request+=zr.flush();need(independent_request==request,'independent whole request reconstruction')
 need(ident(request)==dict(bytes=13600076,sha256='ecf7e1237dae2fa127c9d32a18b2188f496637f4dac1511be256108fa8b5a100'),'exact actual request identity')
 bootstrap=module('independent_bootstrap_admission',sources[CI+'bootstrap.py'],REPO/CI/'bootstrap.py')
 official_files,official_manifest=bootstrap.admit(capsule);need(official_files==members and official_manifest==manifest,'independent complete bootstrap admission match')
 negatives=[]
 def reject(name,action):
  try:action()
  except (AssertionError,ValueError)as e:negatives.append(dict(name=name,rejected=True,reason=str(e)));return
  raise AssertionError('failed to reject '+name)
 reject('capsule whole-byte mutation',lambda:bootstrap.admit(bytes([capsule[0]^1])+capsule[1:]))
 reject('capsule trailing second stream or bytes',lambda:bootstrap.admit(capsule+b'\0'))
 reject('different complete original builder',lambda:derive.derive(sources[CI+'build.py']+b' '))
 changed=dict(records);key=CI+'inputs/exact-request/reversed54.bin.gz.part00';changed[key]=bytes([changed[key][0]^1])+changed[key][1:]
 reject('different exact request part',lambda:runner.request_bytes(REPO,changed))
 for path,fact in physical.items():need(read(path)[1]==fact,'complete physical source before/after '+path)
 report=dict(schema='heptatorch.linker-lookup-hoist.independent-retained-bootstrap-source-review.v1',
 status='PASS_INDEPENDENT_COMPLETE_SOURCE_REVIEW_NO_NATIVE_EXECUTION',source_commit='0cb1a9424f9b1efc536dcd2d622d5deaed011ebf',
 sources=physical,complete21_input_source_plan=plan,whole_original_builder_inverse=True,seven_explicit_builder_edits=len(proof['changes']),
 entire_four_native_build_loop_byte_identical=True,original_compile_link120_second_deadlines_unchanged=True,
 original_exact_request30_second_deadline_unchanged=True,exact_six_benchmark_native_processes_preserved=True,
 new_runner_uses_already_bound_audit_bytes=True,complete_runner_single_line_inverse=True,prior_runner=ident(oldrunner),new_runner=ident(sources[CI+'run.py']),
 all_twelve_bootstrap_members=tar_rows,historical_archive_member_matches=source_matches,historical582_custody_inventory_full_consistency=True,
 bootstrap_compiler_and_bridge_explicitly_retained=True,compiler_rebuilt=False,bridge_rebuilt=False,
 old_archive582_reexecuted_or_rematerialized_by_this_review=False,historical_execution_qualification_transferred=False,
 exact_request=ident(request),negative_controls=negatives,all_complete_source_bytes_and_physical_fields_unchanged=True,
 HIA_native_processes_started=0,Torch_processes_started=0,new_native_or_performance_qualification_claimed=False,
 qualifications=['This review validates frozen source, complete inverses, capsule/readback metadata, and original request construction.',
 'The 582-member observation is historical pinned evidence. Only the 12-member retained-bootstrap capsule is fully re-read here.',
 'The new 38ab runner source is reviewed after the root actual pipeline. Its new hosted execution remains separate from the old d9f runner execution.',
 'No arbitrary adversarial concurrent filesystem substitution theorem is claimed; actual Audit binds complete physical and byte identities before and after execution.'])
 save(OUT/'report.json',report)
 save(OUT/'builder-independent-inverse.json',proof)
 print(json.dumps(dict(status=report['status'],fixed_inputs=21,bootstrap_members=12,negative_controls=len(negatives),HIA_native_processes_started=0,report=ident((OUT/'report.json').read_bytes())),sort_keys=True))
if __name__=='__main__':main()

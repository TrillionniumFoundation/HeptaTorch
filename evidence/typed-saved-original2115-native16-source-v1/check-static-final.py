#!/usr/bin/env python3
"""Complete source-only reproduction and bounded negative admission tests."""
from pathlib import Path
import argparse,ast,hashlib,json,os,re,stat,subprocess,sys,tarfile
def need(v,m):
 if not v:raise AssertionError(m)
def pin(raw):
 if isinstance(raw,str):raw=raw.encode()
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def jt(v):return json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n'
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,'ordinary single-link source')
 raw=p.read_bytes();b=p.lstat()
 fields=lambda s:[s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]
 need(fields(a)==fields(b)and len(raw)==a.st_size,'whole stable source')
 return raw,dict(path=str(p.resolve()),**pin(raw),physical=fields(a))
def module(p,name):
 m=type(sys)(name);m.__file__=str(p);sys.modules[name]=m
 exec(compile(Path(p).read_bytes(),str(p),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
def funcs(s):
 lines=s.splitlines(keepends=True)
 return {n.name:''.join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(s).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def literal(s,name):
 n=[n for n in ast.parse(s).body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id==name for t in n.targets)]
 need(len(n)==1,('one literal',name));return ast.literal_eval(n[0].value)
def main():
 ap=argparse.ArgumentParser()
 for n in ('repository','inputs','output'):ap.add_argument('--'+n,type=Path,required=True)
 a=ap.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,'isolated source-only')
 root=a.repository.resolve(strict=True);inputs=a.inputs.resolve(strict=True);out=a.output.absolute()
 need(not out.exists(),'new complete checker outputs');out.mkdir(parents=True)
 base=root/'tools/ci/typed_saved_original2115_native_v1'
 bundle=json.loads(read(inputs/'frozen-inputs.json')[0]);frozen_input=read(inputs/'frozen-inputs.json')[1]
 proof=json.loads(read(root.parent/(root.name+'-derivation.json'))[0])
 for name,want in proof['outputs'].items():need(pin(read(root/name)[0])==want,('whole production',name))
 need(len(proof['outputs'])==11,'complete11 production sources')
 census=module(base/'verify_sources.py','saved2115_actual_source_checker')
 lockraw,_=read(base/'source-lock.json');lock=json.loads(lockraw)
 before=census.capture(root,pin(lockraw)['sha256']);need(len(before['files'])==60,'all60 complete source inputs')
 reverse=0;inverse=json.loads(read(base/'whole-inverse.json')[0])
 for p in inverse['module_derivations']:
  need(pin(p['before'])==p['before_pin']and pin(p['after'])==p['after_pin'],'all transformation endpoints')
  if 'edits'not in p:continue
  s=p['before']
  for e in p['edits']:
   need(s.count(e['before'])==e['count'],'whole forward occurrence');s=s.replace(e['before'],e['after'])
  need(s==p['after'],'whole after body')
  for e in reversed(p['edits']):
   need(s.count(e['after'])==e['count'],'whole inverse occurrence');s=s.replace(e['after'],e['before'])
  need(s==p['before'],'whole original recovered');reverse+=1
 pair=bundle['formal']['tools/ci/typed_saved_original2115_cold_v1/pair.py']['text']
 oldf,newf=funcs(pair),funcs((base/'formal_rebind.py').read_text())
 need(set(oldf)-{'main'}==set(newf)-{'inspect'},'same pair helper population')
 helpers=[n for n in oldf if n!='main']
 for n in helpers:need(oldf[n]==newf[n],('whole unchanged pair helper',n))
 derive=module(base/'derive.py','saved2115_derivation_check')
 cfg,parents,bodies,generation_inputs=derive.inputs()
 need(parents['native_files']==bundle['native_files']and parents['pure_replay']==bundle['pure_replay'],'all18 native parents and original pureV2')
 binding=dict(schema='heptatorch.saved_original2115.original16.execution-binding.v1',state='UNBOUND',
              source=cfg['source'],actual_elf=None,complete_receipts={})
 generated,edits=derive.transform(parents,bodies,binding);need(len(generated)==25,'complete25 derived runtime bodies')
 stage=out/'unbound-derived';stage.mkdir()
 for n,s in generated.items():
  p=stage/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s)
  if n.endswith('.py'):compile(s,n,'exec',dont_inherit=True,optimize=0)
 for n,s in bundle['native_files'].items():
  if n not in ('native/qualify.py','source-manifest.json'):need(generated['native/'+n]==s,('original unchanged native body',n))
 q=generated['native/native/qualify.py'];qold=bundle['native_files']['native/qualify.py']
 need(set(funcs(q))==set(funcs(qold)),'qualifier function set')
 for n,s in funcs(qold).items():
  if n!='bind':need(funcs(q)[n]==s,('entire original qualifier function',n))
 need(literal(q,'ELF')==(None,None)and literal(q,'COLD')==(None,None),'ELF/report not inherited')
 need(literal(q,'SOURCE')==literal(qold,'SOURCE')and literal(q,'INPUTS')==literal(qold,'INPUTS'),'unchanged2115 source and original16 plan')
 pure=generated['pure/replay.py']
 need(funcs(pure)==funcs(bundle['pure_replay'])and literal(pure,'ELF_SHA')is None,'every pureV2 function unchanged')
 manifest=json.loads(generated['native/source-manifest.json'])
 need(len(manifest['files'])==20 and manifest['actual_native']is None,'complete unbound generated source census')
 for n,want in manifest['files'].items():need(pin(generated['native/'+n])==want,('stage source pin',n))
 bridge=module(base/'admission.py','saved2115_unbound_admission_check')
 compare=module(stage/'comparison/compare_saved_original16.py','saved220_comparison_schema_check')
 rejects={}
 for label,call in [('admission',lambda:bridge.bind(out,stage/'native/execution-binding.json')),
  ('verify_existing',lambda:derive.verify_existing(stage)),('comparison',lambda:compare.compare(None,None,None,None,None,None))]:
  try:call()
  except AssertionError as error:rejects[label]=str(error)
  else:raise AssertionError('UNBOUND accepted '+label)
 need(len(rejects)==3,'three real unbound rejection entrances')
 refroot='tools/ci/typed_saved_original220_reference_v1/'
 refpins={}
 for n,r in bundle['raw_reference'].items():
  raw,_=read(root/n);need(raw==r['text'].encode(),'all9 official raw source bodies unchanged');refpins[n]=pin(raw)
 rawplan=bundle['raw_reference'][refroot+'reference/fixed-inputs.json']['text']
 need(rawplan==parents['native_files']['fixed-inputs.json']and pin(rawplan)['bytes']==18487,'whole original shared18487-byte plan')
 plan=json.loads(rawplan);need(len(plan['cases'])==plan['case_count']==16,'all16 unchanged recipes')
 reader=module(root/refroot/'reader/reference_records.py','saved220_reference_schema_check')
 need(compare.FIELDS==reader.FIELDS and len(compare.FIELDS)==17
      and compare.RELATION_FIELDS==('same_tensor','same_storage','left_version','right_version'),'entire17 and four directed fields')
 observer=module(root/refroot/'reference/reference-observer.py','saved220_observer_plan_only')
 need(observer.recipes()==plan['cases'],'actual original recipe loader, no Torch import or observation')
 roles=(1,1,1,2,3,2,1,0,1,2,2,2,2,2,1,0,1)
 counted=dict(cases=16,checkpoints=304,timeline_snapshots=0,relationships=0,saved_events=128,public_unpacks=80)
 for row in plan['cases']:
  rr=roles+((0,0)if plan['release_order'][row['case_id']]=='saved-last'else(1,0))
  counted['timeline_snapshots']+=sum(rr);counted['relationships']+=sum(x*(x-1)//2 for x in rr)
 need(counted==dict(cases=16,checkpoints=304,timeline_snapshots=392,relationships=160,saved_events=128,public_unpacks=80),'complete original population')
 core=bundle['native_files']['native/original_core.py']
 literals=[n.value for n in ast.walk(ast.parse(core))if isinstance(n,ast.Constant)and isinstance(n.value,str)]
 for label in compare.STATES+compare.TAILS['saved-last']+compare.TAILS['tensor-last']:need(label in literals,('unchanged native state label',label))
 need(compare.EXPECTED_COUNTS['timeline_fields']==392*17 and compare.EXPECTED_COUNTS['relationship_fields']==160*4
      and compare.EXPECTED_COUNTS['saved_snapshot_fields']==96*17 and len(compare.EVENTS)==8
      and len(compare.ACCESSES)==5,'no reduced field/event population')
 need(not compare.exact({'left_version':0,'right_version':1},{'left_version':1,'right_version':0})
      and not compare.exact({'version':0},{'version':1})
      and not compare.exact({'strides':[1,0]},{'strides':[1,1]}),'direction/Version/layout exact comparisons')
 workflow=(root/'.github/workflows/typed-saved-original2115-native16.yml').read_text()
 need(workflow==proof['workflow']['after'],'whole workflow endpoint')
 positions=[m.start()for m in re.finditer(r'^      - name: ',workflow,re.M)]
 header=workflow[:positions[0]];steps=[workflow[x:positions[i+1]if i+1<len(positions)else len(workflow)]for i,x in enumerate(positions)]
 need(len(steps)==24,'all24 complete stages')
 expected_paths=sorted(set(lock['files'])|{'tools/ci/typed_saved_original2115_native_v1/source-lock.json','.github/workflows/typed-saved-original2115-native16.yml'})
 paths=header.split('    paths:\n',1)[1].split('\npermissions:',1)[0].splitlines()
 need(paths==['      - '+n for n in expected_paths]and len(paths)==62,'exact62 consumed/self paths')
 need('branches: [codex/hia-native-20261210-closure]'in header and 'cancel-in-progress: false'in header
      and 'timeout-minutes: 180'in header,'same actual branch and resource/cancellation scope')
 shell=[]
 for i,s in enumerate(steps):
  if '        run: |\n'not in s:continue
  body=''.join(l[10:]if l.startswith('          ')else l for l in s.split('        run: |\n',1)[1].splitlines(keepends=True))
  p=out/('stage-'+str(i).zfill(2)+'.sh');p.write_text(body)
  r=subprocess.run(['/bin/bash','-n',str(p)],capture_output=True,timeout=10)
  need(r.returncode==0,('full shell syntax',i,r.stderr.decode()));shell.append(dict(step=i,body=pin(body),exit_code=r.returncode,stdout=r.stdout.decode(),stderr=r.stderr.decode()))
 def step(prefix):
  found=[(i,s)for i,s in enumerate(steps)if s.startswith('      - name: '+prefix)];need(len(found)==1,('unique step',prefix));return found[0]
 ci,cap=step('Check captured');si,source=step('Formal original');fi,_=step('First39');seci,_=step('Second39')
 pi,_=step('Rebind formal');di,_=step('Bind only');ni,native_step=step('Run all16');pui,_=step('Replay every')
 ii,install=step('Install fixed');ri,collect=step('Collect16');coi,_=step('Compare all')
 need(ci<si<fi<seci<pi<di<ni<pui<ii<ri<coi,'real SOURCE/two39/pair then native/pure then independent official')
 need("!cancelled() && steps.pair.outcome == 'success'"in install
      and "!cancelled() && steps.private_install.outcome == 'success'"in collect,'eligible official runs after native failure')
 need('python3.12 -I -S -B'in native_step and '--only-index'not in native_step,'system interpreter and full16')
 need('--require-hashes'in install and '--no-deps --require-hashes'in install and 'private-reference/bin/python3.12'in workflow,'strict official/private boundary')
 capture=(root/'tests/check_stage_capture.py').read_text()
 need('output.mkdir(parents=True, exist_ok=False)'in capture
      and '--output "$RUNNER_TEMP/typed-saved-original2115-native16-ci/capture-controls"'in cap
      and '--output "$RUNNER_TEMP/typed-saved-original2115-native16-ci/source"'in source,
      'original capture controls really create the required output parent')
 formal=bundle['formal']['.github/workflows/typed-saved-original2115-source-cold.yml']['text']
 need('--output "$RUNNER_TEMP/typed-saved-original2115-source-cold-ci/capture-controls"'in formal
      and '--output "$RUNNER_TEMP/typed-saved-original2115-source-cold-ci/source"'in formal
      and '--path 'not in formal and '        shell: bash\n' in formal,'standalone formal2115 also has valid parent and archive CLI')
 for k,v in lock.items():
  if k.startswith('actual_'):need(v is None,('future result is genuinely unbound',k))
 oldworkflow=(inputs/'generated-v1/.github/workflows/typed-saved-original2115-native16.yml').read_text()
 expected=oldworkflow.replace('python3.12 -I -S -B tools/archive_evidence.py \\\n',
   'python3.12 -I -S -B tools/archive_evidence.py \\\n            --root "runner-temp=$RUNNER_TEMP" --root "workspace=$GITHUB_WORKSPACE" \\\n')
 expected=expected.replace('--path "$RUNNER_TEMP/','--include "runner-temp/').replace('--path "$GITHUB_WORKSPACE/','--include "workspace/')
 for title in ('Preserve all original records and all complete source cold and private bodies','Preserve compact complete original records and exact custody without copying installed member bodies'):
  old='      - name: '+title+'\n        if: always()\n'
  need(expected.count(old)==1,'one archive shell entry');expected=expected.replace(old,old+'        shell: bash\n')
 need(expected==workflow,'whole archive correction changes only the real CLI/shell and preserves every selected absolute path')
 for n in proof['outputs']:
  if n.endswith('.yml'):continue
  need(read(root/n)[0]==read(inputs/'generated-v1'/n)[0],('ten other production bodies unchanged',n))
 oldarchive=[s for s in oldworkflow.split('      - name: ')if 'tools/archive_evidence.py \\\n'in s]
 newarchive=[s for s in steps if 'tools/archive_evidence.py \\\n'in s]
 need(len(oldarchive)==len(newarchive)==2,'two complete archive calls')
 archive_runs=[]
 for ix,(old,new)in enumerate(zip(oldarchive,newarchive)):
  original=re.findall(r'--path "\$(RUNNER_TEMP|GITHUB_WORKSPACE)/([^"]+)"',old)
  selections=re.findall(r'--include "([^"]+)"',new)
  remap={'RUNNER_TEMP':'runner-temp','GITHUB_WORKSPACE':'workspace'}
  need(selections==[remap[label]+'/'+name for label,name in original],'complete ordered evidence selection retained')
  need([n[len('workspace/'):]for n in selections if n.startswith('workspace/')]==expected_paths,'all62 complete source selections')
  need(new.count('        shell: bash\n')==1,'archive runs after capture closes; no self-mutating capture artifact')
  need('--path 'not in new and '--root "runner-temp=$RUNNER_TEMP" --root "workspace=$GITHUB_WORKSPACE"'in new,'actual archival CLI')
  fixture=out/('archive-fixture-'+str(ix));fixture.mkdir()
  roots={n:fixture/n for n in ('runner-temp','workspace')}
  for p in roots.values():p.mkdir()
  expected_files={}
  for i,n in enumerate(selections):
   label,rel=n.split('/',1);p=roots[label]/rel;p.parent.mkdir(parents=True,exist_ok=True)
   raw=('exact-archive-interface-fixture\n'+str(i)+'\n'+n+'\n').encode()
   p.write_bytes(raw);p.chmod(0o600)
   expected_files[n]=dict(bytes=raw,physical=read(p)[1])
  argv=[sys.executable,'-I','-S','-B',str(root/'tools/archive_evidence.py'),'--output',str(fixture/'packed')]
  for n,p in roots.items():argv+=['--root',n+'='+str(p)]
  for n in selections:argv+=['--include',n]
  run=subprocess.run(argv,capture_output=True,timeout=60)
  (fixture/'stdout.txt').write_bytes(run.stdout);(fixture/'stderr.txt').write_bytes(run.stderr)
  need(run.returncode==0,('real original archive CLI',ix,run.stderr.decode()))
  output=fixture/'packed';manifest=json.loads(read(output/'manifest.json')[0])
  need(manifest['requested_inputs']==selections and not manifest['missing_inputs'],'actual full requested selection')
  raw_archive,archive_pin=read(output/'native-evidence.tar')
  need(manifest['archive']['size']==len(raw_archive)and manifest['archive']['sha256']==pin(raw_archive)['sha256'],'actual full tar identity')
  manifest_members={r['path']:r for r in manifest['members']}
  seen=[]
  with tarfile.open(output/'native-evidence.tar','r:')as tar:
   for member in tar:
    need(member.isfile()and member.name not in seen and member.name in expected_files,'all original complete selected fixture files')
    raw=tar.extractfile(member).read()
    want=expected_files[member.name];mr=manifest_members[member.name]
    need(raw==want['bytes']and member.size==len(raw)and member.mode==0o600,'whole member and mode')
    need(mr['size']==len(raw)and mr['sha256']==pin(raw)['sha256']and mr['mode']=='0600','member manifest all fields')
    seen.append(member.name)
  need(seen==selections and set(manifest_members)==set(selections),'whole ordered tar/member census')
  for n,w in expected_files.items():
   label,rel=n.split('/',1);need(read(roots[label]/rel)[1]==w['physical'],'no original fixture mutation')
  archive_runs.append(dict(argv=argv,returncode=run.returncode,stdout=run.stdout.decode(),stderr=run.stderr.decode(),
   selected_count=len(selections),members=seen,archive=archive_pin,manifest=read(output/'manifest.json')[1],
   qualification='real original archive CLI only; synthetic file contents; not product or reference evidence'))
 after=census.capture(root,pin(lockraw)['sha256'])
 need(before==after,'complete source identities and all physical fields unchanged after the source-only checks')
 report=dict(schema='heptatorch.saved_original2115.same_run16.complete_source_check.v1',
   status='PASS_COMPLETE_SOURCE_ONLY_NO_PRODUCT_EXECUTION',
   complete_input=frozen_input,production=proof['outputs'],source_census=before,
   whole_inverse_modules=reverse,unchanged_formal_pair_helpers=helpers,
   derived_files={n:pin(s)for n,s in generated.items()},
   derived_source_count=len(generated),unbound_actual_execution_binding=binding,
   unbound_rejections=rejects,original_native18_whole_unchanged_except_qualifier_and_manifest=True,
   original_qualifier_functions_unchanged_except_bind=True,original_pureV2_functions_all_unchanged=True,
   complete_raw_reference9=refpins,complete_original_plan=pin(rawplan),counts=counted,
   strict_compare_field_counts=compare.EXPECTED_COUNTS,all17_fields=list(compare.FIELDS),
   all_four_directed_relation_fields=list(compare.RELATION_FIELDS),workflow=pin(workflow),
   workflow_steps=len(steps),exact_trigger_paths=expected_paths,shell_checks=shell,
   actual_original_archive_tool=read(root/'tools/archive_evidence.py')[1],
   ordered_archive_selections_preserved=True,archive_cli_fixture_runs=archive_runs,
   capture_parent_creation_verified=True,standalone_formal_parent_and_archive_verified=True,
   forbidden_execution=dict(native=False,Torch=False,compiler=False,linker=False,H=False,CI=False),
   actual_formal_source=None,actual_cold_pair=None,actual_elf=None,actual_native16=None,actual_reference16=None,actual_comparison=None)
 (out/'report.json').write_text(jt(report))
 print(json.dumps(dict(status=report['status'],production=len(proof['outputs']),source_inputs=60,
   derived=len(generated),whole_inverse_modules=reverse,unchanged_formal_pair_helpers=len(helpers),
   shell_checks=len(shell),archive_cli_runs=len(archive_runs),archive_selected_counts=[r['selected_count']for r in archive_runs],
   original_cases=16,expected_snapshots=392,expected_fields=6664,expected_relationships=160,
   real_product_execution=False,report=pin(jt(report))),sort_keys=True))
if __name__=='__main__':main()


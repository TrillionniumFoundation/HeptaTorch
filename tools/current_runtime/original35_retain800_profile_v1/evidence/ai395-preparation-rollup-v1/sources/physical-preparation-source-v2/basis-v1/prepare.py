"""Prepare explicit ai395 physical bindings, preserving every original source and gate."""
import argparse, ast, contextlib, copy, hashlib, io, json, os, stat, sys, types
from pathlib import Path
HERE=Path(__file__).resolve().parent
NS='repository/tools/current_runtime/original35_retain800_profile_v1/'
TARGET='repository/tools/current_runtime/successor_admission/profile.py'
SOURCE=dict(bytes=12564779,sha256='1b15b7fcfa5a5c0196c2fc14c707b818b62d284c49920c9c0fc2f545e70071d0')
PROJECTED=dict(bytes=11423800,sha256='8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2')
NATIVE=dict(bytes=13352960,sha256='b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057')
BUILD_PINS=[dict(bytes=49657,sha256='54803e9359ef508c343e77841e0c671f0a7f0b7e08306749add730cad8cb9f8e'),dict(bytes=49661,sha256='efcc4588d1fda1cd58a91a60500405520f92b2c5962bf9bdeeda9da65ec701bd')]
PAIR=dict(bytes=18803,sha256='91bda2eeb69721e706f0ea344fcd06acbd040146f2219256a4377b0040ef6a2b')
MANIFEST=dict(bytes=5620,sha256='76f6b2bb13bc0de3cf6a8bc0f9240266c2cee8d6d576572cc12c573ca8d4ed5b')
OLD3395='/tmp/HeptaTorch-training-f32-joint3395-paired-H-v1/build/composed/aggregate.hepta'
PARENT3395=dict(bytes=11117635,sha256='fc490a6d79ef389fb86b2fa4ba7a398589ef7931a8bfe0477a0bd8403ea86795')
PARENT3700=dict(bytes=11900763,sha256='e9f1ce5fedf32ec56eedc73687686afeffeee02e78b4f614f9e4d48665b8cb03')
INPUTS={}
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def identity(p):
 s=p.lstat();return{k:getattr(s,k)for k in('st_dev','st_ino','st_size','st_mode','st_nlink','st_mtime_ns','st_ctime_ns')}
def read(p,want=None):
 p=Path(p);before=identity(p);need(p.is_absolute()and p.resolve(strict=True)==p and stat.S_ISREG(before['st_mode'])and before['st_nlink']==1,'ordinary whole physical source '+str(p))
 b=p.read_bytes();need(identity(p)==before and len(b)==before['st_size'],'stable full source')
 if want:need(pin(b)=={k:want[k]for k in('bytes','sha256')},'whole expected source '+str(p))
 row=dict(**pin(b),physical=before)
 need(str(p)not in INPUTS or INPUTS[str(p)]==row,'unchanged repeated preparation input');INPUTS[str(p)]=row
 return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as stream:stream.write(b)
 p.chmod(0o644);need(p.read_bytes()==b,'whole prepared source readback')
def load(p,name):
 raw=read(p);m=types.ModuleType(name);m.__file__=str(p);sys.modules[name]=m;exec(compile(raw,str(p),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
def invoke(p,args,record):
 old=sys.argv;stdout=io.StringIO();stderr=io.StringIO();sys.argv=[str(p),*map(str,args)]
 try:
  with contextlib.redirect_stdout(stdout),contextlib.redirect_stderr(stderr):
   m=load(p,'whole_preparation_'+record.name.replace('-','_'));m.main()
 finally:sys.argv=old
 put(record.with_suffix('.stdout'),stdout.getvalue().encode());put(record.with_suffix('.stderr'),stderr.getvalue().encode())
 need(not stderr.getvalue(),'complete original source preparation stderr')
def derive(before,edits):
 current=before;rows=[]
 for label,a,b in edits:
  a=a.encode();b=b.encode();need(current.count(a)==1,'one exact physical source context '+label)
  current=current.replace(a,b);rows.append(dict(label=label,before=a.decode(),after=b.decode(),count=1))
 inverse=current
 for row in reversed(rows):
  a=row['before'].encode();b=row['after'].encode();need(inverse.count(b)==1,'one exact physical inverse context');inverse=inverse.replace(b,a)
 need(inverse==before,'whole original source independently recovered')
 return current,dict(original=pin(before),derived=pin(current),edits=rows,whole_original_inverse=True)
def tree(root):return{p.relative_to(root).as_posix():read(p)for p in sorted(root.rglob('*'))if p.is_file()}
def source_lock(files,schema):return enc(dict(schema=schema,files=[dict(path=k,**pin(v),mode=0o644)for k,v in sorted(files.items())]))
def install(root,files):
 for k,b in files.items():put(root/k,b)
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for name in('source-basis','fresh','materials','originals','parents','output'):ap.add_argument('--'+name,required=True,type=Path)
 ap.add_argument('--expected-source-lock-sha256',required=True);a=ap.parse_args()
 need(__debug__ and sys.implementation.name=='cpython'and sys.version_info[:2]==(3,12)
      and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'complete original CPython3.12 isolated contract')
 lockraw=read(HERE/'source-lock.json');need(pin(lockraw)['sha256']==a.expected_source_lock_sha256,'entire prepared controller lock');lock=json.loads(lockraw)
 need({q.relative_to(HERE).as_posix()for q in HERE.rglob('*')if q.is_file()}=={r['path']for r in lock['files']}|{'source-lock.json'},'closed complete physical binding source package')
 for row in lock['files']:read(HERE/row['path'],row)
 audit=dict(process_attempts=0,Torch_import_attempts=0)
 def hook(event,args):
  if event.startswith('subprocess')or event in('os.system','os.posix_spawn','os.fork','os.forkpty'):
   audit['process_attempts']+=1;raise RuntimeError('source preparation cannot start a process')
  if event=='import'and args and(str(args[0])=='torch'or str(args[0]).startswith('torch.')):
   audit['Torch_import_attempts']+=1;raise RuntimeError('source preparation cannot import Torch')
 sys.addaudithook(hook)
 source_rows=json.loads(read(HERE/'basis125.json'));need(len(source_rows)==125,'all125 entire original source files')
 need({q.relative_to(a.source_basis).as_posix()for q in a.source_basis.rglob('*')if q.is_file()}=={r['path']for r in source_rows},'complete frozen125 source population')
 out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);os.umask(0o022)
 for row in source_rows:
  b=read(a.source_basis/row['path']);need(len(b)==row['bytes']and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==row['git_blob']
      and stat.S_IMODE((a.source_basis/row['path']).stat().st_mode)==row['mode']==0o644,'all125 exact original Git blobs and modes')
  put(out/'basis'/row['path'],b)
 B=out/'basis';F=a.fresh.absolute();M=a.materials.absolute();O=a.originals.absolute();parents=a.parents.absolute()
 base=M/'restored/actual/build/inputs/build-basis';build=F/'native/build';producer=base/'package/capacity/frozen-builder'
 read(F/'source/aggregate.hepta',SOURCE);read(build/'reachable/aggregate.hepta',PROJECTED);read(build/'native-first/heptatorch',NATIVE)
 read(build/'paired.json',PAIR);read(build/'partition/manifest.json',MANIFEST)
 for side,want in zip(('native-first','native-second'),BUILD_PINS,strict=True):read(build/side/'build.json',want)
 read(parents/'common3700/aggregate.hepta',PARENT3700);read(parents/'original3395/aggregate.hepta',PARENT3395)
 for name,want in [('original-partition.py',dict(bytes=6372,sha256='ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de')),
                   ('partition-inverse.json',dict(bytes=6067,sha256='e58c9fbc8014daacd20f1c5c581a13b0f3651ee039b0dfb5aee61ace476e1b74'))]:
  put(out/'dense-source'/name,read(HERE/'dense-source'/name,want))
 reader_basis=B/'file-readers-source-v1';old_config=read(reader_basis/'preparation/configuration.json');config=json.loads(old_config)
 config['build_root']=str(build);config['producer_root']=str(producer);config['full_source']['path']=str(F/'source/aggregate.hepta')
 config['pair']=PAIR;config['builds']=BUILD_PINS;config['manifest']=MANIFEST
 config['profile'].update(build_directory=str(build/'native-first'),second_build_directory=str(build/'native-second'),source_manifest=str(build/'partition/manifest.json'),
      build_sha256=BUILD_PINS[0]['sha256'],second_build_sha256=BUILD_PINS[1]['sha256'])
 new_config=enc(config);put(out/'reader-configuration.json',new_config)
 invoke(reader_basis/'preparation/prepare_reader.py',['--basis',reader_basis/'preparation/basis','--configuration',out/'reader-configuration.json',
     '--reader',reader_basis/'preparation/read_originals.py','--output',out/'original-readers'],out/'original-reader-preparation')
 files=tree(B/'profile-source-v1');old_files=files.copy();profile=out/'profile-source-v1';ns=profile/NS
 for name,source in [('basis-build.py','tools/current_runtime/original35_retain800_profile_v1/basis-build.py'),
     ('basis-qualification.py','tools/current_runtime/original35_retain800_profile_v1/basis-qualification.py'),
     ('builder_bridge.py','tools/current_runtime/original35_retain800_profile_v1/builder_bridge.py'),('staged-build.py','tools/current_runtime/build.py'),
     ('derived-qualification.py','tools/current_runtime/qualification.py'),('original-reader-inverses.json','whole-file-inverses.json')]:
  files[NS+name]=read(out/'original-readers'/source)
 current=json.loads(files[NS+'current-receipt-reader/current-policy.json'])
 current.update(build_root=str(build),source_root=str(F/'source'),source_package=str(F/'source-package'),basis=str(base),
     original_reader_root=str(out/'original-readers'),original_reader_source_lock_sha256=pin(read(out/'original-readers/source-lock.json'))['sha256'])
 files[NS+'current-receipt-reader/current-policy.json']=enc(current)
 cprefix=NS+'current-receipt-reader/'
 cfiles={k.removeprefix(cprefix):v for k,v in files.items()if k.startswith(cprefix)and k!=cprefix+'source-lock.json'}
 files[cprefix+'source-lock.json']=source_lock(cfiles,'heptatorch.original35.retained800.current-read-source-lock.v1')
 before_template=files[NS+'profile-template.py']
 template,physical_template=derive(before_template,[('explicit new physical location of unchanged complete dense source proof',
     '    dense_source = Path(dense["dense_source_root"])\n','    dense_source = Path(dense["physical_dense_source_root"])\n')])
 files[NS+'profile-template.py']=template
 template_inverse=json.loads(files[NS+'profile-template-inverse.json']);template_inverse['edits'].extend(physical_template['edits']);template_inverse['derived']=pin(template)
 files[NS+'profile-template-inverse.json']=enc(template_inverse)
 policy=json.loads(files[NS+'policy.json']);policy.update(paired=str(build),resource_root=str(build.parent),builds=BUILD_PINS,manifest=MANIFEST)
 dense=policy['dense'];cap=base/'package/capacity'
 dense.update(builder=str(producer),capacity_wrapper=str(cap/'partition.py'),capacity_original=str(producer/'tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py'),
     capacity_inverse=str(cap/'partition-inverse.json'),capacity_before=str(cap/'partition-capacity-before.py'),capacity_budget=str(cap/'object-budget-derivation.json'),
     actual_partition_report=str(build/'partition/partition.json'),physical_dense_source_root=str(out/'dense-source'))
 policy['bridge_files']={k.removeprefix(NS):pin(v)for k,v in sorted(files.items())if k.startswith(NS)and not k.startswith(cprefix)and k!=NS+'policy.json'}
 policy['current_reader_files']={k.removeprefix(cprefix):pin(v)for k,v in sorted(files.items())if k.startswith(cprefix)}
 policy_raw=enc(policy);files[NS+'policy.json']=policy_raw;need(template.count(b'RETAIN800_EXACT_POLICY_SHA256')==1,'original complete policy marker')
 files[TARGET]=template.replace(b'RETAIN800_EXACT_POLICY_SHA256',pin(policy_raw)['sha256'].encode())
 for key,b in files.items():
  if key not in ('publication-manifest.json','source-preparation.json'):put(profile/key,b)
 verifier=load(ns/'derive_profile.py','whole_original_profile_derivation')
 def bind(p,expected=None):
  b=read(p);need(expected is None or pin(b)['sha256']==expected,'whole original source binding');return b
 profile_source_proof=verifier.verify_all(ns,bind,policy_raw)
 files['source-preparation.json']=enc(dict(**profile_source_proof,profile_inverse_edits=len(template_inverse['edits']),capacity_inverse_edits=4,
     explicit_new_physical_dense_source=True,actual_current_pair_admitted=False,original35_qualified=False,same_image_F64_qualified=False))
 put(profile/'source-preparation.json',files['source-preparation.json'])
 pub=json.loads(old_files['publication-manifest.json'])
 pub['files']=[dict(path=k,**pin(v),mode=0o644)for k,v in sorted(files.items())if k!='publication-manifest.json']
 need(len(pub['files'])==42 and set(files)==set(old_files),'all43 original profile source roles preserved')
 files['publication-manifest.json']=enc(pub);put(profile/'publication-manifest.json',files['publication-manifest.json'])
 projection=F/'native-package/projection-package';read(projection/'preflight.py',dict(bytes=10245,sha256='21465e9a813ba326e7a49f4fc9d6ea492816df892ac4e0e222354ce088a74ac4'))
 invoke(projection/'preflight.py',['--source',F/'source/aggregate.hepta','--basis',base,'--canonical-source',M/'restored/actual/build/canonical800.hepta',
     '--expected-source-lock-sha256','7daf46933962929cf76ce912952456d481ce488994afbf8896bbbc9ae9a9bede','--output',out/'source-preflight'],out/'whole-source-preflight')
 callback_files=tree(B/'source-inverse/source-package');old_callback=callback_files['source_inverse.py'];callback=out/'source-inverse'
 aux=out/'callback-originals-repository';aux_ns=aux/'tools/current_runtime/original35_common3700_source_inverse_v1'
 for source,target in [('basis-common3700-source_inverse.py','source_inverse.py'),('basis3395-source_inverse.py','basis3395-source_inverse.py'),('basis-common3700-policy.json','policy.json')]:put(aux_ns/target,callback_files[source])
 for path in ('tools/current_runtime/source/runtime.hepta','tests/common2019_sum_f32_v1/source_binding.py','tests/common2019_sum_f32_v1/source-delta.json'):put(aux/path,read(O/'repository'/path))
 old_callback_policy=callback_files['policy.json'];cp=json.loads(old_callback_policy)
 cp['full3836']['path']=str(F/'source/aggregate.hepta');cp['adapter']['directory']=str(projection)
 cp['preflight'].update(directory=str(out/'source-preflight'),report=pin(read(out/'source-preflight/report.json')),
     projection_report=pin(read(out/'source-preflight/projection/report.json')),inverse=pin(read(out/'source-preflight/projection/inverse.json')))
 cp['builder']['path']=str(producer/'tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py')
 cp['common3700']['path']=str(parents/'common3700/aggregate.hepta');cp['canonical']['path']=str(aux/'tools/current_runtime/source/runtime.hepta')
 for key,name in [('original_callback','source_inverse.py'),('original_basis3395','basis3395-source_inverse.py'),('original_policy','policy.json')]:cp[key]['path']=str(aux_ns/name)
 for key in('parser','delta'):cp[key]['path']=str(aux/('tests/common2019_sum_f32_v1/'+('source_binding.py'if key=='parser'else'source-delta.json')))
 cp['physical_aliases']={OLD3395:dict(path=str(parents/'original3395/aggregate.hepta'),**PARENT3395)}
 cpraw=enc(cp)
 insertion='''    physical_inverse_raw=bound(HERE/"physical-binding-inverse.json")
    physical_inverse=json.loads(physical_inverse_raw)
    original_callback=bound(HERE/"basis-retain800-source_inverse.py","9875e43b6914dd3786cf4ab178d9f99ae142c77e2c481b93bb09a58a0007a007")
    value=bound(Path(__file__).resolve())
    need(pin(original_callback)==physical_inverse["original"] and pin(value)==physical_inverse["derived"],"both complete physical callback source endpoints")
    for edit in reversed(physical_inverse["edits"]):
        before,after=edit["before"].encode(),edit["after"].encode()
        need(value.count(after)==1,"unique whole physical callback inverse context")
        value=value.replace(after,before)
    need(value==original_callback,"every original retained800 callback byte recovered")
    aliases=policy["physical_aliases"]
    need(set(aliases)=={"OLD3395_VALUE"} and aliases["OLD3395_VALUE"]["bytes"]==11117635
         and aliases["OLD3395_VALUE"]["sha256"]=="fc490a6d79ef389fb86b2fa4ba7a398589ef7931a8bfe0477a0bd8403ea86795",
         "only the one complete old3395 source input has an explicit new physical binding")
'''.replace('OLD3395_VALUE',OLD3395)
 before_line='    policy_raw=bound(HERE/"policy.json",POLICY_SHA);policy=json.loads(policy_raw)\n'
 callback_edits=[('exact fresh physical policy pin','POLICY_SHA="a61c28b8f9ac6fada7141d468b5ac08f749926d308f7d1b94978fe7b9da123b8"','POLICY_SHA='+json.dumps(pin(cpraw)['sha256'])),
     ('explicit physical input alias records','    records={}\n','    records={};aliases={};alias_observations={}\n'),
     ('only one declared immutable historical source may move','        path=Path(path)\n','''        path=Path(path);requested=str(path)
        if requested in aliases:
            mapping=aliases[requested]
            need(expected==mapping["sha256"],"original expected historical source SHA is preserved")
            path=Path(mapping["path"])
'''),
     ('check the whole original historical alias bytes','        row=pin(raw)\n','''        row=pin(raw)
        if requested in aliases:
            need(row=={k:aliases[requested][k]for k in("bytes","sha256")},"entire original historical source identity")
            alias_observations[requested]=dict(actual_path=str(path),**row)
'''),
     ('whole original callback inverse and exact physical map',before_line,before_line+insertion),
     ('record requested and actual source identities without historical physical transfer','        callback_inputs=records,compiler_executed=False,Torch_executed=False,native_execution_performed=False,',
      '        callback_inputs=records,explicit_physical_input_aliases=alias_observations,complete_original_callback_source_inverse=pin(physical_inverse_raw),compiler_executed=False,Torch_executed=False,native_execution_performed=False,')]
 new_callback,callback_inverse=derive(old_callback,callback_edits);ast.parse(new_callback)
 callback_files['basis-retain800-source_inverse.py']=old_callback;callback_files['basis-retain800-policy.json']=old_callback_policy
 callback_files['source_inverse.py']=new_callback;callback_files['policy.json']=cpraw;callback_files['physical-binding-inverse.json']=enc(callback_inverse)
 callback_files.pop('source-lock.json');callback_files['source-lock.json']=source_lock(callback_files,'heptatorch.original35.retained800.physical-callback-source-lock.v1');install(callback,callback_files)
 old_controllers=tree(B/'execution-controllers-v4');controllers=old_controllers.copy();old_stage=controllers['stage_and_admit.py'];old_run=controllers['run_profile.py']
 stage_guard='''def verify_physical_controller_inverse():
    before,_=read(HERE/"basis-stage-and-admit-v4.py")
    actual,_=read(Path(__file__).resolve())
    raw,_=read(HERE/"physical-stage-inverse.json");proof=json.loads(raw)
    need(pin(before)==proof["original"] and pin(actual)==proof["derived"],"entire original and new physical source controller")
    value=actual
    for edit in reversed(proof["edits"]):
        left,right=edit["before"].encode(),edit["after"].encode()
        need(value.count(right)==1,"one full physical controller inverse context")
        value=value.replace(right,left)
    need(value==before,"whole previous source controller recovered before original inverse gate")
'''
 stage_edits=[('new complete original6139 physical input root','ORIGIN=Path("/tmp/HeptaTorch-joint3395-full35-complete-inputs-v1")','ORIGIN=Path('+json.dumps(str(O))+')'),
     ('separate full physical successor source inverse','def main():\n',stage_guard+'def main():\n'),
     ('verify the new layer before the entire original three-edit source inverse','    predecessor,_=read(HERE/"basis-stage-and-admit-v1.py")\n','    verify_physical_controller_inverse()\n    predecessor,_=read(HERE/"basis-stage-and-admit-v1.py")\n'),
     ('old whole source gate reads the complete preserved previous producer','    actual,_=read(Path(__file__).resolve())\n    inverse_raw,_=read(HERE/"stage-v1-to-v2-inverse.json")',
      '    actual,_=read(HERE/"basis-stage-and-admit-v4.py")\n    inverse_raw,_=read(HERE/"stage-v1-to-v2-inverse.json")'),
     ('actual complete2829 validation location','original_validation_source=str(ORIGIN/"validation-source")','original_validation_source=str(ORIGIN/"validation")')]
 new_stage,stage_inverse=derive(old_stage,stage_edits);ast.parse(new_stage)
 new_run,run_inverse=derive(old_run,[('same complete callback at the explicit new physical path',
     'callback=Path("/tmp/HeptaTorch-original35-retain800-source-inverse-H-v2/source-package/source_inverse.py")','callback=Path('+json.dumps(str(callback/'source_inverse.py'))+')'),
     ('entire physically rebound callback source pin','"9875e43b6914dd3786cf4ab178d9f99ae142c77e2c481b93bb09a58a0007a007"',json.dumps(pin(new_callback)['sha256']))])
 controllers['basis-stage-and-admit-v4.py']=old_stage;controllers['basis-run-profile-v4.py']=old_run
 controllers['basis-missing-input-bindings-v4.json']=controllers['missing-input-bindings.json']
 controllers['basis-source-lock-v4.json']=controllers['source-lock.json']
 aliases=json.loads(controllers['missing-input-bindings.json']);need(set(aliases['bindings'])=={'validation/differentiable-view-r1-build-history/complete.tar.xz'},'same one complete declared restored original')
 for relative,row in aliases['bindings'].items():
  target=O/'repository'/relative;read(target,row['expected']);row['path']=str(target)
 controllers['missing-input-bindings.json']=enc(aliases);controllers['stage_and_admit.py']=new_stage;controllers['run_profile.py']=new_run
 controllers['physical-stage-inverse.json']=enc(stage_inverse);controllers['physical-run-profile-inverse.json']=enc(run_inverse)
 controllers.pop('source-lock.json');controllers['source-lock.json']=source_lock(controllers,'heptatorch.original35.retained800.physical-execution-controller-lock.v1');install(out/'controllers',controllers)
 for p in out.rglob('*.py'):compile(p.read_bytes(),str(p),'exec',dont_inherit=True,optimize=0)
 need(audit==dict(process_attempts=0,Torch_import_attempts=0),'complete preparation is process and Torch free')
 for path,row in list(INPUTS.items()):need(read(Path(path))==Path(path).read_bytes()and INPUTS[path]==row,'every full original source and physical identity independently rechecked')
 changed={k:dict(before=pin(old_files[k]),after=pin(v))for k,v in files.items()if v!=old_files[k]}
 result=dict(schema='heptatorch.original35.ai395-physical-profile-preparation.v1',status='PREPARED_COMPLETE_SOURCE_INVERSES_AND_EXPLICIT_FRESH_PHYSICAL_BINDINGS_ONLY',
     fixed_basis_files=125,fixed_basis_bytes=sum(r['bytes']for r in source_rows),source_profile_files=43,original_reader_sources=13,
     original_source_populations=dict(repository=3310,validation=2829,full_inverse_files=206,whole35_groups=35,whole35_cases=16365,F64_cases=1124,F64_sessions=1175),
     profile_package=str(profile),profile_manifest=pin(files['publication-manifest.json']),controllers=str(out/'controllers'),controller_lock=pin(controllers['source-lock.json']),
     callback=str(callback/'source_inverse.py'),callback_source=pin(new_callback),original_full_profile_source_inverses=profile_source_proof,
     changed_profile_files=changed,explicit_dense_physical_binding=str(out/'dense-source'),historical_dense_policy_label_preserved=policy['dense']['dense_source_root'],
     original_reader_config_before=pin(old_config),original_reader_config_after=pin(new_config),source_preflight_report=pin(read(out/'source-preflight/report.json')),
     all_inputs=INPUTS,audit=audit,original_phase_timeout_seconds=1200,outer_timeout_seconds=3600,
     native_executed=False,Torch_executed=False,actual_profile_executed=False,original35_qualified=False,same_image_F64_qualified=False,numerical_qualification_transferred=False)
 put(out/'report.json',enc(result));print(json.dumps({k:result[k]for k in('status','fixed_basis_files','profile_package','profile_manifest','controllers','controller_lock','callback','callback_source')},sort_keys=True))
if __name__=='__main__':main()

#!/usr/bin/env python3
"""Derive the unchanged public192 matrix for independently admitted common3675."""
import ast,hashlib,json,stat
from pathlib import Path
ROOT=Path('/workspace/HeptaTorch-integration-common3675-public192-v1')
OLD=Path('/tmp/heptatorch-nd3618-public192-v2/package')
CORE=Path('/run/heptatorch-combined-core3675-v4/package')
PUB=Path('/run/heptatorch-combined-core3675-v4/paired-publication-v2')
OUT=ROOT/'package'
SOURCE=dict(bytes=11825347,sha256='35f957734d1597250b3a448ad442916084d1e016c1b947364cd230138793ab06')
NATIVE=dict(bytes=13385728,sha256='47309913ebf4403ec3fdc01788d497299bca77d97195e4b856a5bde6a060e4fe')
PAIR=dict(bytes=39790,sha256='4555f696be707fe5a77f1b9abf761f58634ac395ed323d9b6be18110849b9119')
HROOT='/tmp/HeptaTorch-combined-core3675-native-H-v2/native-sampled-v1'
HPACKAGE='/tmp/HeptaTorch-combined-core3675-native-H-v2/package'
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'ordinary input '+str(p))
 b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable full input');return b
def js(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def edit(text,before,after,rows,count=1):
 need(before and after and text.count(before)==count,'unique forward edit: '+before[:90])
 rows.append(dict(before=before,after=after,count=count));return text.replace(before,after)
def record(old,new,rows):
 value=new
 for e in reversed(rows):
  need(value.count(e['after'])==e['count'],'unique complete inverse: '+e['after'][:90]);value=value.replace(e['after'],e['before'])
 need(value==old,'every original byte recovered')
 return dict(original=pin(old.encode()),derived=pin(new.encode()),whole_original_inverse=True,edits=rows)
old={p.relative_to(OLD).as_posix():read(p) for p in sorted(OLD.rglob('*')) if p.is_file()}
oldmanifest=json.loads(old['source-manifest.json'])
need(len(old)==268 and set(old)==set(oldmanifest['files'])|{'source-manifest.json'},'full original268 source population')
for name,want in oldmanifest['files'].items():need(pin(old[name])==want,'full original source '+name)
core_manifest=json.loads(read(CORE/'native-source-manifest.json'));need(len(core_manifest['files'])==86,'full common manifest')
core={'native-source-manifest.json':read(CORE/'native-source-manifest.json')}
for name,want in core_manifest['files'].items():
 core[name]=read(CORE/name);need(pin(core[name])==want,'full common source '+name)
files=dict(old)
for n in ('image_admission.py','public_image_prefix.py','source_check.py','source-manifest.json'):files['basis-logmath3618/'+n]=old[n]
for n,b in core.items():files['common-core3675/'+n]=b
manifests=list(PUB.rglob('publication-manifest.json'));need(len(manifests)==1,'one original paired publication')
publication_raw=read(manifests[0]);need(pin(publication_raw)==dict(bytes=7649,sha256='ce925d7bc5b87b0c70de45618bacff4781a357df7970bbd4cddd14bb62b31e2b'),'exact immutable paired publication')
publication=json.loads(publication_raw);publication_root=manifests[0].parent;report_lock={}
for path,want in publication['files'].items():
 if '/original/' in path:
  name=path.split('/original/',1)[1];b=read(publication_root/'original'/name)
  need(pin(b)=={k:want[k] for k in ('bytes','sha256')},'complete paired report '+name);report_lock[name]=pin(b)
for name,target in [('authority-sdk.json','image-authority-sdk.json'),('complete-streams-sdk.json','image-complete-streams-sdk.json')]:
 b=read(publication_root/name);path=next(p for p in publication['files'] if p.endswith('/'+name));want=publication['files'][path]
 need(pin(b)=={k:want[k] for k in ('bytes','sha256')},'whole original SDK '+name);files[target]=b
need(len(report_lock)==10,'all ten actual paired reports')
files['actual-image-report-lock.json']=js(dict(root=HROOT,package=HPACKAGE,reports=report_lock,
 standalone_source='/tmp/HeptaTorch-class-index-nd3618-public192-native-H-v3/source',
 standalone_build='/tmp/HeptaTorch-class-index-nd3618-logmath-native-H-v2/native-sampled-v1',
 original_source_manifest=pin(old['source-manifest.json'])))
cfg=json.loads(old['config.json']);cfg.update(source=SOURCE,native=NATIVE,pair=PAIR,build_output=HROOT);files['config.json']=js(cfg)
inverses={}
text=old['image_admission.py'].decode();rows=[]
for label,value in [('SOURCE',SOURCE),('NATIVE',NATIVE),('PAIR',PAIR)]:
 before=next(l for l in text.splitlines() if l.startswith(label+'='));text=edit(text,before,label+'='+json.dumps(value,separators=(',',':')),rows)
text=edit(text,"authority['job_id']==streams['job_id']=='1a28afb7507-774e-65b1'","authority['job_id']==streams['job_id']=='1a28b28eddc-774e-6673'",rows)
text=edit(text,"(('stdout',6870),('stderr',0))","(('stdout',10806),('stderr',0))",rows)
marker="    prefix=load(HERE/'public_image_prefix.py','weighted96_complete_current_public_image_prefix')\n"
addition="""    old_source=Path(lock['standalone_source'])
    old_manifest_raw=get(old_source/'source-manifest.json',lock['original_source_manifest'])
    need(old_manifest_raw==get(HERE/'basis-logmath3618/source-manifest.json'),'entire original standalone source manifest')
    old_manifest=json.loads(old_manifest_raw);need(len(old_manifest['files'])==267,'all original standalone sources')
    for name,want in old_manifest['files'].items():get(old_source/name,want,0o644)
    need(get(old_source/'image_admission.py')==get(HERE/'basis-logmath3618/image_admission.py') and
         get(old_source/'public_image_prefix.py')==get(HERE/'basis-logmath3618/public_image_prefix.py'),'complete original reader bodies')
    prior=load(old_source/'image_admission.py','common3675_entire_standalone3618_image_reader')
    prior_admission=prior.admit(Path(lock['standalone_build']))
    need(prior_admission['status']=='PASS_COMPLETE_CURRENT_IMAGE_SOURCE_BUILD_AND_RESOURCE_ADMISSION' and
         prior_admission['functions']==3618 and not prior_admission['numerical_qualification_granted'],
         'all original source/build/resource gates reexecuted without numerical qualification transfer')
"""
text=edit(text,marker,addition+marker,rows)
start=text.index("    package=Path(lock['package']);local=HERE/'joint-source';build=root/'build'\n")
stop=text.index("    tools=obj(package/'native-builder-lock.json');",start)
after="""    package=Path(lock['package']);local=HERE/'common-core3675';build=root/'build'
    manifest=obj(package/'native-source-manifest.json')
    need(get(package/'native-source-manifest.json')==get(local/'native-source-manifest.json') and len(manifest['files'])==86,'entire87-file current production manifest')
    expected_base={str(package/'native-source-manifest.json'):pin(get(package/'native-source-manifest.json'))}
    for name,wanted in manifest['files'].items():
        need(get(package/name,wanted,0o644)==get(local/name,wanted),'every whole current production source')
        expected_base[str(package/name)]=wanted
    argv=outer['process']['argv'];need(argv[:5]==[sys.executable,'-I','-S','-B',str(package/'build.py')],'whole actual outer build command')
    need(len(argv[5:])==12 and len(set(argv[5::2]))==6,'all actual common outer options')
    args=dict(zip(argv[5::2],argv[6::2],strict=True))
    need(set(args)=={'--parent','--builder','--compiler','--linker','--supervisor','--output'} and args['--output']==str(build),'complete actual outer argument population')
    G=load(package/'compose.py','common3675_complete_current_composer');producer=G.source_inputs()
    need({k:pin(v) for k,v in producer.items()}==proof['inputs'] and len(producer)==78,'all78 complete current source inputs')
    parent_path=Path(args['--parent']);get(parent_path,G.PARENT)
    source,reproof=G.compose(parent_path)
    need(pin(source)==SOURCE and get(build/'source/aggregate.hepta',SOURCE)==source and reproof==proof,'whole current source and complete proof reexecuted')
    need(len(reproof['all_ten_whole_source_inverses'])==10 and all(r['complete_byte_inverse'] for r in reproof['all_ten_whole_source_inverses']),'all ten complete source inverses')
    controls=reproof['negative_controls'];parent_controls=reproof['complete_original_core_source_proof']['negative_controls']
    spatial_controls=reproof['complete_corrected_ND_source_proof']['complete_original_ND_negative_controls']
    corrected_controls=reproof['complete_corrected_ND_negative_controls']
    need(len(controls)==3 and len(parent_controls)==5 and len(spatial_controls)==19 and len(corrected_controls)==16 and
         all(r['status']=='REJECTED' for r in controls+parent_controls+spatial_controls+corrected_controls),'all complete original and current source controls')
    expected_base[str(parent_path)]=G.PARENT
    del source,producer
"""
text=edit(text,text[start:stop],after,rows)
before="""    expected_pair[str(build/'parent-source/aggregate.hepta')]=S.PARENT
    expected_pair[str(build/'parent-source/source-admission.json')]=S.PARENT_PROOF
    expected_pair[str(build/'original-spatial-source/aggregate.hepta')]=ND_PARENT
    expected_pair[str(build/'original-spatial-source/source-admission.json')]=pin(get(build/'original-spatial-source/source-admission.json'))
    expected_pair[str(build/'source/aggregate.hepta')]=SOURCE
"""
text=edit(text,before,"    expected_pair[str(build/'source/aggregate.hepta')]=SOURCE\n",rows)
text=edit(text,"len(expected_pair)==108,'all108 independently reconstructed current paired inputs'","len(expected_pair)==100,'all100 independently reconstructed current paired inputs'",rows)
text=edit(text,"partition['functions']==partition['complete_core_bodies_matched']==3618 and partition['units_planned']==31","partition['functions']==partition['complete_core_bodies_matched']==3675 and partition['units_planned']==32",rows)
before="""    for name in ('build_portable.py','partition_portable.py','rng03.hepta','owners.hepta'):part_inputs[str(part/name)]=pin(get(part/name))['sha256']
    need(partition['inputs']==part_inputs,'all and only original partition inputs')
"""
after="""    for name in ('rng03.hepta','owners.hepta'):part_inputs[str(part/name)]=pin(get(part/name))['sha256']
    original_part=package/'basis-core3670/frozen-builder/tools/current_runtime/integrated_is_set_to1317_v1'
    for name in ('build_portable.py','partition_portable.py'):part_inputs[str(original_part/name)]=pin(get(original_part/name))['sha256']
    for name in ('partition.py','partition-inverse.json'):part_inputs[str(package/'basis-core3670'/name)]=pin(get(package/'basis-core3670'/name))['sha256']
    need(partition['inputs']==part_inputs,'all and only complete current partition inputs')
    capacity=partition['partition_capacity'];C=load(package/'basis-core3670/partition.py','common3675_complete_partition_inverse')
    derived_partition,partition_inverse=C.derive(get(original_part/'partition_portable.py'))
    need(partition_inverse==obj(package/'basis-core3670/partition-inverse.json')==capacity['partition_derivation'] and
         partition_inverse['complete_original_file_inverse'] and partition_inverse['all_original_limits_preserved'] and
         partition_inverse['original_outer_source_manifest_body_ABI_DAG_and_unit_checks_preserved'] and
         partition_inverse['linker_patch_capacity_unchanged']==32768,'whole original partition-file inverse')
    need(capacity['status']=='PASS_SOURCE_ONLY' and capacity['source']==SOURCE and capacity['functions']==3675 and capacity['units']==32 and
         capacity['global_patch_capacity']==32768 and capacity['external_call_sites']==32086 and
         all(capacity[k] for k in ('complete_original_partition_source_inverse','all_original_unit_limits_preserved','whole_aggregate_bytes_unchanged',
                                  'all_complete_function_bodies_unchanged','original_topological_order_unchanged','unchanged_support_sources')) and
         all(capacity[k] is False for k in ('compiler_executed','linker_executed','native_executed','numerical_qualification_granted')),
         'unchanged full source and original global patch capacity')
    dense=load(original_part/'build_portable.py','common3675_complete_original_dense_reader')
    parsed=dense.parse_source(get(build/'source/aggregate.hepta',SOURCE));support=dense.parse_source(get(part/'rng03.hepta'),unit=True)
    manifest_units=obj(partition_dir/'manifest.json')['units'];need(len(manifest_units)==32,'entire physical partition unit population')
    seen=set();active=set();ordered=[];external=set(support['exports'])
    def visit(name):
        if name in external:return
        need(name in parsed['definitions'] and name not in active,'whole original acyclic source order')
        if name in seen:return
        active.add(name)
        for target in sorted(parsed['calls'][name]):visit(target)
        active.remove(name);seen.add(name);ordered.append(name)
    for name in parsed['definitions']:visit(name)
    covered=[];external_calls=0;unit_census=[]
    for index,unit in enumerate(manifest_units):
        path=Path(unit['path']);need(not path.is_absolute() and '..' not in path.parts,'ordinary exact partition unit path')
        raw=get(partition_dir/path);need(pin(raw)['sha256']==unit['sha256'],'complete unit manifest identity')
        value=dense.parse_source(raw,unit=True)
        calls=sum(target.decode() in value['imports'] for target in dense.CALL.findall(raw));external_calls+=calls
        if index in (0,len(manifest_units)-1):
            wanted='rng03' if index==0 else 'owners';need(unit['name']==wanted and raw==get(part/(wanted+'.hepta')),'complete original support source unchanged')
        else:
            for name,body in value['definitions'].items():
                need(body==parsed['definitions'][name],'entire current physical function body');covered.append(name)
        unit_census.append(dict(name=unit['name'],bytes=len(raw),sha256=pin(raw)['sha256'],functions=value['functions'],signatures=len(value['signatures']),blocks=value['blocks'],instructions=value['instructions'],external_calls=calls))
    need(covered==ordered and len(covered)==len(set(covered))==3675 and external_calls==capacity['external_call_sites'] and
         unit_census==capacity['source_units'] and capacity['original_unit_limits']==dense.LIMITS,
         'all original unit limits, topological order and every external call independently recounted')
    del parsed,support
"""
text=edit(text,before,after,rows)
start=text.index("    phases=[('parent-source',");stop=text.index("    for label in ('native-first','native-second'):",start)
after="""    phases=[('source',package/'compose.py',['--parent',args['--parent'],'--output',build/'source']),
        ('partition',package/'basis-core3670/partition.py',['--runtime',build/'source/aggregate.hepta','--rng',part/'rng03.hepta','--owners',part/'owners.hepta','--name','combined-core-public3675','--prefix','combinedcore3675','--output',partition_dir])]
"""
text=edit(text,text[start:stop],after,rows)
changes=[
 ("'all six complete actual stages'","'all four complete actual common source/partition/build stages'"),
 ("report['profile']=='class-index-nd3618' and report['complete_core_bodies_matched']==3618","report['profile']=='combined-core-public3675' and report['complete_core_bodies_matched']==3675"),
 ("report['units_planned']==len(report['units'])==31 and len(report['processes'])==32,'all original native limits and actual31 compile units'","report['units_planned']==len(report['units'])==32 and len(report['processes'])==33,'all original native limits and actual32 compile units'"),
 ("['class_index_nd3618_'+str(i).zfill(2) for i in range(29)]","['combinedcore3675_'+str(i).zfill(2) for i in range(30)]"),
 ("len(actual)==len(products)==100 and set(actual)==required and actual==products,'all100 complete actual bytes and original modes'","len(actual)==len(products)==103 and set(actual)==required and actual==products,'all103 complete actual bytes and original modes'"),
 ("len(expected_outer)==outer['complete_input_count']==96,'all96 independently reconstructed resource inputs'","len(expected_outer)==outer['complete_input_count']==92,'all92 independently reconstructed current resource inputs'"),
 ("sampled['sample_count']==outer['sample_count']==59","sampled['sample_count']==outer['sample_count']==70"),
 ("functions=3618,units_per_build=31,products_per_build=100,resource_samples=59","functions=3675,units_per_build=32,products_per_build=103,resource_samples=70"),
 ("all_six_phase_terminals=phase_records","all_four_phase_terminals=phase_records"),
 ("complete_parent_replay=True,all_source_negative_controls=controls","complete_parent_replay=True,complete_standalone3618_baseline_admission=prior_admission,all_corrected_ND_negative_controls=corrected_controls,all_source_negative_controls=controls"),
]
for before,after in changes:text=edit(text,before,after,rows)
files['image_admission.py']=text.encode();inverses['image_admission.py']=record(old['image_admission.py'].decode(),text,rows)

# Whole original prefix still executes via prior.admit. This complete successor
# prefix admits the actual common proof and independently fresh common builds.
text=old['public_image_prefix.py'].decode();rows=[]
for label,value in [('SOURCE',SOURCE),('NATIVE',NATIVE)]:
 before=next(l for l in text.splitlines() if l.startswith(label+'='));text=edit(text,before,label+'='+json.dumps(value,separators=(',',':')),rows)
text=edit(text,"resource['whole_3618_runtime_built']","resource['whole_3675_runtime_built']",rows)
text=edit(text,"pair['functions']==3618 and pair['units']==31","pair['functions']==3675 and pair['units']==32",rows)
start=text.index("    proof=json.loads(admit(a.build_output/'build/source/source-admission.json'))\n");stop=text.index('    maps=[]\n',start)
after="""    proof=json.loads(admit(a.build_output/'build/source/source-admission.json'));current_proof=proof
    need(proof['status']=='PASS_COMPLETE_CORE3675_SOURCE_ONLY' and proof['source']==SOURCE and proof['functions']==3675 and
         proof['whole_parent_byte_inverse'] and proof['all_inputs_unchanged'] and proof['unchanged_parent_functions']==3578 and
         len(proof['replaced_functions'])==17 and len(proof['added_functions'])==80 and
         len(proof['new_replaced_functions'])==3 and len(proof['new_added_functions'])==5 and proof['unchanged_previous_core_functions']==3667 and
         len(proof['all_ten_whole_source_inverses'])==10 and all(r['complete_byte_inverse'] for r in proof['all_ten_whole_source_inverses']) and
         all(proof[k] for k in ('complete_original_core_composer_executed','complete_corrected_ND_composer_executed',
             'original_five_core_controls_reexecuted','original_nineteen_ND_controls_reexecuted','all_sixteen_new_ND_controls_reexecuted',
             'whole_Adagrad_component_bodies_unchanged','whole_cumsum_component_bodies_unchanged','both_NaN_corrections_unchanged',
             'all_eighteen_ND_predecessor_functions_unchanged','all_eight_frozen_builders_unchanged')) and
         proof['highest_SSA_slot']<=2047 and proof['original_SSA_ceiling']==2047 and proof['original_max_block_arguments']==16 and
         len(proof['negative_controls'])==3 and all(r['status']=='REJECTED' for r in proof['negative_controls']) and
         proof['source_inputs_only'] and not proof['numerical_qualification_transferred'] and not proof['MSE_included'],
         'whole actual common source, original bounds and all ten complete inverses')
    donor=proof['complete_corrected_ND_source_proof']
    need(donor['candidate']=={'bytes':11678901,'sha256':'a5a01d230cfdd751d5dcf5324f7258d7639216f7eb4dda6217939f3eff20902b'} and donor['functions']==3618 and
         donor['whole_parent_inverse'] and donor['all3618_original_SSA_checks'] and donor['complete_dense_source_envelope'] and
         donor['all18_original_ND_functions_unchanged'] and donor['spatial_input_ranks']==[3,4] and donor['class_axis']==1 and
         len(donor['complete_original_ND_negative_controls'])==19 and all(r['status']=='REJECTED' for r in donor['complete_original_ND_negative_controls']) and
         len(proof['complete_corrected_ND_negative_controls'])==16 and all(r['status']=='REJECTED' for r in proof['complete_corrected_ND_negative_controls']),
         'complete corrected donor and all19 original plus16 new controls')
    core=proof['complete_original_core_source_proof']
    need(core['status']=='PASS_COMPLETE_CORE3670_SOURCE_ONLY' and core['functions']==3670 and core['whole_parent_byte_inverse'] and
         len(core['component_proofs'])==6 and all(r['whole_source_reproduced'] and r['whole_parent_inverse'] for r in core['component_proofs']) and
         len(core['all_eight_whole_source_inverses'])==8 and all(r['complete_byte_inverse'] for r in core['all_eight_whole_source_inverses']) and
         len(core['complete_ND_predecessor_aliases'])==6 and len(core['both_NaN_corrections_preserved'])==2 and
         len(core['negative_controls'])==5 and all(r['status']=='REJECTED' for r in core['negative_controls']) and
         core['all_inputs_unchanged'] and core['complete_original_composer_inverse'] and not core['numerical_qualification_transferred'],
         'all current source stages, original aliases, NaN corrections and complete source inverses')
"""
text=edit(text,text[start:stop],after,rows)
text=edit(text,"build['functions']==3618 and build['units_planned']==31","build['functions']==3675 and build['units_planned']==32",rows)
text=edit(text,"len(maps[0])==100","len(maps[0])==103",rows)
text=edit(text,"'all 100 paired product identities'","'all 103 paired product identities'",rows)
files['public_image_prefix.py']=text.encode();inverses['public_image_prefix.py']=record(old['public_image_prefix.py'].decode(),text,rows)
text=old['source_check.py'].decode();rows=[]
before="    for name,row in successor.items():inverse(files['basis-spatial192/'+name],files[name],row)\n"
after="""    for name,row in successor.items():inverse(files['basis-spatial192/'+name],files['basis-logmath3618/'+name],row)
    common=json.loads(files['common-core-inverses.json'])
    need(set(common)=={'image_admission.py','public_image_prefix.py','source_check.py'},'only three complete source/image adaptations')
    for name,row in common.items():inverse(files['basis-logmath3618/'+name],files[name],row)
"""
text=edit(text,before,after,rows)
marker="    D=module(root/'driver.py','spatial192_actual_public_driver');W=D.WIRE\n"
after="""    G2=module(root/'common-core3675/compose.py','public192_complete_common_composer_sources')
    need(len(G2.source_inputs())==78,'all complete common composition inputs')
    V2=module(root/'common-core3675/verify_build.py','public192_complete_common_builder_inverses');V2.main()
"""+marker
text=edit(text,marker,after,rows)
text=edit(text,"'basis-spatial192/source_check.py'):","'basis-spatial192/source_check.py','common-core-inverses.json','common-core3675/compose.py','common-core3675/basis-core3670/partition.py'):",rows)
marker="        all_original_factory_controls=factory,"
after="        whole_common_file_inverses={n:dict(original=r['original'],derived=r['derived'],edits=len(r['edits'])) for n,r in common.items()},\n"+marker
text=edit(text,marker,after,rows)
files['source_check.py']=text.encode();inverses['source_check.py']=record(old['source_check.py'].decode(),text,rows)
files['common-core-inverses.json']=js(inverses)
files['README.md']=b'''# Public N-D192 on exact common3675

The complete original192 plan, fixed reference, normal public wire driver,
deterministic command ordering and strict12-field comparator are unchanged.
This independently admits exact common3675 source, both32-unit cold builds,
all103 products and original process/resource gates. The complete old3618 image
and source gates also execute over their unchanged physical source capsule.

Only image/source admission changes. No previous numerical result transfers.
No private14-field or full-PyTorch qualification is granted. Independent native
execution and exact34200-field/9444-frame pure replay are still required.
'''
for name,b in files.items():
 if name.endswith('.py'):ast.parse(b,filename=name)
for name in ('driver.py','native.py','run_native.py','compare.py','public_wire.py','cases.json','make_cases.py','fixed_reference_admission.py','reference-lock.json','current_runtime_process.py','basis-resource.py'):
 need(files[name]==old[name],'entire original numerical/public/process file unchanged '+name)
for name,b in old.items():
 if name.startswith('reference-source/'):need(files[name]==b,'all original fixed reference source unchanged')
nm=json.loads(old['native-source-manifest.json']);nm['files']={n:pin(b) for n,b in files.items() if n not in ('native-source-manifest.json','source-manifest.json')};files['native-source-manifest.json']=js(nm)
sm=json.loads(old['source-manifest.json']);sm['files']={n:pin(b) for n,b in files.items() if n!='source-manifest.json'};files['source-manifest.json']=js(sm)
OUT.mkdir(parents=True,exist_ok=False)
for name,b in sorted(files.items()):
 p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as stream:stream.write(b)
 p.chmod(0o644);need(read(p)==b,'whole new source reread '+name)
result=dict(status='PASS_COMPLETE_COMMON3675_PUBLIC192_SOURCE_DERIVATION',source_files=len(files),source=SOURCE,native=NATIVE,pair=PAIR,
 original_source_files=len(old),core_source_files=len(core),whole_file_inverses={n:dict(edits=len(r['edits']),original=r['original'],derived=r['derived']) for n,r in inverses.items()},
 original_plan=pin(files['cases.json']),all_original_numeric_code_unchanged=True,all_original_reference_sources_unchanged=True,
 original_resource_limits_unchanged=True,native_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
(ROOT/'derivation-result.json').write_bytes(js(result));print(json.dumps(result,sort_keys=True))

"""Pure full-source and actual own-cold admission for this 0433/382996 candidate.

The original 15233 SOURCE and 1530e build are consumed as complete evidence.
This module executes no compiler, ELF, Torch process, or historical suite.
"""
import hashlib
import json
import struct
from pathlib import Path
from common import HERE, SOURCE, IMAGE, require, parse, sha, load
import authority

COMPILER='/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/stack-module-compiler'
LINKER='/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/generator-session-linker'
COMPILER_SHA='b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f'
LINKER_SHA='761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e'
BUILDER_SHA='6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead'
INSPECTOR_SHA='71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92'
PARENT_SHA='69caa8db34ff3719730d3cc7a748e6dc9aa1964a4820b0ca764d6b3b4c64d93c'

def git(raw):
 return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()

def copied(inputs,path,name):
 raw=inputs.bind(HERE/name)
 require(inputs.bind(path,sha(raw),len(raw))==raw,'complete original physical body equals packaged actual '+name)
 return raw

def table(value,count,label,annotations=()):
 require(type(value)is dict and len(value)==count,'exact original input count '+label)
 for path,row in value.items():
  require(type(path)is str and str(Path(path))==path and Path(path).is_absolute()
          and '..'not in Path(path).parts,'absolute original input path '+label)
  expected={'bytes','sha256','mode'}|({'git_blob_sha1','new_input'}if path in annotations else set())
  require(type(row)is dict and set(row)==expected and type(row['bytes'])is int and row['bytes']>=0
          and type(row['mode'])is int and 0<=row['mode']<=0o7777
          and type(row['sha256'])is str and len(row['sha256'])==64
          and all(c in '0123456789abcdef'for c in row['sha256']),'complete fixed original input row '+label)

def inventory_relation(source,pre,post,meta,source_report_raw,source_inventory_raw,build_raw,controller_raw,authority_raw):
 S=Path(meta['source_directory']);D=Path(meta['build_directory']);B=Path(meta['repository']).parent
 cpath=str(B/'continuation-inputs/run-nativeops-data-alias1493-own-cold-v1.py')
 apath=str(B/'continuation-inputs/data-alias1493-source-actual-authority-v1.json')
 table(source,61,'SOURCE61');table(pre,67,'prebuild67',(cpath,apath));table(post,69,'postbuild69')
 extra={COMPILER:dict(bytes=729088,sha256=COMPILER_SHA,mode=0o500),
        LINKER:dict(bytes=450560,sha256=LINKER_SHA,mode=0o500)}
 for path,raw,mode in ((str(S/'report.json'),source_report_raw,0o644),
                      (str(S/'input-inventory.json'),source_inventory_raw,0o644),
                      (cpath,controller_raw,0o600),(apath,authority_raw,0o600)):
  extra[path]=dict(bytes=len(raw),sha256=sha(raw),mode=mode)
 require(not(set(source)&set(extra)) and set(pre)==set(source)|set(extra),
         'exact61 plus six original own-cold bindings, no omitted or substituted path')
 expected=dict(source);expected.update(extra)
 for path,row in pre.items():
  core={k:row[k]for k in ('bytes','sha256','mode')}
  require(core==expected[path],'all original prebuild full identities unchanged')
  if path in (cpath,apath):
   raw=controller_raw if path==cpath else authority_raw
   require(row['new_input']is True and row['git_blob_sha1']==git(raw),
           'two explicit create-only annotations retained, not generalized away')
 expected[str(D/'build.json')]=dict(bytes=len(build_raw),sha256=sha(build_raw),mode=0o600)
 expected[str(D/'heptatorch')]=dict(bytes=6258688,sha256=IMAGE,mode=0o500)
 require(post==expected,'complete69 current rows are exact67 projection plus original build and ELF')
 return expected

def source_result(report,meta,limits):
 require(report['schema']=='heptatorch.data-alias1493.source-admission-result.v1'
         and report['status']=='PASS_OWN_DATA_ALIAS1493_SOURCE_AND_PARTITION_ONLY'
         and report['source_sha256']==SOURCE==meta['source_sha256']
         and report['source_bytes']==4886611==meta['source_bytes']
         and report['source_contract_sha256']==meta['source_contract_sha256']
         and report['functions']==1493 and report['partition_units']==28
         and report['source_variants']==24 and report['source_identity_refusals']==48
         and report['inherited_source_constructions']==20
         and report['published_data_alias_constructions']==3 and report['new_actual_parent_constructions']==1
         and report['changed_parent_functions']==['data_alias'] and report['unchanged_parent_functions']==1492
         and report['complete_parent_inverse']is True and report['all_inputs_unchanged']is True
         and report['fixed_limits']==limits,'complete actual own SOURCE counters and unchanged limits')
 for key in ('compiler_executed','native_executed','Torch_executed','old_qualification_transferred',
             'full_HIA_SSA_and_semantics_claimed'):
  require(report[key]is False,'original SOURCE-only boundary '+key)
 outputs={'aggregate.hepta','function-identities.json','input-inventory.json','parent1493.hepta',
          'partition/manifest.json','partition/partition.json','source-build-contract.json',
          'source-config.json','source-controls.json','source-proof.json'}
 require(type(report['outputs'])is dict and set(report['outputs'])==outputs,'all ten exact original SOURCE outputs')
 for name,row in report['outputs'].items():
  require(set(row)=={'bytes','mode','path','sha256'}and row['path']==str(Path(meta['source_directory'])/name),
          'every whole original SOURCE output path, no alias')

def process_record(row,name,payload,output):
 require(set(row)=={'elapsed_seconds','exit_code','input_bytes','input_sha256','name','started',
                   'stderr_EOF','stderr_bytes','stderr_sha256','stdout_EOF','stdout_bytes','stdout_sha256'},
         'complete original native-tool receipt fields')
 require(row['name']==name and row['started']is True and row['exit_code']==0
         and row['stdout_EOF']is True and row['stderr_EOF']is True and row['stderr_bytes']==0
         and row['stderr_sha256']==sha(b'') and row['input_bytes']==len(payload)
         and row['input_sha256']==sha(payload) and row['stdout_bytes']==len(output)
         and row['stdout_sha256']==sha(output) and type(row['elapsed_seconds'])in(int,float)
         and 0<=row['elapsed_seconds']<=120,'one actual successful fixed-tool process with both complete streams')

def admit(inputs,meta):
 S=Path(meta['source_directory']);D=Path(meta['build_directory']);Q=Path(meta['candidate_package'])
 require(meta['source_sha256']==SOURCE and meta['native_sha256']==IMAGE and meta['functions']==1493
         and meta['native_bytes']==6258688 and meta['native_mode']==0o500,'one exact own candidate and image')
 source_raw=copied(inputs,S/'report.json','evidence/source15233/report.json');sr=parse(source_raw)
 source_inventory_raw=copied(inputs,S/'input-inventory.json','evidence/source15233/input-inventory.json')
 source_inputs=parse(source_inventory_raw)
 source_auth_raw=inputs.bind(HERE/'evidence/source15233-authority.json')
 source_auth=parse(source_auth_raw);source_intent=parse(inputs.bind(HERE/'evidence/source15233-exact-intent.json'))
 source_stdout,_,source_H=authority.complete(source_auth,source_intent['request'],
  meta['SOURCE']['job_id'],meta['SOURCE']['request_digest'],meta['SOURCE']['stdout_bytes'],meta['SOURCE']['stderr_bytes'])
 require(source_stdout==(json.dumps(sr,sort_keys=True)+'\n').encode(),'entire original SOURCE stdout equals complete physical report')
 source_contract_raw=copied(inputs,Q/'source-contract.json','evidence/source15233/package/source-contract.json')
 require(sha(source_contract_raw)==meta['source_contract_sha256'],'original complete thirteen-file source contract')
 source_contract=parse(source_contract_raw)
 build_contract=parse(copied(inputs,S/'source-build-contract.json','evidence/source15233/source-build-contract.json'))
 builder_path=S/'portable/HeptaTorch/tools/current_runtime/tensor_rankn_unified1396_v2/build_portable.py'
 inspector_path=S/'portable/HeptaTorch/tools/stack_budget/inspect_stack.py'
 require(copied(inputs,builder_path,'origin/build_portable.py')==inputs.bind(builder_path,BUILDER_SHA,18770),
         'entire original actual portable producer, not an unrelated historical builder')
 require(copied(inputs,inspector_path,'origin/inspect_stack.py')==inputs.bind(inspector_path,INSPECTOR_SHA,4962),
         'entire original independent stack inspector')
 builder=load(builder_path,'data_alias1493_original_portable_source_reader')
 inspector=load(inspector_path,'data_alias1493_original_machine_stack_reader')
 source_result(sr,meta,builder.LIMITS)
 require(build_contract['limits']==builder.LIMITS and build_contract['functions']==1493
         and build_contract['own_fresh_object_count']==28 and build_contract['own_tool_processes']==29
         and build_contract['source_contract_sha256']==sha(source_contract_raw)
         and sr['source_build_contract_sha256']==sha(inputs.bind(S/'source-build-contract.json')),
         'fixed original source/build contract and all limits')
 for name,row in sr['outputs'].items():inputs.bind(row['path'],row['sha256'],row['bytes'],row['mode'])
 controls=parse(copied(inputs,S/'source-controls.json','evidence/source15233/source-controls.json'))
 require(controls['status']=='PASS_24_COMPLETE_SOURCE_VARIANTS_48_IDENTITY_REFUSALS_ONLY',
         'original actual source controls are SOURCE-only')
 proof=parse(copied(inputs,S/'source-proof.json','evidence/source15233/source-proof.json'))
 inputs.bind(Q/'project.py',meta['project_sha256'],7989,0o644)
 project=load(Q/'project.py','data_alias1493_exact_whole_source_composition')
 source=inputs.bind(S/'aggregate.hepta',SOURCE,4886611,0o644)
 require(project.verify_source(source,inputs.bind)==proof,'full current composition and all four ancestor inverses')
 parent=inputs.bind(S/'parent1493.hepta',PARENT_SHA,4886611,0o644)
 require(project.recover_parent(source,inputs.bind)==parent,'whole direct1493 parent inverse, not only a selected function hash')
 manifest_raw=copied(inputs,S/'partition/manifest.json','evidence/source15233/partition/manifest.json')
 manifest=parse(manifest_raw)
 require(manifest==build_contract['expected_manifest'],'exact original28 unit manifest including ordering and every field')
 runtime,units,summary=builder.check_sources(manifest,S/'partition',inputs.bind)
 partition=parse(copied(inputs,S/'partition/partition.json','evidence/source15233/partition/partition.json'))
 require(runtime==source and partition['summary']==summary and partition['compiler_executed']is False
         and partition['full_HIA_SSA_and_semantics_claimed']is False,'complete original partition envelope independently reread')
 require(summary['functions']==summary['complete_core_bodies_matched']==1493 and len(units)==28,
         'all1493 bodies represented in exactly28 complete units')
 build_raw=copied(inputs,D/'build.json','evidence/cold1530e/build.json');built=parse(build_raw)
 cold_controller_raw=copied(inputs,D/'own-cold-controller.py','evidence/cold1530e/own-cold-controller.py')
 post_raw=copied(inputs,D/'controller-input-inventory.json','evidence/cold1530e/controller-input-inventory.json')
 pre=parse(inputs.bind(HERE/'evidence/cold1530e-prebuild67.json'));post=parse(post_raw)
 physical=inventory_relation(source_inputs,pre,post,meta,source_raw,source_inventory_raw,
                             build_raw,cold_controller_raw,source_auth_raw)
 for path,row in physical.items():inputs.bind(path,row['sha256'],row['bytes'],row['mode'])
 require(copied(inputs,D/'manifest.json','evidence/cold1530e/manifest.json')==manifest_raw
         and inputs.bind(D/'runtime.hepta',SOURCE,4886611,0o600)==source,
         'cold complete source and complete manifest equal actual SOURCE')
 cold_intent=parse(inputs.bind(HERE/'evidence/cold1530e-exact-intent.json'))
 cold_authority=parse(inputs.bind(HERE/'evidence/cold1530e-authority.json'))
 cmeta={k:meta['cold'][k]for k in ('job_id','request_digest','stdout_bytes','stderr_bytes')}
 cold_stdout,_,cold_H=authority.complete(cold_authority,cold_intent['request'],
  cmeta['job_id'],cmeta['request_digest'],cmeta['stdout_bytes'],cmeta['stderr_bytes'])
 controller_report=parse(copied(inputs,D/'own-controller-report.json','evidence/cold1530e/own-controller-report.json'))
 builder_line={k:built[k]for k in ('status','source_sha256','functions','units_planned')}
 builder_line.update(native_sha256=built['native_sha256'],runtime_qualified=False)
 require(cold_stdout==(json.dumps(builder_line)+'\n'+json.dumps(controller_report,sort_keys=True)+'\n').encode(),
         'all original cold stdout is the complete builder and controller report')
 require(built['schema']=='heptatorch.complete-runtime-build.v1'and built['status']=='PASS_NATIVE_BUILD_ONLY'
         and built['profile']==manifest['name'] and built['manifest_sha256']==sha(manifest_raw)
         and built['limits']==builder.LIMITS and built['native_basename']=='heptatorch'
         and built['native_bytes']==6258688 and built['native_sha256']==IMAGE
         and built['link_exit']==0 and built['compiler_sha256']==COMPILER_SHA
         and built['linker_sha256']==LINKER_SHA and built['stack_inspector_sha256']==INSPECTOR_SHA
         and built['all_inputs_unchanged']is True,'one exact actual own cold report')
 for key in ('objects_reused','historical_runtime_executed','result_executable_executed',
             'torch_executed','runtime_qualified','full_pytorch_rewrite_complete'):
  require(built[key]is False,'original cold report cannot confer numerical qualification '+key)
 require(all(built[key]==value for key,value in summary.items()),'all original source counts, providers and dependencies')
 expected_inputs={str(builder_path),str(inspector_path),COMPILER,LINKER,str(S/'partition/manifest.json'),
                  str(S/'partition'/manifest['runtime']['path'])}
 expected_inputs.update(str(S/'partition'/entry['path'])for entry,_,_ in units)
 require(len(expected_inputs)==34 and set(built['inputs'])==expected_inputs,'exact34 actual builder inputs')
 for path,row in built['inputs'].items():
  require(set(row)=={'bytes','sha256'}and {k:physical[path][k]for k in row}==row,'actual builder input equals pre/post full binding')
  inputs.bind(path,row['sha256'],row['bytes'])
 for name,path,pin,size in (('stack-module-compiler',COMPILER,COMPILER_SHA,729088),
                           ('stack-linker-session',LINKER,LINKER_SHA,450560)):
  require(inputs.bind(D/'toolchain'/name,pin,size,0o500)==inputs.bind(path,pin,size,0o500),
          'whole original fixed native tool snapshot')
 require(len(built['units'])==28 and len(built['processes'])==29,'exact28 fresh compiled units and one link')
 views=[];objects=[]
 for index,(entry,raw,parsed)in enumerate(units):
  name=entry['name'];row=built['units'][index]
  require(set(row)=={'name','source_sha256','object_sha256','object_bytes','functions','blocks',
                    'instructions','compiler_exit','compiler_stderr_bytes'},'whole native unit fields')
  require(row['name']==name and row['source_sha256']==entry['sha256']==sha(raw)
          and all(row[k]==parsed[k]for k in ('functions','blocks','instructions'))
          and row['compiler_exit']==0 and row['compiler_stderr_bytes']==0,'actual unit complete source identity and parser counts')
  require(inputs.bind(D/(name+'.hepta'),entry['sha256'],len(raw))==raw,'all complete compiler source copies')
  obj=inputs.bind(D/(name+'.o'),row['object_sha256'],row['object_bytes'])
  require(64<=len(obj)<=builder.LIMITS['object_bytes']and obj[:6]==b'\x7fELF\x02\x01'
          and struct.unpack_from('<H',obj,16)[0]==1 and struct.unpack_from('<H',obj,18)[0]==62,
          'complete original bounded x86-64 relocatable object')
  if 'expected_object_sha256'in entry:
   require(sha(obj)==entry['expected_object_sha256'],'original optional support object expectation')
  process_record(built['processes'][index],name,raw,obj)
  require(inputs.bind(D/(name+'.stderr'),sha(b''),0)==b'','complete original empty compiler stderr')
  views.append(inspector.inspect(raw,obj));objects.append(obj)
 budget=inspector.longest(views);stack={k:v for k,v in budget.items()if k!='per_function_path_bytes'}
 require(stack==built['stack'] and stack=={'maximum_path_bytes':175504,'reserved_helper_and_startup_bytes':4096,
         'required_stack_bytes':179600,'sum_all_frames_bytes':3264240}
         and stack['maximum_path_bytes']<=builder.LIMITS['stack_path_bytes']
         and stack['required_stack_bytes']<=builder.LIMITS['stack_bytes'],'all machine frames and full call-graph stack budget')
 link=b'HIACGS01'+struct.pack('<3Q',28,4,0)+b'step'
 link+=b''.join(struct.pack('<Q',len(obj))+obj for obj in objects)
 require(len(link)<=builder.LIMITS['link_bytes']and inputs.bind(D/'link.request.bin',sha(link),len(link))==link,
         'whole original linker request rebuilt from every complete actual object')
 image=inputs.bind(D/'heptatorch',IMAGE,6258688,0o500)
 require(image[:6]==b'\x7fELF\x02\x01'and struct.unpack_from('<H',image,16)[0]==2
         and struct.unpack_from('<H',image,18)[0]==62 and len(image)<=builder.LIMITS['link_bytes'],
         'one exact whole x86-64 executable, not executed by admission')
 process_record(built['processes'][-1],'link',link,image)
 require(inputs.bind(D/'link.stderr',sha(b''),0)==b'','complete original empty linker stderr')
 admission=parse(copied(inputs,D.parent/'cold-v1-admission.json','evidence/cold1530e/cold-v1-admission.json'))
 expected_argv=['--manifest',str(S/'partition/manifest.json'),'--source-root',str(S/'partition'),
                '--compiler',COMPILER,'--linker',LINKER,'--output',str(D)]
 require(admission['argv']==expected_argv and admission['source_sha256']==SOURCE
         and admission['source_job']==meta['SOURCE']['job_id']and admission['controller_sha256']==sha(cold_controller_raw)
         and admission['builder_sha256']==BUILDER_SHA and admission['minimum_free_bytes']==16*(1<<30)
         and admission['free_bytes']>=admission['minimum_free_bytes']
         and admission['no_native_qualification_transferred']is True and admission['no_Tensor_execution']is True,
         'complete actual cold pre-admission and unchanged original argv/resources')
 require(controller_report['status']=='PASS_OWN_DATA_ALIAS1493_COLD_BUILD_ONLY'
         and controller_report['build_sha256']==sha(build_raw)and controller_report['native_sha256']==IMAGE
         and controller_report['native_bytes']==6258688 and controller_report['source_sha256']==SOURCE
         and controller_report['source_bytes']==4886611 and controller_report['functions']==1493
         and controller_report['units']==28 and controller_report['tool_processes']==29
         and controller_report['objects_reused']is False and controller_report['Tensor_executed']is False
         and controller_report['Torch_executed']is False and controller_report['full_upstream_contract_qualified']is False,
         'whole actual controller result remains build-only')
 return dict(status='PASS_PURE_OWN_SOURCE_AND_BUILD_BINDING',source_sha256=SOURCE,native_sha256=IMAGE,
  source_job=meta['SOURCE']['job_id'],cold_job=meta['cold']['job_id'],source_H=source_H,cold_H=cold_H,
  complete_parent_inverse=True,ancestor_inverse_layers=4,functions=1493,unchanged_parent_functions=1492,
  source_inputs=61,prebuild_inputs=67,postbuild_inputs=69,builder_inputs=34,complete_unit_sources=28,
  complete_objects=28,complete_tool_receipts=29,stack=stack,source_controls=24,source_identity_refusals=48,
  original_limits=builder.LIMITS,compiler_executed=False,ELF_executed=False,Torch_executed=False,
  old_numerical_qualification_transferred=False)

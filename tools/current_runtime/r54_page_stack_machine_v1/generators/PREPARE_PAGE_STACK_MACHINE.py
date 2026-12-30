"""Prepare the original full64 decoder for a fresh page-stack original65.

The four original computational blocks and all14 limits remain exact.
No H process, compiler, linker or application is executed by this preparer.
The first phase produces an unbound template; only genuine current65 records
can supply a later native identity and complete ready request.
"""
import argparse,ast,copy,hashlib,json,types
from pathlib import Path
W=Path('/workspace/scratch/d5c0a953b5f8/numeric-recovery-v2')
B=Path('/tmp/heptatorch-copy-phase64-machine-prepared-v2')
C=Path('/tmp/heptatorch-page-stack-supervised65-prepared-v1')
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
CONTROL=H+'/r54-page-stack-machine-readback-controls-v1'
OUTPUT=H+'/r54-page-stack-machine-readback-actual-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def need(v,m):
 if not v:raise AssertionError(m)
def module(raw,path):
 m=types.ModuleType('_page_stack_machine_preparation_helpers');m.__file__=str(path);exec(compile(raw,str(path),'exec'),m.__dict__);return m
def helper():
 p=W/'machine-original/prepared/prepared-final/MACHINE_BINDING_FACTORY.py';raw=p.read_bytes()
 need(pin(raw)==dict(bytes=19499,sha256='f19588d1384eef9e3cfa4265aa85faacbd428237d05d611ccc8904da2ed3be81'),'whole original inverse helpers')
 return module(raw,p)

AUTHORITY='''def verify_page_stack_authority(Q, CR, J, I):
    request = SMALLINT_COLD_REQUEST
    TB = module("_page_stack_complete_actual_tool_authority", request["tool_authority_module"],
                {"bytes": 20481, "sha256": "1971fbc54ae766746193185804252348595e5598c5c066f96250361e63b88148"})
    authority = TB.verify(read, request["tool_authority"])
    need(authority["candidate"] == Q["linker"] == request["linker"],
         "new linker actual whole four-process authority matches original65")
    expected_authority = {"path": request["output"] + "/COMPLETE_ACTUAL_LINKER_AUTHORITY.json", **pin(encode(authority))}
    need(CR["actual_linker_authority"] == expected_authority
         and read(expected_authority) == encode(authority),
         "complete actual53 linker authority freshly reconstructed without inherited qualification")
    original_builder = read(I["source82"]["tools/current_runtime/build.py"])
    original_inspector = read(I["source82"]["tools/stack_budget/inspect_stack.py"])
    derived_builder, relation = TB.builder_relation(read, request, original_builder, original_inspector)
    expected_relation = {"path": request["output"] + "/COMPLETE_EXECUTED_BUILDER_RELATION.json", **pin(encode(relation))}
    need(CR["executed_builder_relation"] == expected_relation
         and read(expected_relation) == encode(relation)
         and CR["executed_builder"] == request["derived_builder"]
         and CR["all_original_builder_algorithms_unchanged"] is True,
         "entire executed builder differs only in actual linker constant")
    need(J["inputs"][request["derived_builder"]["path"]] == pin(derived_builder)
         and J["inputs"][request["derived_inspector"]["path"]] == pin(original_inspector),
         "actual original65 inputs name the real derived builder and unchanged inspector")
    previous_build = parse(read(request["prior_build"]))
    previous_image = read(request["prior_native"])
    image = read(Q["native"])
    need(previous_build["status"] == "PASS_NATIVE_BUILD_ONLY"
         and previous_build["all_inputs_unchanged"] is True and previous_build["objects_reused"] is False
         and previous_build["units"] == J["units"] and len(J["units"]) == 64
         and previous_build["stack"] == J["stack"] and previous_build["limits"] == J["limits"],
         "all64 whole object records and complete stack unchanged across actual linker replacement")
    need(pin(previous_image) == {"bytes": previous_build["native_bytes"], "sha256": previous_build["native_sha256"]}
         == {"bytes": 16773120, "sha256": "a124e74ce721726eecc800a92857529f5876d44f2dccd92e1b7634392947734b"},
         "whole prior actual image, never patched in place")
    image_relation = TB.image_transition(previous_image, image, J["stack"]["maximum_path_bytes"], J["stack"]["required_stack_bytes"])
    expected_image_relation = {"path": request["output"] + "/COMPLETE_IMAGE_FOUR_IMMEDIATE_RELATION.json", **pin(encode(image_relation))}
    need(CR["complete_image_relation"] == expected_image_relation
         and read(expected_image_relation) == encode(image_relation)
         and CR["prior_build"] == request["prior_build"] and CR["prior_native"] == request["prior_native"]
         and CR["all64_object_records_identical"] is True
         and CR["actual_reserved_usable_stack_bytes"] == image_relation["reserved_usable_bytes"]
         and CR["original_24MiB_test_unchanged"] is True,
         "entire new image differs only by the four explicitly derived stack immediates")
    return {"schema": "r54.page-stack.machine-complete-tool-builder-image-authority.v1",
            "actual_linker_authority": expected_authority, "actual_builder_relation": expected_relation,
            "whole_image_relation": expected_image_relation, "whole_image": image_relation,
            "all64_object_records_identical": True, "all_original_builder_algorithms_unchanged": True,
            "original24MiB_resource_test_qualification": None, "native_executed": False}


'''

def template():
 F=helper();before=(B/'CURRENT_MACHINE_READBACK.py').read_bytes();original=(B/'ORIGINAL_MACHINE_READBACK.py').read_bytes()
 old_adaptation=json.loads((B/'MACHINE_ADAPTATION.json').read_bytes())
 need(pin(before)==dict(bytes=44809,sha256='d7f224d69e5e96ee40ef5611489bdf4fc6919a2f71b896d0c4b5d28fd3c4390a'),'whole actual preceding machine controller')
 F.replay_adaptation(original,before,old_adaptation)
 cold_raw=(C/'REQUEST.ready.json').read_bytes();cold=json.loads(cold_raw);launch_raw=(C/'LAUNCH.ready.json').read_bytes();launch=json.loads(launch_raw)
 need(pin(cold_raw)==dict(bytes=8829,sha256='ede1cc6b7c8065d5d2bff03ac37becf38af2b00ce290ad329f928b532bc26f1f') and launch['stdin'].encode()==cold_raw,'whole reviewed new original65 request')
 current=before;steps=[]
 def change(a,b,label):
  nonlocal current
  if type(a)is str:a=a.encode()
  if type(b)is str:b=b.encode()
  current,e=F.replacement(current,a,b,label);steps.append(e)
 def line(prefix,after,label):
  found=[x for x in current.splitlines(keepends=True)if x.startswith(prefix.encode())];need(len(found)==1,'one fixed line '+prefix);change(found[0],after,label)
 line('CURRENT_NATIVE = ','CURRENT_NATIVE = None\n','explicit unbound new application until genuine65')
 line('SMALLINT_COLD_REQUEST = ','SMALLINT_COLD_REQUEST = parse('+repr(json.dumps(cold,separators=(',',':')))+')\n','entire real new-linker cold request')
 line('SMALLINT_COLD_REQUEST_PIN = ','SMALLINT_COLD_REQUEST_PIN = '+repr(pin(cold_raw))+'\n','whole new original65 request identity')
 change('CR["schema"] == "r54.copy-entry-phase64.supervised-original65-build.v1"','CR["schema"] == "r54.page-stack.supervised-original65-build.v1"','explicit page-stack actual original65 scope')
 change("{'bytes': 10899, 'sha256': '851ad01980f43f851ccfc2e50d42a4eac4961c3d11851755ed9b89218b9ea1b7'}",repr({k:cold['controller'][k]for k in('bytes','sha256')}),'whole new executed65 controller identity')
 change("'r54-smallint-copy-phase64-supervised-original65-v1'",repr(launch['idempotency_key']),'exact fresh original65 H invocation key')
 change('request["schema"] == "r54.copy-entry-phase64.complete110.supervised-original65-request.v1"','request["schema"] == "r54.page-stack.complete110.supervised-original65-request.v1"','new explicit complete original65 request scope')
 change('adaptation["schema"] == "r54.copy-entry-phase64.original65.whole-controller-inverse.v1"','adaptation["schema"] == "r54.page-stack.original65.whole-controller-inverse.v1"','new full original65 inverse schema')
 change('len(adaptation["edits"]) == 20, "entire original supervised65 and twenty exact adaptations"','len(adaptation["edits"]) == 26, "entire original supervised65 and twenty-six exact adaptations"','all20 existing plus6 exact controller edits')
 start='def verify_h_cold(Q, CR, J, I, M):\n'
 change(start,AUTHORITY+start,'additional complete real tool-builder-image authority, original machine algorithm untouched')
 change('    del prepared, checked_runtime, checked_units, input_binding, input_binding_raw\n','    page_stack_authority = verify_page_stack_authority(Q, CR, J, I)\n    del prepared, checked_runtime, checked_units, input_binding, input_binding_raw\n','fresh complete actual53 and image relation before final watched reads')
 change('"changed_files": 6, "unchanged_files": 104, "changed_client_files": 2,','"page_stack_authority": page_stack_authority,\n            "changed_files": 6, "unchanged_files": 104, "changed_client_files": 2,','publish separately recomputed new linker authority')
 change('             "cold_resource_profile": actual["resource_profile"],\n','             "cold_resource_profile": actual["resource_profile"],\n             "page_stack_authority": actual["page_stack_authority"],\n','complete machine proof includes full new image relation')
 for a,b in [
  ('r54.copy-phase64.h-original65-all64-diagnostic-machine-readback.v1','r54.page-stack.h-original65-all64-diagnostic-machine-readback.v1'),
  ('r54.copy-phase64.h-original65-all64-diagnostic-machine-request.v1','r54.page-stack.h-original65-all64-diagnostic-machine-request.v1'),
  ('r54.copy-phase64.h-original65-complete64-decoded-machine-stack.v1','r54.page-stack.h-original65-complete64-decoded-machine-stack.v1')]:change(a,b,'explicit '+b)
 ast.parse(current)
 direct=F.source_inverse(before,current,steps,'r54.page-stack.machine.current-target-whole-inverse.v1')
 adaptation=copy.deepcopy(old_adaptation);adaptation['after']=pin(current);adaptation['replacements'] += [{k:e[k]for k in('before_utf8','after_utf8')}for e in steps]
 F.replay_adaptation(original,current,adaptation)
 return dict(original=original,before=before,template=current,direct=direct,adaptation=adaptation,cold=cold,cold_raw=cold_raw,cold_launch=launch,cold_launch_raw=launch_raw)

def write_template(output):
 out=Path(output);need(not out.exists(),'fresh local template directory');data=template()
 files={'PREVIOUS_MACHINE_READBACK.py':data['before'],'ORIGINAL_MACHINE_READBACK.py':data['original'],'MACHINE_TEMPLATE.unbound.py':data['template'],'MACHINE_ADAPTATION.unbound.json':enc(data['adaptation']),'WHOLE_TARGET_INVERSE.unbound.json':enc(data['direct']),'CURRENT_COLD_REQUEST.json':data['cold_raw'],'CURRENT_COLD_LAUNCH.json':data['cold_launch_raw']}
 out.mkdir()
 for n,b in files.items():
  with(out/n).open('xb')as f:f.write(b)
  need((out/n).read_bytes()==b,'whole template output')
 report=dict(schema='r54.page-stack.machine-template.prepared.v1',status='PREPARED_UNBOUND_NO_NATIVE_INHERITANCE',new_machine=pin(data['template']),direct_edits=len(data['direct']['edits']),cumulative_edits=len(data['adaptation']['replacements']),four_original_blocks_unchanged=True,limits=data['cold']['limits'],native=None,actual65=None,machine_execution=None,numerical_qualification=None,outputs={n:pin(b)for n,b in files.items()})
 (out/'TEMPLATE_REPORT.json').write_bytes(enc(report));return report

def prepare_bound(output,actual_directory):
 out=Path(output);A=Path(actual_directory);need(not out.exists(),'fresh local bound machine directory')
 F=helper();data=template();cold=data['cold'];actual=json.loads((A/'ACTUAL_BINDINGS.json').read_bytes())
 need(set(actual)=={'job_id','report','build','product_readback','start','status','streams'} and type(actual['job_id'])is str and actual['job_id'],'exact complete genuine65 binding request')
 local_names={'report':'REPORT.json','build':'build.json','product_readback':'ORIGINAL65_PRODUCT_READBACK.json','start':'START.raw.json','status':'STATUS.raw.json','streams':'STREAMS.raw.json'}
 observed={}
 for key,name in local_names.items():
  row=actual[key];F.exact_row(row);raw=(A/name).read_bytes();need(pin(raw)==F.ident(row),'whole actual65 original '+key);observed[key]=raw
 for key,suffix in [('report','/REPORT.json'),('build','/cold/build.json'),('product_readback','/ORIGINAL65_PRODUCT_READBACK.json')]:need(actual[key]['path']==cold['output']+suffix,'one exact new actual path '+key)
 cr=F.parse(observed['report']);build=F.parse(observed['build']);product=F.parse(observed['product_readback']);native=cr.get('native');F.exact_row(native,cold['output']+'/cold/heptatorch')
 need(cr.get('status')=='PASS_FRESH_ORIGINAL65_DIAGNOSTIC_BUILD' and cr.get('schema')=='r54.page-stack.supervised-original65-build.v1' and cr.get('error')is None,'genuine new65 success required')
 need(build['status']=='PASS_NATIVE_BUILD_ONLY' and build['objects_reused']is False and build['all_inputs_unchanged']is True and len(build['units'])==64 and len(build['processes'])==65 and len(build['inputs'])==70,'complete new original65 build metadata')
 need(cr['native']==product['native'] and F.ident(native)==dict(bytes=build['native_bytes'],sha256=build['native_sha256']) and build['limits']==cold['limits'] and cr['source_index']==cold['source_index'],'entire source/newnative/limits pairing')
 need(cr['build']==actual['build'] and cr['product_readback']==actual['product_readback'] and native['bytes']==16773120 and native['sha256']!=cold['prior_native']['sha256'],'actual freshly rebuilt same-size image has a separately observed identity')
 current,native_edit=F.replacement(data['template'],b'CURRENT_NATIVE = None\n',('CURRENT_NATIVE = '+repr(native)+'\n').encode(),'genuine current65 new application identity')
 ast.parse(current);direct=F.source_inverse(data['before'],current,data['direct']['edits']+[native_edit],'r54.page-stack.machine.current-target-whole-inverse.v1')
 adaptation=copy.deepcopy(data['adaptation']);adaptation['after']=pin(current);adaptation['replacements'].append({k:native_edit[k]for k in('before_utf8','after_utf8')});F.replay_adaptation(data['original'],current,adaptation)
 files={};rows={}
 def add(name,raw):
  need(name not in files,'unique complete prepared output');files[name]=raw;rows[name]=dict(path=CONTROL+'/'+name,**pin(raw));return rows[name]
 original_row=add('ORIGINAL_MACHINE_READBACK.py',data['original']);controller_row=add('CURRENT_MACHINE_READBACK.py',current);adaptation_row=add('MACHINE_ADAPTATION.json',enc(adaptation));add('WHOLE_TARGET_INVERSE.json',enc(direct))
 receipts={k:add('SUPERVISED65_'+k.upper()+'.raw.json',observed[k])for k in('start','status','streams')}
 old_request=(B/'REQUEST.ready.json').read_bytes();q=F.parse(old_request)
 q.update(schema='r54.page-stack.h-original65-all64-diagnostic-machine-request.v1',ready=True,source_index=cold['source_index'],composition=cold['composition_index'],expected_source_counts=cold['expected_source_counts'],native=native,compiler=cold['compiler'],linker=cold['linker'],limits=cold['limits'],build=actual['build'],cold_report=actual['report'],product_readback=actual['product_readback'],cold_request=dict(path=str(Path(cold['controller']['path']).parent/'REQUEST.ready.json'),**pin(data['cold_raw'])),original_readback_controller=original_row,readback_controller=controller_row,controller_adaptation=adaptation_row,output=OUTPUT,cold_execution=dict(controller=cold['controller'],launch=dict(path=str(Path(cold['controller']['path']).parent/'LAUNCH.ready.json'),**pin(data['cold_launch_raw'])),job_id=actual['job_id'],**receipts))
 need(q['execution']==dict(cwd=H,environment=dict(LC_ALL='C',PATH=''),wall_limit_seconds=600) and q['full_SOURCE_admission']is None and q['numerical_qualification']is None,'all original execution and qualification boundaries')
 known={q['cold_request']['path']:data['cold_raw'],q['cold_execution']['launch']['path']:data['cold_launch_raw'],cold['controller']['path']:(C/'SUPERVISED_ORIGINAL65.py').read_bytes(),actual['product_readback']['path']:observed['product_readback']}
 for name,raw in files.items():known[rows[name]['path']]=raw
 index_path=W/'source-actual-v2/SOURCE_INDEX.json'
 if not index_path.exists():index_path=W/'source-copy-phase64-actual-v2/SOURCE_INDEX.json'
 if not index_path.exists():
  index_candidates=[p for p in W.rglob('SOURCE_INDEX.json')if pin(p.read_bytes())==F.ident(cold['source_index'])]
  need(len(index_candidates)>=1,'actual source index already transported');index_path=index_candidates[0]
 index_raw=index_path.read_bytes();need(pin(index_raw)==F.ident(cold['source_index']),'actual current source index complete bytes')
 index=F.parse(index_raw);known[cold['source_index']['path']]=index_raw
 source_root=Path('/tmp/heptatorch-numeric-copy-phase64-v1/candidate/source82');builder_raw=(source_root/'tools/current_runtime/build.py').read_bytes();known[index['source82']['tools/current_runtime/build.py']['path']]=builder_raw
 reads=[]
 def read(row):
  need(row['path']in known,'metadata-only prefix may use only exact locally held originals');raw=known[row['path']];need(pin(raw)==F.ident(row),'whole genuine metadata prefix input');reads.append(dict(input=row,result=pin(raw)));return raw
 prefix=current[:current.index(b'need(sys.flags.isolated and sys.flags.no_site')];ns={'__name__':'_genuine_page_stack65_metadata_only','__file__':controller_row['path']};exec(compile(prefix,controller_row['path'],'exec'),ns);ns['read']=read
 M=ns['module']('_unaltered_original_builder_metadata',index['source82']['tools/current_runtime/build.py'],cold['builder'])
 start=prefix.index(b'def verify_h_cold(Q, CR, J, I, M):\n');stop=prefix.index(b'    adaptation = parse(read(request["controller_adaptation"]))\n',start)
 cut=prefix[start:stop]+b'    return {"job_id": job_id, "all65_metadata_pairs": len(children), "complete_stdout": pin(complete_streams["stdout"]), "complete_stderr": pin(complete_streams["stderr"])}\n'
 exec(compile(cut,controller_row['path']+'#complete-actual-metadata-prefix','exec'),ns);fact=ns['verify_h_cold'](q,cr,build,index,M);need(fact['all65_metadata_pairs']==65,'all actual65 original pairs checked')
 add('REQUEST.ready.json',enc(q));add('REQUEST_WHOLE_INVERSE.json',enc(F.metadata_inverse(old_request,enc(q),'r54.page-stack.machine-request.whole-inverse.v1')))
 launch_before=(B/'LAUNCH.ready.json').read_bytes();launch=F.parse(launch_before);need(launch['timeout_seconds']==600 and launch['memory_max_bytes']==4294967296 and launch['nice']==19 and launch['args'][:4]==['-I','-S','-B','-c'] and launch['env']=={},'all original machine launch limits')
 launch['args'][-1]=current.decode();launch['stdin']=enc(q).decode();launch['idempotency_key']='r54-page-stack-original64-machine-readback-v1'
 add('LAUNCH.ready.json',enc(launch));add('LAUNCH_WHOLE_INVERSE.json',enc(F.metadata_inverse(launch_before,enc(launch),'r54.page-stack.machine-launch.whole-inverse.v1')))
 report=dict(schema='r54.page-stack.machine.prepared.v1',status='PREPARED_GENUINE_COLD_BOUND_MACHINE_NOT_EXECUTED',original_machine=pin(data['original']),previous_machine=pin(data['before']),current_machine=pin(current),actual_cold_report=actual['report'],actual65_metadata_fact=fact,complete_metadata_prefix_reads=reads,current_target_edits=len(direct['edits']),cumulative_original_machine_edits=len(adaptation['replacements']),four_original_computational_blocks_unchanged=True,whole_cold_record_replay_pending=True,all14_limits=cold['limits'],native=native,source_index=cold['source_index'],outputs=copy.deepcopy(rows),machine_execution=None,native_execution=None,full_SOURCE=None)
 out.mkdir()
 for n,b in files.items():
  with(out/n).open('xb')as f:f.write(b)
  need((out/n).read_bytes()==b,'complete prepared output readback')
 (out/'PREPARATION.json').write_bytes(enc(report));return report

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',required=True);p.add_argument('--actual');a=p.parse_args();print(json.dumps(prepare_bound(a.output,a.actual)if a.actual else write_template(a.output),sort_keys=True))

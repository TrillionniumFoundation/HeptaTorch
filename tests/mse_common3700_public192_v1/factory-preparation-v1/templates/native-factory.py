#!/usr/bin/env python3
"""Freeze the unchanged public-192 observer against the complete admitted MSE image."""
from pathlib import Path
import argparse,ast,base64,hashlib,importlib.util,json,os,stat,sys,traceback,zlib
SOURCE={"bytes":11900763,"sha256":"e9f1ce5fedf32ec56eedc73687686afeffeee02e78b4f614f9e4d48665b8cb03"}
IMAGE_SHA="__ACTUAL_RANK_IMAGE_SHA256__"
SOURCE_PROOF={"bytes":0,"sha256":"__ACTUAL_JOINT_SOURCE_PROOF_SHA256__"}
OLD_MANIFEST={"bytes":3184,"sha256":"91ff71310ff559e24ba34d44d94136e1da76af451c7220eb8ddee90cab8737c2"}
COLD_MANIFEST={"bytes":0,"sha256":"__ACTUAL_RANK_COLD_MANIFEST_SHA256__"}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary complete input")
 raw=p.read_bytes();b=p.lstat();need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns")),"stable complete input");return raw
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b)
 p.chmod(0o644);need(read(p)==b,"complete created file readback")
def save(p,d):write(p,(json.dumps(d,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
def prepare(basis,build,out,checker):
 inputs={}
 def admit(p,want=None):
  raw=read(p);actual=pin(raw)
  if want is not None:need(actual==want,"whole exact input "+str(p))
  inputs[str(p.resolve())]=actual;return raw
 oldraw=admit(basis/"native-source-manifest.json",OLD_MANIFEST);old=json.loads(oldraw);original={}
 for name,want in old["files"].items():
  need(Path(name).name==name,"flat complete original observer");original[name]=admit(basis/name,want)
 original["native-source-manifest.json"]=oldraw;need(len(original)==21,"all original 21 producer files")
 coldroot=build.parent/"package";cmraw=admit(coldroot/"native-source-manifest.json",COLD_MANIFEST);cm=json.loads(cmraw)
 need(cm["source"]==SOURCE and cm["functions"]==3700 and len(cm["files"])==15,"all 16 actual joint cold source inputs plus complete admitted dependencies")
 for name,want in cm["files"].items():admit(coldroot/name,want)
 resource_raw=admit(build/"report.json");resource=json.loads(resource_raw)
 pair_raw=admit(build/"build/report.json",resource["paired_report"]);pair=json.loads(pair_raw)
 need(resource["status"]=="PASS_RESOURCE_OBSERVED_PAIRED_PUBLIC_RUNTIME_BUILD_ONLY" and resource["source"]==SOURCE and resource["functions"]==3700 and resource["whole_3700_runtime_built"] and resource["all_inputs_unchanged"] and resource["all_original_resource_limits_preserved"] and resource["whole_original_resource_implementation_unchanged"] and resource["whole_original_supervisor_unchanged"] and resource["sample_count"]>0,"entire original resource gate")
 need(pair["status"]=="PASS_PAIRED_COMPLETE_PUBLIC_RUNTIME_BUILD_ONLY" and pair["source"]==SOURCE and pair["functions"]==3700 and pair["units"]==32 and pair["complete_products_identical"] and pair["inputs_unchanged"] and pair["native_limits_unchanged"],"entire original paired gate")
 sampled=json.loads(admit(build/'control/resource-report.json',resource['resource_report']))
 limits={'schema':'heptatorch.f32-triple3410.paired-resource.v1','startup_disk_bytes':8589934592,'disk_reserve_bytes':2147483648,'startup_memory_bytes':3221225472,'memory_reserve_bytes':2147483648,'group_output_cap_bytes':4294967296,'stop_before_group_bytes':3758096384,'sample_interval_seconds':2,'timeout_seconds':3600}
 need(sampled['profile']==limits and sampled['sample_count']>0 and sampled['final_resource_violation'] is None and sampled['actual_process_resource_violation'] is None,'whole original sampled resource report')
 need(sampled['complete_original_process_inverse']['complete_original_file_inverse'] and sampled['complete_original_process_inverse']['original_PID_incarnation_pidfd_cleanup_and_two_stream_EOF_logic_unchanged'],'complete original supervisor inverse')
 bad=('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup','resource_violation','error')
 terminals=[(build/'control',resource['process'],3600)]+[(build/'build/processes'/r['phase'],r['terminal'],1200) for r in pair['processes']]
 for directory,terminal,timeout in terminals:
  need(terminal['started'] and terminal['exit_code']==0 and terminal['stdout_EOF'] and terminal['stderr_EOF'] and terminal['stderr_bytes']==0 and terminal['timeout_seconds']==timeout and not any(terminal.get(k) for k in bad),'all original cold phase terminal predicates')
  need(json.loads(admit(directory/'terminal.json'))==terminal,'whole original terminal report')
  admit(directory/'request.json') if directory.name!='control' else admit(build/'native-request.json')
  for stream in ('stdout','stderr'):admit(directory/('runner.'+stream),dict(bytes=terminal[stream+'_bytes'],sha256=terminal[stream+'_sha256']))
 native=pair["native"];need(native["sha256"]==IMAGE_SHA and resource["native"]==native,"actual fixed complete image")
 proofraw=admit(build/"build/source/source-admission.json",SOURCE_PROOF);joint_proof=json.loads(proofraw)
 factory_root=Path(__file__).resolve().parent
 binder_raw=admit(factory_root/"joint_source_binding.py",{"bytes":5314,"sha256":"1b14216571aef2236f277ce981f7cc0af13d76ea0b28835e13503bfb7afa4fc1"})
 joint_helper_raw=admit(factory_root/"joint_source_admission.py",{"bytes":16239,"sha256":"3c3e3bfc9ec5b9005ec2e48a21b8ef29a7342b0dafa9fcd12117931d02b700a3"})
 adam_helper_raw=admit(factory_root/"basis-adam-source-admission.py",{"bytes":8903,"sha256":"e52d0b0e2734d0b193b64af51625bfd9716063392a93ce187631c0777f90113c"})
 binding_spec=importlib.util.spec_from_file_location("actual_joint3700_source_binding",factory_root/"joint_source_binding.py")
 binding=importlib.util.module_from_spec(binding_spec);binding_spec.loader.exec_module(binding)
 actual_joint,proof,common_admission,basis_native=binding.admit(build,admit,source_proof=SOURCE_PROOF)
 need(actual_joint==joint_proof,"whole actual joint source proof equals admitted physical source")
 helper_raw=admit(basis_native/"source_admission.py",{"bytes":17601,"sha256":"faced13bbb1703b249dbd391f46cde3c77721ef8fc5d342a7766aac902e62852"})
 helper_spec=importlib.util.spec_from_file_location("common3692_full_source_admission",basis_native/"source_admission.py")
 helper=importlib.util.module_from_spec(helper_spec);helper_spec.loader.exec_module(helper)
 need(helper.SOURCE=={"bytes":11877133,"sha256":"24e1539a478c9a4c5409392c2e0bd775bb5532cb352d20193488f7ff9d4d3de3"} and helper.PROOF=={"bytes":691935,"sha256":"4e1273fadb2758b5023cec62378ab0fa5caa5b75563dca0c1211787df14c8870"},"whole original common source helper identity")
 original_common_proof=helper.validate(proof)
 need(common_admission["source"]==SOURCE and common_admission["source_proof"]==SOURCE_PROOF and
      common_admission["complete_original_Adam_and_parent_admission"]["complete_original_source_admission"]["all353_inputs_reread"],
      "complete physical joint and unchanged common source admission")
 rankproof=proof["complete_MSE_v5_source_proof"]
 need(rankproof['schema']=='heptatorch.mse-native-node3619.source.v5' and
      rankproof['status']=='PASS_COMPLETE_MSE_DIRECT_RANK_SOURCE_ONLY' and
      rankproof['source']=={"bytes":11677464,"sha256":"5b59a4533856cb19be23f712406b87d8c45028aec45e3ae0cf0962bd15ca36ae"} and
      rankproof['previous_source']=={"bytes":11677336,"sha256":"6800cedbdb5d93d144b9348ee6f5aac45eb13916bdbd440997206bbd6fcb8a34"} and
      rankproof['v4_source_proof_identity']=={"bytes":82538,"sha256":"b79ba11480e0fd3f44acd122fd07f093e027632325e5a33bccb3b549120427aa"} and
      rankproof['functions']==3619 and
      rankproof['changed_functions']==['gradient_direct'] and
      rankproof['added_functions']==[] and
      rankproof['unchanged_previous_functions']==3618 and
      rankproof['complete_original_v4_composer_executed'] and
      rankproof['whole_previous_v4_source_inverse'] and
      rankproof['whole_gradient_direct_body_inverse'] and
      len(rankproof['all_five_whole_source_inverses'])==5 and
      all(x['complete_byte_inverse'] for x in rankproof['all_five_whole_source_inverses']) and
      [x['name'] for x in rankproof['all_five_whole_source_inverses']]==['previous_v4','contribution_hooks3619','core3617','original3608','l1_3602'] and
      [x['functions'] for x in rankproof['all_five_whole_source_inverses']]==[3619,3619,3617,3608,3602] and
      rankproof['all_original_source_controls_reexecuted'] and
      rankproof['original_source_control_count']==18 and
      [(x['name'],x['count'],x['all_rejected']) for x in rankproof['original_source_control_groups']]==[('v4',3,True),('original3608',3,True),('core3617',3,True),('capacity',4,True),('contribution_hooks3619',5,True)] and
      rankproof['all_inputs_unchanged'] and
      rankproof['highest_SSA_slot']<=2047 and
      rankproof['original_SSA_ceiling']==2047 and
      rankproof['original_max_block_arguments']==16 and
      len(rankproof['negative_controls'])==4 and
      all(x['status']=='REJECTED' for x in rankproof['negative_controls']) and
      [x['name'] for x in rankproof['negative_controls']]==['removed_parent_rank_predicate','rank_branch_bypassed','parent_rank_read_wrong_ABI','duplicate_gradient_direct'] and
      rankproof['rank_guard']['function']=='gradient_direct' and
      rankproof['rank_guard']['previous_body']=={'bytes':2792,'sha256':'45ee76cbaa6a9a7f08d5cdc07f7b5ec9efee205010f1d183624897aa5420fe12'} and
      rankproof['rank_guard']['derived_body']=={'bytes':2920,'sha256':'f2c94049d2191f7b0c1aef947ca0df77cc6473d328ee09420fd1197ca65771cf'} and
      rankproof['rank_guard']['parent_rank_read']=='getw(count_s,mh28)' and
      rankproof['rank_guard']['comparison']=='parent_rank == count_rank' and
      rankproof['rank_guard']['conjunction']=='numel_equal AND rank_equal' and
      rankproof['rank_guard']['branch_predicate']=='mh42' and
      rankproof['rank_guard']['added_instructions']==3 and
      rankproof['rank_guard']['old_nonoverlap_and_ND_fallback_unchanged'] and
      rankproof['dense_envelope']['functions']==3619 and
      rankproof['public_opcode']==60121 and
      rankproof['graph_tags']==[63280,63281,63282] and
      rankproof['explicit_edge_slots']==[0,1] and
      rankproof['same_parent_edges_preserved'] and
      rankproof['actual_reduced_scalar_data_capacity'] and
      rankproof['original_public_wire_and_numeric_rules_unchanged'] and
      not rankproof['numerical_qualification_transferred'] and
      not rankproof['native_compilation_executed'] and
      not rankproof['fixed_torch_reference_executed'] and
      not rankproof['numerical_tests_executed'],
      'complete leading-rank source proof and original limits')
 proof=rankproof['complete_v4_source_proof']
 previous_raw=admit(build/"build/source/adam3695/common3692/previous-core3692/mse3619/source-admission.json",{"bytes":82538,"sha256":"b79ba11480e0fd3f44acd122fd07f093e027632325e5a33bccb3b549120427aa"})
 need(json.loads(previous_raw)==proof,"complete physical previous source proof")
 need(proof["status"]=="PASS_COMPLETE_MSE_DEDICATED_GRAPH_SOURCE_ONLY" and proof["source"]=={"bytes":11677336,"sha256":"6800cedbdb5d93d144b9348ee6f5aac45eb13916bdbd440997206bbd6fcb8a34"} and proof["functions"]==3619 and proof["whole_source_chain_byte_inverses"] and proof["all_inputs_unchanged"],"complete fixed source proof")
 maps=[]
 for phase in ("native-first","native-second"):
  root=build/"build"/phase
  raw=admit(root/"build.json",pair["builds"][phase]["report"]);report=json.loads(raw)
  need(report["status"]=="PASS_NATIVE_BUILD_ONLY" and report["source_sha256"]==SOURCE["sha256"] and report["native_sha256"]==IMAGE_SHA and report["functions"]==3700 and report["units_planned"]==32 and report["all_inputs_unchanged"] and not report["objects_reused"] and len(report["processes"])==33,"complete fresh build report")
  need(report["limits"]["image_bytes"]==16777216 and report["limits"]["objects"]==64 and report["limits"]["instructions"]==8192 and report["limits"]["functions"]==256 and report["limits"]["stack_bytes"]==8388608,"original native limits")
  items=json.loads(admit(build/"build"/(phase+"-products.json")));need(len(items)==103,"all actual products")
  for name,want in items.items():
   p=Path(name);need(not p.is_absolute() and ".." not in p.parts,"ordinary product path")
   admit(root/p,dict(bytes=want["bytes"],sha256=want["sha256"]));need(stat.S_IMODE((root/p).stat().st_mode)==want["mode"],"whole native product mode")
  admit(root/"runtime.hepta",SOURCE);admit(root/"heptatorch",native);maps.append(items)
 need(maps[0]==maps[1],"all complete 103 paired product bytes and modes")
 out.mkdir(parents=True,exist_ok=False);package=out/"package";package.mkdir()
 for name,raw in original.items():write(package/"basis-mse3608"/name,raw)
 for name in ("cases.json","public_wire.py","basis-resource.py"):write(package/name,original[name])
 records=[]
 def derive(name,changes):
  raw=original[name];text=raw.decode();actual=[]
  for before,after in changes:
   count=text.count(before);need(count>0 and before!=after,"nonempty exact successor edit "+name)
   text=text.replace(before,after);actual.append(dict(before=before,after=after,count=count))
  result=text.encode();reverse=text
  for change in reversed(actual):
   need(reverse.count(change["after"])==change["count"],"exact inverse occurrences "+name)
   reverse=reverse.replace(change["after"],change["before"])
  need(reverse.encode()==raw,"every original observer byte restored "+name)
  ast.parse(result,filename=name);write(package/name,result)
  records.append(dict(target=name,basis="basis-mse3608/"+name,original=pin(raw),derived=pin(result),changes=actual))
 oldtext=original["native.py"].decode();renamed=oldtext.replace("3608","3700")
 start=renamed.index("    need(proof['status']=='PASS_COMPLETE_MSE_SOURCE_ONLY'")
 end=renamed.index("    maps=[]\n",start);oldproof=renamed[start:end]
 originalproof=oldtext[oldtext.index("    need(proof['status']=='PASS_COMPLETE_MSE_SOURCE_ONLY'"):oldtext.index("    maps=[]\n")]
 priorproof=originalproof.replace("proof[","previous[")
 newproof="""    binder_raw=admit(HERE/'joint_source_binding.py',__JOINT_BINDER_PIN__)
    binding_spec=importlib.util.spec_from_file_location('actual_joint3700_observer_source',HERE/'joint_source_binding.py')
    binding=importlib.util.module_from_spec(binding_spec);binding_spec.loader.exec_module(binding)
    actual_joint,parent_proof,joint_admission,basis_native=binding.admit(a.build_output,admit,source_proof=__JOINT_PROOF_PIN__)
    need(actual_joint==proof,'entire actual joint source proof admitted immediately before public observation')
    proof=parent_proof
    helper_raw=admit(HERE/'common_source_admission.py',{"bytes":17601,"sha256":"faced13bbb1703b249dbd391f46cde3c77721ef8fc5d342a7766aac902e62852"})
    helper_spec=importlib.util.spec_from_file_location('actual_common3692_mse_source',HERE/'common_source_admission.py')
    helper=importlib.util.module_from_spec(helper_spec);helper_spec.loader.exec_module(helper)
    need(helper.SOURCE=={"bytes":11877133,"sha256":"24e1539a478c9a4c5409392c2e0bd775bb5532cb352d20193488f7ff9d4d3de3"} and helper.PROOF=={"bytes":691935,"sha256":"4e1273fadb2758b5023cec62378ab0fa5caa5b75563dca0c1211787df14c8870"},'complete original common3692 source helper')
    helper.validate(proof)
    rankproof=proof['complete_MSE_v5_source_proof']
    need(rankproof['schema']=='heptatorch.mse-native-node3619.source.v5' and
         rankproof['status']=='PASS_COMPLETE_MSE_DIRECT_RANK_SOURCE_ONLY' and
         rankproof['source']=={"bytes":11677464,"sha256":"5b59a4533856cb19be23f712406b87d8c45028aec45e3ae0cf0962bd15ca36ae"} and
         rankproof['previous_source']=={"bytes":11677336,"sha256":"6800cedbdb5d93d144b9348ee6f5aac45eb13916bdbd440997206bbd6fcb8a34"} and
         rankproof['v4_source_proof_identity']=={"bytes":82538,"sha256":"b79ba11480e0fd3f44acd122fd07f093e027632325e5a33bccb3b549120427aa"} and
         rankproof['functions']==3619 and
         rankproof['changed_functions']==['gradient_direct'] and
         rankproof['added_functions']==[] and
         rankproof['unchanged_previous_functions']==3618 and
         rankproof['complete_original_v4_composer_executed'] and
         rankproof['whole_previous_v4_source_inverse'] and
         rankproof['whole_gradient_direct_body_inverse'] and
         len(rankproof['all_five_whole_source_inverses'])==5 and
         all(x['complete_byte_inverse'] for x in rankproof['all_five_whole_source_inverses']) and
         [x['name'] for x in rankproof['all_five_whole_source_inverses']]==['previous_v4','contribution_hooks3619','core3617','original3608','l1_3602'] and
         [x['functions'] for x in rankproof['all_five_whole_source_inverses']]==[3619,3619,3617,3608,3602] and
         rankproof['all_original_source_controls_reexecuted'] and
         rankproof['original_source_control_count']==18 and
         [(x['name'],x['count'],x['all_rejected']) for x in rankproof['original_source_control_groups']]==[('v4',3,True),('original3608',3,True),('core3617',3,True),('capacity',4,True),('contribution_hooks3619',5,True)] and
         rankproof['all_inputs_unchanged'] and
         rankproof['highest_SSA_slot']<=2047 and
         rankproof['original_SSA_ceiling']==2047 and
         rankproof['original_max_block_arguments']==16 and
         len(rankproof['negative_controls'])==4 and
         all(x['status']=='REJECTED' for x in rankproof['negative_controls']) and
         [x['name'] for x in rankproof['negative_controls']]==['removed_parent_rank_predicate','rank_branch_bypassed','parent_rank_read_wrong_ABI','duplicate_gradient_direct'] and
         rankproof['rank_guard']['function']=='gradient_direct' and
         rankproof['rank_guard']['previous_body']=={'bytes':2792,'sha256':'45ee76cbaa6a9a7f08d5cdc07f7b5ec9efee205010f1d183624897aa5420fe12'} and
         rankproof['rank_guard']['derived_body']=={'bytes':2920,'sha256':'f2c94049d2191f7b0c1aef947ca0df77cc6473d328ee09420fd1197ca65771cf'} and
         rankproof['rank_guard']['parent_rank_read']=='getw(count_s,mh28)' and
         rankproof['rank_guard']['comparison']=='parent_rank == count_rank' and
         rankproof['rank_guard']['conjunction']=='numel_equal AND rank_equal' and
         rankproof['rank_guard']['branch_predicate']=='mh42' and
         rankproof['rank_guard']['added_instructions']==3 and
         rankproof['rank_guard']['old_nonoverlap_and_ND_fallback_unchanged'] and
         rankproof['dense_envelope']['functions']==3619 and
         rankproof['public_opcode']==60121 and
         rankproof['graph_tags']==[63280,63281,63282] and
         rankproof['explicit_edge_slots']==[0,1] and
         rankproof['same_parent_edges_preserved'] and
         rankproof['actual_reduced_scalar_data_capacity'] and
         rankproof['original_public_wire_and_numeric_rules_unchanged'] and
         not rankproof['numerical_qualification_transferred'] and
         not rankproof['native_compilation_executed'] and
         not rankproof['fixed_torch_reference_executed'] and
         not rankproof['numerical_tests_executed'],
         'complete leading-rank source proof and original limits')
    proof=rankproof['complete_v4_source_proof']
    need(proof['status']=='PASS_COMPLETE_MSE_DEDICATED_GRAPH_SOURCE_ONLY' and proof['source']=={"bytes":11677336,"sha256":"6800cedbdb5d93d144b9348ee6f5aac45eb13916bdbd440997206bbd6fcb8a34"} and proof['functions']==3619 and
         proof['whole_source_chain_byte_inverses'] and proof['all_inputs_unchanged'] and proof['actual_reduced_scalar_data_capacity'] and
         proof['explicit_edge_slots']==[0,1] and proof['same_parent_edges_preserved'] and
         proof['original_SSA_ceiling']==2047 and proof['original_max_block_arguments']==16 and proof['highest_SSA_slot']<=2047 and
         proof['public_opcode']==60121 and proof['reductions']==dict(none=0,mean=1,sum=2) and proof['graph_tags']==[63280,63281,63282] and
         proof['original_public_wire_and_numeric_rules_unchanged'] and len(proof['negative_controls'])==3 and
         all(c['status']=='REJECTED' for c in proof['negative_controls']) and not proof['numerical_qualification_transferred'],
         'complete dedicated MSE source proof and original source limits')
    chain=proof['source_chain'];previous=chain['original3608']
"""+priorproof.replace("previous['source']==SOURCE","previous['source']=={'bytes':11638206,'sha256':'99cef7bcb2abdc3a9c8d8886041512035ac727a8b478fedf516ed1d265ecfc8b'}")+"""    core=chain['core3617'];hooks=chain['contribution_hooks3619'];edge=chain['explicit_two_edges'];capacity=core['capacity_source_proof']
    need(core['status']=='PASS_COMPLETE_MSE_GRAPH_CORE_SOURCE_ONLY' and core['functions']==3617 and core['whole_parent_byte_inverse'] and
         core['whole_producer_inverse'] and core['all_inputs_unchanged'] and len(core['negative_controls'])==3 and
         all(c['status']=='REJECTED' for c in core['negative_controls']), 'complete graph-core source proof')
    need(capacity['status']=='PASS_COMPLETE_SOURCE_ONLY' and capacity['functions']==3610 and capacity['all_inputs_unchanged'] and
         len(capacity['negative_controls'])==4 and all(c['status']=='REJECTED' for c in capacity['negative_controls']) and
         capacity['whole_constructor_inverse']['complete_forward_and_inverse'], 'complete scalar-capacity source proof')
    need(hooks['status']=='PASS_COMPLETE_SOURCE_ONLY' and hooks['functions']==3619 and hooks['whole_parent_byte_inverse'] and
         hooks['all_inputs_unchanged'] and len(hooks['negative_controls'])==5 and all(c['status']=='REJECTED' for c in hooks['negative_controls']) and
         all(v['whole_original_inverse'] for v in hooks['whole_original_hook_inverses'].values()), 'complete contribution hooks source proof')
    need(edge['functions']==3619 and edge['whole_parent_inverse'] and edge['whole_body_forward_inverse'] and edge['other_functions_unchanged']==3618 and
         edge['per_function_check'] and edge['strict_parser'], 'complete explicit two-edge source proof')
"""
 need(newproof.count('__JOINT_BINDER_PIN__')==1 and newproof.count('__JOINT_PROOF_PIN__')==1,'exact whole joint observer bindings')
 newproof=newproof.replace('__JOINT_BINDER_PIN__',repr(pin(binder_raw))).replace('__JOINT_PROOF_PIN__',repr(SOURCE_PROOF))
 source_line=next(x for x in renamed.splitlines() if x.startswith('SOURCE='))
 native_line=next(x for x in renamed.splitlines() if x.startswith('NATIVE='))
 derive('native.py',[
  ('3608','3700'),(source_line,'SOURCE='+repr(SOURCE)),(native_line,'NATIVE='+repr(native)),
  ("dict(bytes=36583,sha256='da1cc29a48df46fb988eac54b4219be9d624eb491e0a0d763ebc3e6f4376f6b2')",repr(pin(pair_raw))),
  ("dict(bytes=6225,sha256='9efbe626ee226a5210a685cd135345e9e3033289beb57686e390b88c545d7b23')",repr(pin(proofraw))),
  (oldproof,newproof),("pair['units']==31","pair['units']==32"),("build['units_planned']==31","build['units_planned']==32"),
  ('len(maps[0])==100','len(maps[0])==103'),('all 100 paired product identities','all 103 paired product identities')])
 derive('run_native.py',[('3608','3700')])
 save(package/'observer-inverses.json',dict(previous_manifest=OLD_MANIFEST,records=records))
 save(package/'actual-cold-admission.json',dict(source=SOURCE,native=native,source_proof=pin(proofraw),paired_report=pin(pair_raw),resource_report=pin(resource_raw),
  units=32,products=103,both_full_images_read=True,all_complete_cold_reports_read=True,all_206_product_bytes_and_modes_read=True,
  all_complete_cold_source_inputs_read=True,inputs=inputs,native_executed=False,numerical_qualification=False))
 write(package/'common_source_admission.py',helper_raw)
 write(package/'joint_source_binding.py',binder_raw)
 write(package/'joint_source_admission.py',joint_helper_raw)
 write(package/'basis-adam-source-admission.py',adam_helper_raw)
 write(package/'source_check.py',checker)
 write(package/'README.md',b'# Dedicated MSE public192 observer\n\nThe original 192 cases, 288 backward cycles, 1680 tensor snapshots and 6624 complete public frames are unchanged.\nThe original 21 source files and six inverses are retained. Two complete observer inverses bind the actual common3700 source and paired image; the complete common source admission helper is included.\nThe original resource, process, snapshot and numerical rules are unchanged. This source package alone grants no numerical qualification.\n')
 files={str(p.relative_to(package)):pin(read(p)) for p in sorted(package.rglob('*')) if p.is_file()}
 need(len(files)==34,'complete 34 files before self-excluded manifest')
 save(package/'native-source-manifest.json',dict(schema='heptatorch.mse-loss3700.public192-native-source.v1',source=SOURCE,native=native,files=files,
  original_manifest=OLD_MANIFEST,whole_file_inverses=8,cases=192,cycles=288,snapshots=1680,frames=6624))
 for path,want in inputs.items():need(pin(read(Path(path)))==want,'all complete cold inputs unchanged after preparation')
 save(out/'preparation.json',dict(status='PASS_COMPLETE_COMMON3700_MSE_PUBLIC192_PREPARATION_ONLY',source=SOURCE,native=native,manifest=pin(read(package/'native-source-manifest.json')),
  source_files=35,source_inputs=len(inputs),whole_file_inverses=8,all_inputs_unchanged=True,source_checker_executed=False,native_executed=False,numerical_qualification=False))
 return package

def make_controller(template,package,build,root,out):
 import gzip
 original=template;current=original.decode();changes=[]
 def change(before,after):
  nonlocal current
  count=current.count(before);need(count>0 and before!=after,'complete controller substitution')
  current=current.replace(before,after);changes.append(dict(before=before,after=after,count=count))
 manifest=pin(read(package/'native-source-manifest.json'))
 change('ROOT=Path("/tmp/HeptaTorch-mse-loss3608-public192-native-H-v1")','ROOT=Path('+repr(str(root))+')')
 change('BUILD=Path("/tmp/HeptaTorch-mse-loss3608-native-H-v1/native-sampled-v1")','BUILD=Path('+repr(str(build))+')')
 change('MANIFEST={"bytes":3184,"sha256":"91ff71310ff559e24ba34d44d94136e1da76af451c7220eb8ddee90cab8737c2"}','MANIFEST='+repr(manifest))
 change('need(len(payload)==21,','need(len(payload)==35,')
 change(' need(Path(name).name==name and name not in (".",".."),"flat whole package")',
        ' need(not Path(name).is_absolute() and name not in (".","..") and ".." not in Path(name).parts and str(Path(name))==name,"complete relative source path")')
 change(' p=package/name\n with p.open("xb") as f:f.write(b)',' p=package/name;p.parent.mkdir(parents=True,exist_ok=True)\n with p.open("xb") as f:f.write(b)')
 change('heptatorch.mse-loss3608.public192-native.complete-stage.v1','heptatorch.mse-loss3700.public192-native.complete-stage.v1')
 inverse=current
 for item in reversed(changes):
  need(inverse.count(item['after'])==item['count'],'complete controller inverse occurrence');inverse=inverse.replace(item['after'],item['before'])
 need(inverse.encode()==original,'all original public controller bytes restored')
 ast.parse(current);write(out/'controller-template.py',current.encode())
 save(out/'controller-inverse.json',dict(original=pin(original),derived=pin(current.encode()),changes=changes,whole_original_inverse=True,
  original_phase_limits_and_predicates_unchanged=True))
 payload={str(p.relative_to(package)):dict(pin=pin(read(p)),base64=base64.b64encode(read(p)).decode()) for p in sorted(package.rglob('*')) if p.is_file()}
 encoded=base64.b64encode(gzip.compress(json.dumps(payload,sort_keys=True,separators=(',',':')).encode(),mtime=0)).decode()
 need(current.count('__PAYLOAD__')==1,'single complete payload binding');controller=current.replace('__PAYLOAD__',encoded).encode();ast.parse(controller)
 write(out/'controller.py',controller)
 return controller

def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for name in ('basis','build-output','output','checker','controller-template','native-output'):p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--execute',action='store_true');a=p.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated source preparation')
 for path in (a.basis,a.build_output,a.output,a.checker,a.controller_template,a.native_output):need(path.is_absolute(),'explicit absolute roots')
 package=prepare(a.basis,a.build_output,a.output,read(a.checker))
 controller=make_controller(read(a.controller_template),package,a.build_output,a.native_output,a.output)
 print(json.dumps(dict(status='PASS_COMPLETE_PUBLIC192_FACTORY_ONLY',controller=pin(controller),manifest=pin(read(package/'native-source-manifest.json')),
  source=SOURCE,source_files=35,cases=192,frames=6624,native_executed=False,numerical_qualification=False),sort_keys=True),flush=True)
 if a.execute:os.execv(sys.executable,[sys.executable,'-I','-S','-B',str(a.output/'controller.py')])
if __name__=='__main__':main()


"""Independently recompose the bounded triple source after all original source gates."""
import importlib.util,json,sys
from pathlib import Path

def module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m

def admit(C,parent,inputs,read,pin,need):
 root=Path(C['triple_source_root']);package=Path(C['triple_source_package'])
 def bind(path,wanted=None):
  raw=read(path);actual=pin(raw)
  if wanted is not None:need(actual==wanted,'whole triple input '+str(path))
  inputs[str(path)]=actual;return raw
 need(pin(parent)==dict(bytes=11117974,sha256='efe1f0747ae8223b0b98a2b7accd47dbc3d7654c1535300d4c64bbbca0087890'),'exact source returned by all original double gates')
 source=bind(root/'source/aggregate.hepta',C['triple_source_pin'])
 proof_raw=bind(root/'source/source-admission.json',C['triple_source_proof_pin']);proof=json.loads(proof_raw)
 outer_raw=bind(root/'report.json',C['triple_source_outer_pin']);outer=json.loads(outer_raw)
 need(outer['status']=='PASS_COMPLETE_ACTUAL_SOURCE' and outer['functions']==3410 and outer['source']==pin(source) and outer['source_report']==pin(proof_raw) and outer['all_inputs_unchanged'],'actual complete source producer result')
 t=outer['actual_process'];terminal=json.loads(bind(root/'process/terminal.json'))
 need(terminal==t and t['started'] and t['exit_code']==0 and t['stdout_EOF'] and t['stderr_EOF'] and t['stderr_bytes']==0 and t['timeout_seconds']==300 and not any(t.get(k) for k in ('timed_out','forced_cleanup','cleanup_errors','execution_error','terminated_process_groups','running_descendants_after_cleanup')),'complete actual source process')
 for ch in ('stdout','stderr'):bind(root/'process'/('runner.'+ch),dict(bytes=t[ch+'_bytes'],sha256=t[ch+'_sha256']))
 source_index=bind(package/'source-index.json',C['triple_source_pins']['source-index.json']);lock=json.loads(source_index)
 need(set(C['triple_source_pins'])==set(lock['files'])|{'source-index.json'} and len(C['triple_source_pins'])==8 and {p.name for p in package.iterdir()}==set(C['triple_source_pins']),'entire8-file source package')
 for name,want in C['triple_source_pins'].items():bind(package/name,want)
 need(all(lock['files'][n]==p for n,p in C['triple_source_pins'].items() if n!='source-index.json'),'complete source index policy')
 M=module(package/'compose.py','whole_triple_source_producer_for_cold')
 parser=M.module('basis-call-checker.py');ssa=M.module('basis-source-checker.py');slots=M.module('basis-ssa-slot-checker.py')
 old=parser.functions(parent.decode());need(len(old)==3395,'all original3395 functions')
 new,replaced,inverses=M.derive(old);current={**old,**replaced,**new}
 emitted=parent.decode()
 for name,body in replaced.items():need(emitted.count(old[name])==1,'one complete original body');emitted=emitted.replace(old[name],body,1)
 emitted+=''.join(new.values())
 need(emitted.encode()==source and len(current)==3410 and parser.functions(emitted)==current,'independent whole-source recomposition')
 for name,body in current.items():ssa.check_function(name,body.encode());need(slots.highest_slot(body.encode())<=2047,'original complete SSA slot budget')
 parser.check_calls(old,current)
 inv_raw=bind(root/'source/whole-parent-inverse.json',proof['whole_parent_inverse']);inv=json.loads(inv_raw)
 need(inv['parent']==pin(parent) and inv['source']==pin(source) and inv['changed']==replaced and inv['added']==new and inv['clone_inverses']==inverses and inv['whole_original_entries']=={n:old[n] for n in replaced} and inv['whole_parent_inverse'],'complete actual whole-parent inverse contents')
 recovered=emitted
 for body in reversed(list(new.values())):need(recovered.endswith(body),'complete new suffix inverse');recovered=recovered[:-len(body)]
 for n,b in replaced.items():need(recovered.count(b)==1,'one inverse entry');recovered=recovered.replace(b,old[n],1)
 need(recovered.encode()==parent and all(current[n]==old[n] for n in set(old)-set(replaced)),'entire parent recovered and3391 untouched bodies')
 need(proof['status']=='PASS_COMPLETE_SOURCE_INVERSE' and proof['functions']==3410 and proof['source']==pin(source) and proof['parent']==pin(parent) and proof['source_index']==pin(source_index) and proof['all3391_other_function_bodies_unchanged'] and proof['all3410_function_SSA_checked'] and proof['whole_call_arities_and_DAG_checked'] and proof['all_inputs_unchanged'],'all actual complete source clauses')
 parent_native=bind(Path(C['triple_parent_native']),C['expected_double_native'])
 return source,proof_raw,dict(parent_source=pin(parent),parent_native=pin(parent_native),source=pin(source),actual_source_report=pin(outer_raw),source_proof=pin(proof_raw),source_index=pin(source_index),complete_parent_inverse=True,all3410_SSA_and_calls_rechecked=True,original3391_bodies_unchanged=True,all_original_double_source_admission_gates_precede_this_gate=True)

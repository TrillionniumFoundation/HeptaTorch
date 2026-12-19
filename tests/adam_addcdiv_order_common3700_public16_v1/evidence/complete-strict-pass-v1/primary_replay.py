#!/usr/bin/env python3
"""Independently replay complete archived traffic/numbers and actual source-report inverses."""
import argparse,ast,hashlib,importlib.util,json,stat,types
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def module(path,name):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--restored',type=Path,required=True);p.add_argument('--manifest',type=Path,required=True);p.add_argument('--source',type=Path,required=True);p.add_argument('--reference',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 manifest_raw=a.manifest.read_bytes();need(pin(manifest_raw)==dict(bytes=220717,sha256='34efc8ad2d921b3b7075f71f3c7c3b17bd5c728d12b95e82f3d2b54358648dfb'),'complete actual archive manifest')
 m=json.loads(manifest_raw);by_original={row['actual_source_path']:(name,row) for name,row in m['members'].items()}
 need(len(by_original)==len(m['members'])==166,'all distinct complete original paths')
 readback={}
 def get(path,want=None):
  name,row=by_original[str(path)];local=a.restored/name
  raw=local.read_bytes();identity=pin(raw)
  need(identity=={k:row[k] for k in ('bytes','sha256')} and stat.S_IMODE(local.stat().st_mode)==row['original_mode'],'complete local copy actual original byte/mode')
  if want is not None:need(identity=={k:want[k] for k in ('bytes','sha256')},'requested complete child identity')
  if want is not None and 'mode' in want:need(row['original_mode']==want['mode'],'requested original mode')
  readback[str(path)]=identity;return raw
 def obj(path,want=None):return json.loads(get(path,want))
 for path in by_original:get(path)
 strict=obj(m['strict_path'],m['original_strict_report']);native_root=Path(m['source_root'])
 outer=obj(native_root/'report.json',m['original_native_outer']);Nraw=get(native_root/'native/report.json',m['original_native_report']);N=json.loads(Nraw)
 need(strict['native_observation']==pin(Nraw) and outer['native_report']==pin(Nraw),'same entire terminal/native/strict')
 for path,row in strict['inputs'].items():
  if path in by_original:get(path,row)
 plan_raw=(a.source/'cases.json').read_bytes();need(pin(plan_raw)==dict(bytes=50144,sha256='df2acae232d181da2bf6d40c51de05d15f662c472edfd8ec7fb3fb3910ec1e55'),'unchanged original16 plan')
 plan=json.loads(plan_raw);need(plan['comparison']==dict(policy='exact_complete_finite_words_and_all_public_metadata',f32_tolerance=0,f64_tolerance=0,signed_zero_exact=True),'unchanged zero tolerance including signed zero')
 reference_raw=a.reference.read_bytes();need(pin(reference_raw)==strict['fixed_reference']==dict(bytes=2234928,sha256='afa35abf595e9ad5589265211a93e7f75bfc0891a93f1a2802fc986ebd5923b1'),'whole unchanged original reference observation')
 reference=json.loads(reference_raw);compare_raw=(a.source/'compare.py').read_bytes()
 need(pin(compare_raw)==dict(bytes=57949,sha256='fd3ce43cc80808108724c0efc4f24af419081120ab44e658fa2e0b8d7798a434'),'complete frozen actual pure reader')
 C=module(a.source/'compare.py','original_adam16_immutable_pure')
 parsed=ast.parse(compare_raw);main=next(n for n in parsed.body if isinstance(n,ast.FunctionDef) and n.name=='main')
 block=main.body[118:131]
 need(len(block)==13 and isinstance(block[0],ast.Assign) and ast.unparse(block[0])=='differences = []' and [n.name for n in block if isinstance(n,ast.FunctionDef)]==['tensor','state','phase','replay'],'exact complete frozen numeric and replay block')
 env=dict(vars(C),N=N,R=reference,plan=plan,plan_raw=plan_raw,a=types.SimpleNamespace(native=native_root),get=get,obj=obj)
 exec(compile(ast.Module(body=block,type_ignores=[]),str(a.source/'compare.py'), 'exec'),env)
 need(env['differences']==strict['differences']==[] and strict['difference_count']==0 and env['counts']==strict['counters'],'entire independently replayed exact numeric counts and zero differences')
 need(env['wire_totals']==strict['wire_totals'] and env['wire_case_reports']==strict['wire_cases'],'all complete per-case actual frame/lifetime/release results unchanged')
 rb_raw=(a.source/'native/complete_source_rebinding.py').read_bytes();need(pin(rb_raw)==dict(bytes=14515,sha256='016c7b46e02577ba747f30282abcd98f0b869396d8da9d8d4d583e569efdd573'),'frozen whole-child dependency comparator')
 ph_raw=(a.source/'native/physical_source_rebinding.py').read_bytes();need(pin(ph_raw)==dict(bytes=8214,sha256='6d4aee6679922243ab69f6ad2048e29b03c4e25fe06490979dea9351c400dd65'),'frozen exact path comparator')
 Rb=module(a.source/'native/complete_source_rebinding.py','original_actual_raw_report_rebinding')
 admission=obj(native_root/'native/production-admission.json',N['production_admission'])
 saved_raw=get(native_root/'native/complete-source-rebinding.json',admission['complete_source_rebinding']);saved=json.loads(saved_raw)
 before=saved['original_root'];after=saved['reproduction_root']
 actual=Rb.compare(get(Path(before)/'source-admission.json',saved['original_source_proof']),get(Path(after)/'source-admission.json',saved['reproduced_source_proof']),
  get(m['original_cold_physical_path'],saved['original_physical_admission']),get(native_root/'native/reproduced-physical-source-admission.json',saved['reproduced_physical_admission']),before,after,get)
 need(Rb.encoded(actual)==saved_raw and actual==admission['complete_rebinding_report'],'complete actual rebinding report byte-for-byte independently reproduced')
 need(C.AUDIT==dict(process_attempts=0,Torch_import_attempts=0),'no process or Torch attempted in independent reader')
 report=dict(status='PASS_COMPLETE_ARCHIVED_ORIGINAL16_NUMBERS_TRAFFIC_AND_ACTUAL_RAW_REPORT_INVERSES',
  archive_manifest=pin(manifest_raw),strict=pin(get(m['strict_path'])),native=pin(Nraw),original_reference=pin(reference_raw),original_plan=pin(plan_raw),
  pure_source=pin(compare_raw),whole_child_comparator=pin(rb_raw),path_comparator=pin(ph_raw),actual_rebinding=pin(saved_raw),
  complete_restored_originals=len(by_original),complete_read_originals=len(readback),counters=env['counts'],difference_count=0,
  wire_totals=env['wire_totals'],wire_cases=env['wire_case_reports'],
  complete_numeric_and_replay_AST_reused_without_changes=True,complete_actual_raw_report_inverses_reexecuted=True,
  all_fourteen_actual_child_files_fully_rechecked=True,source_raw_equal=actual['source_proof_raw_bytes_equal'],physical_raw_equal=actual['physical_admission_raw_bytes_equal'],
  local_copy_original_inode_identity_claimed=False,full_remote_custody_reexecuted=False,existing_actual_H_strict_report_retained=True,
  audit=C.AUDIT,native_executed=False,Torch_executed=False,true_F64_parameter_scope_qualified=False,full_precision_hyperparameter_scope_qualified=False,whole_PyTorch_rewrite_complete=False)
 encoded=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n').encode();a.output.write_bytes(encoded);a.output.chmod(0o644)
 print(json.dumps(dict(status=report['status'],counters=report['counters'],difference_count=0,report=pin(encoded))))
if __name__=='__main__':main()

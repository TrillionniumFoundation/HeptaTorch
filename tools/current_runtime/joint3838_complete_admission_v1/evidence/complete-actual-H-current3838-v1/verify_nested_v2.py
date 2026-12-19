"""Independent full-dictionary joins for preserved actual J/E and original parent."""
from pathlib import Path
import hashlib,json,stat,sys
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def canonical(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and len(sys.argv)==5
 current,parent,binding_path,out=map(Path,sys.argv[1:]);jr=current.read_bytes();pr=parent.read_bytes();binding_raw=binding_path.read_bytes();j=json.loads(jr);p=json.loads(pr)
 assert pin(jr)==dict(bytes=3249894,sha256='58814b0b77d3fc0de6f78347e5dde1572c70c2fcfe540ee420ff1898461e826f')
 assert pin(pr)==j['original_parent_admission_raw']==dict(bytes=1873721,sha256='128f461d05b34b3d9b3c67a548b2c69852044974b9f842e148d8244e3e543a74')
 assert p['audit']==j['audit']==dict(process_attempts=0,Torch_import_attempts=0)
 assert j['original_parent_admission']=={k:v for k,v in p.items()if k!='audit'}
 inputs=j['inputs'];assert len(inputs)==1981 and len(p['inputs'])==1317
 for path,row in inputs.items():
  assert Path(path).is_absolute()and '..'not in Path(path).parts
  assert set(row)=={'bytes','sha256','mode','physical'}and len(row['physical'])==7
  physical=row['physical'];assert physical[2]==row['bytes']and stat.S_ISREG(physical[3])and stat.S_IMODE(physical[3])==row['mode']and physical[4]==1
 for path,row in p['inputs'].items():assert inputs[path]==row
 e=j['complete3838_source_capacity_evidence'];assert pin(canonical(e))==j['complete_source_capacity_evidence_pin']==dict(bytes=92374,sha256='ed07571c09cd6f8644deb304448854f30730d8ea91f15d0a546f3dfd63e24278')
 assert e['status']=='PASS_FULL_SOURCE_CAPACITY_AND_PHYSICAL_INPUTS_ONLY'and len(e['physical_inputs'])==200
 assert pin(binding_raw)==j['portable_input_binding']==dict(bytes=3710,sha256='8f8bf0fb74a632e0dd5ba5aeb611418bde7b32231d06c0e86e2363c06a591d07')
 assert e['portable_binding']==json.loads(binding_raw)and canonical(e['portable_binding'])==binding_raw
 assert len(e['portable_binding']['roots'])==19 and len(e['portable_binding']['reports'])==11
 for path,row in e['physical_inputs'].items():
  physical=row['physical'];assert len(physical)==7
  mapped=dict(row,physical=[physical[0],physical[1],physical[4],physical[2],physical[3],physical[5],physical[6]])
  assert inputs[path]==mapped,(path,inputs[path],mapped)
 for name in ('whole_component_and_parent_inverses','whole_source_checks_reexecuted','old_admit_status_proof_reexecuted','all_inputs_unchanged','full_current_source_report_recomputed','full_current_graft_report_recomputed','full_current_projection_adaptation_recomputed','all_original800_in_actual_partition'):assert e[name]
 assert len(j['original_limits'])==14 and j['original_limits']==e['original_limits']
 assert j['original_phase_timeout_seconds']==e['original_phase_timeout_seconds']==1200 and j['original_outer_timeout_seconds']==e['original_outer_timeout_seconds']==3600
 assert len(j['joint_controls'])==10 and all(x['rejected']for x in j['joint_controls']) and len(j['original_retained_adapter_controls']['controls'])==6
 for name in ('Torch_executed','new_native_executed','new_numeric_qualification_granted','original14_qualified','original35_qualified','full_PyTorch_rewrite_complete'):assert not j[name]
 assert not e['Torch_executed']and not e['native_executed']and not e['numerical_qualification_granted']
 report=dict(status='PASS_COMPLETE_PARENT_AND_CURRENT_E_PHYSICAL_LEDGER_JOINS',current=pin(jr),parent=pin(pr),complete_nested_E=pin(canonical(e)),all1981_J_inputs_schema_verified=True,all1317_parent_input_rows_entirely_equal=True,all200_E_input_rows_entirely_equal_after_exact_documented_tuple_order=True,entire_parent_dictionary_equal_except_explicit_standalone_audit_field=True,parent_and_current_audit_zero=True,all14_limits_equal=True,original1200_and3600=True,ten_actual_joint_refusals=True,six_actual_adapter_refusals=True,native_executed=False,Torch_executed=False,physical_identity_not_transferred=True)
 raw=canonical(report)
 with out.open('xb')as f:f.write(raw)
 out.chmod(0o644);print(raw.decode(),end='')
if __name__=='__main__':main()

"""Finite, deterministic source-proof controls; no tensor/native execution."""
import ast
import hashlib
import json
from pathlib import Path
import sys
import types

def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def need(ok, text):
    if not ok:
        raise ValueError("publication source controls: "+text)

def load(path):
    data=path.read_bytes()
    m=types.ModuleType("_publication_controls_target")
    m.__file__=str(path);sys.modules[m.__name__]=m
    exec(compile(data,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__)
    return m,data

def replace_one(raw,a,b):
    a,b=a.encode(),b.encode()
    need(raw.count(a)==1 and a!=b,"one exact control mutation")
    changed=raw.replace(a,b,1)
    need(changed.replace(b,a,1)==raw,"whole mutated-body reverse")
    return changed,dict(before=a.decode(),after=b.decode())

def main():
    import argparse
    ap=argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--module",type=Path,required=True)
    ap.add_argument("--source",type=Path,required=True)
    ap.add_argument("--canonical",type=Path,required=True)
    ap.add_argument("--output",type=Path,required=True)
    a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    m,producer=load(a.module)
    before={str(p):m.snapshot(p) for p in [a.module,a.source,a.canonical,*m.source_paths()]}
    raw=a.source.read_bytes();oldraw=a.canonical.read_bytes()
    need(m.sha(raw)==m.SOURCES[0] and m.sha(oldraw)==m.CANONICAL,"exact original full inputs")
    actual,old=m.functions(raw),m.functions(oldraw)
    basis,guard,binary,original_reader=m.load_helpers()
    positive=m.prove_bodies(actual,old,basis,guard,binary,enforce_body_pins=False)
    need(positive["complete_cells"]==952,"positive semantic proof without fixed-body pin shortcut")
    rows=[]
    mutations=[
      ("nonunary32_enters_new_graph",m.ROOT,'  v1:u64 = const() {"value":3}\n','  v1:u64 = const() {"value":32}\n',"semantic"),
      ("detach_admits_rank4",m.CANDIDATE,'  v6:u64 = const() {"value":5}\n','  v6:u64 = const() {"value":4}\n',"semantic"),
      ("integer_new_publish_admits_rank4","int64mm_v2_publish",'  v8:u64 = const() {"value":4}\n','  v8:u64 = const() {"value":3}\n',"semantic"),
      ("floating_new_publish_admits_rank4","ranknmm_restore_v1_publish",'  v8:u64 = const() {"value":4}\n','  v8:u64 = const() {"value":3}\n',"semantic"),
      ("changed_original_dtype_classification","ranknmm_restore_v1_dtype",'  v1:u64 = const() {"value":0}\n','  v1:u64 = const() {"value":1}\n',"semantic"),
      ("parent_rank_selector_admits_rank4",m.SELECTED,'  v42:u64 = const() {"value":4}\n','  v42:u64 = const() {"value":3}\n',"semantic"),
      ("parent_selector_short_exit_one",m.SELECTED,'  v50:u64 = const() {"value":0}\n','  v50:u64 = const() {"value":1}\n',"semantic"),
      ("detach_uses_error_writing_validator",m.CANDIDATE,'"function":"f64ranknfill3219_readonly_rankn_previous_valid"','"function":"rankn_previous_valid"',"semantic"),
      ("readonly_validator_writes_error",m.READONLY_VALID,'  v26:u64 = const() {"value":0}\n','  v26:u64 = call(v21,v25) {"function":"terror"}\n',"semantic"),
      ("terminal_different_node","ranknmm_restore_v1_previous_publish",'  v10:u64 = call(previous_s,previous_node) {"function":"publish_tensor"}\n','  control_node:u64 = const() {"value":0}\n  v10:u64 = call(previous_s,control_node) {"function":"publish_tensor"}\n',"semantic"),
      ("arbitrary_terminal_return_discarded",m.ROOT,'  ret(v7)\n','  control_return:u64 = const() {"value":0}\n  ret(control_return)\n',"semantic"),
      ("added_state_write_before_publication",m.ROOT,'  v7:u64 = call(previous_s,previous_node,previous_opcode) {"function":"ranknf64legacy3_previous_int64mm2962_publish"}\n','  control_zero:u64 = const() {"value":0}\n  control_write:u64 = call(previous_s,control_zero,control_zero) {"function":"putw"}\n  v7:u64 = call(previous_s,previous_node,previous_opcode) {"function":"ranknf64legacy3_previous_int64mm2962_publish"}\n',"semantic"),
      ("original_failure_validated_twice","rankndetach3227_previous_int64mm2962_publish",'  branch v5 dtype(inspect_s,inspect_node,inspect_opcode) zero()\n','  branch v5 dtype(inspect_s,inspect_node,inspect_opcode) previous(inspect_s,inspect_node,inspect_opcode)\n',"semantic"),
      ("first_original_validation_skipped","rankndetach3227_previous_int64mm2962_publish",'  v3:u64 = call(inspect_s,inspect_node) {"function":"rankn_previous_valid"}\n','  v3:u64 = const() {"value":1}\n',"semantic"),
      ("new_original_error_return","terror",'  v13:u64 = const() {"value":0}\n','  v13:u64 = const() {"value":1}\n',"semantic"),
      ("retained_call_wrong_node",m.LEGACY,m.NEW_CALL.decode(),m.NEW_CALL.decode().replace("v1916,v1924,v1920","v1916,v1925,v1920"),"retained"),
      ("unrelated_original_command_read_changed",m.LEGACY,'  v6:u64 = call(v0,v3) {"function":"getr"}\n','  v6:u64 = call(v0,v4) {"function":"getr"}\n',"retained"),
    ]
    for number,(name,function,find,replacement,mode) in enumerate(mutations,1):
        original=actual[function]
        changed,edit=replace_one(original,find,replacement)
        altered=dict(actual);altered[function]=changed
        record=dict(name=name,target_function=function,mutation=edit,
                    original=identity(original),mutated=identity(changed),
                    outer_source_and_body_pins_bypassed=True,mode=mode)
        d=a.output/f"{number:02d}-{name}";d.mkdir()
        (d/"original.hepta").write_bytes(original);(d/"mutated.hepta").write_bytes(changed)
        try:
            if mode=="semantic":
                m.prove_bodies(altered,old,basis,guard,binary,enforce_body_pins=False)
            else:
                m.retained_bodies(altered,old,enforce_body_pins=False)
        except ValueError as e:
            record.update(status="EXPECTED_REJECTION",error_type=type(e).__name__,error=str(e))
        else:
            record.update(status="UNEXPECTED_ACCEPTANCE")
            (d/"result.json").write_text(json.dumps(record,sort_keys=True,indent=2)+"\n")
            raise AssertionError("semantic control was admitted: "+name)
        (d/"result.json").write_text(json.dumps(record,sort_keys=True,indent=2)+"\n")
        rows.append(record)
    for name,new,canonical in (("unknown_complete_actual_source",raw+b"\n",oldraw),
                               ("unknown_complete_canonical_source",raw,oldraw+b"\n")):
        try:
            m.prove(new,canonical)
        except ValueError as e:
            rows.append(dict(name=name,status="EXPECTED_REJECTION",error_type=type(e).__name__,error=str(e),
                             outer_source_pins_enforced=True,
                             source=identity(new),canonical=identity(canonical)))
        else:
            raise AssertionError("whole source drift was admitted: "+name)
    after={str(p):m.snapshot(p) for p in [a.module,a.source,a.canonical,*m.source_paths()]}
    need(before==after and a.module.read_bytes()==producer,"all original physical inputs unchanged")
    result=dict(schema="heptatorch.f64-factory3485.publication-source-controls.v1",
      status="PASS_SOURCE_CONTROLS_ONLY",positive_semantic_cases=1,positive_complete_cells=952,
      semantic_rejections=len(mutations),whole_source_rejections=2,total_rejections=len(rows),
      results=rows,whole_inputs_before=before,whole_inputs_after=after,
      all_inputs_unchanged=True,native_executed=False,Torch_executed=False,
      synthetic_mutations_not_original_numerical_cases=True)
    (a.output/"report.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:result[k] for k in ("status","positive_semantic_cases","semantic_rejections","whole_source_rejections","total_rejections")},sort_keys=True))

if __name__=="__main__":main()


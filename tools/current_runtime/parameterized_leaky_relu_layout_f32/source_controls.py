#!/usr/bin/env python3
"""Reject altered aggregates through the same production admission as execution."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    for name in ("parent-source","fixed858-source","output"):ap.add_argument("--"+name,type=Path,required=True)
    a=ap.parse_args()
    assert sys.flags.isolated and not sys.flags.optimize
    path=HERE/"project.py";spec=importlib.util.spec_from_file_location("leaky_layout_controls",path)
    p=importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),p.__dict__)
    parent=p.read(a.parent_source.resolve(strict=True),p.PARENT)
    candidate=p.apply_extension(parent)
    proof=p.verify_complete(p.read(a.fixed858_source.resolve(strict=True),p.FIXED858),candidate)
    old=p.parent_module().bodies(parent);rows=p.parent_module().bodies(candidate)
    def once(before,after):return p.parent_module().once(candidate,before,after,"negative control")
    mutants={
      "predecessor":parent,
      "helper_missing":candidate[:-len(rows[p.HELPER])],
      "helper_wrong_operand_order":once(b'call(gs,gp,gi,gg) {"function":"native_gradient_mul_axis_order"}',
                                        b'call(gs,gp,gg,gi) {"function":"native_gradient_mul_axis_order"}'),
      "descriptor_wrong_graph":once(b'leaky_graph_operation:u64 = const() {"value":62}',
                                     b'leaky_graph_operation:u64 = const() {"value":61}'),
      "reserve_wrong_graph":once(b'leaky_preserve_graph:u64 = const() {"value":62}',
                                  b'leaky_preserve_graph:u64 = const() {"value":61}'),
      "descriptor_rolled_back":once(rows[p.DESCRIBE],old[p.DESCRIBE]),
      "reservation_rolled_back":once(rows[p.RESERVE],old[p.RESERVE]),
      "helper_wrong_channels_last_order":once(rows[p.HELPER],
          rows[p.HELPER].replace(b'{"value":131841}',b'{"value":131840}',1)),
      "original_backward_removed":once(rows["native_parameterized_leaky_backward"],b""),
      "original_phase_removed":once(rows["native_parameterized_leaky_phase"],b""),
      "original_ELU_helper_removed":once(rows["native_parameterized_elu_incoming_layout"],b""),
      "helper_renamed":once(rows[p.HELPER],rows[p.HELPER].replace(p.HELPER.encode(),b"wrong_private_helper",1)),
      "body_order_changed":p.ENVELOPE+b"".join(reversed(list(rows.values()))),
      "extra_suffix":candidate+b"\n",
      "truncated_end":candidate[:-1],
      "wrong_envelope":b"x"+candidate[1:],
    }
    assert len(mutants)==16 and all(raw!=candidate for raw in mutants.values())
    results=[]
    for name,mutant in mutants.items():
        try:p.admit(parent,mutant)
        except (AssertionError,ValueError) as exc:results.append(dict(name=name,status="REJECTED",reason=str(exc),sha256=p.sha(mutant)))
        else:raise AssertionError("production admission accepted mutant: "+name)
    result=dict(schema="heptatorch.parameterized-leaky-layout-f32.source-controls.v1",
        status="PASS_SOURCE_CONTROLS_ONLY",controls=16,rejected=16,
        source_sha256=p.sha(candidate),source_proof=proof,
        same_production_admission_used=True,rows=results,
        native_executed=False,numerical_qualification_transferred=False)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open("x") as f:json.dump(result,f,sort_keys=True,indent=2);f.write("\n")
    print(json.dumps(dict(status=result["status"],controls=16,rejected=16,source_sha256=p.sha(candidate))),flush=True)
if __name__=="__main__":main()

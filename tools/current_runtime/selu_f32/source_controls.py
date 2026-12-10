#!/usr/bin/env python3
"""Keep all111 frozen parent controls and reject40 additional SELU source corruptions."""
import argparse
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import time

HERE=Path(__file__).resolve().parent

def variants(p,candidate):
    rows=p.bodies(candidate)
    def changed(function,before,after):
        body=rows[function]
        return p.replace(candidate,body,p.replace(body,before,after))
    result=[
        ("truncated-source",candidate[:-1]),
        ("extra-source-byte",candidate+b"\n"),
        ("changed-envelope",candidate.replace(b"heptatorch_runtime",b"invalid_runtime",1)),
        ("wrong-wire",changed("unary",b'{"value":65555}',b'{"value":65556}')),
        ("wrong-forward-graph",changed("native_f32_selu",b'{"value":76}',b'{"value":77}')),
        ("wrong-forward-scale",changed("native_f32_selu_word",
            b'  scale:u64 = const() {"value":1065778527}',
            b'  scale:u64 = const() {"value":1065353216}')),
        ("wrong-forward-alpha",changed("native_f32_selu_word",
            b'  alpha:u64 = const() {"value":1071000957}',
            b'  alpha:u64 = const() {"value":1065353216}')),
        ("wrong-forward-coefficient",changed("native_f32_selu_word",
            b'call(alpha,scale_n,mode_n)',b'call(alpha,alpha,mode_n)')),
        ("missing-positive-scale",changed("native_f32_selu_word",
            b'call(xp,scale,mode) {"function":"half_mul_f32"}',b'call(xp,mode,mode) {"function":"half_mul_f32"}')),
        ("wrong-negative-forward-phase",changed("native_f32_selu_word",
            b'call(xn,xn,coefficient,pn)',b'call(xn,xn,coefficient,mode_n)')),
        ("wrong-forward-zero-branch",changed("native_f32_selu_word",
            b'compare.ne(a,zero)',b'compare.eq(a,zero)')),
        ("wrong-backward-scale",changed("native_f32_selu_backward_word",
            b'  scale:u64 = const() {"value":1065778527}',
            b'  scale:u64 = const() {"value":1065353216}')),
        ("wrong-backward-coefficient",changed("native_f32_selu_backward_word",
            b'call(alpha,scale_m,mode_m)',b'call(alpha,alpha,mode_m)')),
        ("wrong-backward-zero-branch",changed("native_f32_selu_backward_word",
            b'compare.ne(a,zero)',b'compare.eq(a,zero)')),
        ("wrong-scalar-nan-branch",changed("native_f32_selu_backward_word",
            b'compare.eq(pn,zero_n)',b'compare.ne(pn,zero_n)')),
        ("wrong-negative-backward-seed",changed("native_f32_selu_backward_word",
            b'call(xm,gm,coefficient,pm)',b'call(xm,coefficient,gm,pm)')),
        ("missing-early-refresh",changed("native_f32_selu",
            b'call(s0,x0) {"function":"to_view_refresh"}',b'const() {"value":1}')),
        ("wrong-refresh-error-branch",changed("native_f32_selu",
            b'compare.eq(refreshed,refresh_zero)',b'compare.ne(refreshed,refresh_zero)')),
        ("wrong-output-layout",changed("native_f32_selu",
            b'call(sl,yl,xl,xl) {"function":"integer_pointwise_layout"}',
            b'call(sl,yl,yl,yl) {"function":"integer_pointwise_layout"}')),
        ("missing-input-parent",changed("native_f32_selu",
            b'call(sr,yr2,graph_operation,xr,zr)',b'call(sr,yr2,graph_operation,zr,zr)')),
        ("spurious-second-parent",changed("native_f32_selu",
            b'call(sr,yr2,graph_operation,xr,zr)',b'call(sr,yr2,graph_operation,xr,xr)')),
        ("wrong-saved-input",changed("native_f32_selu_backward",
            b'call(se,xe,ie) {"function":"tget"}',b'call(se,ye,ie) {"function":"tget"}')),
        ("wrong-forward-iterator-phase",changed("native_f32_selu",
            b'call(se,input_descriptor,ie,input_strides,input_strides)',
            b'call(se,input_descriptor,input_descriptor,input_strides,input_strides)')),
        ("wrong-backward-iterator-phase",changed("native_f32_selu_backward",
            b'call(se,output_descriptor,ie,incoming_strides,input_strides)',
            b'call(se,output_descriptor,ie,input_strides,input_strides)')),
        ("wrong-input-stride-slot",changed("native_f32_selu_backward",
            b'  input_stride_offset:u64 = const() {"value":128}',
            b'  input_stride_offset:u64 = const() {"value":96}')),
        ("wrong-incoming-stride-slot",changed("native_f32_selu_backward",
            b'  incoming_stride_offset:u64 = const() {"value":496}',
            b'  incoming_stride_offset:u64 = const() {"value":128}')),
        ("wrong-gradient-owner-target",changed("native_f32_selu_backward",
            b'call(se,xe,ie,contribution) {"function":"gadd"}',
            b'call(se,ye,ie,contribution) {"function":"gadd"}')),
        ("wrong-backward-graph",changed("partial_apply_node",b'{"value":76}',b'{"value":75}')),
        ("missing-native-f32-admission",changed("unary",
            b'call(sa,xa) {"function":"valid_f32"}',b'const() {"value":1}')),
    ]
    for name in sorted(p.ADDED):
        result.append(("missing-"+name,p.replace(candidate,rows[name],b"")))
    for name,before,operation,ending in p.HOOKS:
        result.append(("removed-hook-"+name,p.replace(candidate,p.addition(operation,ending),before)))
    for name,before,after in p.EXTRA_HOOKS:
        result.append(("removed-extra-hook-"+name,p.replace(candidate,after,before)))
    p.need(len(result)==40 and len({name for name,_ in result})==40,"all40 distinct SELU source corruptions")
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("parent-source","fixed858-source","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    args=parser.parse_args()
    if not(sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize):
        raise ValueError("isolated unoptimized source controls")
    path=HERE/"project.py"
    spec=importlib.util.spec_from_file_location("selu_source_controls",path)
    p=importlib.util.module_from_spec(spec);sys.modules[spec.name]=p
    exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),p.__dict__)
    watched=p.verify_inputs()
    parent=p.read(args.parent_source.resolve(strict=True),p.PARENT)
    fixed=p.read(args.fixed858_source.resolve(strict=True),p.FIXED858)
    candidate=p.apply_extension(parent);proof=p.verify_complete(fixed,candidate)
    p.need(p.recover_parent(candidate)==parent,"entire fixed1063 inverse")
    inherited=args.output.parent/"inherited-source-controls";inherited.mkdir(parents=True,exist_ok=False)
    old_parent=p.base().recover_parent(parent)
    parent_input=inherited/"original1056.hepta";parent_input.write_bytes(old_parent)
    inherited_report=inherited/"report.json"
    argv=[sys.executable,"-I","-S","-B",str(p.RUNTIME/p.PARENT_DIRECTORY/"source_controls.py"),
          "--parent-source",str(parent_input),"--fixed858-source",str(args.fixed858_source),
          "--output",str(inherited_report)]
    started=time.monotonic()
    with (inherited/"stdout").open("xb") as out,(inherited/"stderr").open("xb") as err:
        child=subprocess.run(argv,cwd=p.ROOT,stdin=subprocess.DEVNULL,stdout=out,stderr=err,timeout=7200,check=False)
    process=dict(argv=argv,cwd=str(p.ROOT),exit_code=child.returncode,seconds=time.monotonic()-started,
        stdout_EOF=True,stderr_EOF=True,stdout_sha256=p.sha((inherited/"stdout").read_bytes()),
        stderr_sha256=p.sha((inherited/"stderr").read_bytes()))
    (inherited/"process.json").write_text(json.dumps(process,sort_keys=True,indent=2)+"\n")
    p.need(child.returncode==0,"all unchanged frozen1063 source controls")
    original=json.loads(p.read(inherited_report.resolve(strict=True)))
    p.need(original["status"]=="PASS_SOURCE_CONTROLS_ONLY" and original["source_sha256"]==p.PARENT
        and original["functions"]==1063 and original["corrupted_candidates"]==111
        and original["production_refusals"]==222 and original["all_inputs_unchanged"] is True
        and parent_input.read_bytes()==old_parent,"complete inherited111 controls and222 production refusals")
    results=[]
    for name,damaged in variants(p,candidate):
        p.need(damaged!=candidate,"real full-source corruption: "+name)
        rejected=0
        for reader in (lambda:p.recover_parent(damaged),lambda:p.verify_parent(parent,damaged)):
            try:reader()
            except(ValueError,KeyError):rejected+=1
            else:raise AssertionError("corrupted source admitted: "+name)
        results.append(dict(name=name,rejected_by_production_readers=rejected,sha256=p.sha(damaged)))
    p.need(all(row["rejected_by_production_readers"]==2 for row in results),"all80 own production refusals")
    p.need(all(p.read(path)==raw for path,raw in watched.items()),"all complete source inputs unchanged")
    report=dict(schema="heptatorch.selu-f32.source-controls.v1",status="PASS_SOURCE_CONTROLS_ONLY",
        functions=p.FUNCTIONS,source_sha256=p.sha(candidate),source_proof=proof,
        inherited_controls=original,inherited_process=process,inherited_corrupted_candidates=111,
        integration_corrupted_candidates=40,corrupted_candidates=151,production_refusals=302,
        controls=results,all_inputs_unchanged=True,native_runtime_executed=False,
        numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("x") as stream:
        json.dump(report,stream,sort_keys=True,indent=2);stream.write("\n")
    print(json.dumps(dict(status=report["status"],functions=p.FUNCTIONS,controls=151)),flush=True)

if __name__=="__main__":main()

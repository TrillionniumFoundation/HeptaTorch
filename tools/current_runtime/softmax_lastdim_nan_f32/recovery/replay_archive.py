#!/usr/bin/env python3
"""Validate both source inverses and replay restored production native images."""
import argparse, hashlib, importlib.util, json, subprocess, time
from pathlib import Path
if not __debug__:
    raise RuntimeError("replay refuses -O and -OO")
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(condition,message):
    if not condition:raise ValueError(message)
def dump(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2)+"\n")
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",required=True,type=Path)
    p.add_argument("--manifest",required=True,type=Path)
    p.add_argument("--output",required=True,type=Path)
    a=p.parse_args()
    root=a.root.resolve();O=a.output.resolve();O.mkdir(parents=True,exist_ok=False)
    manifest=json.loads(a.manifest.read_bytes());pins={r["name"]:r for r in manifest["members"]}
    def bound(name):
        path=root/name
        raw=path.read_bytes();pin=pins[name]
        need(len(raw)==pin["bytes"] and sha(raw)==pin["sha256"] and path.stat().st_mode&0o7777==pin["mode"],"bound file: "+name)
        return path,raw
    def load(name,module_name):
        path,raw=bound(name)
        spec=importlib.util.spec_from_file_location(module_name,path)
        module=importlib.util.module_from_spec(spec)
        exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
        return module
    P="workspace/HeptaTorch/tools/current_runtime/"
    finite=load(P+"softmax_lastdim_reduction_f32/project.py","restored_finite")
    nan=load(P+"softmax_lastdim_nan_f32/project.py","restored_nan")
    _,original=bound("workspace/softmax-normalization-draft-v1/aggregate.hepta")
    _,parent=bound("workspace/native-source-review-softmax-reduction-source-v1/aggregate.hepta")
    _,candidate=bound("workspace/native-source-review-softmax-nan-source-v1/aggregate.hepta")
    need(finite.construct(original)==parent and finite.recover_parent(parent)==original,"complete finite parent inverse")
    need(nan.construct(parent)==candidate and nan.recover_parent(candidate)==parent,"complete NaN parent inverse")
    cases=[
      ("forward-parent","workspace/native-source-review-softmax-nan-forward-native-v1/parent/forward-kernels","workspace/native-source-review-softmax-forward-reference-v1/requests.frames.bin","workspace/native-source-review-softmax-nan-forward-native-v1/parent/responses.frames.bin",345),
      ("forward-candidate","workspace/native-source-review-softmax-nan-forward-native-v1/candidate/forward-kernels","workspace/native-source-review-softmax-forward-reference-v1/requests.frames.bin","workspace/native-source-review-softmax-nan-forward-native-v1/candidate/responses.frames.bin",345),
      ("reducer-candidate","workspace/native-source-review-softmax-nan-reducer-native-v1/reduction","workspace/native-source-review-softmax-nan-reducer-native-v1/requests.frames.bin","workspace/native-source-review-softmax-nan-reducer-native-v1/responses.frames.bin",757)]
    results=[]
    for label,image_name,input_name,output_name,count in cases:
        executable,image=bound(image_name);_,requests=bound(input_name);_,expected=bound(output_name)
        started=time.monotonic()
        execution=subprocess.run([str(executable)],input=requests,capture_output=True,env={"PATH":""},cwd=O,timeout=120)
        (O/(label+".stdout")).write_bytes(execution.stdout);(O/(label+".stderr")).write_bytes(execution.stderr)
        result=dict(name=label,native_sha256=sha(image),frames=count,returncode=execution.returncode,stdout_bytes=len(execution.stdout),stderr_bytes=len(execution.stderr),stdout_sha256=sha(execution.stdout),expected_stdout_sha256=sha(expected),elapsed_seconds=time.monotonic()-started,stdout_EOF=True,stderr_EOF=True,raw_output_identical=execution.stdout==expected)
        results.append(result);dump(O/(label+".json"),result)
        need(execution.returncode==0 and not execution.stderr and execution.stdout==expected,"complete recovered native replay: "+label)
        need(bound(image_name)[1]==image and bound(input_name)[1]==requests and bound(output_name)[1]==expected,"replay inputs unchanged")
    _,forward_raw=bound("workspace/native-source-review-softmax-nan-forward-native-v1/report.json")
    _,reducer_raw=bound("workspace/native-source-review-softmax-nan-reducer-native-v1/report.json")
    forward=json.loads(forward_raw);reducer=json.loads(reducer_raw)
    need(forward["candidate_total_exact"]==345 and reducer["official_bit_exact_cases"]==757,"recorded pinned qualifications")
    report=dict(status="PASS_RECOVERED_SOURCE_INVERSES_AND_EXACT_NATIVE_REPLAY",source_sha256=sha(candidate),parent_source_sha256=sha(parent),pre_finite_parent_source_sha256=sha(original),complete_source_inverses=2,all_native_frames_replayed=sum(r["frames"] for r in results),replays=results,replay_is_raw_output_identity=True,forward_candidate_actual_torch_bit_exact=345,reducer_candidate_instruction_bit_exact=757,whole_runtime_executed=False,public_owner_protocol_qualified=False,autograd_qualified=False,source800_complete_inverse_rerun=False,full_pytorch_rewrite_complete=False)
    dump(O/"report.json",report)
    print(json.dumps({k:report[k] for k in ("status","complete_source_inverses","all_native_frames_replayed","source_sha256")},sort_keys=True),flush=True)
if __name__=="__main__":main()

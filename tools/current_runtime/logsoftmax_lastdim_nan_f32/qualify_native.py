#!/usr/bin/env python3
"""Run exact parent and candidate forward kernels with real descriptor/storage fixtures."""
import argparse,hashlib,importlib.util,json,re,struct,subprocess,sys,time,traceback
from pathlib import Path
if not __debug__:raise RuntimeError("native qualification refuses optimized Python")
def sha(x):return hashlib.sha256(x).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+"\n")
def load(p,n):
 r=p.read_bytes();s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);exec(compile(r,str(p),"exec"),m.__dict__);return m,r
def main():
 p=argparse.ArgumentParser();p.add_argument("--workspace",required=True,type=Path);p.add_argument("--reference",required=True,type=Path);p.add_argument("--output",required=True,type=Path);a=p.parse_args()
 assert sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize and "torch" not in sys.modules
 B=a.workspace.resolve();R=B/"HeptaTorch";H=Path(__file__).resolve().parent;O=a.output.resolve();O.mkdir(exist_ok=False)
 report=dict(status="PREPARING",full_runtime_executed=False,owner_protocol_qualified=False,autograd_qualified=False,full_pytorch_rewrite_complete=False)
 try:
  project,pr=load(H/"project.py","project")
  parent=project.read(B/"native-source-review-forward-union-source-v1/aggregate.hepta",project.PARENT)
  candidate=project.construct(parent);assert project.recover_parent(candidate)==parent
  fixtures={};fixture_raws={}
  for operator in ("softmax","logsoftmax"):
   fixtures[operator],fixture_raws[operator]=load(H/("fixture_"+operator+".py"),"fixture_"+operator)
  driver=(H/"native_driver.hepta").read_bytes()
  assert re.findall(rb"(?m)^fn (\w+)\(",driver)==[b"step",b"close"]
  reference_raw=a.reference.read_bytes();reference=json.loads(reference_raw)
  assert reference["status"]=="BOUND_ACTUAL_TWO_OPERATOR_REFERENCE_AND_INHERITED_AXIS_CONTROLS"
  assert len(reference["sources"])==2
  for source in reference["sources"]:
   assert source["fixture_sha256"]==sha(fixture_raws[source["operator"]])
   assert source["installation_unchanged"] and source["installed_members_checked_before_and_after"]==12567
  frames=(a.reference.parent/"requests.frames.bin").read_bytes()
  assert len(frames)==reference["requests_bytes"] and sha(frames)==reference["requests_sha256"]
  cases=reference["cases"];assert len(cases)==702 and reference["official_reference_cases"]==690 and reference["inherited_axis_control_cases"]==12
  at=0
  for row in cases:
   fixture=fixtures[row["operator"]]
   state,frame,matrix=fixture.build(row["input_words"],row["mode"],row["group"])
   if not row["official_reference"]:
    changed=bytearray(state);struct.pack_into("<Q",changed,8192+2*672+176,0);state=bytes(changed);frame=frame[:48]+state
   assert sha(state)==row["fixture_sha256"] and sha(frame)==row["request_frame_sha256"] and matrix==row["matrix_words"]
   assert row["frame_offset"]==at and frames[at:at+len(frame)]==frame
   at+=len(frame)
  assert at==len(frames)
  build,br=load(R/"tools/current_runtime/build.py","build")
  home=B/"integrated-view-saved1177/cold-v1/two-cold/native-1/toolchain"
  tools={"compiler":(home/"stack-module-compiler","b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"),"linker":(home/"stack-linker-session","761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e")}
  snapshots={n:project.read(path,pin) for n,(path,pin) in tools.items()}
  calls=lambda raw:set(x.decode() for x in re.findall(rb'"function":"([^"]+)"',raw))
  versions={};control_baseline={}
  for label,source in (("parent",parent),("candidate",candidate)):
   V=O/label;V.mkdir()
   definitions=project.bodies(source);selected=calls(driver);pending=set(selected)
   while pending:
    name=pending.pop();assert name in definitions,name
    added=calls(definitions[name])-selected;pending|=added;selected|=added
   assert {"softmax_group","softmax_forward_group","tget","dptr","soft_index","so_storage_live"}<=selected
   unit=b"hia-asm.v1 hepta.hia.program.v8 actual_forward_fixture\nexports(step,close)\n"+driver+b"".join(body for name,body in definitions.items() if name in selected)
   assert calls(unit)<=selected
   build.parse_source(unit,unit=True)
   (V/"kernels.hepta").write_bytes(unit)
   commands=[]
   def execute(executable,payload,name,timeout):
    started=time.monotonic()
    r=subprocess.run([str(executable)],input=payload,capture_output=True,env={"PATH":""},cwd=V,timeout=timeout)
    (V/(name+".stdout")).write_bytes(r.stdout);(V/(name+".stderr")).write_bytes(r.stderr)
    receipt=dict(argv=[str(executable)],environment={"PATH":""},exit_code=r.returncode,stdout_EOF=True,stderr_EOF=True,stdout_bytes=len(r.stdout),stderr_bytes=len(r.stderr),stdout_sha256=sha(r.stdout),stderr_sha256=sha(r.stderr),elapsed_seconds=time.monotonic()-started)
    dump(V/(name+".json"),receipt);commands.append(receipt)
    assert r.returncode==0 and not r.stderr,receipt
    return r.stdout
   obj=execute(tools["compiler"][0],unit,"compile",180);assert obj[:4]==b"\x7fELF";(V/"kernels.o").write_bytes(obj)
   request=b"HIACGS01"+struct.pack("<3Q",1,4,0)+b"step"+struct.pack("<Q",len(obj))+obj
   (V/"link.request.bin").write_bytes(request)
   image=execute(tools["linker"][0],request,"link",180);assert image[:4]==b"\x7fELF"
   executable=V/"forward-kernels";executable.write_bytes(image);executable.chmod(0o500)
   output=execute(executable,frames,"execute",240);(V/"responses.frames.bin").write_bytes(output)
   results=[];at=0
   for row in cases:
    n=row["length"];count=3*n
    assert output[at:at+8]==b"HTOWNS01" and at+16<=len(output),(label,row["name"],at)
    size=struct.unpack_from("<Q",output,at+8)[0]
    assert size==32+4*count and at+16+size<=len(output),(row["name"],size)
    payload=output[at+16:at+16+size];at+=16+size
    error,returned,actual_count,mode=struct.unpack_from("<4Q",payload)
    assert (error,returned,actual_count,mode)==(0,1,count,row["mode"]),(label,row["name"],error,returned,actual_count,mode)
    values=list(struct.unpack_from("<"+"I"*count,payload,32))
    active=set(row["active_indices"]);assert all(values[i]==row["expected_words"][i] for i in range(count) if i not in active),(row["name"],"untouched positions")
    if row["official_reference"]:
     expected=row["expected_words"]
    else:
     if label=="parent":control_baseline[row["name"]]=values
     expected=control_baseline[row["name"]]
     assert values==expected,(label,row["name"],"inherited nonlast full output")
    is_nan=lambda w:(w&0x7fffffff)>0x7f800000
    differences=[i for i,(x,y) in enumerate(zip(values,expected)) if x!=y]
    non_nan_differences=[i for i in differences if not (is_nan(values[i]) and is_nan(expected[i]))]
    results.append(dict(name=row["name"],operator=row["operator"],official_reference=row["official_reference"],kind=row["kind"],length=n,mode=mode,actual_words=values,expected_words=expected,differing_elements=differences,non_nan_differing_elements=non_nan_differences,bit_equal=not differences,outer_groups_unchanged=True,fixture_error=error,kernel_return=returned))
   assert at==len(output)
   entry=dict(source_sha256=sha(source),native_sha256=sha(image),native_bytes=len(image),unit_source_sha256=sha(unit),object_sha256=sha(obj),production_functions={name:sha(definitions[name]) for name in sorted(selected)},production_bodies_unchanged=True,cases=results,frame_count=len(results),bit_exact_cases=sum(r["bit_equal"] for r in results),official_bit_exact_cases=sum(r["official_reference"] and r["bit_equal"] for r in results),inherited_control_exact_cases=sum(not r["official_reference"] and r["bit_equal"] for r in results),operator_exact_cases={op:sum(r["official_reference"] and r["operator"]==op and r["bit_equal"] for r in results) for op in ("softmax","logsoftmax")},finite_regression_exact_cases=sum(r["kind"]=="finite_regression" and r["bit_equal"] for r in results),non_nan_different_cases=sum(bool(r["non_nan_differing_elements"]) for r in results),commands=commands)
   dump(V/"report.json",entry);versions[label]=entry
  assert versions["candidate"]["finite_regression_exact_cases"]==90 and versions["parent"]["finite_regression_exact_cases"]==90
  assert versions["candidate"]["official_bit_exact_cases"]==690
  assert versions["parent"]["official_bit_exact_cases"]==480
  assert versions["candidate"]["inherited_control_exact_cases"]==12 and len(control_baseline)==12
  for n,(path,pin) in tools.items():assert project.read(path,pin)==snapshots[n]
  assert project.construct(parent)==candidate and a.reference.read_bytes()==reference_raw and (H/"native_driver.hepta").read_bytes()==driver
  assert all((H/("fixture_"+op+".py")).read_bytes()==raw for op,raw in fixture_raws.items())
  report.update(status="PASS_NATIVE_TWO_OPERATOR_FORWARD_AND_INHERITED_NONLAST_CONTROLS",
   source_sha256=sha(candidate),parent_source_sha256=sha(parent),functions=1243,parent_functions=1242,
   reference_report_sha256=sha(reference_raw),fixture_source_sha256={op:sha(raw) for op,raw in fixture_raws.items()},
   driver_source_sha256=sha(driver),script_sha256=sha(Path(__file__).read_bytes()),
   requests_sha256=sha(frames),requests_bytes=len(frames),frames_per_image=len(cases),
   native_executed=True,production_forward_callers_natively_executed=True,real_descriptor_storage_and_soft_index_executed=True,
   official_reference_frames=690,inherited_axis_control_frames=12,
   candidate_official_exact=versions["candidate"]["official_bit_exact_cases"],
   parent_official_exact=versions["parent"]["official_bit_exact_cases"],
   repaired_parent_official_frames=210,candidate_operator_exact=versions["candidate"]["operator_exact_cases"],
   parent_operator_exact=versions["parent"]["operator_exact_cases"],candidate_inherited_controls_exact=12,
   candidate_finite_regression_exact=90,parent_finite_regression_exact=90,
   all_untouched_positions_unchanged=True,full_streams_consumed=True,all_bound_inputs_unchanged=True,
   images={name:dict(source_sha256=v["source_sha256"],native_sha256=v["native_sha256"],native_bytes=v["native_bytes"],production_function_count=len(v["production_functions"])) for name,v in versions.items()},
   source800_complete_inverse_rerun=False)
  dump(O/"report.json",report)
  print(json.dumps({k:report[k] for k in ("status","frames_per_image","candidate_official_exact","parent_official_exact","candidate_operator_exact","candidate_inherited_controls_exact","images")},sort_keys=True),flush=True)
 except BaseException as e:
  report.update(status="FAILED",exception_type=type(e).__name__,exception=str(e),traceback=traceback.format_exc());dump(O/"failure.json",report);raise
if __name__=="__main__":main()

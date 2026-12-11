#!/usr/bin/env python3
"""Bind two already captured official references and add explicit inherited-axis controls."""
import argparse,hashlib,importlib.util,json,struct,sys
from pathlib import Path
if not __debug__:raise RuntimeError("reference composition refuses optimized Python")
def sha(x):return hashlib.sha256(x).hexdigest()
def load(p,n):
 raw=p.read_bytes();s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);exec(compile(raw,str(p),"exec"),m.__dict__);return m,raw
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for n in ("workspace","softmax-reference","logsoftmax-reference","output"):p.add_argument("--"+n,required=True,type=Path)
 a=p.parse_args();assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and "torch" not in sys.modules
 D=Path(__file__).resolve().parent;O=a.output.resolve();O.mkdir(exist_ok=False)
 rows=[];sources=[];controls=[];digest=hashlib.sha256();offset=0
 with (O/"requests.frames.bin").open("xb") as out:
  for operator,path in (("softmax",a.softmax_reference),("logsoftmax",a.logsoftmax_reference)):
   raw=path.read_bytes();reference=json.loads(raw);frames=(path.parent/"requests.frames.bin").read_bytes()
   fixture,fixture_raw=load(D/("fixture_"+operator+".py"),"combined_"+operator)
   assert reference["fixture_source_sha256"]==sha(fixture_raw) and reference["case_count"]==345
   assert reference["torch_git_version"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
   assert reference["installation_unchanged"] and reference["installed_members_checked_before_and_after"]==12567
   assert len(frames)==reference["requests_bytes"] and sha(frames)==reference["requests_sha256"]
   at=0
   for original in reference["cases"]:
    state,frame,matrix=fixture.build(original["input_words"],original["mode"],original["group"])
    assert sha(state)==original["fixture_sha256"] and sha(frame)==original["request_frame_sha256"] and matrix==original["matrix_words"]
    assert original["frame_offset"]==at and frames[at:at+len(frame)]==frame;at+=len(frame)
    row=dict(original);row.update(name=operator+":"+original["name"],operator=operator,official_reference=True,frame_offset=offset,active_indices=list(range(original["length"],2*original["length"])))
    out.write(frame);digest.update(frame);offset+=len(frame);rows.append(row)
   assert at==len(frames)
   sources.append(dict(operator=operator,report_path=str(path),report_sha256=sha(raw),requests_sha256=sha(frames),fixture_sha256=sha(fixture_raw),reference_kind=reference["reference_kind"],cases=345,installed_members_checked_before_and_after=12567,installation_unchanged=True))
   for pattern,values in (("finite",[0,0xbf800000,0x40000000,0x3f000000,0x3f800000]),("nan",[0,0xffc54321,0x40000000,0x3f000000,0x3f800000])):
    for mode in (0,1,2):
     state,frame,matrix=fixture.build(values,mode,1)
     changed=bytearray(state);axis_offset=8192+2*672+176;struct.pack_into("<Q",changed,axis_offset,0)
     changed_offsets=[i for i,(x,y) in enumerate(zip(state,changed)) if x!=y];assert changed_offsets==[axis_offset]
     state=bytes(changed);frame=frame[:48]+state
     assert struct.unpack_from("<Q",frame,8)[0]+16==len(frame)
     n=len(values);name=operator+":axis0-"+pattern+"-mode"+str(mode)
     controls.append((frame,dict(name=name,operator=operator,official_reference=False,kind="inherited_nonlast_axis_control",length=n,mode=mode,group=1,input_words=values,matrix_words=matrix,fixture_sha256=sha(state),request_frame_sha256=sha(frame),frame_bytes=len(frame),active_indices=[1,1+n,1+2*n],expected_words=[fixture.SENTINEL]*(3*n),only_changed_state_offsets=changed_offsets)))
   assert path.read_bytes()==raw and (path.parent/"requests.frames.bin").read_bytes()==frames
  for frame,row in controls:
   row["frame_offset"]=offset;out.write(frame);digest.update(frame);offset+=len(frame);rows.append(row)
 assert len(rows)==702 and len(controls)==12 and sum(r["official_reference"] for r in rows)==690
 report=dict(status="BOUND_ACTUAL_TWO_OPERATOR_REFERENCE_AND_INHERITED_AXIS_CONTROLS",script_sha256=sha(Path(__file__).read_bytes()),case_count=702,official_reference_cases=690,finite_regression_cases=90,inherited_axis_control_cases=12,requests_bytes=offset,requests_sha256=digest.hexdigest(),sources=sources,cases=rows,reference_acquisition_repeated=False,new_Torch_execution=False,public_owner_protocol_qualified=False,autograd_qualified=False,full_pytorch_rewrite_complete=False)
 (O/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps({k:report[k] for k in ("status","case_count","official_reference_cases","inherited_axis_control_cases","requests_bytes","requests_sha256")},sort_keys=True),flush=True)
if __name__=="__main__":main()

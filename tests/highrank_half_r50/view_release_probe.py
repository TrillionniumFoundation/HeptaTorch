#!/usr/bin/env python3
"""Exercise live half permute/cast/backward and audit every public release."""
import argparse, gc, hashlib, json, struct, sys, traceback
from pathlib import Path

def pin(path):
    raw=Path(path).read_bytes()
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    for name in ("assembly","build","output"):p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--client",choices=("matching","canonical"),default="matching")
    a=p.parse_args();out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
    assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
    client=a.assembly.resolve(strict=True)/("client14" if a.client=="matching" else "canonical-client14")
    binary=a.build.resolve(strict=True)/"heptatorch";image=pin(binary);build=json.loads((a.build/"build.json").read_text())
    assert image=={"bytes":build["native_bytes"],"sha256":build["native_sha256"]}
    sys.path.insert(0,str(client));import heptatorch as h
    rows=[]
    for dtype in ("float16","bfloat16"):
      for rank in (5,6):
        row={"id":f"{dtype}-rank{rank}","events":[]};held=[];graph=None
        def step(label,fn):
            try:
                value=fn();row["events"].append({"step":label,"status":"PASS","value":str(value)});return value
            except Exception as error:
                row["events"].append({"step":label,"status":"FAIL","error":{"type":type(error).__name__,"message":str(error)}});raise
        s=h.TensorSession(str(binary),expected_sha256=image["sha256"],trace_directory=out/row["id"],timeout=10)
        try:
            shape=(1,)*(rank-2)+(2,3);axes=tuple(range(rank-2))+(rank-1,rank-2);vshape=(1,)*(rank-2)+(3,2)
            raw=bytes.fromhex("003c0040003800bc00c00000" if dtype=="float16" else "803f0040003f80bf00c00000")
            root=step("construct",lambda:s.from_bytes(raw,shape,dtype=getattr(h,dtype),requires_grad=True));held.append(root)
            step("construct_live_audit",s.audit)
            view=step("permute",lambda:root.permute(axes));held.append(view);step("permute_live_audit",s.audit)
            vm=step("view_metadata",view.metadata);assert vm.shape==vshape and vm.requires_grad and not vm.is_leaf
            assert vm.storage_id==root.metadata().storage_id
            graph=step("view_graph",lambda:view.grad_fn);assert graph.name()=="PermuteBackward0"
            assert tuple(step("saved_axes",lambda:graph._saved_dims))==axes
            step("owned_graph_live_audit",s.audit);graph=None;gc.collect();step("graph_release_live_audit",s.audit)
            cast=step("cast",lambda:view.to(h.float32,copy=True));held.append(cast);step("cast_live_audit",s.audit)
            seed=step("seed",lambda:s.from_bytes(struct.pack("<6f",.5,1,2,-.5,-1,-2),vshape,dtype=h.float32));held.append(seed)
            step("seed_live_audit",s.audit)
            for iteration in (1,2,3):
                step(f"backward_{iteration}",lambda:cast.backward(seed,retain_graph=iteration==1));step(f"backward_{iteration}_live_audit",s.audit)
                grad=step(f"gradient_{iteration}",lambda:root.grad);assert grad is not None;held.append(grad)
                gm=step(f"gradient_metadata_{iteration}",grad.metadata);assert gm.shape==shape and not gm.requires_grad and gm.version==iteration
                values=tuple(iteration*v for v in (.5,2,-1,1,-.5,-2))
                expected=struct.pack("<6e",*values) if dtype=="float16" else struct.pack("<6H",*(struct.unpack("<I",struct.pack("<f",v))[0]>>16 for v in values))
                assert step(f"gradient_bytes_{iteration}",grad.to_bytes)==expected
                step(f"gradient_{iteration}_live_audit",s.audit);step(f"gradient_release_{iteration}",grad.release);held.remove(grad)
                step(f"gradient_release_{iteration}_live_audit",s.audit)
            row["status"]="PASS"
        except Exception as error:
            row.update(status="FAIL",error={"type":type(error).__name__,"message":str(error)},traceback=traceback.format_exc())
        finally:
            graph=None;gc.collect()
            for index,tensor in enumerate(reversed(held)):
                try:step(f"release_{index}",tensor.release)
                except Exception:row["status"]="FAIL"
                try:step(f"release_{index}_live_audit",s.audit)
                except Exception:row["status"]="FAIL"
            try:step("cleanup_audit",s.audit)
            except Exception:row["status"]="FAIL"
            try:step("close",s.close)
            except Exception:row["status"]="FAIL"
        rows.append(row);print(json.dumps({"id":row["id"],"status":row["status"],"failed_events":[v for v in row["events"] if v["status"]!="PASS"]}),flush=True)
    assert pin(binary)==image
    report={"schema":"heptatorch.highrank-view-release-live.r50.v1","native":{"path":str(binary),**image},"client":a.client,
      "client_files":{str(f.relative_to(client)):pin(f) for f in sorted(client.rglob("*.py"))},"cases":rows,
      "passed":sum(r["status"]=="PASS" for r in rows),"native_executed":True,"numerical_fallback":False,
      "full_highrank196_qualification":False,"whole_owner_wire_qualification":False}
    (out/"REPORT.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    return 0 if report["passed"]==len(rows) else 1

if __name__=="__main__":raise SystemExit(main())

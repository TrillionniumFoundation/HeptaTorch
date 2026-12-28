#!/usr/bin/env python3
"""Audit live high-rank half identity-gradient state after every public operation."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys
import traceback

def pin(path):
    raw=Path(path).read_bytes()
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument("--client",type=Path,required=True)
    p.add_argument("--native",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
    client=a.client.resolve(strict=True);native=a.native.resolve(strict=True);native_pin=pin(native)
    sys.path.insert(0,str(client))
    import heptatorch as h
    records=[]
    for name in ("float16","bfloat16"):
      for rank in (5,6):
       for empty in (False,True):
        ident=f"{name}-rank{rank}-"+("empty" if empty else "dense")
        row={"id":ident,"dtype":name,"rank":rank,"empty":empty,"events":[]}
        def step(label,fn):
            try:
                result=fn()
                row["events"].append({"step":label,"status":"PASS","value":str(result)})
                return result
            except Exception as error:
                row["events"].append({"step":label,"status":"FAIL",
                    "error":{"type":type(error).__name__,"message":str(error)}})
                raise
        s=h.TensorSession(str(native),expected_sha256=native_pin["sha256"],
                           trace_directory=out/ident,timeout=10)
        tensors=[]
        try:
            shape=(1,)*(rank-2)+(2,0 if empty else 3)
            raw=b"" if empty else bytes.fromhex("003c0040003800bc00c00000" if name=="float16"
                                                else "803f0040003f80bf00c00000")
            seedraw=b"" if empty else bytes.fromhex("0038003c004000b800bc00c0" if name=="float16"
                                                    else "003f803f004000bf80bf00c0")
            x=step("construct",lambda:s.from_bytes(raw,shape,dtype=getattr(h,name),requires_grad=True))
            tensors.append(x);step("construct_live_audit",s.audit)
            y=step("identity_to",lambda:x.to(dtype=getattr(h,name),copy=False))
            assert y is x
            step("identity_live_audit",s.audit)
            seed=step("seed_construct",lambda:s.from_bytes(seedraw,shape,dtype=getattr(h,name)))
            tensors.append(seed);step("seed_live_audit",s.audit)
            for iteration in (1,2,3):
                step(f"backward_{iteration}",lambda:x.backward(seed,retain_graph=iteration==1))
                step(f"backward_{iteration}_live_audit",s.audit)
                meta=step(f"root_metadata_{iteration}",x.metadata)
                assert meta.shape==shape and meta.requires_grad and meta.is_leaf
                grad=step(f"gradient_{iteration}",lambda:x.grad)
                assert grad is not None
                tensors.append(grad)
                gm=step(f"gradient_metadata_{iteration}",grad.metadata)
                assert gm.shape==shape and not gm.requires_grad and gm.version==iteration
                expected=b""
                if not empty:
                    values=[iteration*v for v in (.5,1,2,-.5,-1,-2)]
                    if name=="float16":expected=struct.pack("<6e",*values)
                    else:expected=struct.pack("<6H",*(struct.unpack("<I",struct.pack("<f",v))[0]>>16
                                                      for v in values))
                assert step(f"gradient_bytes_{iteration}",grad.to_bytes)==expected
                step(f"gradient_{iteration}_live_audit",s.audit)
                step(f"gradient_release_{iteration}",grad.release);tensors.remove(grad)
                step(f"gradient_release_{iteration}_live_audit",s.audit)
            row["status"]="PASS"
        except Exception as error:
            row["status"]="FAIL";row["failure"]={"type":type(error).__name__,"message":str(error)}
            row["traceback"]=traceback.format_exc()
            try:step("failure_live_audit",s.audit)
            except Exception:pass
        finally:
            for i,t in enumerate(reversed(tensors)):
                try:step(f"cleanup_release_{i}",t.release)
                except Exception:row["status"]="FAIL"
            try:step("cleanup_audit",s.audit)
            except Exception:row["status"]="FAIL"
            try:step("close",s.close)
            except Exception:row["status"]="FAIL"
        records.append(row)
        print(json.dumps({"id":ident,"status":row["status"],
                          "failed_events":[v for v in row["events"] if v["status"]!="PASS"]}),flush=True)
    report={"schema":"heptatorch.highrank-half-identity-live.r50.v1",
      "native":{"path":str(native),**native_pin},
      "client_files":{str(p.relative_to(client)):pin(p) for p in sorted(client.rglob("*.py"))},
      "cases":records,"passed":sum(c["status"]=="PASS" for c in records),
      "live_audit_required":True,"full_highrank196_qualification":False,
      "whole_owner_wire_qualification":False,"native_executed":True,"numerical_fallback":False}
    assert pin(native)==native_pin
    (out/"REPORT.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    return 0 if report["passed"]==len(records) else 1
if __name__=="__main__":raise SystemExit(main())


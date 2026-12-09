#!/usr/bin/env python3
"""Source and synthetic refusal controls for the complete saved-resource adapter."""
import argparse
import copy
import importlib.util
import json
from pathlib import Path
import struct
import sys
from types import SimpleNamespace

HERE=Path(__file__).resolve().parent
READER="3f574c7ef20bb3bd1f9320f2e5ed5ecaafc0d59f600079a56219aadc05d01f5c"
PHYSICAL="c156000a78316d5c2ad6443e78e8c91f93b4d55d88ecb77078e99d32ab105c27"

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",type=Path,required=True)
    args=p.parse_args()
    import hashlib
    raw=(HERE/"read_backward_observed.py").read_bytes()
    if hashlib.sha256(raw).hexdigest()!=READER:raise ValueError("complete production observed reader")
    spec=importlib.util.spec_from_file_location("observed_backward_control_target",HERE/"read_backward_observed.py")
    m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m
    exec(compile(raw,str(spec.origin),"exec",dont_inherit=True,optimize=0),m.__dict__)
    physical=m.load(HERE/"read_backward_resource.py","observed_backward_control_physical",PHYSICAL)
    def snapshot(shape,strides,value,version=0):
        count=1
        for n in shape:count*=n
        data=struct.pack("<f",value)*count
        return dict(shape=shape,strides=strides,numel=count,storage_offset=0,storage_bytes=len(data),
                    version=version,requires_grad=0,physical_hex=data.hex(),logical_hex=data.hex())
    files={}
    for prefix,value,version in (("first",128.0,0),("second",256.0,1)):
        root=snapshot([256],[1],value,version)
        retained=snapshot([256,256],[1,256],0.5 if prefix=="first" else 1.0,version)
        files[prefix+"-root-reference.bin"]=bytes.fromhex(root["logical_hex"])
        files[prefix+"-root-reference.json"]=json.dumps(root).encode()
        files[prefix+"-retained-reference.json"]=json.dumps(retained).encode()
    files["limits-before.txt"]=b"Max address space         unlimited            unlimited            bytes\n"
    files["limits-after.txt"]=files["limits-before.txt"]
    files["limits-restricted.txt"]=b"Max address space         1114112              unlimited            bytes\n"
    files["status-before.txt"]=b"Name:\tcontrolled-synthetic\nPid:\t321\nVmSize:\t1024 kB\n"
    def fixture(operator="softplus",changed=None):
        saved=copy.deepcopy(files)
        if changed:changed(saved)
        return m.SavedReference(operator,saved,SimpleNamespace(pid=321,phase="backward-resource-create"),
                                physical,SimpleNamespace())
    def start(f):
        root=f.tensor(f,struct.pack("<f",0.0)*256).requires_grad_()
        view=f.as_strided(root,(256,256),(0,1),0);view.retain_grad()
        sr=f.tensor(f,struct.pack("<f",1.0)*65536);seed=f.as_strided(sr,(256,256),(1,256),0)
        output=(f.softplus(view,beta=2.0,threshold=20.0) if f.operator=="softplus"
                else f.silu(view,inplace=False))
        return root,view,seed,output
    def complete(f):
        root,view,seed,output=start(f)
        output.backward(seed,retain_graph=True)
        first=f.logical_raw(root.grad);r=f.snapshot(root.grad);v=f.snapshot(view.grad)
        m.need(first.hex()==r["logical_hex"] and v["numel"]==65536,"controlled fixture observations")
        f.path("/proc/321/limits").read_bytes();f.path("/proc/321/status").read_bytes()
        old=f.resource.prlimit(321,9);restricted=f.vm_size(321)+65536
        f.resource.prlimit(321,9,(restricted,old[1]));f.path("/proc/321/limits").read_bytes()
        f.native.phase="backward-resource-pressure";f.phase()
        f.native.phase="backward-resource-transaction-refusal";f.phase()
        f.resource.prlimit(321,9,old);f.path("/proc/321/limits").read_bytes()
        f.native.phase="backward-resource-recovery";f.phase()
        output.backward(seed,retain_graph=True)
        f.logical_raw(root.grad);f.snapshot(root.grad);f.logical_raw(root.grad);f.snapshot(view.grad)
        return f.finish()
    positives=[complete(fixture(op)) for op in ("softplus","silu")]
    rows=[]
    def reject(label,call):
        try:call()
        except (AssertionError,ValueError,TypeError,KeyError,AttributeError,RuntimeError):
            rows.append(dict(name=label,rejected=True))
        else:raise AssertionError("negative control accepted: "+label)
    reject("missing-root-reference",lambda:fixture(changed=lambda f:f.pop("second-root-reference.bin")))
    reject("extra-unused-reference",lambda:fixture(changed=lambda f:f.update(extra=b"unused")))
    reject("different-saved-root-raw",lambda:fixture(changed=lambda f:f.update({"first-root-reference.bin":b"\x00"*1024})))
    def edit_snapshot(name,key,value):
        def change(f):
            obj=json.loads(f[name]);obj[key]=value;f[name]=json.dumps(obj).encode()
        return change
    reject("wrong-root-shape",lambda:fixture(changed=edit_snapshot("first-root-reference.json","shape",[128,2])))
    reject("missing-snapshot-metadata",lambda:fixture(changed=lambda f:f.update({"first-root-reference.json":b"{}"})))
    reject("wrong-physical-extent",lambda:fixture(changed=edit_snapshot("second-root-reference.json","storage_bytes",1020)))
    reject("wrong-root-logical-word",lambda:fixture(changed=edit_snapshot("first-root-reference.json","logical_hex","00"*1024)))
    reject("out-of-storage-retained-stride",lambda:fixture(changed=edit_snapshot("first-retained-reference.json","strides",[256,256])))
    reject("non-restored-native-limits",lambda:fixture(changed=lambda f:f.update({"limits-after.txt":b"changed"})))
    reject("changed-native-status-pid",lambda:fixture(changed=lambda f:f.update({"status-before.txt":files["status-before.txt"].replace(b"321",b"322")})))
    reject("changed-native-vmsize",lambda:fixture(changed=lambda f:f.update({"status-before.txt":files["status-before.txt"].replace(b"1024",b"1025")})))
    reject("unsupported-operator",lambda:fixture("unbound"))
    reject("out-of-order-reference-read",lambda:fixture().event(["grad","root",1]))
    reject("wrong-fixture-root-bytes",lambda:(lambda f:f.tensor(f,b"\0"*1020))(fixture()))
    reject("foreign-fixture-object",lambda:(lambda f:f.tensor(object(),b"\0"*1024))(fixture()))
    def wrong_geometry():
        f=fixture();r=f.tensor(f,b"\0"*1024).requires_grad_();f.as_strided(r,(256,256),(1,256),0)
    reject("different-overlapping-view-strides",wrong_geometry)
    def wrong_softplus():
        f=fixture();r=f.tensor(f,b"\0"*1024).requires_grad_();v=f.as_strided(r,(256,256),(0,1),0)
        v.retain_grad();sr=f.tensor(f,struct.pack("<f",1.0)*65536);f.as_strided(sr,(256,256),(1,256),0)
        f.softplus(v,beta=1.0,threshold=20.0)
    reject("different-original-beta",wrong_softplus)
    reject("wrong-silu-inplace",lambda:fixture("silu").silu(object(),inplace=True))
    def wrong_backward_seed():
        f=fixture();r,v,s,o=start(f);o.backward(object(),retain_graph=True)
    reject("different-backward-seed-identity",wrong_backward_seed)
    def wrong_retain_graph():
        f=fixture();r,v,s,o=start(f);o.backward(s,retain_graph=False)
    reject("different-backward-retain-graph",wrong_retain_graph)
    def early_gradient():
        f=fixture();r,v,s,o=start(f);return r.grad
    reject("gradient-before-original-backward",early_gradient)
    def wrong_epoch():
        f=fixture();r,v,s,o=start(f);o.backward(s,retain_graph=True);g=r.grad
        g.epoch=2;f.logical_raw(g)
    reject("different-reference-epoch",wrong_epoch)
    reject("unexpected-live-proc-path",lambda:fixture().path("/proc/999/limits"))
    reject("foreign-native-limit-pid",lambda:fixture().resource.prlimit(999,9))
    reject("different-native-limit-resource",lambda:fixture().resource.prlimit(321,8))
    reject("different-native-restriction",lambda:fixture().resource.prlimit(321,9,(0,-1)))
    reject("early-native-pressure",lambda:(lambda f:(setattr(f.native,"phase","backward-resource-pressure"),f.phase()))(fixture()))
    reject("unconsumed-reference-observations",lambda:fixture().finish())
    reject("actual-prlimit-audit-refused",lambda:m.forbid_os("resource.prlimit",(321,9)))
    reject("actual-proc-read-audit-refused",lambda:m.forbid_os("open",("/proc/321/status","r",0)))
    sources=[]
    for role,pins in m.REGISTRY.items():
        component=HERE.parents[2]/Path(role).parent
        observed=(component/"qualify_backward_resource_observed.py").read_bytes()
        original=(component/"qualify_backward_resource.py").read_bytes()
        contract=(component/"backward-observed-derivation.json").read_bytes()
        sources.append(m.source_proof(observed,original,contract,role,pins))
        reject(pins["operator"]+"-changed-observed-source",
               lambda observed=observed,original=original,contract=contract,role=role,pins=pins:
               m.source_proof(observed+b"\n",original,contract,role,pins))
        reject(pins["operator"]+"-changed-original-source",
               lambda observed=observed,original=original,contract=contract,role=role,pins=pins:
               m.source_proof(observed,original+b"\n",contract,role,pins))
        reject(pins["operator"]+"-changed-insertion-contract",
               lambda observed=observed,original=original,contract=contract,role=role,pins=pins:
               m.source_proof(observed,original,contract+b"\n",role,pins))
    args.output.mkdir(parents=True,exist_ok=False)
    report=dict(status="PASS_SOURCE_AND_SYNTHETIC_SAVED_REFERENCE_REFUSALS_ONLY",
        reader_sha256=READER,physical_reader_sha256=PHYSICAL,source_inverses=sources,
        synthetic_positive_fixture_sequences=positives,rejected=rows,rejected_count=len(rows),
        actual_native_executed=False,Torch_executed=False,actual_resource_qualification=False)
    (args.output/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps(dict(status=report["status"],rejected=len(rows),whole_source_inverses=len(sources),
                          synthetic_sequences=len(positives)),sort_keys=True),flush=True)

if __name__=="__main__":main()

#!/usr/bin/env python3
"""Execute independent owned CPU F32 AMSGrad lifecycle and dyadic controls.

The target numerical operations execute only in the native image. Expected
dyadic values below are fixed analytical controls; this file imports no Torch.
"""
import argparse, hashlib, importlib.util, json, math, os, signal, struct, traceback
from pathlib import Path

Q=lambda words:struct.pack("<"+"Q"*len(words),*words)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("binary","source","protocol","output"):
        ap.add_argument("--"+name,type=Path,required=True)
    ap.add_argument("--expected-native-sha256",required=True)
    ap.add_argument("--expected-source-sha256",required=True)
    a=ap.parse_args()
    a.output.mkdir(parents=True,exist_ok=False)
    inputs={str(p.resolve()):p.read_bytes() for p in (Path(__file__),a.binary,a.source,a.protocol)}
    assert sha(a.binary.read_bytes())==a.expected_native_sha256
    assert sha(a.source.read_bytes())==a.expected_source_sha256
    assert sha(a.protocol.read_bytes())=="5b99b0e508c2093fe830e509fffbb46b709f65e85b669ab6d79a32d425aa95ac"
    spec=importlib.util.spec_from_file_location("amsgrad_wire",a.protocol)
    W=importlib.util.module_from_spec(spec);spec.loader.exec_module(W)
    report={"schema":"heptatorch.owned-amsgrad-f32.native-controls.v1","status":"RUNNING",
            "native":a.expected_native_sha256,"source":a.expected_source_sha256,
            "Torch_executed_here":False,"full_pytorch_rewrite_complete":False,
            "native_executed":False,"cases":[],"frames":0,"exact_values":0}
    def save():
        (a.output/"report.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    def cfg(amsgrad=1,lr=.125,beta1=0.,beta2=0.,eps=0.,weight_decay=0.,maximize=0):
        return [W.bits(x) for x in (lr,beta1,beta2,eps,weight_decay)]+[amsgrad,maximize,0]
    def group(ids,mask=0,words=None):
        return Q([len(ids),mask]+(words or [0]*8)+list(ids))
    def create(s,ids=(),algorithm=1,groups=None,**options):
        gs=groups if groups is not None else [group(ids)]
        row=s.run([(71,algorithm,W.Payload(Q(cfg(**options))),W.Payload(Q([len(gs)])+b"".join(gs)))])[0]
        return row["value"]
    def inv(s,opt,g=0,p=0):
        row=s.run([(76,opt,g,p)])[0]
        assert len(row["payload"]) in (64,80)
        return row["value"],struct.unpack("<"+"Q"*(len(row["payload"])//8),row["payload"])
    def fields(s,opt,g=0,p=0,count=4):
        return tuple(x["value"] for x in s.run([(77,opt,g,p,j) for j in range(1,count+1)]))
    def meta(s,t):
        return W.meta(s.run([(13,t)])[0])
    def values(s,t,expected):
        row=s.run([(10,t)])[0]
        target=struct.pack("<"+"f"*len(expected),*expected)
        assert row["value"]==len(expected) and row["payload"]==target,(t,row,target.hex())
        report["exact_values"]+=len(expected)
    def seed(s,p,shape,data):
        t=s.run([W.tensor(shape,data)])[0]["value"]
        assert s.run([(58,p,t,0)])[0]["value"]==0
    def reject(s,commands,status):
        actual,rows=W.parse(s.exchange(W.packet(commands)))
        assert actual==status and rows==[],(actual,status,rows)
    def versions(s,ids):
        return [meta(s,t)["version"] for t in ids]
    def case(name,body):
        row={"case":name,"status":"RUNNING"};report["cases"].append(row);save()
        s=W.Session(a.binary,directory=a.output/name,address_limit=512<<20)
        report["native_executed"]=True
        try:
            details=body(s)
            s.run([(53,)]);s.finish()
            row.update(status="PASS",frames=s.frames,details=details,
                       all_responses_before_stdin_EOF=True)
            report["frames"]+=s.frames
        except BaseException:
            row.update(status="FAIL",error=traceback.format_exc());report["status"]="FAIL";save()
            if s.poll() is None:os.kill(s.pid,signal.SIGKILL)
            try:s.finish(expected=-signal.SIGKILL)
            except BaseException:pass
            raise
        finally:save()

    def falling(s):
        p=s.run([W.tensor((2,),[1.,-2.],1)])[0]["value"]
        opt=create(s,[p]);before=meta(s,p)
        assert inv(s,opt)[1][1]==0 and fields(s,opt)==(0,0,0,0)
        s.run([(72,opt)])
        assert meta(s,p)==before and inv(s,opt)[1][1]==0
        seed(s,p,(2,),[8.,-4.]);s.run([(72,opt)])
        st=fields(s,opt);step,avg,sq,mx=st
        assert len(set((p,)+st))==5 and inv(s,opt)[1][1]==30 and len(inv(s,opt)[1])==10
        ms=[meta(s,t) for t in (p,)+st]
        assert len({m["storage_id"] for m in ms})==5
        assert len({m["version_id"] for m in ms})==5
        assert all(m["requires_grad"]==0 for m in ms[1:])
        assert ms[1]["rank"]==0 and ms[1]["numel"]==1
        assert versions(s,(p,)+st)==[1,1,1,2,1]
        values(s,p,[.875,-1.875]);values(s,mx,[64.,16.])
        s.run([(73,opt,1)]);seed(s,p,(2,),[2.,-1.]);s.run([(72,opt)])
        assert fields(s,opt)==st
        values(s,p,[.84375,-1.84375]);values(s,avg,[2.,-1.])
        values(s,sq,[4.,1.]);values(s,mx,[64.,16.]);values(s,step,[2.])
        assert versions(s,(p,)+st)==[2,2,2,4,2]
        s.run([(73,opt,0),(72,opt)])
        values(s,p,[.84375,-1.84375]);values(s,avg,[0.,0.])
        values(s,sq,[0.,0.]);values(s,mx,[64.,16.]);values(s,step,[3.])
        assert versions(s,(p,)+st)==[3,3,3,6,3]
        s.run([(73,opt,1)])
        unchanged=[meta(s,t) for t in (p,)+st]
        s.run([(72,opt)])
        assert [meta(s,t) for t in (p,)+st]==unchanged
        ids=[(m["storage_id"],m["version_id"]) for m in unchanged]
        s.run([(33,0)])
        np=s.run([(75,opt,0,0)])[0]["value"];nst=fields(s,opt)
        assert all(x!=y for x,y in zip((np,)+nst,(p,)+st))
        assert [(meta(s,t)["storage_id"],meta(s,t)["version_id"]) for t in (np,)+nst]==ids
        s.run([(78,opt)]);values(s,nst[3],[64.,16.])
        return {"four_real_independent_state_objects":True,"historical_maximum_retained":True,
                "defined_zero_updates":True,"None_skips":True,"reset_and_drop_lifetime":True}
    case("falling-gradient-zero-None-and-public-lifetime",falling)

    def groups(s):
        p,q,r=[x["value"] for x in s.run([W.tensor((),[1.],1),W.tensor((),[1.],1),W.tensor((),[2.],1)])]
        disabled=[0]*8
        opt=create(s,groups=[group([p]),group([q],32,disabled)])
        reject(s,[(77,opt,1,0,4)],7)
        seed(s,p,(),[8.]);seed(s,q,(),[2.]);s.run([(72,opt)])
        ps=fields(s,opt);qs=fields(s,opt,1,count=3)
        assert inv(s,opt,0)[1][1]==30 and inv(s,opt,1)[1][1]==14
        assert len(inv(s,opt,0)[1])==10 and len(inv(s,opt,1)[1])==8
        reject(s,[(77,opt,1,0,4)],7)
        s.run([(79,opt,W.Payload(group([r,r])))])
        assert fields(s,opt)==ps and fields(s,opt,1,count=3)==qs
        assert inv(s,opt,2)[1][1]==0
        s.run([(73,opt,1)]);seed(s,r,(),[4.]);s.run([(72,opt)])
        rs=fields(s,opt,2);assert fields(s,opt,2,1)==rs
        values(s,r,[1.75]);values(s,rs[0],[2.]);values(s,rs[3],[16.])
        assert versions(s,(r,)+rs)==[2,2,2,4,2]
        s.run([(73,opt,1)]);seed(s,r,(),[1.]);s.run([(72,opt)])
        values(s,r,[1.6875]);values(s,rs[0],[4.])
        values(s,rs[2],[1.]);values(s,rs[3],[16.])
        values(s,ps[3],[64.]);assert versions(s,ps)==[1,1,2,1]
        return {"mixed_group_modes":True,"add_group_preserves_all_state_references":True,
                "same_group_duplicates_share_maximum_and_step_in_order":True}
    case("mixed-modes-inherited-add-group-and-duplicates",groups)

    def adamw(s):
        base=s.run([W.tensor((2,2),[1.,1.,1.,1.])])[0]["value"]
        p=s.run([(6,base,0,1)])[0]["value"];s.run([(90,p,1)])
        opt=create(s,[p],algorithm=2,weight_decay=.25)
        seed(s,p,(2,2),[8.,8.,8.,8.]);s.run([(72,opt)])
        st=fields(s,opt)
        assert meta(s,st[3])["strides"][:2]==[1,2]
        values(s,p,[.84375]*4);values(s,st[3],[64.]*4)
        s.run([(73,opt,1)]);seed(s,p,(2,2),[2.,2.,2.,2.]);s.run([(72,opt)])
        values(s,p,[.7861328125]*4);values(s,st[3],[64.]*4)
        assert versions(s,(p,)+st)==[4,2,2,4,2] and meta(s,base)["version"]==4
        e=s.run([W.full((0,3),0.,1)])[0]["value"]
        eo=create(s,[e],algorithm=2,weight_decay=-0.)
        seed(s,e,(0,3),[]);s.run([(72,eo)])
        es=fields(s,eo)
        assert versions(s,(e,)+es)==[1,1,1,2,1]
        values(s,es[0],[1.]);values(s,es[3],[])
        s.run([(73,eo,1),(72,eo)])
        assert versions(s,(e,)+es)==[1,1,1,2,1]
        return {"AdamW_decoupled_decay":True,"strided_maximum_layout":True,
                "empty_defined_gradient_updates_versions":True,"empty_None_skips":True}
    case("adamw-strided-and-empty-fourth-state",adamw)

    def modes(s):
        p=s.run([W.tensor((),[1.],1)])[0]["value"]
        opt=create(s,[p],amsgrad=0)
        reject(s,[(77,opt,0,0,4)],7)
        seed(s,p,(),[8.]);s.run([(72,opt)])
        st=fields(s,opt,count=3)
        s.run([(73,opt,1)]);seed(s,p,(),[2.]);s.run([(72,opt)])
        values(s,p,[.75]);values(s,st[2],[4.])
        assert inv(s,opt)[1][1]==14 and len(inv(s,opt)[1])==8
        reject(s,[(77,opt,0,0,4)],7)
        bad=cfg(amsgrad=2)
        reject(s,[(71,1,W.Payload(Q(bad)),W.Payload(Q([1])+group([p])))],7)
        bad=cfg();bad[7]=1
        reject(s,[(71,1,W.Payload(Q(bad)),W.Payload(Q([1])+group([p])))],7)
        bad=[0]*8;bad[5]=2
        reject(s,[(71,1,W.Payload(Q(cfg())),W.Payload(Q([1])+group([p],32,bad)))],7)
        reject(s,[(77,opt,0,0,5)],7)
        m=s.run([W.tensor((),[0.],1)])[0]["value"]
        mo=create(s,[m],weight_decay=.5,maximize=1)
        seed(s,m,(),[4.]);s.run([(72,mo)])
        ms=fields(s,mo);values(s,m,[.125]);values(s,ms[3],[16.])
        s.run([(73,mo,1)]);seed(s,m,(),[.0625]);s.run([(72,mo)])
        values(s,m,[.125]);values(s,ms[1],[0.]);values(s,ms[2],[0.]);values(s,ms[3],[16.])
        return {"ordinary_Adam_behavior_preserved":True,"remaining_flag_refusals_preserved":True,
                "maximize_before_coupled_weight_decay":True}
    case("ordinary-mode-refusals-and-maximize",modes)

    def mutable_maximum(s):
        p=s.run([W.tensor((),[1.],1)])[0]["value"]
        opt=create(s,[p]);seed(s,p,(),[8.]);s.run([(72,opt)])
        st=fields(s,opt);mx=st[3]
        s.run([(95,mx,W.bits(-80.))]);values(s,mx,[-16.])
        s.run([(73,opt,1)]);seed(s,p,(),[2.]);s.run([(72,opt)])
        values(s,p,[.75]);values(s,mx,[4.])
        assert meta(s,mx)["version"]==3
        s.run([(95,mx,W.bits(float("nan"))),(73,opt,1)])
        seed(s,p,(),[1.]);s.run([(72,opt)])
        for t in (p,mx):
            row=s.run([(10,t)])[0]
            assert math.isnan(struct.unpack("<f",row["payload"])[0])
        return {"published_maximum_is_the_actual_mutable_state":True,"NaN_maximum_propagates":True}
    case("mutable-maximum-and-NaN-propagation",mutable_maximum)
    assert all(Path(path).read_bytes()==data for path,data in inputs.items())
    report["status"]="PASS_NATIVE_DYADIC_AND_LIFECYCLE"
    report["inputs_unchanged"]=True;save()
    print(json.dumps({k:report[k] for k in ("status","frames","exact_values")}),flush=True)

if __name__=="__main__":main()

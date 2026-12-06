#!/usr/bin/env python3
"""Compare native Half rounding with pinned Torch, raw layouts and physical owners."""
import argparse
import hashlib
import importlib.util
import itertools
import json
import math
import os
from pathlib import Path
import resource
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
OPS = {19:"trunc", 20:"floor", 21:"ceil", 22:"frac"}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def pack(values):
    values = list(values)
    return struct.pack(f"<{len(values)}H", *values)


def corpus(code):
    for start in range(0, 65536, 1024):
        yield "complete-bit-space", (1024,), pack(range(start,start+1024))
    inf = 0x7c00 if code == 5 else 0x7f80
    one = 0x3c00 if code == 5 else 0x3f80
    # Every NaN word occurs in a scalar tail too. BF16 frac has a distinct
    # scalar-narrowing result even when the input NaN is already quiet.
    nans = [w for w in range(65536) if (w & 0x7fff) > inf]
    for start in range(0,len(nans),31):
        words = nans[start:start+31]
        yield "all-nans-scalar-tail", (len(words),), pack(words)
    pattern = [0,0x8000,1,0x8001,one-1,one,one+1,one|0x8000,
               one+3,(one+3)|0x8000,inf-1,inf,inf|0x8000,
               inf+1,(inf+1)|0x8000,inf+33,(inf+33)|0x8000,0x7fff,0xffff]
    for shape in [(), (0,), (2,0), (2,0,3), (2,3,0,4), (1,2,1,3),
                  (2,3),(2,3,4),(2,3,4,5),
                  *[(n,) for n in (1,2,7,8,9,15,16,17,31,32,33,63,64,65,127,128,129,257,32768)]]:
        yield "shape-and-tail", shape, pack(itertools.islice(itertools.cycle(pattern),math.prod(shape)))
    for word in pattern:
        yield "rank-zero", (), pack([word])


def dense_layouts():
    # Tensor.to(preserve_format) exposes these Half layouts through the
    # public F32 view constructor. No private descriptor mutation is used.
    for shape in ((2,3),(2,33),(3,33),(2,3,17),(2,3,4),(2,3,4,5)):
        for permutation in itertools.permutations(range(len(shape))):
            strides, extent = [0]*len(shape), 1
            for axis in permutation:
                strides[axis], extent = extent, extent*shape[axis]
            yield shape, tuple(strides)


def qualify(a, source_admission=None):
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    assert os.environ.get("ATEN_CPU_CAPABILITY") == "avx2"
    proj = load(HERE/"project.py", "half_round_source")
    source = (a.build/"runtime.hepta").read_bytes()
    if source_admission is None:
        assert source == proj.apply_extension(a.parent_source.read_bytes())
    else:
        source_admission(a.parent_source.read_bytes(), source)
    common = load(HERE.parent/"unified_cpu/qualify.py", "half_round_build")
    built, _ = common.admit_build(REPO,a.build)
    assert built["source_sha256"] == sha(source)
    objects = {p.name:sha(p.read_bytes()) for p in a.build.glob("*.o")}
    if a.second_build:
        second, _ = common.admit_build(REPO,a.second_build)
        assert source == (a.second_build/"runtime.hepta").read_bytes()
        assert (a.build/"heptatorch").read_bytes() == (a.second_build/"heptatorch").read_bytes()
        assert objects == {p.name:sha(p.read_bytes()) for p in a.second_build.glob("*.o")}
        assert second["source_sha256"] == built["source_sha256"]
    prod = load(HERE.parent/"opt_in_integral_prod/qualify.py", "half_round_prod")
    life = load(HERE.parent/"opt_in_count_nonzero/lifecycle.py", "half_round_life")
    count = load(HERE.parent/"opt_in_count_nonzero/qualify.py", "half_round_count")
    old = load(HERE.parent/"opt_in_round_rne/qualify.py", "half_round_owners")
    w = prod.load(REPO/"tests/integer_tensor_review/wire/protocol.py", "half_round_wire", prod.WIRE)
    prod.bind(REPO/"tests/half_logical/native.py", prod.OWNER)
    sys.path.insert(0,str(REPO/"tests"))
    from half_logical.native import Memory
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/"oracle").mkdir()
    _, provenance = prod.observe(REPO,a.output/"oracle",a.install_report,[])
    import torch
    assert torch.backends.cpu.get_cpu_capability() == "AVX2" and torch.get_num_threads() == 1
    rows, controls, terminals = [], [], {}
    sessions = []

    def session(binary,name):
        s=w.Session(binary,directory=a.output/name)
        count.initialize(prod,w,s,Memory,life)
        sessions.append(s)
        return s

    def output(s,y,expected,code,parents):
        m=prod.meta(w,s,y)
        raw,node=prod.physical(s,Memory,y,m)
        wanted=bytes(expected.untyped_storage())
        if raw != wanted:
            gw=list(struct.unpack(f"<{len(raw)//2}H",raw))
            ew=list(struct.unpack(f"<{len(wanted)//2}H",wanted))
            raise AssertionError((code,tuple(expected.shape),expected.stride(),
                [(i,hex(g),hex(e)) for i,(g,e) in enumerate(zip(gw,ew)) if g!=e][:16]))
        assert tuple(m["shape"][:m["rank"]]) == tuple(expected.shape)
        assert tuple(m["strides"][:m["rank"]]) == expected.stride()
        assert m["storage_offset"] == m["version"] == m["requires_grad"] == 0
        assert m["storage_bytes"] == len(wanted) and m["numel"] == expected.numel()
        assert node[72] == code and node[51] == node[5] == 0
        assert all(m["storage_id"]!=p["storage_id"] and m["version_id"]!=p["version_id"] for p in parents)
        r=s.run([(98,y,0,expected.numel())])[0]
        assert r["value"]==expected.numel() and r["payload"]==bytes(expected.contiguous().untyped_storage())
        return sha(raw)

    try:
        for code,dtype in ((5,torch.float16),(6,torch.bfloat16)):
            s=session(a.build/"heptatorch",f"native-{code}")
            p=session(a.parent,f"parent-{code}")

            def check(label,x,xp,handles,phandles,tx,raw):
                im=prod.meta(w,s,x)
                assert tuple(im["shape"][:im["rank"]])==tuple(tx.shape)
                assert tuple(im["strides"][:im["rank"]])==tx.stride()
                assert prod.physical(s,Memory,x,im)[0]==raw
                outputs=[]
                for op,name in OPS.items():
                    p.error([(3,op,xp)],7)
                    expected=getattr(torch,name)(tx)
                    assert expected.dtype==dtype and not expected.requires_grad
                    assert expected._version==0 and expected.storage_offset()==0
                    assert expected.untyped_storage()._cdata!=tx.untyped_storage()._cdata
                    before=life.counts(s.owner(),Memory)
                    y=s.run([(3,op,x)])[0]["value"]
                    after=life.counts(s.owner(),Memory)
                    old.delta(before,after,code,1)
                    digest=output(s,y,expected,code,[im])
                    assert prod.meta(w,s,x)==im and prod.physical(s,Memory,x,im)[0]==raw
                    if label != "complete-bit-space":
                        s.error([(3,op,x),(3,op,0)],1)
                    outputs.append((y,expected))
                    rows.append({"dtype":code,"operation":name,"case":label,
                        "shape":list(tx.shape),"input_strides":list(tx.stride()),
                        "output_strides":list(expected.stride()),"words":tx.numel(),
                        "input_sha256":sha(raw),"output_sha256":digest})
                s.run([(41,h) for h in handles])
                p.run([(41,h) for h in phandles])
                for y,expected in outputs:
                    output(s,y,expected,code,[im])
                s.run([(41,y) for y,_ in outputs])
                final=life.counts(s.owner(),Memory)
                assert final["valid_descriptors"]==0
                assert all(final["live_objects"][i]==0 for i in (0,2,3,6))

            for label,shape,raw in corpus(code):
                tx=(torch.frombuffer(bytearray(raw),dtype=dtype).reshape(shape)
                    if raw else torch.empty(shape,dtype=dtype))
                x=prod.create(w,s,code,shape,raw)
                xp=prod.create(w,p,code,shape,raw)
                check(label,x,xp,[x],[xp],tx,raw)

            inf=0x7c00 if code==5 else 0x7f80
            pattern=[0,0x8000,1,0x8001,inf+1,(inf+1)|0x8000,inf+3,
                     0xffff,inf,inf|0x8000,0x3e00,0xbe00,0x3fc0,0xbfc0]
            for shape,strides in dense_layouts():
                n=math.prod(shape)
                values=list(itertools.islice(itertools.cycle(pattern),n))
                cfg=struct.pack("<10Q",len(shape),*shape,*([0]*(4-len(shape))),
                                *strides,*([0]*(4-len(shape))),0)
                made=[]
                for current in (s,p):
                    root=current.run([w.tensor((n,),[0.0]*n)])[0]["value"]
                    view=current.run([(111,root,w.Payload(cfg),80)])[0]["value"]
                    half=current.run([(108,view,code,0,0)])[0]["value"]
                    for start in range(0,n,128):
                        current.run([(12,half,i,values[i]) for i in range(start,min(start+128,n))])
                    made.append((half,[half,view,root]))
                tx=torch.zeros(n).as_strided(shape,strides).to(dtype)
                tx.view(torch.uint16).copy_(torch.tensor(values,dtype=torch.int32).to(torch.uint16).reshape(shape))
                raw=bytes(tx.untyped_storage())
                check("dense-permutation",made[0][0],made[1][0],made[0][1],made[1][1],tx,raw)

            # Existing Half as_strided constructors remain unsupported; only
            # actually created, dtype-preserving tensors reach our new route.
            for current in (s,p):
                x=prod.create(w,current,code,(2,),pack([0,0]))
                cfg=struct.pack("<10Q",1,2,0,0,0,1,0,0,0,0)
                current.error([(111,x,w.Payload(cfg),80)],7)
                current.run([(41,x)])
            for op,name in OPS.items():
                raw=pack(itertools.islice(itertools.cycle(pattern),32768))
                x=prod.create(w,s,code,(32768,),raw)
                im=prod.meta(w,s,x)
                req=w.packet([(3,op,x)])
                rlim=resource.prlimit(s.pid,resource.RLIMIT_AS)
                vm=int(next(line.split()[1] for line in Path(f"/proc/{s.pid}/status").read_text().splitlines() if line.startswith("VmSize:")))*1024
                limit=vm+1024*1024
                held=[]
                try:
                    resource.prlimit(s.pid,resource.RLIMIT_AS,(limit,rlim[1]))
                    for attempt in range(128):
                        before=s.owner()
                        status,records=w.parse(s.exchange(req))
                        if status:
                            assert status==3 and not records and s.owner()==before
                            break
                        assert len(records)==1
                        held.append(records[0]["value"])
                    else:
                        raise AssertionError("physical allocation refusal not reached")
                finally:
                    if s.poll() is None:
                        resource.prlimit(s.pid,resource.RLIMIT_AS,rlim)
                status,records=w.parse(s.exchange(req))
                assert status==0 and len(records)==1
                y=records[0]["value"]
                expected=getattr(torch,name)(torch.frombuffer(bytearray(raw),dtype=dtype))
                digest=output(s,y,expected,code,[im])
                assert prod.meta(w,s,x)==im and prod.physical(s,Memory,x,im)[0]==raw
                s.run([(41,x)])
                output(s,y,expected,code,[im])
                s.run([(41,z) for z in held+[y]])
                controls.append({"dtype":code,"operation":name,"refusal_attempt":attempt,
                    "limit_bytes":limit,"refusal_status":3,"owner_unchanged":True,
                    "same_request_recovery_sha256":digest})
            terminals[f"native-{code}"]=old.finish(s,life,Memory)
            terminals[f"parent-{code}"]=old.finish(p,life,Memory)
        # Replay existing dtype routes in identically initialized native
        # sessions. Exact wire replies catch accidental dispatcher capture.
        regressions=[]
        reg=[session(a.parent,"regression-parent"),session(a.build/"heptatorch","regression-native")]
        fixtures=((0,struct.pack("<4f",1.5,-2.5,0.0,-0.0)),
                  (1,b"\x00\x01\x01\x00"),
                  (2,struct.pack("<4q",-2,-1,0,3)),
                  (4,struct.pack("<4d",1.5,-2.5,0.0,-0.0)))
        for dt,raw in fixtures:
            tokens=[prod.create(w,q,dt,(2,2),raw) for q in reg]
            for op in range(16,28):
                replies=[]
                for q,x in zip(reg,tokens):
                    before=q.owner()
                    reply=q.exchange(w.packet([(3,op,x)]))
                    status,records=w.parse(reply)
                    data=reply
                    if status:
                        assert q.owner()==before
                    else:
                        y=records[0]["value"]
                        m=prod.meta(w,q,y)
                        data+=q.exchange(w.packet([(13,y),(98,y,0,m["numel"]),(41,y)]))
                    replies.append(data)
                assert replies[0]==replies[1],(dt,op,"unrelated route changed")
                regressions.append({"dtype":dt,"opcode":op,"response_sha256":sha(replies[0])})
            for q,x in zip(reg,tokens):
                q.run([(41,x)])
        for i,q in enumerate(reg):
            terminals[f"regression-{i}"]=old.finish(q,life,Memory)
        report={"schema":"heptatorch.half-rounding-qualification.v1","status":"SCOPED_PASS",
            "source_sha256":sha(source),"native_sha256":sha((a.build/"heptatorch").read_bytes()),
            "parent_native_sha256":sha(a.parent.read_bytes()),"object_sha256":objects,
            "two_cold_builds_identical":a.second_build is not None,"oracle_checks":provenance,
            "oracle":{"version":torch.__version__,"git":torch.version.git_version,
                      "cpu":torch.backends.cpu.get_cpu_capability(),"threads":torch.get_num_threads()},
            "cases":len(rows),"words":sum(r["words"] for r in rows),
            "exhaustive_words_per_dtype_per_operation":65536,
            "resource_controls":controls,"terminal_counts":terminals,"unchanged_routes":regressions,
            "frames":{str(i):s.frames for i,s in enumerate(sessions)},
            "canonical_credit":False,"full_pytorch_rewrite_complete":False}
        save(a.output/"cases.json",rows)
        save(a.output/"report.json",report)
        return report
    except BaseException:
        save(a.output/"partial-cases.json",rows)
        save(a.output/"failure.json",{"status":"FAIL","traceback":traceback.format_exc()})
        for s in sessions:
            if s.input is not None and s.poll() is None:
                s.finish()
        raise


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("parent-source","parent","build","install-report","output"):
        p.add_argument("--"+name,type=lambda x:Path(x).absolute(),required=True)
    p.add_argument("--second-build",type=lambda x:Path(x).absolute())
    r=qualify(p.parse_args())
    print(json.dumps({k:r[k] for k in ("status","cases","words","native_sha256","two_cold_builds_identical")},sort_keys=True))

"""Independent exact factory comparison and complete native wire readback."""
import argparse, hashlib, json, math, os, pathlib, struct

def enc(v): return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b): return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p): return p.read_bytes()
def data(p): return json.loads(read(p))
def save(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb") as f: f.write(b); f.flush(); os.fsync(f.fileno())

def envelopes(blob, magic):
    offset=0; result=[]
    while offset<len(blob):
        assert offset+16<=len(blob)
        got,size=struct.unpack_from("<8sQ",blob,offset)
        assert got==magic and 32<=size<=1048576 and offset+16+size<=len(blob)
        whole=blob[offset:offset+16+size]
        result.append((whole,whole[16:]))
        offset+=16+size
    assert offset==len(blob)
    return result

def requests(body):
    assert len(body)>=32
    magic,count,size,version=struct.unpack_from("<8s3Q",body)
    assert magic==b"HTORCH03" and size==len(body) and version==0
    assert count>0 and 32+64*count<=len(body)
    return [struct.unpack_from("<8Q",body,32+64*i) for i in range(count)]

def responses(body):
    magic,version,count,status=struct.unpack_from("<8s3Q",body)
    assert magic==b"HTORSP03" and version==3 and status==0
    offset=32; rows=[]
    for _ in range(count):
        assert offset+32<=len(body)
        opcode,error,value,size=struct.unpack_from("<4Q",body,offset);offset+=32
        assert error==0 and offset+size<=len(body)
        rows.append((opcode,value,body[offset:offset+size]));offset+=size
    assert offset==len(body)
    return rows

DTYPES={0:("float32",4,"f"),1:("bool",1,"?"),2:("int64",8,"q"),4:("float64",8,"d"),
        7:("complex64",8,"ff"),8:("complex128",16,"dd")}
EMPTY=pin(b"")

def verify_native_case(directory, row, spec, image):
    transport=data(directory/"transport.json")
    assert transport["exit_code"]==0 and transport["clean_eof"] and transport["process_stopped"]
    assert transport["error"] is None and not transport["cleanup_errors"]
    assert transport["automatic_request_retry"] is False
    assert transport["binary_before"]==transport["binary_after"]==image
    assert read(directory/"stderr.bin")==read(directory/"stdout-after-responses.bin")==b""
    assert transport["stderr"]==transport["stdout_after_responses"]==EMPTY
    blobs={}
    for name in ("requests.frames.bin","responses.frames.bin","frames.jsonl"):
        blobs[name]=read(directory/name);assert pin(blobs[name])==transport[name]
    req=envelopes(blobs["requests.frames.bin"],b"HTOWNR01")
    res=envelopes(blobs["responses.frames.bin"],b"HTOWNS01")
    events=[json.loads(line) for line in blobs["frames.jsonl"].splitlines()]
    assert len(req)==len(res)==len(events)==transport["attempted_frames"]==transport["completed_frames"]
    assert row["terminal"]==dict(exit_code=0,clean_eof=True,process_stopped=True,frames=len(req))
    assert row["released_and_audited"] is True
    commands=[]; answers=[]
    for i,(rq,rs,event) in enumerate(zip(req,res,events)):
        assert event==dict(frame=i+1,request=pin(rq[0]),response=pin(rs[0]),status=0)
        command=requests(rq[1]);answer=responses(rs[1])
        assert [x[0] for x in command]==[x[0] for x in answer]
        commands.append(command);answers.append(answer)
    if row["status"]=="ERROR":
        assert row["exception"]=="TypeError"
        assert spec["dtype_mode"]=="none" and spec["requires_grad"] is True
        assert len(commands)==1 and commands[0]==[(53,0,0,0,0,0,0,0)]
        assert answers[0]==[(53,1,b"")]
        return dict(frames=len(req),paired_bytes=sum(len(x[0]) for x in req+res),wire_metadata_verified=False)
    assert row["status"]=="OK" and len(req)==6
    assert [tuple(x[0] for x in c) for c in commands] in [
        [(38,),(13,96),(13,96),(98,),(41,),(53,)],
        [(97,),(13,96),(13,96),(98,),(41,),(53,)]]
    handle=answers[0][0][1]
    assert handle and answers[0][0][2]==b""
    for i in (1,2):
        assert commands[i]==[(13,handle,0,0,0,0,0,0),(96,handle,0,0,0,0,0,0)]
        assert answers[i][0][1]==handle
        assert len(answers[i][0][2])==128 and len(answers[i][1][2])==32
    assert answers[1]==answers[2]
    words=struct.unpack("<16Q",answers[1][0][2])
    code,width,incarnation,leaf=struct.unpack("<4Q",answers[1][1][2])
    dtype,itemsize,fmt=DTYPES[code]
    rank,count,requires=words[:3]
    assert rank<=4 and width==itemsize and incarnation>0
    assert requires in (0,1) and leaf in (0,1) and words[14]%width==0
    shape=list(words[3:3+rank]);strides=list(words[7:7+rank])
    assert count==math.prod(shape)
    assert commands[3]==[(98,handle,0,count,0,0,0,0)]
    assert answers[3][0][1]==count
    raw=answers[3][0][2];assert len(raw)==count*width
    observed=dict(shape=shape,strides=strides,numel=count,dtype=dtype,requires_grad=bool(requires),
                  is_leaf=bool(leaf),storage_offset=words[14]//width,storage_bytes=words[15],
                  version=words[13],words=raw.hex(),raw=pin(raw))
    assert observed==row["metadata"]
    assert shape==spec["shape"] and bool(requires)==spec["requires_grad"]
    assert commands[4]==[(41,handle,0,0,0,0,0,0)] and answers[4]==[(41,1,b"")]
    assert commands[5]==[(53,0,0,0,0,0,0,0)] and answers[5]==[(53,1,b"")]
    factory=commands[0][0];body=req[0][1];fill=0 if spec["factory"]=="zeros" else 1
    if factory[0]==38:
        assert dtype=="float32"
        bits=struct.unpack("<I",struct.pack("<f",fill))[0]
        assert factory==(38,rank,requires,*(tuple(shape)+(0,)*(4-rank)),bits)
        assert len(body)==96
    else:
        assert factory==(97,code,96,0,0,0,0,0)
        cfg=struct.unpack_from("<8Q",body,96)
        assert cfg==(rank,requires,*(tuple(shape)+(0,)*(4-rank)),160,len(raw))
        assert body[160:]==raw and len(body)==160+len(raw)
    packed=struct.pack("<"+fmt,fill,0) if dtype.startswith("complex") else struct.pack("<"+fmt,fill)
    assert raw==packed*count
    return dict(frames=len(req),paired_bytes=sum(len(x[0]) for x in req+res),wire_metadata_verified=True)

def load_capture(root, backend, kind, fixture, config):
    report=data(root/"report.json")
    assert report["status"]=="PASS_COMPLETE_CAPTURE" and report["comparison_performed"] is False
    assert report["backend"]==backend and report["binding_kind"]==kind and report["cases"]==44
    assert report["fixture"]==config["fixture"] and report["worker"]==config["worker"]
    assert report["config"]==pin(enc(config))
    assert report["inputs_unchanged"] is True
    assert data(root/"inputs-before.json")==data(root/"inputs-after.json")
    assert read(root/"executed-source/fixture.json")==enc(fixture)
    assert read(root/"executed-source/config.json")==enc(config)
    assert pin(read(root/"executed-source/run.py"))==config["worker"]
    if backend=="native":
        for name,p in config["bindings"][kind]["files"].items():
            assert pin(read(root/"executed-source/bindings"/name))==p
    rows=data(root/"cases-result.json");assert len(rows)==44
    assert [r["id"] for r in rows]==[s["id"] for s in fixture["cases"]]
    for row in rows: assert data(root/"cases"/row["id"]/"observation.json")==row
    assert sum(r["status"]=="OK" for r in rows)==report["observed_ok"]
    assert sum(r["status"]=="ERROR" for r in rows)==report["observed_error"]
    return rows

def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--root",type=pathlib.Path,required=True)
    ap.add_argument("--output",type=pathlib.Path,required=True);a=ap.parse_args()
    config=data(a.root/"source/config.json");fixture=data(a.root/"source/fixture.json")
    assert config["fixture"]==pin(read(a.root/"source/fixture.json"))
    assert config["worker"]==dict(bytes=10387,sha256="1299fe8b8b2cff0f105b0934e5d509001704c19590851050d3b237087c9c8625")
    assert config["fixture"]==dict(bytes=8504,sha256="43fc46c349fe0e499f25631cfac70e99ad97e3b0bbe2ff19d81226933df30765")
    ref=load_capture(a.root/"torch-v1","torch",None,fixture,config)
    old=load_capture(a.root/"native-baseline-v1","native","baseline",fixture,config)
    new=load_capture(a.root/"native-candidate-v1","native","candidate",fixture,config)
    image={k:config["image"][k] for k in ("bytes","sha256")}
    before_differences=[];after_differences=[];wire=[];compared=0
    fields=("shape","strides","numel","dtype","requires_grad","is_leaf","storage_offset","storage_bytes","version","words","raw")
    for spec,reference,baseline,candidate in zip(fixture["cases"],ref,old,new):
        assert reference["status"]=="OK"
        for kind,row in (("baseline",baseline),("candidate",candidate)):
            result=verify_native_case(a.root/("native-"+kind+"-v1")/"cases"/spec["id"],row,spec,image)
            wire.append(dict(id=spec["id"],kind=kind,**result))
        for row,collection in ((baseline,before_differences),(candidate,after_differences)):
            if row["status"]!="OK":
                collection.append(dict(id=spec["id"],error=row["exception"],message=row["message"]))
            else:
                differences={k:dict(native=row["metadata"][k],torch=reference["metadata"][k])
                             for k in fields if row["metadata"][k]!=reference["metadata"][k]}
                if differences:collection.append(dict(id=spec["id"],fields=differences))
        compared+=len(fields)
    old_ids={r["id"] for r in before_differences}
    intended={s["id"] for s in fixture["cases"] if s["dtype_mode"]=="none"}
    regressions=sorted(old_ids-intended)
    missing=sorted(intended-old_ids)
    failed=bool(after_differences or regressions or missing)
    report=dict(schema="heptatorch.factory-none-dtype.comparison.v1",
                status="FAIL_FACTORY_PARITY" if failed else "PASS_FACTORY_PARITY",
                cases=44,baseline_matches=44-len(before_differences),baseline_differences=len(before_differences),
                candidate_matches=44-len(after_differences),candidate_differences=len(after_differences),
                compared_fields=compared,native_sessions=len(wire),native_frames=sum(r["frames"] for r in wire),
                paired_wire_bytes=sum(r["paired_bytes"] for r in wire),
                complete_wire_readback=True,raw_value_bytes_exact=True,
                unintended_baseline_differences=regressions,missing_baseline_reproductions=missing,
                fixture=config["fixture"],worker=config["worker"],image=image,
                tolerance=None,reference_recaptured=False,native_executed=False,torch_executed=False,
                default_promoted=False,full_rewrite_complete=False)
    a.output.mkdir(parents=True,exist_ok=False)
    save(a.output/"report.json",enc(report));save(a.output/"baseline-differences.json",enc(before_differences))
    save(a.output/"candidate-differences.json",enc(after_differences));save(a.output/"wire-readback.json",enc(wire))
    save(a.output/"executed-comparer.py",pathlib.Path(__file__).read_bytes())
    print(json.dumps(report,sort_keys=True),flush=True)
    return int(failed)
if __name__=="__main__":raise SystemExit(main())

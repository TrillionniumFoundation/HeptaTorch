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

INPUTS = {}
def physical(path):
    s=path.lstat()
    assert __import__("stat").S_ISREG(s.st_mode) and s.st_nlink==1 and not path.is_symlink()
    return [s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]
def read(path):
    before=physical(path);raw=path.read_bytes();assert physical(path)==before
    row=dict(**pin(raw),physical=before)
    assert str(path) not in INPUTS or INPUTS[str(path)]==row
    INPUTS[str(path)]=row
    return raw
def scalar_words(spec,Model):
    from fractions import Fraction
    f64=Model.Format(8);target=Model.Format(4 if spec["dtype"]=="complex64" else 8)
    s=spec["scalar"]
    if s["kind"]=="int": real=f64.round(Fraction(int(s["decimal"])));imag=0
    elif s["kind"]=="bool": real=f64.one if s["value"] else 0;imag=0
    elif s["kind"]=="float": real=f64.bits(s["word"]);imag=0
    else: real=f64.bits(s["real"]);imag=f64.bits(s["imag"])
    return target.raw(target.convert(real,f64))+target.raw(target.convert(imag,f64))

def wire(folder,row,spec,image,Model,python_reverse_add_uses_tensor_left=False):
    tr=data(folder/"transport.json")
    assert tr["exit_code"]==0 and tr["clean_eof"] and tr["process_stopped"] and not tr["cleanup_errors"]
    assert tr["error"] is None and not tr["automatic_request_retry"]
    assert tr["binary_before"]==tr["binary_after"]==image
    assert read(folder/"stderr.bin")==read(folder/"stdout-after-responses.bin")==b""
    assert tr["stderr"]==tr["stdout_after_responses"]==EMPTY
    blobs={name:read(folder/name)for name in("requests.frames.bin","responses.frames.bin","frames.jsonl")}
    assert all(pin(raw)==tr[name]for name,raw in blobs.items())
    req=envelopes(blobs["requests.frames.bin"],b"HTOWNR01");res=envelopes(blobs["responses.frames.bin"],b"HTOWNS01")
    events=[json.loads(x)for x in blobs["frames.jsonl"].splitlines()]
    assert len(req)==len(res)==len(events)==tr["attempted_frames"]==tr["completed_frames"]
    assert row["terminal"]==dict(exit_code=0,clean_eof=True,process_stopped=True,frames=len(req))
    assert row["released_and_audited"] and row["input_released"]
    alive={};latest={};captures={};literals=[];binary=[];releases=[];audits=0;root_handle=None
    code=7 if spec["dtype"]=="complex64"else 8
    for frame,((rq,body),(rs,reply),event)in enumerate(zip(req,res,events),1):
        assert event==dict(frame=frame,request=pin(rq),response=pin(rs),status=0)
        cmds=requests(body);answers=responses(reply)
        assert [c[0]for c in cmds]==[a[0]for a in answers]
        values=[]
        def resolve(value):
            if value>>24==0xFE:
                index=value&0xFFFFFF
                assert 1<=index<=len(values)
                return values[index-1]
            return value
        segments=[];pending={}
        for command,answer in zip(cmds,answers,strict=True):
            opcode=command[0];got,value,payload=answer
            if opcode==97:
                literal_code,offset=command[1:3]
                assert command[3:]==(0,)*5 and literal_code in(7,8)
                assert offset>=32+64*len(cmds) and offset+64<=len(body)
                rank,grad,*tail=struct.unpack_from("<8Q",body,offset)
                dims=tail[:4];data_offset,size=tail[4:]
                assert rank<=4 and grad==0 and all(x==0 for x in dims[rank:])
                shape=tuple(dims[:rank]);width=DTYPES[literal_code][1]
                assert size==math.prod(shape)*width and data_offset==offset+64 and data_offset+size<=len(body)
                raw=body[data_offset:data_offset+size];segments.append((offset,data_offset+size))
                assert value and value not in alive and payload==b""
                alive[value]=(literal_code,shape);captures[value]=[]
                literals.append(dict(handle=value,code=literal_code,shape=shape,words=raw.hex(),frame=frame))
                if root_handle is None:
                    root_handle=value
                    assert literal_code==code and shape==tuple(spec["shape"]) and raw.hex()==spec["words"]
            elif opcode==2:
                kind,left,right=command[1:4];assert command[4:]==(0,)*4
                left,right=resolve(left),resolve(right);assert left in alive and right in alive
                assert kind in(257,258,259,260) and payload==b"" and value and value not in alive
                alive[value]=(code,tuple(spec["shape"]));captures[value]=[]
                binary.append(dict(kind=kind,left=left,right=right,output=value,frame=frame))
            elif opcode==13:
                handle=resolve(command[1]);assert command[2:]==(0,)*6 and handle in alive
                assert value==handle and len(payload)==128
                pending[handle]=struct.unpack("<16Q",payload)
            elif opcode==96:
                handle=resolve(command[1]);assert command[2:]==(0,)*6 and handle in pending and len(payload)==32
                words=pending.pop(handle);dtype,width,incarnation,leaf=struct.unpack("<4Q",payload)
                rank,count,grad=words[:3];assert rank<=4 and dtype in(7,8) and width==DTYPES[dtype][1]
                shape=tuple(words[3:3+rank]);strides=tuple(words[7:7+rank])
                assert alive[handle]==(dtype,shape) and count==math.prod(shape) and grad==0 and leaf==1 and incarnation>0
                assert words[14]%width==0
                latest[handle]=dict(shape=list(shape),strides=list(strides),numel=count,dtype=DTYPES[dtype][0],
                    requires_grad=bool(grad),is_leaf=bool(leaf),storage_offset=words[14]//width,
                    storage_bytes=words[15],version=words[13])
            elif opcode==98:
                handle=resolve(command[1]);offset,count=command[2:4];assert command[4:]==(0,)*4
                assert handle in alive and handle in latest and offset==0 and count==latest[handle]["numel"] and value==count
                assert len(payload)==count*DTYPES[alive[handle][0]][1]
                captures[handle].append(dict(**latest[handle],words=payload.hex(),raw=pin(payload)))
            elif opcode==41:
                handle=resolve(command[1]);assert command[2:]==(0,)*6 and handle in alive
                assert value==1 and payload==b"";del alive[handle];releases.append((handle,frame))
            elif opcode==53:
                assert command[1:]==(0,)*7 and value==1 and payload==b"" and not alive
                audits+=1
            else:raise AssertionError(("unhandled command",command))
            values.append(value)
        assert not pending
        end=32+64*len(cmds)
        for lo,hi in sorted(segments):
            assert lo>=end and body[end:lo]==b"\0"*(lo-end);end=hi
        assert end==len(body)
    assert not alive and audits==1 and len(releases)==len(literals)+len(binary)
    assert captures[root_handle]==[row["input_before"],row["input_after"]]
    assert row["input_before"]==row["input_after"] and row["input_before"]["words"]==spec["words"]
    if row["status"]=="ERROR":
        assert len(literals)==1 and not binary and set(captures)=={root_handle}
    else:
        assert row["status"]=="OK"
        reverse_div=spec["reverse"] and spec["operation"]=="div"
        scalar=scalar_words(spec,Model)
        if reverse_div:
            assert len(literals)==3 and len(binary)==2
            fmt=Model.Format(4 if code==7 else 8)
            assert (literals[1]["code"],literals[1]["shape"],literals[1]["words"])==(code,(),fmt.raw(fmt.one)+fmt.raw(0))
            assert (literals[2]["code"],literals[2]["shape"],literals[2]["words"])==(code,(),scalar)
            reciprocal,final=binary
            assert (reciprocal["kind"],reciprocal["left"],reciprocal["right"])==(260,literals[1]["handle"],root_handle)
            assert (final["kind"],final["left"],final["right"])==(259,reciprocal["output"],literals[2]["handle"])
            assert not captures[reciprocal["output"]]
        else:
            assert len(literals)==2 and len(binary)==1
            assert (literals[1]["code"],literals[1]["shape"],literals[1]["words"])==(code,(),scalar)
            final=binary[0];temporary=literals[1]["handle"]
            reverse=spec["reverse"] and not (python_reverse_add_uses_tensor_left and spec["operation"]=="add")
            left,right=(temporary,root_handle)if reverse else(root_handle,temporary)
            assert (final["kind"],final["left"],final["right"])==({"add":257,"sub":258,"mul":259,"div":260}[spec["operation"]],left,right)
        assert captures[final["output"]]==[row["metadata"],row["result_after_input_release"]]
        assert row["metadata"]==row["result_after_input_release"]
        assert all(not captures[literal["handle"]]for literal in literals[1:])
    return dict(frames=len(req),paired_bytes=sum(len(x[0])for x in req+res),literals=len(literals),
                binary_operations=len(binary),releases=len(releases),audits=audits,whole_wire_verified=True)
FIELDS=("shape","strides","numel","dtype","requires_grad","is_leaf","storage_offset","storage_bytes","version")
def load_capture(folder,backend,kind,config,fixture_bytes,fixture):
    report=data(folder/"report.json")
    assert report["status"]=="PASS_COMPLETE_CAPTURE" and not report["comparison_performed"]
    assert (report["backend"],report["binding_kind"],report["cases"])==(backend,kind,576)
    assert report["worker"]==config["worker"] and report["fixture"]==pin(fixture_bytes)
    assert report["config"]==pin(enc(config)) and report["inputs_unchanged"]
    assert data(folder/"inputs-before.json")==data(folder/"inputs-after.json")
    assert read(folder/"executed-source/fixture.json")==fixture_bytes
    assert read(folder/"executed-source/config.json")==enc(config)
    assert pin(read(folder/"executed-source/run.py"))==config["worker"]
    if backend=="native":
        for name,wanted in config["bindings"][kind]["files"].items():
            assert pin(read(folder/"executed-source/bindings"/name))==wanted
    rows=data(folder/"cases-result.json")
    assert len(rows)==576 and [r["id"]for r in rows]==[s["id"]for s in fixture["cases"]]
    for row in rows:
        assert data(folder/"cases"/row["id"]/"observation.json")==row
        assert row["input_before"]==row["input_after"]
        for field in ("input_before","input_after","metadata","result_after_input_release"):
            if field in row:
                m=row[field];raw=bytes.fromhex(m["words"])
                assert pin(raw)==m["raw"] and len(raw)==math.prod(m["shape"])*DTYPES[7 if m["dtype"]=="complex64"else 8][1]
    assert report["observed_ok"]==sum(r["status"]=="OK"for r in rows)
    assert report["observed_error"]==sum(r["status"]=="ERROR"for r in rows)
    return rows,report

def main():
    import ast,traceback,types
    ap=argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--root",type=pathlib.Path,required=True)
    ap.add_argument("--output",type=pathlib.Path,required=True)
    ap.add_argument("--candidate-directory",default="native-candidate-v1")
    ap.add_argument("--candidate-config",default="config-candidate-v1.json")
    a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    script=read(pathlib.Path(__file__).resolve())
    fixture_bytes=read(a.root/"source/fixture.json")
    assert pin(fixture_bytes)==dict(bytes=203272,sha256="1ab9a79364dee5fe631afce689e6371c31ec512ca5cd17c42c849917892f8b46")
    fixture=json.loads(fixture_bytes)
    common=read(a.root/"source/common.recorded.py")
    assert pin(common)==dict(bytes=5759,sha256="118953bba5f77bb911e6c3c26db44fc5f10c80a6b9b6804ebf2e85e3d7f2e8d6")
    helpers={};tree=ast.parse(common);wanted=("classify","compare_component")
    nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in wanted]
    assert len(nodes)==2
    exec(compile(ast.Module(body=nodes,type_ignores=[]),"<pinned-component-policy>","exec"),dict(struct=struct),helpers)
    classify,compare=helpers["classify"],helpers["compare_component"]
    model_raw=read(a.root/"source/exact_rne.recorded.py")
    assert pin(model_raw)==dict(bytes=12256,sha256="9d443004d7b4956fe2eee50df84373526adef8d9f0e2a86f2d43213a9d4d9db5")
    Model=types.ModuleType("recorded_exact_integer_rne")
    exec(compile(model_raw,"<pinned-exact-rne>","exec"),Model.__dict__)
    configs=[data(a.root/"source"/name)for name in("config-reference.json","config-baseline.json",a.candidate_config)]
    for config in configs:
        assert config["fixture"]==pin(fixture_bytes)
        assert config["worker"]==dict(bytes=12071,sha256="60e790f33623a920268d04c934df7cd77372193562e2c5b255482d6c2a43d3e5")
    folders=[a.root/"torch-v1",a.root/"native-baseline-v1",a.root/a.candidate_directory]
    captures=[load_capture(folder,backend,kind,config,fixture_bytes,fixture)for folder,backend,kind,config in zip(folders,("torch","native","native"),(None,"baseline","candidate"),configs,strict=True)]
    reference,old,new=[item[0]for item in captures]
    wire_rows=[];wire_failures=[];differences=[[],[]];results=[];components=exact_components=0
    for spec,ref,baseline,candidate in zip(fixture["cases"],reference,old,new,strict=True):
        case=dict(id=spec["id"],checks={})
        for index,(kind,row)in enumerate((("baseline",baseline),("candidate",candidate)),1):
            image={k:configs[index]["image"][k]for k in("bytes","sha256")}
            try:
                profile=configs[index]["bindings"][kind]
                tensor_first=profile.get("python_reverse_add_uses_tensor_left",False)
                assert type(tensor_first)is bool
                if tensor_first:
                    assert profile["files"]["_tensor.py"]==dict(bytes=38809,sha256="e0c0f968009f1a78e344d8a0a1f43ce4ed01a2f542a34eab9b5769d5cf2b8286")
                w=wire(folders[index]/"cases"/spec["id"],row,spec,image,Model,tensor_first)
                wire_rows.append(dict(id=spec["id"],kind=kind,**w))
            except Exception as error:
                wire_failures.append(dict(id=spec["id"],kind=kind,error=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
            errors=[];detail=[]
            for field in FIELDS+("words","raw"):
                if row["input_before"][field]!=ref["input_before"][field]:
                    errors.append(dict(field="input."+field,actual=row["input_before"][field],reference=ref["input_before"][field]))
            if row["status"]!=ref["status"]:
                errors.append(dict(field="status",actual=row["status"],reference=ref["status"]))
            elif ref["status"]=="ERROR":
                for field in("exception","message"):
                    if row[field]!=ref[field]:errors.append(dict(field=field,actual=row[field],reference=ref[field]))
            else:
                for field in FIELDS:
                    if row["metadata"][field]!=ref["metadata"][field]:
                        errors.append(dict(field=field,actual=row["metadata"][field],reference=ref["metadata"][field]))
                actual=bytes.fromhex(row["metadata"]["words"]);expected=bytes.fromhex(ref["metadata"]["words"])
                width=4 if ref["metadata"]["dtype"]=="complex64"else 8
                if len(actual)!=len(expected):errors.append(dict(field="value_extent",actual=len(actual),reference=len(expected)))
                else:
                    for offset in range(0,len(actual),width):
                        item=compare(classify(actual[offset:offset+width]),classify(expected[offset:offset+width]))
                        detail.append(dict(component=offset//width,**item))
                        if not item["passed"]:errors.append(dict(field="component",component=offset//width,**item))
                    if kind=="candidate":
                        components+=len(detail);exact_components+=sum(x["exact_word_equal"]for x in detail)
            if errors:differences[index-1].append(dict(id=spec["id"],errors=errors))
            case["checks"][kind]=dict(passed=not errors,errors=errors,components=detail)
        results.append(case)
    for path,row in list(INPUTS.items()):
        p=pathlib.Path(path);before=physical(p);raw=p.read_bytes()
        assert before==row["physical"] and physical(p)==before and pin(raw)=={k:row[k]for k in("bytes","sha256")}
    failed=bool(differences[1]or wire_failures)
    report=dict(schema="heptatorch.complex-python-scalar.comparison.v1",status="FAIL_COMPLEX_SCALAR_PARITY"if failed else"PASS_COMPLEX_SCALAR_PARITY",
        cases=576,reference_ok=captures[0][1]["observed_ok"],reference_error=captures[0][1]["observed_error"],
        baseline_matches=576-len(differences[0]),candidate_matches=576-len(differences[1]),
        candidate_components=components,candidate_exact_components=exact_components,
        wire_cases=len(wire_rows),wire_failures=len(wire_failures),
        native_frames=sum(r["frames"]for r in wire_rows),paired_wire_bytes=sum(r["paired_bytes"]for r in wire_rows),
        complete_wire_readback=not wire_failures,all_inputs_physically_and_bytewise_unchanged=True,
        baseline_image=configs[1]["image"],candidate_image=configs[2]["image"],fixture=pin(fixture_bytes),worker=configs[0]["worker"],
        finite_ulp_limit=4,signed_zero_and_infinity_sign_exact=True,nan_payload_and_sign_not_required=True,
        error_type_and_message_exact=True,inputs=INPUTS,
        native_executed=False,torch_executed=False,reference_recaptured=False,default_promoted=False,full_rewrite_complete=False)
    save(a.output/"report.json",enc(report));save(a.output/"case-comparisons.json",enc(results))
    save(a.output/"baseline-differences.json",enc(differences[0]));save(a.output/"candidate-differences.json",enc(differences[1]))
    save(a.output/"wire-verification.json",enc(wire_rows));save(a.output/"wire-failures.json",enc(wire_failures))
    save(a.output/"executed-comparer.py",script)
    print(json.dumps({k:v for k,v in report.items()if k!="inputs"},sort_keys=True),flush=True)
    return int(failed)
if __name__=="__main__":raise SystemExit(main())

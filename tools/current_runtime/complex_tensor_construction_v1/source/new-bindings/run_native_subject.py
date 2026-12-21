"""Capture frozen complex IEEE edge inputs; semantic comparison is separate."""
import argparse,fcntl,hashlib,json,math,operator,os,stat,struct,sys,time,traceback
from pathlib import Path

def enc(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    s=path.lstat()
    assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not path.is_symlink(),str(path)
    raw=path.read_bytes()
    fields=lambda q:[q.st_dev,q.st_ino,q.st_mode,q.st_nlink,q.st_size,q.st_mtime_ns,q.st_ctime_ns]
    assert fields(s)==fields(path.lstat())
    return raw,dict(**identity(raw),physical=fields(s))
def save(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb")as stream:stream.write(raw);stream.flush();os.fsync(stream.fileno())
def snapshot(paths):return {str(path):read(path)[1]for path in paths}
def components(raw,dtype):
    width=4 if dtype in("float32","complex64")else 8;fmt="f"if width==4 else"d"
    result=[]
    for offset in range(0,len(raw),width):
        word=raw[offset:offset+width];value=struct.unpack("<"+fmt,word)[0]
        kind="nan"if math.isnan(value)else"infinity"if math.isinf(value)else"zero"if value==0 else"finite"
        row=dict(word=word.hex(),kind=kind,negative=bool(int.from_bytes(word,"little")>>(width*8-1)))
        if kind=="finite":row["hex_float"]=value.hex()
        result.append(row)
    return result
def reject_torch(event,args):
    if event=="import"and(args[0]=="torch"or args[0].startswith("torch.")):raise RuntimeError("native capture forbids Torch")
def observe_native(tensor):
    m=tensor.metadata();raw=tensor.to_bytes();fmt="f"if m.dtype.name in("float32","complex64")else"d"
    is_complex=m.dtype.name.startswith("complex")
    for value in(tensor.item(),tensor.tolist()):
        words=[value.real,value.imag]if is_complex else[value]
        assert struct.pack("<"+str(len(words))+fmt,*words)==raw
    return dict(shape=list(m.shape),strides=list(m.strides),numel=m.numel,dtype=m.dtype.name,
        requires_grad=m.requires_grad,is_leaf=m.is_leaf,incarnation=m.incarnation,storage_key=m.storage_id,
        version_id=m.version_id,version=m.version,storage_offset=m.storage_offset_bytes//m.dtype.itemsize,
        storage_bytes=m.storage_bytes,words=raw.hex(),components=components(raw,m.dtype.name))
def observe_torch(tensor,torch):
    raw=bytes(tensor.detach().reshape(-1).contiguous().view(torch.uint8).tolist())
    dtype=str(tensor.dtype).removeprefix("torch.")
    return dict(shape=list(tensor.shape),strides=list(tensor.stride()),numel=tensor.numel(),dtype=dtype,
        requires_grad=tensor.requires_grad,is_leaf=tensor.is_leaf,storage_key=tensor.untyped_storage()._cdata,
        version=tensor._version,storage_offset=tensor.storage_offset(),words=raw.hex(),components=components(raw,dtype))

def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--backend",choices=("torch","native"),required=True)
    parser.add_argument("--fixture-sha256",required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--bindings",type=Path)
    parser.add_argument("--image",type=Path)
    parser.add_argument("--subject-binding",type=Path)
    args=parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.dont_write_bytecode
    source=Path(__file__).resolve();fixture_path=source.parent/"cases-v1.json"
    raw,_=read(fixture_path);assert identity(raw)["sha256"]==args.fixture_sha256
    fixture=json.loads(raw);assert fixture["schema"]=="heptatorch.complex-ieee640.frozen.v1"and len(fixture["cases"])==640
    assert args.backend=="native" and args.subject_binding is not None
    subject_raw,_=read(args.subject_binding.resolve(strict=True));subject=json.loads(subject_raw)
    assert subject["schema"]=="heptatorch.complex-ieee640.new-subject.v1"
    assert subject["fixture"]==identity(raw) and subject["parent_source_sha256"]==fixture["source_sha256"]
    assert subject["parent_native_image"]==fixture["native_image"] and subject["parent_bindings"]==fixture["bindings"]
    assert subject["worker"]==identity(read(source)[0])
    out=args.output.absolute();out.mkdir(parents=True,exist_ok=False)
    paths=[source,fixture_path,Path(sys.executable).resolve(),args.subject_binding.resolve(strict=True)]
    lock_fd=None;torch=None;ht=None
    try:
        if args.backend=="torch":
            ref=fixture["reference"]
            assert identity(read(paths[-1])[0])==dict(bytes=ref["interpreter_bytes"],sha256=ref["interpreter_sha256"])
            lock=Path("/var/tmp/HeptaTorch-torch215-finite-oracle-v1.lock")
            lock_fd=os.open(lock,os.O_RDONLY|os.O_CLOEXEC|os.O_NOFOLLOW);ls=os.fstat(lock_fd)
            assert stat.S_ISREG(ls.st_mode)and ls.st_nlink==1 and stat.S_IMODE(ls.st_mode)==0o600
            fcntl.flock(lock_fd,fcntl.LOCK_EX)
            save(out/"oracle-lock.json",enc(dict(path=str(lock),device=ls.st_dev,inode=ls.st_ino,original35_strict_lock=False)))
            import torch
            assert torch.__version__==ref["torch_version"]and torch.version.git_version==ref["torch_git_version"]
            ti=Path(torch.__file__).resolve();tc=Path(torch._C.__file__).resolve()
            assert identity(read(ti)[0])["sha256"]==ref["torch_init_sha256"]
            assert identity(read(tc)[0])["sha256"]==ref["torch_C_sha256"]
            paths += [ti,tc]
            torch.set_num_threads(1)
        else:
            assert sys.flags.no_site and args.bindings is not None and args.image is not None
            sys.addaudithook(reject_torch)
            bindings=args.bindings.resolve(strict=True);image=args.image.resolve(strict=True)
            assert identity(read(image)[0])==subject["native_image"]
            for name,pin in subject["bindings"].items():
                file=bindings/"heptatorch"/name;assert identity(read(file)[0])==pin;paths.append(file)
            paths.append(image);sys.path.insert(0,str(bindings))
            import heptatorch as ht
            assert Path(ht.__file__).resolve()==bindings/"heptatorch/__init__.py"
        before=snapshot(paths);save(out/"inputs-before.json",enc(before))
        save(out/"executed-source/run_ieee.py",read(source)[0]);save(out/"executed-source/cases-v1.json",raw)
        save(out/"executed-source/subject-binding.json",subject_raw)
        if ht is not None:
            for name in subject["bindings"]:save(out/"executed-source/bindings"/name,read(bindings/"heptatorch"/name)[0])
        rows=[];terminals=[];started=time.monotonic()
        for spec in fixture["cases"]:
            directory=out/"cases"/spec["id"]
            row=dict(id=spec["id"],status="CAPTURED",direction=spec["direction"],op=spec["op"],dtype=spec["dtype"])
            fmt="f"if spec["dtype"]=="float32"else"d"
            scalar=complex(*struct.unpack("<2"+fmt,bytes.fromhex(spec["complex_words"])))
            assert struct.pack("<2"+fmt,scalar.real,scalar.imag).hex()==spec["complex_words"]
            row["scalar_words"]=struct.pack("<2"+fmt,scalar.real,scalar.imag).hex()
            if torch is not None:
                try:
                    x=torch.frombuffer(bytearray.fromhex(spec["real_words"]),dtype=getattr(torch,spec["dtype"])).clone().reshape(()).detach()
                    row["input_before"]=observe_torch(x,torch)
                    y=getattr(torch,spec["op"])(x,scalar)if spec["direction"]=="forward"else getattr(operator,{"div":"truediv"}.get(spec["op"],spec["op"]))(scalar,x)
                    row["output"]=observe_torch(y,torch);row["input_after"]=observe_torch(x,torch)
                    assert row["input_before"]==row["input_after"] and row["input_before"]["words"]==spec["real_words"]
                    assert row["output"]["storage_key"]!=row["input_before"]["storage_key"]
                    assert row["output"]["dtype"]==spec["expected_dtype"]and row["output"]["shape"]==[]
                    row["input_unchanged"]=True;row["output_aliases_input"]=False
                except Exception as error:
                    row.update(status="ERROR",exception=type(error).__name__,message=str(error),traceback=traceback.format_exc())
            else:
                with ht.TensorSession(image,expected_sha256=subject["native_image"]["sha256"],trace_directory=directory)as session:
                    try:
                        x=session.from_bytes(bytes.fromhex(spec["real_words"]),(),dtype=getattr(ht,spec["dtype"]),requires_grad=False)
                        row["input_before"]=observe_native(x)
                        y=getattr(ht,spec["op"])(x,scalar)if spec["direction"]=="forward"else getattr(operator,{"div":"truediv"}.get(spec["op"],spec["op"]))(scalar,x)
                        row["output"]=observe_native(y);row["input_after"]=observe_native(x)
                        assert row["input_before"]==row["input_after"]and row["input_before"]["words"]==spec["real_words"]
                        assert row["output"]["storage_key"]!=row["input_before"]["storage_key"]
                        assert row["output"]["dtype"]==spec["expected_dtype"]and row["output"]["shape"]==[]
                        row["input_unchanged"]=True;row["output_aliases_input"]=False
                        assert session.audit();y.release();x.release();assert session.audit();row["released_and_audited"]=True
                    except Exception as error:
                        row.update(status="ERROR",exception=type(error).__name__,message=str(error),traceback=traceback.format_exc())
                    assert session.audit()
                transport=json.loads(read(directory/"transport.json")[0])
                assert transport["exit_code"]==0 and transport["clean_eof"]and transport["process_stopped"]and not transport["cleanup_errors"]
                assert transport["binary_before"]==transport["binary_after"]==subject["native_image"]
                assert not read(directory/"stderr.bin")[0]and not read(directory/"stdout-after-responses.bin")[0]
                terminals.append(dict(id=spec["id"],frames=transport["completed_frames"],exit_code=0,clean_eof=True))
            rows.append(row);save(directory/"observation.json",enc(row))
        save(out/"cases-result.json",enc(rows));save(out/"terminals.json",enc(terminals))
        after=snapshot(paths);save(out/"inputs-after.json",enc(after));assert after==before
        failures=[dict(id=row["id"],exception=row.get("exception"),message=row.get("message"))for row in rows if row["status"]!="CAPTURED"]
        report=dict(schema=fixture["schema"],status="ERROR_CAPTURE"if failures else"PASS_COMPLETE_CAPTURE",
            backend=args.backend,cases=len(rows),captured=sum(row["status"]=="CAPTURED"for row in rows),failures=failures,
            sessions=len(terminals),frames=sum(row["frames"]for row in terminals),fixture=identity(raw),
            native_image=subject["native_image"]if ht is not None else None,source_sha256=subject["source_sha256"],
            all_inputs_physically_unchanged=True,semantic_qualification=False,complete_installed_distribution_qualified=False,
            native_executed=ht is not None,torch_executed=torch is not None,source33_qualified=False,
            original35_qualified=False,default_promoted=False,full_rewrite_complete=False,elapsed_seconds=time.monotonic()-started)
        save(out/"report.json",enc(report));print(json.dumps(report,sort_keys=True),flush=True)
        return int(bool(failures))
    finally:
        if lock_fd is not None:
            fcntl.flock(lock_fd,fcntl.LOCK_UN);os.close(lock_fd)

if __name__=="__main__":raise SystemExit(main())

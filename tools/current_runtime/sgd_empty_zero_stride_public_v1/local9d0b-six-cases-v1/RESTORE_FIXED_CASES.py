#!/usr/bin/env python3
"""Recover six complete previously executed fixtures from their immutable Git carriers."""
import base64,gzip,hashlib,io,json,os,pathlib,resource,signal,stat,time,zipfile
resource.setrlimit(resource.RLIMIT_CPU,(45,45))
resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
signal.alarm(60)
ROOT=pathlib.Path(__file__).resolve().parent
START=time.monotonic()
def need(value,message):
    if not value:raise AssertionError(message)
def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())
def checked(raw,expected,label):
    q=pin(raw)
    for k in ("bytes","sha256","git_blob_sha"):
        if k in expected:need(q[k]==expected[k],label+" "+k)
    return q
def write(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
    need(path.read_bytes()==raw,"whole output readback")
inputs=json.loads((ROOT/"FIXED_TRANSPORT_INPUTS.json").read_bytes())
raws={}
for row in inputs["files"]:
    raw=(ROOT/"git-originals"/row["commit_path"]).read_bytes()
    checked(raw,row,"complete Git input")
    raws[row["commit_path"]]=raw
out=ROOT/"restored"
out.mkdir(exist_ok=False)
reports=[]
for case in range(6):
    prefix="tools/current_runtime/sgd_empty_zero_stride_public_v1/linked-source-v2/actual-case-%02d/"%case
    census_raw=raws[prefix+"CENSUS.json"];census=json.loads(census_raw)
    part_paths=sorted(p for p in raws if p.startswith(prefix+"transport/part-"))
    need(part_paths,"complete fixed part list")
    pieces=[];offset=0
    for number,path in enumerate(part_paths):
        part=json.loads(raws[path]);raw=base64.b64decode(part["base64"],validate=True)
        need(part["part"]==number and part["offset"]==offset and part["zip"]==census["ZIP"],"whole sequential original carrier")
        checked(raw,part,"complete original ZIP part");pieces.append(raw);offset+=len(raw)
    archive=b"".join(pieces);checked(archive,census["ZIP"],"whole original ZIP")
    folder=out/("case-%02d"%case);folder.mkdir()
    write(folder/"CENSUS.json",census_raw);write(folder/"ORIGINAL.zip",archive)
    expected={r["path"]:r for r in census["members"]}
    need(len(expected)==len(census["members"]),"unique original member census")
    observed=[];decoded_bytes=0
    with zipfile.ZipFile(io.BytesIO(archive))as z:
        need(len(z.infolist())==len(expected) and set(z.namelist())==set(expected),"complete original member population")
        for member in z.infolist():
            name=member.filename;p=pathlib.PurePosixPath(name)
            need(not member.is_dir() and not p.is_absolute() and all(x not in ("..",".","")for x in p.parts) and "\\"not in name,"ordinary fixed original path")
            need(stat.S_IFMT(member.external_attr>>16)in(0,stat.S_IFREG),"regular archive input")
            raw=z.read(member);row=expected[name];q=checked(raw,row,"entire original member")
            need(member.CRC==row["CRC"],"original complete CRC")
            decoded=None
            if name.endswith(".gz"):
                expanded=gzip.decompress(raw);decoded=pin(expanded);decoded_bytes+=len(expanded)
                if "decoded"in row:checked(expanded,row["decoded"],"whole decoded gzip")
            write(folder/"restored"/name,raw)
            observed.append(dict(path=name,**q,decoded=decoded))
    reports.append(dict(case=case,ZIP=pin(archive),members=len(observed),member_bytes=sum(x["bytes"]for x in observed),nested_gzip_decoded_bytes=decoded_bytes,files=observed))
reference_path="tools/current_runtime/empty_leaf_gradient_layout_v1/ORIGINAL_TORCH_REFERENCE.json"
write(ROOT/"ORIGINAL_TORCH_REFERENCE.json",raws[reference_path])
result=dict(schema="heptatorch.new-local.complete-original-six-fixture-recovery.v1",status="PASS_ALL_SIX_COMPLETE_ORIGINAL_FIXTURES_AND_FIXED_TORCH_BYTES",cases=reports,original_Torch_reference=pin(raws[reference_path]),original_models_reexecuted=False,old_physical_identity_inherited=False,elapsed_seconds=time.monotonic()-START)
raw=(json.dumps(result,sort_keys=True,indent=2)+"\n").encode()
write(ROOT/"RECOVERY_REPORT.json",raw)
print(json.dumps(dict(status=result["status"],cases=len(reports),members=sum(x["members"]for x in reports),decoded_bytes=sum(x["nested_gzip_decoded_bytes"]for x in reports),report=pin(raw),elapsed_seconds=result["elapsed_seconds"]),sort_keys=True))

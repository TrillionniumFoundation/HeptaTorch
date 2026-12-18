#!/usr/bin/env python3
import hashlib,json,os,stat,sys,urllib.request
from pathlib import Path
MANIFEST=json.loads("{\"schema\":\"heptatorch.reference31216.fixed-source-deployment.v1\",\"ref\":\"e25fbebeced6aebc99266d4c221ec23903e2e2cd\",\"files\":[{\"bytes\":699053,\"git_sha\":\"00525bdc1a47f24871f9d3cb578ae2223268d437\",\"path\":\"tools/current_runtime/f64_factory3485_reference31216_v1/basis/deployment/basis.tar.xz.part-000.b64\",\"sha256\":\"608638b813ac8320377c80fde6928d53dceeb708aa2bd7807de4103519eb955a\"},{\"bytes\":664317,\"git_sha\":\"8c4192f8606a1879cb9d51c6ebc78b10e534d925\",\"path\":\"tools/current_runtime/f64_factory3485_reference31216_v1/basis/deployment/basis.tar.xz.part-001.b64\",\"sha256\":\"29198570eecaa6d028c9d5cd6ddf1bf37465f5b842fb1cb3c60fbb7ed90ac0cf\"},{\"bytes\":24693,\"git_sha\":\"d20e56aa09cf19fe4b72b583051fe1d6b6842370\",\"path\":\"tools/current_runtime/f64_factory3485_reference31216_v1/basis/deployment/deployment.py\",\"sha256\":\"e1900ef4ca00a618807e396b60037ddc6e7e8c44ed76189f2dca0ea7f75926c5\"},{\"bytes\":13179,\"git_sha\":\"cd5b038e23cf5ae796437c8f17b26c7f7bc39f7a\",\"path\":\"tools/current_runtime/f64_factory3485_reference31216_v1/basis/deployment/inputs.json\",\"sha256\":\"8d7b8267f0dae53011696a28586faf85695ad3147685d7146496dbb246912c7c\"},{\"bytes\":8480,\"git_sha\":\"bb8705bb5b5fbe9c23c1da3e4653eae582a41eb7\",\"path\":\"tools/current_runtime/f64_factory3485_reference31216_v1/basis-dependencies.py\",\"sha256\":\"e30f36a815b25bf96c54fee4b5cde19fc9151aa129c2b2c47388433471ba1e6c\"},{\"bytes\":8779,\"git_sha\":\"5fa58f2df60065577e10a04ea97a75f249e78d0d\",\"path\":\"tools/current_runtime/f64_factory3485_reference31216_v1/basis-environment.py\",\"sha256\":\"257c8c0517b1c1565c365358e28da1de1ffe8f2c3d9dab02bf926eb6dd2b196f\"},{\"bytes\":8270,\"git_sha\":\"7211fd2089361fd06c0f7219d7946a6b0c6a5b80\",\"path\":\"tools/current_runtime/f64_factory3485_reference31216_v1/basis-private-prepare.py\",\"sha256\":\"e70dc60dd3d210965db2f912f9a9fe653a844bc41ac28ab629acf94b354a292d\"},{\"bytes\":7644,\"git_sha\":\"3097ffe23e71e1dfc30e296f75d1fb546d8c9186\",\"path\":\"tools/current_runtime/f64_factory3485_reference31216_v1/basis-reference-environment.py\",\"sha256\":\"04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1\"},{\"bytes\":10350,\"git_sha\":\"4e22f8ef51b1b520eaccee84b82bafa4308c995e\",\"path\":\"tools/current_runtime/f64_factory3485_reference31216_v1/basis-runtime-deploy.py\",\"sha256\":\"92fed2c0bea2904eec3ab2d65ba09711d3d44497e2b9e140fbd6ef7c153cdc2d\"},{\"bytes\":265037,\"git_sha\":\"285b88d13b8d6892b109a83ab433d2004d4db20a\",\"path\":\"tools/current_runtime/f64_factory3485_reference31216_v1/basis-runtime-manifest.json.gz.b64\",\"sha256\":\"6c7bc3fc8d68aaabaf5cdb850bcd2b631e4c88c37442ebf0528af45d5dfdfeb3\"},{\"bytes\":2946,\"git_sha\":\"ed8b6a1eab0795a196520f7f1b7936df174ef614\",\"path\":\"tools/current_runtime/f64_factory3485_reference31216_v1/inputs.json\",\"sha256\":\"3a49a730dd988b4839a7ef5b6a85dd16b273c776e1d01ec131c91cd4c895926d\"},{\"bytes\":20574,\"git_sha\":\"3e578a20488180984d5ed9b45bfa4e306b721d38\",\"path\":\"tools/current_runtime/f64_factory3485_reference31216_v1/prepare.py\",\"sha256\":\"2e3185f40a047a6ccc2434dcd6ad16efb6a6c7ec2711834d74dfd977d90b1811\"},{\"bytes\":31,\"git_sha\":\"b735d8c7b8e5fb3739b9fd40cc45b2efbe0f1e04\",\"path\":\"tools/current_runtime/f64_factory3485_reference31216_v1/private-site-packages.pth\",\"sha256\":\"586e739fb2f30a054df7954e630ead1d21d902186fcabb58dfd02eb309dc0f5d\"},{\"bytes\":5378,\"git_sha\":\"2184820c8d4429900ba8f35bce296bec46f93287\",\"path\":\"tools/current_runtime/f64_factory3485_reference31216_v1/source.py\",\"sha256\":\"18e1637e7569574580f2cb72ae1a9d716ff67a6ab61e0725193314f26177f725\"}]}")
ROOT=Path("/tmp/heptatorch-reference31216-desktop-c10d-v1")
PYTHON=Path("/tmp/heptatorch-python31216-runtime-desktop-c10d-v1/runtime/bin/python3.12")
def need(ok,message):
    if not ok:raise ValueError("complete reference source deployment: "+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def fields(st):return {k:getattr(st,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")}
def read(path):
    a=path.lstat();need(path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"canonical regular source")
    with path.open("rb")as h:
        need(fields(os.fstat(h.fileno()))==fields(a),"same opened source");raw=h.read()
        need(fields(os.fstat(h.fileno()))==fields(a)==fields(path.lstat()),"complete unchanged source")
    need(len(raw)==a.st_size,"entire source");return raw,fields(a)
def write(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb")as h:h.write(raw)
    path.chmod(0o644);now,identity=read(path);need(now==raw,"whole new file");return identity
need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__
     and tuple(sys.version_info[:3])==(3,12,16),"actual exact3.12.16 source deployment")
need(len(MANIFEST["files"])==14 and not ROOT.exists() and not ROOT.is_symlink(),"fresh complete deployment")
runtime_raw,runtime_identity=read(PYTHON)
need(len(runtime_raw)==13363368 and sha(runtime_raw)=="ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796","whole fixed interpreter")
ROOT.mkdir(mode=0o700);write(ROOT/"executed-transport.py",Path(__file__).read_bytes())
write(ROOT/"fixed-sources.json",(json.dumps(MANIFEST,sort_keys=True,indent=2)+"\n").encode())
rows=[]
for row in MANIFEST["files"]:
    rel=Path(row["path"]);need(not rel.is_absolute() and ".." not in rel.parts and rel.as_posix()==row["path"],"fixed source path")
    url="https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/"+MANIFEST["ref"]+"/"+row["path"]
    with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"HeptaTorch-complete-reference31216-sources"}),timeout=60)as response:
        need(response.status==200 and response.geturl()==url,"one complete fixed Git response")
        raw=response.read(row["bytes"]+1)
    need(len(raw)==row["bytes"] and sha(raw)==row["sha256"]
         and hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==row["git_sha"],"whole fixed Git source")
    path=ROOT/"repository"/rel;identity=write(path,raw);rows.append(dict(row,path=str(path),physical=identity))
for row in rows:
    raw,identity=read(Path(row["path"]))
    need(identity==row["physical"] and len(raw)==row["bytes"] and sha(raw)==row["sha256"],"all complete source inputs unchanged")
raw,identity=read(PYTHON);need(raw==runtime_raw and identity==runtime_identity,"fixed interpreter unchanged by source transport")
script=ROOT/"repository/tools/current_runtime/f64_factory3485_reference31216_v1/prepare.py"
argv=[str(PYTHON),"-I","-S","-B",str(script),"--runtime",str(PYTHON.parent.parent),"--output",str(ROOT/"prepared-v1")]
record=dict(status="PASS_COMPLETE14_SOURCE_DEPLOYMENT_ONLY",files=rows,actual_reference_preparation_not_yet_started=True,
            argv=argv,outer_wall_seconds=21600,cpu_quota_percent=100,memory_max_bytes=4294967296,
            source_commit=MANIFEST["ref"],frozen_runtime=str(PYTHON.parent.parent))
write(ROOT/"source-deployment-report.json",(json.dumps(record,sort_keys=True,indent=2)+"\n").encode())
print(json.dumps(dict(status=record["status"],files=len(rows),next_stage="actual-independent-reference-preparation")),flush=True)
os.execv(str(PYTHON),argv)

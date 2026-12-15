#!/usr/bin/env python3
"""Read complete fixed-parent evidence and independently reproduce five source-only outputs."""
import ast,base64,hashlib,io,json,lzma,re,stat,subprocess,sys,tarfile
from pathlib import Path,PurePosixPath
CONFIG=json.loads("{\"product_root\":\"/workspace/scratch/96be4b2d4f31/scope_main6d117_2352_v1\",\"audit_root\":\"/workspace/scratch/96be4b2d4f31/scope_main6d117_audit_v1\",\"output\":\"/tmp/heptatorch_root_common2352_v832\",\"product_files\":{\"README.md\":{\"bytes\":4427,\"characters\":4427,\"git\":\"b708b30cc67776aa5e20d4b58ed8f8c08240d276\",\"local_path\":\"product/README.md\",\"sha256\":\"fae4d6a1354b429896d4fc2db8531f1b8a40a036cc7f2728060f6819d18887e7\"},\"aggregate.hepta\":{\"bytes\":7321478,\"characters\":7321478,\"git\":\"5bbef5d23e11c5fa38bf5f4c9ad89d14b4be9376\",\"local_path\":\"aggregate.hepta\",\"sha256\":\"e95b6f387248a918c5b6bfd99ce1a834f28dd256b93c10f14aa6abfd819feeb4\"},\"compose.py\":{\"bytes\":18683,\"characters\":18683,\"git\":\"96950665c90f0e9d82859951fd8d5c40ead3169b\",\"local_path\":\"product/compose.py\",\"sha256\":\"8a40f166113fe3054e737e371cb9a5b185cad12c2dfa25a523e0ebc5d079d2d3\"},\"main-registry.json\":{\"bytes\":4999,\"characters\":4999,\"git\":\"10cd5cd50596f41f318f5b8ce51bff6a70a68555\",\"local_path\":\"inputs/main-registry.json\",\"sha256\":\"a648ed8ae7a0da131eb89b9a843938ceb8eae693bdb2803e6af4c245cf14e891\"},\"main-request-modes.json\":{\"bytes\":3569,\"characters\":3569,\"git\":\"f71706cfb59c4c36745f4c9cdee19b360a8f6ba8\",\"local_path\":\"inputs/main-request-modes.json\",\"sha256\":\"7c7871f079f2495d7ddaccb9607fae4187f91ef188827f63c4447b6951ed6dae\"},\"opcode-map.json\":{\"bytes\":35083,\"characters\":35083,\"git\":\"c3d8cd65cdd6de91994112f5c6d2dbcec847ebfc\",\"local_path\":\"opcode-map.json\",\"sha256\":\"7c94c82941a0fa4a6c53c65e75d80096fd06040f768990ce2bd39bfd8a65fa7e\"},\"parents/base2275.hepta\":{\"bytes\":7102982,\"characters\":7102982,\"git\":\"a4cfb18bab6c58d3250a0430c484d7ee43feca59\",\"local_path\":\"inputs/base2275.hepta\",\"sha256\":\"f31230b6b81658a790ec9a23d5edcf7d9794834565eba62ac04abd6766a0bbf0\"},\"parents/main2313.hepta\":{\"bytes\":7203447,\"characters\":7203447,\"git\":\"49030de85dd3831220a6e6bb1dd408f78176fc95\",\"local_path\":\"inputs/main2313.hepta\",\"sha256\":\"42a223174a489bc6e87850ac3c4601805cc9ba7e5bf9412012e7e89e6be2e450\"},\"parents/select60003-v2.hepta\":{\"bytes\":7221013,\"characters\":7221013,\"git\":\"38a7e59f7a75c5156671cbfaf83975263ad55078\",\"local_path\":\"inputs/select60003-v2.hepta\",\"sha256\":\"2c79be5f8addb18d347d1ae7a31d7692302db653f0904ce98d8869e76e471d9a\"},\"source-lock.json\":{\"bytes\":4434,\"characters\":4434,\"git\":\"8252d8e3b822bd4cadad8db521f7a53957320aec\",\"local_path\":\"source-lock.json\",\"sha256\":\"49dad54b81330c2ff6278ae34b9fe72610a8185b135e8f4891bfc99037afc39a\"},\"source-report.json\":{\"bytes\":2917219,\"characters\":2917219,\"git\":\"9c7666c88d250df1b25090cc68ffbf3401ee8314\",\"local_path\":\"source-report.json\",\"sha256\":\"8275ea783e64b5e1e6e1696e04024ab87274033a94a5537e407c45547ab49e4d\"},\"whole-inverse.json\":{\"bytes\":1100823,\"characters\":1100823,\"git\":\"9488d6616f3fdcd31e5952ad3b01b1fc279ecee1\",\"local_path\":\"whole-inverse.json\",\"sha256\":\"cfaf29b26f1789f3b2404c1ba20ee49a7d2da5f9d0c234642d6138a73db7e86a\"}},\"audit_files\":{\"README.md\":{\"bytes\":8560,\"git\":\"a454bcc117ecb3db995a2885faa57f3a1ff6a9a7\",\"sha256\":\"d0367136efa3689b227ad374c2c27c8df4578b5cac327a8873280b82732063f0\"},\"audit-before-shared-closure-classification.py\":{\"bytes\":25834,\"git\":\"21c6566231d3494913e3e4a5bbe44bd678acd047\",\"sha256\":\"41ef1d5950fa64ad341f584ace2689aeb237703b15fc203d71af29a052e3e6b1\"},\"audit.py\":{\"bytes\":26256,\"git\":\"191627c8edb4ef33345c0cae92f5ed06692f3e78\",\"sha256\":\"2e44271b7898b62efbac9f041930fc472011df1ee2f72f28895698fe00d2043a\"},\"checker-whole-inverse.json\":{\"bytes\":3084,\"git\":\"566405e69f56d1b405f75e4e11db4f947df579a0\",\"sha256\":\"72efc3d0876059d2625997b2ad9ce0696b8863227e2d943cd6a6ae15750623c1\"},\"main-reconstruction-report.json\":{\"bytes\":16480,\"git\":\"657cfa482e06270c17609d1394e00c5585b1c87a\",\"sha256\":\"4435b4c8b680984253fa864aa9a9ce99c3f0102bbf5bc6b1f2e733e7e2b62df9\"},\"original-sdk-complete.json\":{\"bytes\":427199,\"git\":\"ecfa8d7e6d051ff2f6d53b03b1f7caf009cebd1d\",\"sha256\":\"883ae7d8a1e0b3c347d73bc06f96fc9c2f9602b6190f6123bc4b130f329ca632\"},\"readonly-check-v2/audit-report.json\":{\"bytes\":6372,\"git\":\"e3aba48ed6739b52579ec34b74909f83f1b4787d\",\"sha256\":\"94083cd4eb9677d208d04cb3e520d73ab8b73611c8d096f97597dc57ef6f18b0\"},\"readonly-check-v2/conflicts-full-bodies.json\":{\"bytes\":340418,\"git\":\"0e8061761fb6689962e8ca5ebaabf0183b03639c\",\"sha256\":\"965555044723af8a9652aa5336e5928fa36dc5e40b3db638d08cbc49eeded8dd\"},\"readonly-check-v2/merge-plan.json\":{\"bytes\":17235,\"git\":\"4f37b5a47e6d02ad1a0e30db2f69159328550acc\",\"sha256\":\"d76ddba1a6a66d1ae57b285bfc4a1dd2682d052979bd9d1608aba69fd58b8735\"},\"readonly-check-v2/owner-proof-full-functions.json\":{\"bytes\":735381,\"git\":\"97af8f5e5e6c2f7fe4f52f6d5bed9c30a7e3c06c\",\"sha256\":\"6d87209a446ccc8c445f893ae77ca030cb5124ee311831e58a8151a2bb83d37f\"},\"readonly-check-v2/result.json\":{\"bytes\":3029,\"git\":\"6de8cb9759fdb0d5041080ecb72398b7cb0a2fdc\",\"sha256\":\"9ebe7635cae7f1feb3a1ddeb519b7a4789b8704ca496a4a162fd191528254e66\"},\"readonly-check-v2/router-census.json\":{\"bytes\":319392,\"git\":\"674df3fdf3fb8acffafe9050fe692b6498d4c6b9\",\"sha256\":\"345513e697bf8bbe94508e42e2083eb93944f0239340d2757a8fee974c9de1fe\"},\"sealed-v1/carrier-manifest.json\":{\"bytes\":1028,\"git\":\"2b5854cb4b0bedb2e53c2fd9615bd6ce98743b01\",\"sha256\":\"d3590da0fdcf0da45aa5b635d0b33818b65087445d0bc0ef88192332b5d341c4\"},\"sealed-v1/manifest.json\":{\"bytes\":12149,\"git\":\"428533dc5b0e82f99b098801333e6125b728f9f4\",\"sha256\":\"1db73c3208c739826ec961cc3ce4d9001189cc8d537a938bb48141965ae8d1e6\"},\"sealed-v1/parts/0000.b64\":{\"bytes\":524288,\"git\":\"d318e0c2478277eed4d2717d84de93e5c496fdd8\",\"sha256\":\"a817e3e3ad05f468899457ad2a3ffdf746892ee19acd6cd0af9f62d1ac6d5311\"},\"sealed-v1/parts/0001.b64\":{\"bytes\":210465,\"git\":\"42c63f61c4fc0eb5d9f6e07537dd1d5625ef5c69\",\"sha256\":\"2e9ca21000405db50d786cf723326b81bf1c88bccb358a1ce104d2bbea9244a9\"},\"sealed-v1/readback.json\":{\"bytes\":723,\"git\":\"d03b33b289d6c3a7739445629ff7739f61a96989\",\"sha256\":\"e26f434874978ae6a12a131cdf2009931c5cc926f35a7b1b54e13dc4009db14a\"}},\"archive\":{\"archive_content_identity\":{\"bytes\":551064,\"git\":\"59356f25775fe7e25ffb93b33be0527f6b9c74a9\",\"sha256\":\"31c1f0f2938f3cd1d21cfc89e4a5d5e6a09d65b867740ee72cbf4b4188a0a18c\"},\"decoded_member_bytes\":26984444,\"member_manifest_actual\":{\"bytes\":12149,\"git\":\"428533dc5b0e82f99b098801333e6125b728f9f4\",\"sha256\":\"1db73c3208c739826ec961cc3ce4d9001189cc8d537a938bb48141965ae8d1e6\"},\"members\":46,\"original_local_whole_readback\":{\"bytes\":723,\"git\":\"d03b33b289d6c3a7739445629ff7739f61a96989\",\"sha256\":\"e26f434874978ae6a12a131cdf2009931c5cc926f35a7b1b54e13dc4009db14a\"},\"parts_actual\":[{\"bytes\":524288,\"git\":\"d318e0c2478277eed4d2717d84de93e5c496fdd8\",\"sha256\":\"a817e3e3ad05f468899457ad2a3ffdf746892ee19acd6cd0af9f62d1ac6d5311\"},{\"bytes\":210465,\"git\":\"42c63f61c4fc0eb5d9f6e07537dd1d5625ef5c69\",\"sha256\":\"2e9ca21000405db50d786cf723326b81bf1c88bccb358a1ce104d2bbea9244a9\"}],\"transport_manifest_actual\":{\"bytes\":1028,\"git\":\"2b5854cb4b0bedb2e53c2fd9615bd6ce98743b01\",\"sha256\":\"d3590da0fdcf0da45aa5b635d0b33818b65087445d0bc0ef88192332b5d341c4\"}},\"helper_names\":[\"abi\",\"calls\",\"closure\",\"declaration\",\"external\",\"need\",\"pin\",\"read\",\"spine\",\"split\",\"structure\",\"wrapper\"]}")
def pin(b):
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def checked(b,p):
    q=pin(b);assert q=={k:p[k] for k in q},(q,p)
    return b
def read(p):
    a=p.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1
    b=p.read_bytes();z=p.lstat()
    fields=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
    assert all(getattr(a,k)==getattr(z,k) for k in fields) and len(b)==a.st_size
    return b
root=Path(CONFIG["product_root"]);audit=Path(CONFIG["audit_root"]);out=Path(CONFIG["output"])
assert out.is_absolute() and not out.exists()
out.parent.resolve(strict=True)
originals={}
for name,p in CONFIG["product_files"].items():
    originals[name]=checked(read(root/p["local_path"]),p)
audit_bodies={}
for name,p in CONFIG["audit_files"].items():
    audit_bodies[name]=checked(read(audit/name),p)
cm=json.loads(audit_bodies["sealed-v1/carrier-manifest.json"])
am=json.loads(audit_bodies["sealed-v1/manifest.json"])
enc=b""
for p in cm["parts"]:
    assert p["offset"]==len(enc)
    enc+=checked(audit_bodies["sealed-v1/"+p["path"]],p)
checked(enc,cm["carrier"]);assert enc.endswith(b"\n")
xz=base64.b64decode(enc[:-1],validate=True)
assert base64.b64encode(xz)+b"\n"==enc
checked(xz,cm["archive"])
d=lzma.LZMADecompressor();tb=d.decompress(xz,max_length=30000000)
assert d.eof and not d.unused_data
members={};full_member_bodies={};transport_modes={};last=0
with tarfile.open(fileobj=io.BytesIO(tb),mode="r:") as t:
    ms=t.getmembers()
    assert len(ms)==len(am["files"])==46 and len({m.name for m in ms})==46
    for v in ms:
        p=PurePosixPath(v.name)
        assert not p.is_absolute() and str(p)==v.name and ".." not in p.parts and v.isfile()
        b=checked(t.extractfile(v).read(),am["files"][v.name])
        assert len(b)==v.size
        transport_modes[v.name]=v.mode
        members[v.name]=pin(b);full_member_bodies[v.name]=b
        last=max(last,v.offset_data+((v.size+511)//512)*512)
assert len(tb)-last>=1024 and not any(tb[last:])
assert sum(p["bytes"] for p in members.values())==am["total_bytes"]==26984444
for name,b in audit_bodies.items():
    if name in full_member_bodies:assert b==full_member_bodies[name]
def functions(source):
    tx=source.decode();lines=tx.splitlines(keepends=True)
    return {n.name:"".join(lines[n.lineno-1:n.end_lineno]).encode() for n in ast.parse(tx).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
composer_functions=functions(originals["compose.py"]);audit_functions=functions(audit_bodies["audit.py"])
for n in CONFIG["helper_names"]:assert composer_functions[n]==audit_functions[n],n
fn=re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",re.M)
parents={key:{r[1].decode():r[0] for r in fn.finditer(originals[path])} for key,path in (("base2275","parents/base2275.hepta"),("main2313","parents/main2313.hepta"),("select60003v2","parents/select60003-v2.hepta"))}
owner=json.loads(audit_bodies["readonly-check-v2/owner-proof-full-functions.json"])
assert len(owner["functions"])==68
owner_bodies=0
for name,versions in owner["functions"].items():
    for parent,v in versions.items():
        b=v["text"].encode()
        assert b==parents[parent][name],(name,parent)
        checked(b,v["body"]);owner_bodies+=1
out.mkdir(mode=0o700)
cmd=[sys.executable,"-I","-B","-S",str(root/"product/compose.py"),"--base",str(root/"inputs/base2275.hepta"),"--main",str(root/"inputs/main2313.hepta"),"--extension",str(root/"inputs/select60003-v2.hepta"),"--registry",str(root/"inputs/main-registry.json"),"--request-modes",str(root/"inputs/main-request-modes.json"),"--output",str(out/"generated")]
r=subprocess.run(cmd,cwd=root,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=False)
(out/"composer.stdout").write_bytes(r.stdout);(out/"composer.stderr").write_bytes(r.stderr)
process=dict(argv=cmd,exit_code=r.returncode,stdout=r.stdout.decode(),stderr=r.stderr.decode(),stdout_pin=pin(r.stdout),stderr_pin=pin(r.stderr))
(out/"process.json").write_text(json.dumps(process,sort_keys=True,indent=2)+"\n")
assert r.returncode==0,process
generated={}
for name in ("aggregate.hepta","whole-inverse.json","opcode-map.json","source-lock.json","source-report.json"):
    b=read(out/"generated"/name);assert b==originals[name],name
    generated[name]=pin(b)
for name,p in CONFIG["product_files"].items():assert read(root/p["local_path"])==originals[name]
report=json.loads(originals["source-report.json"])
assert report["functions"]==2352 and report["blocks"]==25070 and report["instruction_lines"]==126976
assert report["complete_main_inverse"] and report["complete_extension_inverse"]
assert all(v is None for v in report["qualification"].values())
assert report["complete_opcode_wrapper_spine"]==[60003,60002,60001,60012,60010,229,227,226,225]
result=dict(schema="heptatorch.root-common2352-complete-source-review.v831",status="PASS_COMPLETE_SOURCE_COMPOSITION_AND_ORIGINAL_ARCHIVE_READ",source=pin(Path(__file__).read_bytes()),product_files={n:pin(b) for n,b in originals.items()},complete_audit_archive=dict(members=len(members),bytes=am["total_bytes"],files=members,all_full_XZ_and_TAR_bytes_checked=True,transport_modes=transport_modes),whole_helper_bodies_unchanged=CONFIG["helper_names"],owner_function_names=68,owner_whole_bodies_bound=owner_bodies,actual_composer_process=process,five_generated_bodies_byte_identical=generated,complete_main_inverse=True,complete_production_v2_inverse=True,functions=2352,blocks=25070,instruction_lines=126976,source_semantics=dict(main_ABIs=2313,shared_ABIs=2275,unchanged_main_bodies=2309,unchanged_additions=38,whole_replacements=4,additions=39),native_compiler_executed=False,native_or_Torch_executed=False,qualification=report["qualification"],original_scope_audit_failure_retained=True)
b=(json.dumps(result,sort_keys=True,indent=2)+"\n").encode();(out/"report.json").write_bytes(b)
print(json.dumps(dict(status=result["status"],report=pin(b),source_outputs=len(generated),archive_members=len(members),archive_bytes=am["total_bytes"],owner_whole_bodies=owner_bodies,composer_exit_code=r.returncode),sort_keys=True))

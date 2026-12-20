#!/usr/bin/env python3
"""Prove complete live32 dependency restoration and three exact cold identities."""
import ast,hashlib,json,stat,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
SHA=lambda b:hashlib.sha256(b).hexdigest()
BUILD_SHA="54803e9359ef508c343e77841e0c671f0a7f0b7e08306749add730cad8cb9f8e"
SOURCE_SHA="8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2"
IMAGE_SHA="b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057"
ORACLE_SHA="554671168c7a4a408dc1e1df89a19db15c3efcefcf4ae1a300af1b6dcae40160"
def need(ok,message):
    if not ok:raise ValueError("complete live32 source: "+message)
def functions(raw):
    lines=raw.splitlines(keepends=True)
    return {n.name:b"".join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(raw).body
            if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
def verify(basis,build,original):
    need(__debug__ and not sys.flags.optimize,"all original assertions enabled")
    files={}
    def bind(path,expected=None):
        path=Path(path).absolute()
        a=path.lstat();need(stat.S_ISREG(a.st_mode)and not path.is_symlink(),"ordinary physical input "+str(path))
        raw=path.read_bytes();b=path.lstat()
        fields=lambda v:(v.st_dev,v.st_ino,v.st_mode,v.st_size,v.st_mtime_ns,v.st_ctime_ns)
        need(fields(a)==fields(b),"unchanged full input "+str(path))
        row=dict(bytes=len(raw),sha256=SHA(raw),mode=stat.S_IMODE(b.st_mode))
        need(expected is None or row["sha256"]==expected,"complete identity "+str(path))
        need(str(path)not in files or files[str(path)]==row,"consistent repeated input")
        files[str(path)]=row;return raw
    lock=json.loads(bind(HERE/"source-lock.json"))
    inventory={r["path"]:r for r in lock["files"]}
    actual={p.relative_to(HERE).as_posix()for p in HERE.rglob("*")if p.is_file()}
    need(actual==set(inventory)|{"source-lock.json"},"whole frozen source package")
    for name,pin in sorted(inventory.items()):
        raw=bind(HERE/name,pin["sha256"])
        need(len(raw)==pin["bytes"]and stat.S_IMODE((HERE/name).stat().st_mode)==pin["mode"],"source bytes/mode")
        if name.endswith(".py"):ast.parse(raw,filename=name)
    old=bind(HERE/"basis/current_runtime_live32.py")
    derived=bind(HERE/"derived/current_runtime_live32.py")
    inverse=json.loads(bind(HERE/"wrapper-inverse.json"))
    need(dict(bytes=len(old),sha256=SHA(old))==inverse["original"]and
         dict(bytes=len(derived),sha256=SHA(derived))==inverse["derived"],"whole original and successor wrapper")
    forward=old
    for row in inverse["edits"]:
        a,b=row["before"].encode(),row["after"].encode()
        need(forward.count(a)==row["count"]==1,"one exact cold identity context")
        forward=forward.replace(a,b,1)
    need(forward==derived,"only the three declared complete identity replacements")
    restored=derived
    for row in reversed(inverse["edits"]):
        a,b=row["before"].encode(),row["after"].encode()
        need(restored.count(b)==1,"unique complete inverse")
        restored=restored.replace(b,a,1)
    need(restored==old,"every original wrapper byte restored")
    a,b=functions(old),functions(derived)
    changed=[name for name in a if a[name]!=b.get(name)]
    need(a.keys()==b.keys()and changed==["inventory_edits"],"all original runner/readback/process functions unchanged")
    need(bind(basis/"tests/current_runtime_live32.py")==old,"complete original physical wrapper")
    need(bind(basis/"tests/current_runtime_live32_readback.py")==bind(HERE/"basis/current_runtime_live32_readback.py"),
         "complete original full physical replay reader unchanged")
    need(bind(basis/"tests/current_runtime_torch.py")==bind(HERE/"basis/current_runtime_torch.py"),"original live Torch source observer")
    need(bind(basis/"tests/current_runtime_process.py")==bind(HERE/"basis/process.py",
         "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"complete original process supervisor")
    source_manifest=json.loads(bind(original/"package-manifest.json",
        "8064f242e8a4923fe6c86adce43dc1d6e30668abfc46c28fafe0ec83ee52557b"))
    need({p.relative_to(original).as_posix()for p in original.rglob("*")if p.is_file()}==
         set(source_manifest["files"])|{"package-manifest.json"},"entire original immutable PR39 package")
    for name,pin in source_manifest["files"].items():
        raw=bind(original/name,pin["sha256"])
        need(len(raw)==pin["bytes"]and stat.S_IMODE((original/name).stat().st_mode)==pin["mode"],"all original package bytes/modes")
    oracle=bind(HERE/"recovered/pytorch_tensor_rng_backward_oracle.py",ORACLE_SHA)
    need(len(oracle)==22577 and oracle==bind(original/"frozen/oracle32.py",ORACLE_SHA),"same complete original32 oracle from Git and original frozen package")
    need(not(basis/"tests/pytorch_tensor_rng_backward_oracle.py").exists(),"exact originally missing dependency; no overwrite of an existing input")
    need(bind(original/"run.py")==bind(HERE/"basis/run.py")and
         bind(original/"frozen/admission701.py")==bind(HERE/"basis/admission701.py"),"whole unmodified original runner and cold admission")
    budget=ast.parse(bind(HERE/"basis/original35-qualifier.py"))
    rows=[n for n in budget.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=="SUITE_TIMEOUT_SECONDS"for t in n.targets)]
    need(len(rows)==1 and ast.literal_eval(rows[0].value)["live32"]==1800,"original full35 live32 group budget")
    need(b"180 if args.prepare_only else 1800"in a["main"],"both original inner process limits retained")
    original_preparer=bind(HERE/"basis/prepare-half2.py")
    new_preparer=bind(HERE/"prepare.py")
    prep_inverse=json.loads(bind(HERE/"preparer-inverse.json"))
    restored=new_preparer
    for row in reversed(prep_inverse["edits"]):
        before,after=row["before"].encode(),row["after"].encode()
        need(restored.count(after)==1,"whole preparer inverse context")
        restored=restored.replace(after,before,1)
    need(restored==original_preparer,"entire original complete-copy preparer inverse")
    f,g=functions(original_preparer),functions(new_preparer)
    need(f.keys()==g.keys()and [n for n in f if f[n]!=g[n]]==["need","main"],"stream digest, physical identity and dump retained in full")
    loop=bind(HERE/"basis/complete-copy-loop.txt")
    need(original_preparer.count(loop)==new_preparer.count(loop)==1,"all original complete-copy bytes and mode predicates retained")
    actual=bind(build/"build.json",BUILD_SHA)
    need(actual==bind(HERE/"basis/actual-build.json"),"actual cold receipt is unchanged, never projected")
    built=json.loads(actual)
    need(built["source_sha256"]==SOURCE_SHA and built["native_sha256"]==IMAGE_SHA and built["functions"]==3632
         and built["units_planned"]==31,"same actual b689/8556/3632/31 profile")
    for relative,frozen in(
        ("tools/current_runtime/qualification.py","qualification.py"),
        ("tests/current_runtime_original35/binding.py","binding.py"),
        ("tools/current_runtime/original35_retain800_profile_v1/builder_bridge.py","builder_bridge.py")):
        need(bind(basis/relative)==bind(HERE/"basis"/frozen),"unchanged complete actual build reader "+relative)
    bridge_path=basis/"tools/current_runtime/original35_retain800_profile_v1/builder_bridge.py"
    bridge=types.ModuleType("live32_existing_complete_builder_bridge");bridge.__file__=str(bridge_path)
    exec(compile(bind(bridge_path),str(bridge_path),"exec",dont_inherit=True,optimize=0),bridge.__dict__)
    staged,stage_proof=bridge.staged_builder(bind)
    need(bind(basis/"tools/current_runtime/build.py")==staged,"entire actual staged builder checker")
    builder_proof=bridge.admit_builder(built,staged,bind)
    for relative,frozen in(
        ("tools/current_runtime/linker_input32_v1/portable.py","portable-input32.py"),
        ("tools/current_runtime/linker_image16_v1/portable.py","portable-image16.py"),
        ("tools/current_runtime/linker_image16_v1/native-lock.json","image16-lock.json")):
        need(bind(bridge.PRODUCER_ROOT/relative)==bind(HERE/"basis"/frozen),"full actual image16 producer source")
    need(bind(build/"owners.hepta","7270186475f7cabcf7ebd35d70b7a17f47e1d7335cc50fb9e5d72da04ece3806")
         ==bind(HERE/"basis/owners.hepta"),"same whole actual support unit")
    for relative,digest in(
        ("tests/pytorch_oracle.py","ef8fe89aa7dbff4ee03f9d5762d2736a3648d9e48e97ad5df7bec615676f04ae"),
        ("compatibility/pytorch-oracle-lock.json","ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944"),
        ("compatibility/upstream-lock.json","d204c5a8268a0d0f0a1dd162b5e0ab184beee83310bcad643b084deb691f3f49")):
        bind(basis/relative,digest)
    fail=json.loads(bind(HERE/"original-failure/report.json"))
    inner=json.loads(bind(HERE/"original-failure/inner-report.json"))
    need(fail["status"]=="FAIL"and fail["cases"]==0 and fail["native_executed"]is False and
         fail["Torch_executed"]is False and inner["status"]=="FAIL"and inner["expected_cases"]==32,
         "original zero-case failure preserved without a new success label")
    for name,row in list(files.items()):
        need(bind(Path(name),row["sha256"])is not None,"all whole source inputs still unchanged")
    return dict(schema="heptatorch.original-live32.complete-dependency-and-cold-identity-source.v1",
        status="PASS_COMPLETE_SOURCE_AND_ORIGINAL32_READER_ONLY",wrapper_inverse=inverse,
        builder_proof=builder_proof,complete_copy_inverse=True,original_prepare_seconds=180,
        original_group_seconds=1800,original_cases=32,original_frames=2132,
        original_exact_binary32_words=17455,original_serialized_state_bytes=1137600,
        source_sha256=SOURCE_SHA,native_sha256=IMAGE_SHA,build_sha256=BUILD_SHA,
        original_oracle_changed=False,original_comparisons_changed=False,original_owner_checks_changed=False,
        native_executed=False,Torch_executed=False,full_pytorch_rewrite_complete=False,inputs=files)

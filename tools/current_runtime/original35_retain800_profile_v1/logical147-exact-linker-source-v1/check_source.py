#!/usr/bin/env python3
"""Check the complete original logical147 sources, exact references and optional physical build."""
import argparse,ast,base64,hashlib,json,lzma,stat,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
SHA=lambda b:hashlib.sha256(b).hexdigest()
REPOSITORY=Path("/tmp/HeptaTorch-original35-retain800-ai395-complete33-reference-physical-v3/candidate")
BUILD_SHA="54803e9359ef508c343e77841e0c671f0a7f0b7e08306749add730cad8cb9f8e"
SOURCE="8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2"
IMAGE="b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057"
def need(ok,message):
    if not ok:raise ValueError("original147 source: "+message)
def definitions(raw):
    lines=raw.splitlines(keepends=True)
    return {n.name:b"".join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(raw).body
            if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
def load(path,name,bind):
    raw=bind(path);m=types.ModuleType(name);m.__file__=str(path)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def verify(repository=None,build=None):
    need(__debug__ and not sys.flags.optimize and sys.version_info[:3]==(3,12,16),"exact original Python and enabled assertions")
    inputs={}
    def bind(path,expected=None):
        path=Path(path).absolute();before=path.lstat()
        need(stat.S_ISREG(before.st_mode)and not path.is_symlink(),"ordinary full input "+str(path))
        raw=path.read_bytes();after=path.lstat()
        identity=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns)
        need(identity(before)==identity(after),"unchanged complete input")
        row=dict(bytes=len(raw),sha256=SHA(raw),mode=stat.S_IMODE(after.st_mode))
        need(expected is None or row["sha256"]==expected,"full input pin "+str(path))
        need(str(path)not in inputs or inputs[str(path)]==row,"same repeated full input")
        inputs[str(path)]=row;return raw
    lock=json.loads(bind(HERE/"source-lock.json"))
    expected={r["path"]for r in lock["files"]}|{"source-lock.json"}
    need({p.relative_to(HERE).as_posix()for p in HERE.rglob("*")if p.is_file()}==expected,"entire frozen source package")
    for row in lock["files"]:
        p=HERE/row["path"];raw=bind(p,row["sha256"])
        need(len(raw)==row["bytes"]and stat.S_IMODE(p.stat().st_mode)==row["mode"],"whole source length and mode")
        if p.suffix==".py":ast.parse(raw,filename=str(p))
    inverse=json.loads(bind(HERE/"source-inverse.json"))
    for file in inverse["files"]:
        old=bind(HERE/"basis"/file["name"]);new=bind(HERE/"selected"/file["name"])
        need(dict(bytes=len(old),sha256=SHA(old))==file["original"]and
             dict(bytes=len(new),sha256=SHA(new))==file["derived"],"whole original and selected source")
        forward=old
        for edit in file["edits"]:
            a,b=edit["before"].encode(),edit["after"].encode()
            need(forward.count(a)==1,"one complete explicit source context")
            forward=forward.replace(a,b,1)
        need(forward==new,"all selected file bytes equal only the declared source edit")
        restored=new
        for edit in reversed(file["edits"]):
            a,b=edit["before"].encode(),edit["after"].encode()
            need(restored.count(b)==1,"one complete inverse source context")
            restored=restored.replace(b,a,1)
        need(restored==old and definitions(old)==definitions(new),"entire old file recovered and every function/class body unchanged")
    for name in("cases.py","reference.py"):
        need(bind(HERE/"selected"/name)==bind(HERE/"basis"/name),"complete original literal plan and Torch observer")
    qualifier=bind(HERE/"basis/original35-qualifier.py")
    defs=definitions(qualifier)
    need(defs["qualify_logical"]==bind(HERE/"basis/qualify_logical.py"),"entire original35 logical result reader")
    budgets=[n for n in ast.parse(qualifier).body if isinstance(n,ast.Assign)and
             any(isinstance(t,ast.Name)and t.id=="SUITE_TIMEOUT_SECONDS"for t in n.targets)]
    need(len(budgets)==1 and ast.literal_eval(budgets[0].value)["logical147"]==1200,"original1200 group bound")
    native_runner=definitions(bind(HERE/"basis/qualify.py"))["run_native"]
    need(b"timeout_seconds=900"in native_runner and b"communicate(timeout=900)"in native_runner,"original900 inner bound")
    cases=load(HERE/"selected/cases.py","logical147_frozen_cases",bind)
    manifest=json.loads(bind(HERE/"reference/manifest.json","8c9ec07dd94637fc7f1bd3dfc2f24728e4da6d19ab21a0287a05342c3d2f5256"))
    decoded={}
    for name,sz,digest,expanded_size,expanded_sha in(
        ("report.json.xz",9704,"ef98c25d7fc8455e59737a70fa90de4e7ce62294648642a81c3f9d7dce314bcb",223897,
         "e2874986d52e62725d54767ea5824a76d066e948b5d54a99e3b24f9e32c0e425"),
        ("previous-138-report.json.xz",9532,"34cb607a87015f028ef698daee2d8bc76d033e7e79d61da7ae357c4ebf97f47d",212566,
         "661f556b50c26e5ff7c48300f088bd52934450007dd46ee43bab3c0c10403a8a")):
        compressed=base64.b64decode(b"".join(bind(HERE/"reference"/(name+".b64")).split()),validate=True)
        need(len(compressed)==sz and SHA(compressed)==digest,"entire original compressed reference")
        raw=lzma.decompress(compressed);need(len(raw)==expanded_size and SHA(raw)==expanded_sha,"entire original frozen reference")
        decoded[name]=json.loads(raw)
        if repository is not None:need(bind(repository/"validation/logical-reductions-reference"/name,digest)==compressed,"same physical original compressed reference")
    reference,prior=decoded["report.json.xz"],decoded["previous-138-report.json.xz"]
    need(len(cases.CASES)==147 and reference["cases"]==reference["expected_cases"]==len(reference["rows"])==147
         and reference["status"]=="OBSERVED"and reference["torch_executed"]is True and
         reference["inputs_unchanged"]is True and reference["rng_unchanged"]is True and
         reference["case_sha256"]==cases.CASE_SHA256==manifest["case_sha256"],"all147 unchanged actual original reference observations")
    need([r["spec"]for r in reference["rows"]]==list(cases.CASES)and prior["rows"]==reference["rows"][:138],
         "whole ordered literal plan and original138 retained observations")
    need(reference["oracle_provenance"]["status"]=="PASS"and len(reference["oracle_provenance"]["checks"])==11
         and all(v is True for v in reference["oracle_provenance"]["checks"].values()),"all original11 fixed-wheel provenance checks")
    for rel,pin in manifest["source_files"].items():
        need(bind(HERE/"selected"/Path(rel).name,pin["sha256"])is not None,"entire original reference producer source")
    for name,pin in(("execution.json",manifest["execution"]),("previous-138-execution.json",manifest["previous_reference"]["execution"])):
        data=bind(HERE/"reference"/name,pin["sha256"])
        if repository is not None:need(bind(repository/"validation/logical-reductions-reference"/name)==data,"complete actual original reference execution receipt")
    built=json.loads(bind(HERE/"basis/actual-build.json",BUILD_SHA))
    need(built["source_sha256"]==SOURCE and built["native_sha256"]==IMAGE and built["functions"]==3632
         and built["units_planned"]==31 and built["linker_sha256"]=="63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68",
         "identity replacement comes from the entire immutable actual b689 cold receipt")
    if repository is not None:
        need(repository==REPOSITORY and build is not None,"explicit original physical repository and unchanged build")
        for name in("native.py","qualify.py","cases.py","reference.py"):
            need(bind(repository/"tests/logical_reductions"/name)==bind(HERE/"basis"/name),"all original physical group sources")
        for name in("protocol.py","owner_client.py"):
            need(bind(repository/"tests/differentiable_view_native_review"/name)==bind(HERE/"basis"/name),"whole unchanged original wire and own-child observer")
        need(bind(repository/"tools/current_runtime/qualification.py")==bind(HERE/"basis/qualification.py"),"entire original physical source/build admission")
        need(bind(build/"build.json",BUILD_SHA)==bind(HERE/"basis/actual-build.json"),"actual unchanged cold receipt")
        need(bind(repository/"validation/logical-reductions-reference/manifest.json")==bind(HERE/"reference/manifest.json"),"complete original physical fixed reference manifest")
        profile=load(repository/"tools/current_runtime/qualification.py","logical147_actual_full_profile",bind)
        admitted=profile.admit_build(build,bind,BUILD_SHA)
        need(admitted==built,"complete original cold admission returns the unmodified original receipt")
    for path,row in list(inputs.items()):bind(Path(path),row["sha256"])
    return dict(schema="heptatorch.original-logical147.whole-source-proof.v1",
        status="PASS_COMPLETE_PHYSICAL_SOURCE_AND_REFERENCE_GATE"if repository is not None else "PASS_COMPLETE_SOURCE_INVERSES_AND_FROZEN_REFERENCES_ONLY",
        source_inverse=inverse,original_cases=147,original_packet_controls=18,original_allocation_controls=2,
        original_native_children=150,original_inner_seconds=900,original_group_seconds=1200,
        previous_reference_rows_preserved=138,reference_sha256="e2874986d52e62725d54767ea5824a76d066e948b5d54a99e3b24f9e32c0e425",
        native_sha256=IMAGE,source_sha256=SOURCE,physical_admission_performed=repository is not None,
        native_executed=False,Torch_executed=False,all_inputs_unchanged=True,inputs=inputs,
        whole35_status="OPEN",full_pytorch_rewrite_complete=False)
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--output",type=Path,required=True)
    ap.add_argument("--repository",type=Path);ap.add_argument("--build",type=Path);a=ap.parse_args()
    need((a.repository is None)==(a.build is None),"both physical arguments together")
    need(not a.output.exists(),"fresh source proof")
    result=verify(a.repository.resolve(strict=True)if a.repository else None,a.build.resolve(strict=True)if a.build else None)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+"\n")
    print(json.dumps({k:result[k]for k in("status","original_cases","physical_admission_performed","native_executed","Torch_executed")}),flush=True)
if __name__=="__main__":main()

"""Preserve the original Saved4/17/10 observers for an explicitly bound successor."""
import argparse,ast,hashlib,json,re,shutil,types
from pathlib import Path

def sha(raw):
    return hashlib.sha256(raw).hexdigest()
def need(value,message):
    if not value:
        raise ValueError(message)
def encoded(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def function(raw,name):
    nodes=[n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)and n.name==name]
    need(len(nodes)==1,"one whole original function")
    n=nodes[0]
    return b"".join(raw.splitlines(keepends=True)[n.lineno-1:n.end_lineno])
def assignment(raw,name):
    nodes=[n for n in ast.parse(raw).body if isinstance(n,ast.Assign)
        and any(isinstance(t,ast.Name)and t.id==name for t in n.targets)]
    need(len(nodes)==1,"one complete original assignment")
    n=nodes[0]
    return b"".join(raw.splitlines(keepends=True)[n.lineno-1:n.end_lineno])
def write(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb")as f:f.write(raw)
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--original-repository",type=Path,required=True)
    p.add_argument("--chain",type=Path,required=True)
    p.add_argument("--verify-body",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    original_root=a.original_repository.resolve(strict=True)
    original_pkg=original_root/"tests/saved_owner2841_v1"
    config=json.loads(a.chain.read_bytes())
    need(config["schema"]=="heptatorch.saved-successor.complete-cold-chain.v1"
         and config["numerical_qualification_transferred"]is False,"explicit exact current cold chain")
    count=config["target_profile"]["functions"]
    need(type(count)is int and count>2841 and count==config["stages"][-1]["functions"],"fixed successor function census")
    label=str(count)
    target=a.output.absolute()
    need(not target.exists(),"fresh isolated source result")
    target.mkdir(parents=True)
    repo=target/"repo";package=repo/("tests/saved_owner"+label+"_v1")
    package.mkdir(parents=True)
    original_adapter=(original_pkg/"adapt.py").read_bytes()
    need(sha(original_adapter)=="d41e051a46fd6ab4f1c09efbb4cdfcf708cd3cf1c5c8c8b24bd0edcf1050d5cd","fixed whole Saved2841 adapter")
    namespace={"__file__":str(original_pkg/"adapt.py")}
    exec(compile(original_adapter,str(original_pkg/"adapt.py"),"exec",dont_inherit=True,optimize=0),namespace)
    for relative,digest in namespace["PINS"].items():
        raw=(original_root/relative).read_bytes()
        need(sha(raw)==digest,"whole original Saved observer input")
        write(repo/relative,raw)
    basis={}
    for relative in (
        "basis2831/reader-repository/tools/current_runtime/linker_image16_v1/application_reader.py",
        "basis2831/reader-repository/tests/native_extensions_v3/cold_pair.py"):
        raw=(original_pkg/relative).read_bytes()
        write(package/relative,raw);basis[relative]=sha(raw)
    for stage in config["stages"]:
        source=Path(stage["binding_source"]).resolve(strict=True)
        raw=source.read_bytes()
        need(sha(raw)==stage["binding_sha256"],"complete actual ancestor/current binder implementation")
        relative=Path(stage["binding"])
        need(not relative.is_absolute()and ".."not in relative.parts and str(relative)not in basis,
             "unique complete binding dependency")
        write(package/relative,raw);basis[str(relative)]=sha(raw)
    chain=encoded(config)
    write(package/"complete-cold-chain.json",chain)
    basis["complete-cold-chain.json"]=sha(chain)
    verify=a.verify_body.read_bytes()
    need(len([n for n in ast.parse(verify).body if isinstance(n,ast.FunctionDef)])==1
         and function(verify,"verify_build")==verify,"one entire explicit cold-chain binding body")
    originals={}
    expected={
        "adapt.py":"d41e051a46fd6ab4f1c09efbb4cdfcf708cd3cf1c5c8c8b24bd0edcf1050d5cd",
        "binding.py":"28819ecaadc8fd4ef9925eb60d6f913e12e8e64de733a2f5e011dafe4d08f042",
        "history_transition.py":"35cde8b5dce216c440cbbd4bd596b070a33243386e79b22f3fcb2d121bdb8f08",
        "run.py":"da907c6c1d24473cce6efdaa3efdc27113ffa52409450ec7e7a203c94ba27137"}
    records={}
    for name,digest in expected.items():
        original=(original_pkg/name).read_bytes();need(sha(original)==digest,"whole original supervisor source")
        raw=original;edits=[]
        def replace(before,after,number=None):
            nonlocal raw
            need(before!=after and before and raw.count(before)==(number if number is not None else 1),
                 "exact counted complete source edit: "+name)
            positions=[m.start() for m in re.finditer(re.escape(before),raw)]
            old_sha=sha(raw)
            n=len(positions);raw=raw.replace(before,after)
            edited_positions=[position+i*(len(after)-len(before)) for i,position in enumerate(positions)]
            edits.append(dict(before=before.decode(),after=after.decode(),count=n,
                positions=edited_positions,before_sha256=old_sha,after_sha256=sha(raw)))
        old_hashes=re.findall(rb"[0-9a-f]{64}",raw)
        replace(b"2841",label.encode(),raw.count(b"2841"))
        need(re.findall(rb"[0-9a-f]{64}",raw)==old_hashes,"profile labels do not change any original source pin")
        for before,after in (
            (namespace["SOURCE"].encode(),config["target_profile"]["source"].encode()),
            (namespace["IMAGE"].encode(),config["target_profile"]["native"].encode())):
            if before in raw:replace(before,after,raw.count(before))
        if name=="adapt.py":
            replace(assignment(raw,"BASIS"),("BASIS = "+repr(basis)+"\n").encode())
        if name=="binding.py":
            replace(assignment(raw,"PROFILE"),("PROFILE = "+repr(config["target_profile"])+"\n").encode())
            replace(function(raw,"verify_build"),verify)
            old=(b'    parent=before["parent2831_complete_build"]\n'
                 b'    paths += [Path(parent["cold_root"])/p for p in parent["cold_census"]]\n'
                 b'    paths += [Path(p) for p in parent["actual_external_inputs"]]\n')
            new=(b'    for parent in before["complete_ancestor_builds"]:\n'
                 b'        paths += [Path(parent["cold_root"])/p for p in parent["cold_census"]]\n'
                 b'        paths += [Path(p) for p in parent["actual_external_inputs"]]\n')
            replace(old,new)
        inverse=raw
        for edit in reversed(edits):
            before,after=edit["before"].encode(),edit["after"].encode()
            need(sha(inverse)==edit["after_sha256"] and len(edit["positions"])==edit["count"],
                 "whole exact reverse stage and complete edit population")
            for position in reversed(edit["positions"]):
                need(inverse[position:position+len(after)]==after,"exact bounded reverse source selector")
                inverse=inverse[:position]+before+inverse[position+len(after):]
            need(sha(inverse)==edit["before_sha256"],"whole inverse stage bytes")
        need(inverse==original,"entire original Saved2841 supervisor byte inverse")
        compile(raw,str(package/name),"exec",dont_inherit=True,optimize=0)
        write(package/name,raw)
        records[name]=dict(original_sha256=digest,derived_sha256=sha(raw),
            complete_original_byte_inverse=True,edits=edits)
    module=types.ModuleType("original_saved_successor_adapter");module.__file__=str(package/"adapt.py")
    exec(compile((package/"adapt.py").read_bytes(),module.__file__,"exec",dont_inherit=True,optimize=0),module.__dict__)
    derived=module.generate(target/"source-only-derived")
    need(derived["status"]=="PASS_ALL_FOUR_COMPLETE_SOURCE_INVERSES"
         and derived["original_four_case_bodies_preserved"]is True
         and derived["original_seventeen_copied_negative_controls_preserved"]is True
         and derived["full_672_owner_predicates_preserved"]is True,
         "all original numerical and Owner observer bodies preserved")
    history=(target/"source-only-derived/history_transition.py").read_bytes()
    old_history=(original_pkg/"history_transition.py").read_bytes().replace(b"2841",label.encode())
    need(history==old_history,"all ten independent history controls and exact domain remain unchanged")
    result=dict(status="PASS_COMPLETE_SAVED_SUCCESSOR_SOURCE_INVERSES_ONLY",functions=count,
        profile=config["target_profile"],complete_original_supervisor_inverses=records,
        original_observer_derivation=derived,complete_chain_stages=len(config["stages"]),
        whole_chain_verifier=sha(verify),original4_cases_and17_negatives_and10_history_controls_preserved=True,
        numerical_qualification_transferred=False,native_executed=False,full_pytorch_rewrite_complete=False)
    write(target/"preparation.json",encoded(result))
    print(json.dumps(dict(status=result["status"],root=str(target),functions=count,
        source_sha256=config["target_profile"]["source"],native_executed=False)),flush=True)
if __name__=="__main__":
    main()

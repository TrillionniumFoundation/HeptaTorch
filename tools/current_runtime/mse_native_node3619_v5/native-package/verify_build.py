#!/usr/bin/env python3
"""Verify the original nine inverses, the new complete build inverse, and all271 files."""
import ast,hashlib,importlib.util,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
V4_MANIFEST=dict(bytes=22740,sha256="1354554e74689da254c397e74429476658ee9a47cbe13ea4582cc01cb15b97c3")
V5_LOCK=dict(bytes=22084,sha256="a9bfd85e0a670ac16aa1416ed97271165911da7ac473d511c59b19958d72e71f")
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    a=path.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),"ordinary single-link source")
    raw=path.read_bytes();b=path.lstat()
    need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in
         ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable full source")
    return raw
def constants(raw,name):
    return [ast.dump(n.value,include_attributes=False) for n in ast.parse(raw).body
            if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in n.targets)]
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"Python -I -S -B")
    inputs={"native-source-manifest.json":read(HERE/"native-source-manifest.json")}
    manifest=json.loads(inputs["native-source-manifest.json"])
    names={str(p.relative_to(HERE)) for p in HERE.rglob("*") if p.is_file()}
    need(names==set(manifest["files"])|{"native-source-manifest.json"} and len(names)==271,
         "complete exact271-file native source population")
    for name,wanted in manifest["files"].items():
        path=Path(name);need(not path.is_absolute() and ".." not in path.parts,"relative source")
        inputs[name]=read(HERE/name);need(pin(inputs[name])==wanted,"entire frozen source "+name)
    oldraw=inputs["basis-cold-v4/native-source-manifest.json"];newraw=inputs["source-package/source-lock.json"]
    need(pin(oldraw)==V4_MANIFEST and pin(newraw)==V5_LOCK,"entire old and corrected source manifests")
    old=json.loads(oldraw)["files"];new=json.loads(newraw)["files"]
    expected={"basis-cold-v4/"+n for n in old}|{"basis-cold-v4/native-source-manifest.json"}
    expected|={"source-package/"+n for n in new}|{"source-package/source-lock.json"}
    expected|={"build.py","resource_build.py","verify_build.py","native-basis-resource.py",
               "native-builder-lock.json","build-controller-derivations.json","README.md","native-source-manifest.json"}
    need(names==expected and len(old)==129 and len(new)==132,"original130 plus corrected133 plus eight root files")
    for name,wanted in old.items():need(pin(inputs["basis-cold-v4/"+name])==wanted,"all130 original files unchanged")
    for name,wanted in new.items():need(pin(inputs["source-package/"+name])==wanted,"all133 corrected source files unchanged")
    for name in ("resource_build.py","native-basis-resource.py","native-builder-lock.json"):
        need(inputs[name]==inputs["basis-cold-v4/"+name],"whole original resource/tool control unchanged "+name)
    path=HERE/"basis-cold-v4/verify_build.py"
    spec=importlib.util.spec_from_file_location("complete_original_v4_verifier",path)
    original=importlib.util.module_from_spec(spec);spec.loader.exec_module(original);original.main()
    records=json.loads(inputs["build-controller-derivations.json"])["records"]
    need(len(records)==1,"one new complete build derivation");result=[]
    for row in records:
        before=inputs[row["basis"]];after=inputs[row["target"]]
        need(pin(before)==row["original"] and pin(after)==row["derived"],"whole old/new build identities")
        text=before.decode()
        for edit in row["changes"]:
            need(text.count(edit["before"])==edit["count"],"entire forward replacement count")
            text=text.replace(edit["before"],edit["after"])
        need(text.encode()==after,"complete forward build derivation")
        for edit in reversed(row["changes"]):
            need(text.count(edit["after"])==edit["count"],"entire inverse replacement count")
            text=text.replace(edit["after"],edit["before"])
        need(text.encode()==before,"whole original10461-byte build inverse")
        for name in ("BAD","LIMITS","RESOURCE","SUPERVISOR"):
            need(constants(before,name)==constants(after,name),"all original "+name+" definitions unchanged")
        result.append(dict(target=row["target"],original=row["original"],derived=row["derived"],complete_original_inverse=True))
    for name,raw in inputs.items():need(read(HERE/name)==raw,"all271 complete source inputs unchanged")
    print(json.dumps(dict(status="PASS_COMPLETE_MSE_RANK_AND_ALL_ORIGINAL_BUILD_INVERSES",
        source_files=271,original_files=130,corrected_source_files=133,inherited_records=9,new_records=result,
        all_original_limits_and_failure_predicates_unchanged=True,
        resource_wrapper_resource_implementation_and_builder_lock_identical=True),sort_keys=True))
if __name__=="__main__":main()

"""Create a fresh exact source package without modifying the published files."""
import argparse, base64, gzip, hashlib, json, sys, types
from pathlib import Path

def need(value, message):
    if not value: raise ValueError(message)
def sha(raw): return hashlib.sha256(raw).hexdigest()
def pin(raw): return {"bytes": len(raw), "sha256": sha(raw)}
def js(value): return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False)+"\n").encode("ascii")

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "use unoptimized -I -S -B")
    p=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("basis","candidate","output"):p.add_argument("--"+name,type=Path,required=True)
    a=p.parse_args()
    need(all(path.is_absolute() for path in (a.basis,a.candidate,a.output)) and not a.output.exists(),
         "absolute inputs and fresh staging package")
    bp=a.basis/"tools/current_runtime/build.py";B=types.ModuleType("fixed_release_builder");B.__file__=str(bp)
    exec(compile(bp.read_bytes(),str(bp),"exec"),B.__dict__)
    tools={}
    for name in ("tools/current_runtime/build.py","tools/stack_budget/inspect_stack.py"):
        raw=(a.basis/name).read_bytes();need(raw==(a.candidate/name).read_bytes(),"unchanged tool "+name)
        tools[name]=pin(raw)
    contract={"schema":"heptatorch.rankn-f64-tracked.exact-transform.r41.v1",
              "basis_commit":"213155c52b91337599487b30ba97eb269785e9f6","tools":tools,
              "limits":B.LIMITS,"runtime_qualified_by_source_packaging":False,
              "full_pytorch_rewrite_complete":False}
    definitions={};layouts={};manifests={}
    for side,tree in (("before",a.basis),("after",a.candidate)):
        source=tree/"tools/current_runtime/source";manifest=(source/"manifest.json").read_bytes()
        def checked(path,digest):
            raw=path.read_bytes();need(sha(raw)==digest,"source identity "+str(path));return raw
        runtime,units,check=B.check_sources(json.loads(manifest),source,checked)
        parsed=B.parse_source(runtime);definitions[side]=parsed["definitions"];manifests[side]=manifest
        calls=sum(sum(name.decode("ascii") in unit["imports"] for name in B.CALL.findall(raw))
                  for entry,raw,unit in units)
        need(calls<=32768,"unchanged external call budget")
        header=runtime[:runtime.index(next(iter(parsed["definitions"].values())))]
        need(runtime==header+b"".join(parsed["definitions"].values()),"complete aggregate split")
        contract[side]={"manifest":pin(manifest),"runtime":pin(runtime),"runtime_header":header.decode("ascii"),
                        "function_order":list(parsed["definitions"]),"source_check":check,"external_calls":calls}
        layouts[side]={}
        for entry,raw,unit in units:
            name=entry["name"]
            if name in B.SUPPORT:layouts[side][name]={"support":True};continue
            first=next(iter(unit["definitions"].values()));prefix=raw[:raw.index(first)]
            need(raw==prefix+b"".join(unit["definitions"].values()),"complete unit split")
            layouts[side][name]={"prefix":prefix.decode("ascii"),"definitions":list(unit["definitions"])}
    before,after=definitions["before"],definitions["after"]
    need(set(before)<=set(after),"no existing function removed")
    changed=sorted(name for name in before if before[name]!=after[name]);added=sorted(set(after)-set(before))
    contract["changed_functions"]=changed;contract["added_functions"]=added
    generated=a.candidate/"generate-report.json"
    clones=json.loads(generated.read_bytes()).get("local_primitive_clones",[]) if generated.exists() else []
    if clones:
        verified=[]
        for item in clones:
            name,original=item["name"],item["original"]
            need(name in added and original in before,"primitive clone identity")
            need(before[original]==after[original],"unchanged original primitive")
            restored=after[name].replace(("fn "+name+"(").encode(),("fn "+original+"(").encode(),1)
            need(restored==before[original],"whole clone equals original after definition-name substitution")
            rewritten=[]
            for site in item["rewritten"]:
                function=site["function"];need(function in changed or function in added,"clone scope")
                count=after[function].count(('"function":"'+name+'"').encode())
                need(count==site["call_sites"] and count>0,"exact primitive call-site count")
                rewritten.append({"function":function,"call_sites":count})
            verified.append({"name":name,"original":original,"owner":item["owner"],
                             "original_body":pin(before[original]),"clone_body":pin(after[name]),
                             "normalization":"replace only the function definition name",
                             "whole_body_equal_after_normalization":True,"callee_names_unchanged":True,
                             "rewritten":rewritten})
        contract["local_primitive_clones"]=verified
    functions={}
    for name in sorted(set(changed)|set(added)):
        functions[name]={}
        for side in ("before","after"):
            raw=definitions[side].get(name)
            functions[name][side]=None if raw is None else {**pin(raw),"text":raw.decode("ascii")}
    artifacts={"CONTRACT.json":js(contract),"functions.json":js(functions),
               "manifest-before.json":manifests["before"],"manifest-after.json":manifests["after"],
               "unit-layout.json.gz.b64":base64.encodebytes(gzip.compress(js(layouts),mtime=0)),
               "apply.py":(Path(__file__).parent/"apply.py").read_bytes()}
    index={"schema":"heptatorch.rankn-f64-tracked.package-inputs.r41.v1",
           "files":{name:pin(raw) for name,raw in sorted(artifacts.items())}}
    artifacts["INPUTS.json"]=js(index);a.output.mkdir(parents=True,exist_ok=False)
    for name,raw in artifacts.items():
        path=a.output/name
        with path.open("xb") as stream:need(stream.write(raw)==len(raw),"complete package write")
        need(path.read_bytes()==raw,"complete package writeback")
    print(json.dumps({"status":"PASS_SOURCE_PACKAGE_ONLY","changed_functions":len(changed),
                      "added_functions":len(added),"external_calls":contract["after"]["external_calls"],
                      "local_primitive_clones":len(clones),"runtime_qualified":False}),flush=True)

if __name__=="__main__":main()

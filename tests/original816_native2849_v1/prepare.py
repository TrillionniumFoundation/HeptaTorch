"""Rebind only the execution profile for all original 816 finite cases."""
import argparse,ast,hashlib,json,shutil,sys
from pathlib import Path

def need(value,message):
    if not value:raise ValueError(message)
def pin(path):
    raw=path.read_bytes()
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def census(root):
    result={}
    for p in sorted(root.rglob("*")):
        need(not p.is_symlink(),"complete ordinary original input tree")
        if p.is_file():result[str(p.relative_to(root))]=dict(**pin(p),mode=p.stat().st_mode&0o7777)
    return result
def encode(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def write(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb")as f:f.write(raw)
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--original",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--binding",type=Path,required=True)
    a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated whole source preparation")
    old=a.original.resolve(strict=True);before=census(old)
    need(len(before)==158 and sum(r["bytes"]for r in before.values())==61620374,
         "complete original restored816 input population")
    root=a.output.absolute();root.mkdir(parents=True,exist_ok=False)
    target=root/"tree";shutil.copytree(old,target)
    need(census(target)==before,"every complete original input byte and mode copied")
    records={}
    for name,expected in (
        ("run-population-once.py","77af58677d3f8645f52446e3431561b1f782080b1005af8a2d75a5e0d14dcd5c"),
        ("run-all.py","fa088e386775a2d6f5451c6add487f6bac2d445959715a740438fc49715611e4")):
        original=(old/name).read_bytes()
        need(hashlib.sha256(original).hexdigest()==expected,"complete original execution wrapper")
        derived=original.replace(b"2848",b"2849").replace(b"hiazerooverlap2849",b"hiatypedleaf2849")
        inverse=derived.replace(b"hiatypedleaf2849",b"hiazerooverlap2849").replace(b"2849",b"2848")
        need(inverse==original,"whole wrapper inverse with only explicit target changes")
        ast.parse(derived);compile(derived,str(target/name),"exec",dont_inherit=True,optimize=0)
        (target/name).write_bytes(derived)
        records[name]=dict(original=pin(old/name),derived=pin(target/name),
            complete_original_byte_inverse=True,
            edits=[dict(before="2848",after="2849",count=original.count(b"2848")),
                   dict(before="hiazerooverlap2849",after="hiatypedleaf2849",
                        count=original.count(b"hiazerooverlap2848"))])
    binding=a.binding.resolve(strict=True)
    need(pin(binding)==dict(bytes=7793,sha256="743b8eb6b957260c0b69a89d283c15fe26779c22316483c3f389b144cf01689e"),
         "complete current independent source and artifact binding")
    original_binding=pin(old/"binding.py")
    (target/"binding.py").write_bytes(binding.read_bytes())
    manifest_raw=(old/"population-manifest.json").read_bytes();manifest=json.loads(manifest_raw)
    need(manifest["cases"]==816 and len(manifest["populations"])==8
         and [r["cases"]for r in manifest["populations"]]==[48,72,96,72,120,216,96,96],
         "entire original eight populations and exact denominators")
    original_fields={k:manifest[k]for k in ("schema","binding","source_sha256","native_sha256")}
    manifest.update(schema="heptatorch.typed-leaf-capacity2849.regression-inputs.v1",
        binding=pin(binding),source_sha256="80205f134cbe38355687f0d3ab7ddcc86010e1f8b776247785faf6246409fb07",
        native_sha256="a023fb12f4efea9bcaa8902c8bc2eb3c6f81b3b6741a8293d946c77c92df35aa")
    inverse_manifest=dict(manifest,**original_fields)
    need(encode(inverse_manifest)==manifest_raw,"complete original manifest byte inverse")
    (target/"population-manifest.json").write_bytes(encode(manifest))
    after=census(target)
    changes=[name for name in before if before[name]!=after[name]]
    need(sorted(changes)==["binding.py","population-manifest.json","run-all.py","run-population-once.py"]
         and set(before)==set(after),"exactly four declared complete source or target changes")
    count=0
    for relative,row in after.items():
        if relative.endswith(".py"):
            raw=(target/relative).read_bytes()
            ast.parse(raw);compile(raw,str(target/relative),"exec",dont_inherit=True,optimize=0);count+=1
    need(count==102,"all original Python source units compiled with assertions")
    for row in manifest["populations"]:
        name=row["name"]
        need(pin(target/name/"fixture/run-population.py")==row["supervisor"]
             and pin(target/name/"reference-original.json")==row["reference"],
             "unchanged entire original supervisor and full Torch reference")
        for relative,value in before.items():
            if relative.startswith(name+"/"):
                need(after[relative]==value,"every complete original fixture dependency unchanged")
    need(census(old)==before and pin(binding)==manifest["binding"],"complete original inputs unchanged")
    result=dict(schema="heptatorch.original816.current-target-source-inverse.v1",
        status="PASS_ALL816_COMPLETE_ORIGINAL_SOURCE_AND_REFERENCE_INVERSES_ONLY",
        original_root=str(old),output_root=str(root),source_sha256=manifest["source_sha256"],
        native_sha256=manifest["native_sha256"],original_files=len(before),
        original_file_bytes=sum(r["bytes"]for r in before.values()),
        original_populations=manifest["populations"],whole_original_wrapper_inverses=records,
        complete_original_manifest_inverse=True,changed_paths=changes,
        unchanged_file_count=len(before)-len(changes),python_units_compiled=count,
        independent_current_binding=dict(path=str(binding),**pin(binding)),
        historical_binding=original_binding,original_tree=before,current_tree=after,
        numerical_predicates_changed=False,Owner_predicates_changed=False,
        original_fixture_or_supervisor_source_modified=False,
        native_executed=False,Torch_executed=False,numerical_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)
    write(root/"source-inverse.json",encode(result))
    print(json.dumps(dict(status=result["status"],original_files=len(before),
        unchanged_file_count=result["unchanged_file_count"],cases=816,python_units=count,
        source_inverse=pin(root/"source-inverse.json"),native_executed=False)),flush=True)
if __name__=="__main__":main()

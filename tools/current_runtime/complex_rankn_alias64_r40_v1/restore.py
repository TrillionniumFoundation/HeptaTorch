"""Restore complete complex source from its published basis, three whole-function deltas, and exact42-unit placement."""
import argparse,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).absolute().parent))
import public_common as c
SOURCE_NS="tools/current_runtime/complex_rankn_source_r40_v1"
SOURCE_SHA="5caaee1c84f284800e0c47de58650fa9af3c19e3cbd6648d7f030b5857ce688d"
PREFIX="tools/current_runtime/source/"
def main():
    c.guard();ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repository",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);ap.add_argument("--inputs-sha256",required=True)
    a=ap.parse_args();pkg=c.direct(Path(__file__).absolute().parent);repo=c.direct(a.repository);out=c.direct(a.output);basis=out.with_name(out.name+".basis")
    c.need(not out.exists()and not basis.exists()and out.parent.is_dir()and pkg not in out.parents and pkg not in basis.parents,"absent source/basis outputs outside package")
    idx=c.index(pkg,a.inputs_sha256);delta=c.parse(c.read(pkg/"SOURCE_DELTA.json")[0]);layout=c.parse(c.read(pkg/"UNIT_LAYOUT.json")[0])
    for name,pin in idx["basis_resources"].items():c.read(repo/c.relative(name),pin)
    raw,_=c.read(repo/SOURCE_NS/"INPUTS.json");c.need(c.sha(raw)==SOURCE_SHA,"published source basis")
    parent_index=c.parse(raw);expected_basis=dict(parent_index["source_files"],**parent_index["support_files"]);c.need(len(expected_basis)==58,"complete58-file published basis")
    restore=c.module(repo/SOURCE_NS/"restore.py",idx["basis_resources"][SOURCE_NS+"/restore.py"],"published_complex_source_restore")
    restore.main(["--output",str(basis),"--inputs-sha256",SOURCE_SHA])
    parent={name:c.read(basis/c.relative(name),pin)[0]for name,pin in expected_basis.items()}
    builder=c.module(basis/"tools/current_runtime/build.py",expected_basis["tools/current_runtime/build.py"],"alias64_fixed_builder")
    def bind(path,digest):
        data,_=c.read(path);c.need(c.sha(data)==digest,"manifest input hash");return data
    oldraw,oldunits,oldsummary=builder.check_sources(c.parse(parent[PREFIX+"manifest.json"]),basis/PREFIX,bind)
    oldparsed=builder.parse_source(oldraw);c.need(oldparsed["functions"]==3941 and len(oldunits)==41,"fixed3941/41 basis")
    newraw=oldraw;changes={}
    for row in delta["functions"]:
        name=row["name"];old=c.read(pkg/c.relative(row["old"]),row["old_pin"])[0];new=c.read(pkg/c.relative(row["new"]),row["new_pin"])[0]
        c.need(name not in changes and oldparsed["definitions"][name]==old and old.splitlines()[0]==new.splitlines()[0],"exact whole-function delta and header")
        c.need(newraw.count(old)==1 and old!=new,"unique changed function")
        c.need([x.decode()for x in builder.CALL.findall(old)]==row["old_calls"]and[x.decode()for x in builder.CALL.findall(new)]==row["new_calls"],"complete ordered call delta")
        newraw=newraw.replace(old,new,1);changes[name]=(old,new)
    c.need(set(changes)=={"complex_command_refusal_v1","complex_same_dtype_view_state_v1","complex_element_address_v1"},"exact three-function change")
    fresh=builder.parse_source(newraw);c.need(fresh["signatures"]==oldparsed["signatures"],"complete function signatures unchanged")
    c.need({name for name,body in fresh["definitions"].items()if body!=oldparsed["definitions"][name]}==set(changes),"all other3938 complete functions unchanged")
    inverse=newraw
    for old,new in changes.values():
        c.need(inverse.count(new)==1,"unique inverse function");inverse=inverse.replace(new,old,1)
    c.need(inverse==oldraw,"full aggregate inverse equals published basis")
    old_by_name={entry["name"]:(entry,raw,parsed)for entry,raw,parsed in oldunits}
    old_owners={name:entry["name"]for entry,raw,parsed in oldunits if entry["name"]not in builder.SUPPORT for name in parsed["definitions"]}
    providers=dict(fresh["definitions"])
    for name in builder.SUPPORT:
        parsed=old_by_name[name][2]
        for fn in parsed["exports"]:
            c.need(fn not in providers,"unique support provider");providers[fn]=parsed["definitions"][fn]
    output={name:raw for name,raw in parent.items()if not name.startswith(PREFIX)}
    output[PREFIX+"runtime.hepta"]=newraw
    output[PREFIX+"manifest.json"]=c.read(pkg/"manifest.json",idx["source_outputs"][PREFIX+"manifest.json"])[0]
    manifest=c.parse(output[PREFIX+"manifest.json"])
    c.need(layout["schema"]=="heptatorch.complex-rankn-alias64.unit-layout.r40.v1"and[row["name"]for row in layout["units"]]==[entry["name"]for entry in manifest["units"]]and len(layout["units"])==42,"exact ordered42-unit population")
    new_owners={}
    for row,entry in zip(layout["units"],manifest["units"]):
        name=entry["name"];c.need(row["path"]==entry["path"],"exact unit path")
        if name in builder.SUPPORT:
            c.need(set(row)=={"name","path","support"}and row["support"]is True and old_by_name[name][0]["path"]==entry["path"],"unchanged original support")
            unit=old_by_name[name][1]
        else:
            c.need(set(row)=={"name","path","header","definitions"},"exact core unit recipe")
            names=row["definitions"];c.need(names and len(names)==len(set(names))and set(names)<=fresh["definitions"].keys(),"unique ordered core definitions")
            needed={callee.decode()for fn in names for callee in builder.CALL.findall(providers[fn])};imports=sorted(needed-set(names))
            c.need(set(imports)<=providers.keys(),"all external providers present")
            declarations=[]
            for fn in imports:
                header=providers[fn].splitlines(keepends=True)[0];c.need(b" entry("in header,"complete provider header")
                declarations.append(header.split(b" entry(")[0]+b" external()\n")
            unit=row["header"].encode()+b"exports("+",".join(names).encode()+b")\n"+b"".join(declarations)+b"".join(providers[fn]for fn in names)
        parsed=builder.parse_source(unit,unit=True)
        if name not in builder.SUPPORT:
            c.need(list(parsed["definitions"])==names and parsed["exports"]==names,"exact full core unit contents")
            for fn,body in parsed["definitions"].items():
                c.need(fn not in new_owners and fresh["definitions"].get(fn)==body,"complete unique final core bodies");new_owners[fn]=name
        output[PREFIX+entry["path"]]=unit
    c.need(new_owners.keys()==old_owners.keys()==fresh["definitions"].keys(),"complete3941 core coverage")
    moved={name:{"before":old_owners[name],"after":new_owners[name]}for name in old_owners if old_owners[name]!=new_owners[name]}
    c.need(moved==layout["ownership_changes"],"complete exact ownership changes")
    c.need(set(output)==set(idx["source_outputs"])and len(output)==59,"exact59 target source/client/helper files")
    for name,pin in idx["source_outputs"].items():
        body=output[name];c.need(len(body)==pin["bytes"]and c.sha(body)==pin["sha256"],"complete qualified output: "+name)
    c.unchanged();out.mkdir(mode=0o700);produced={name:c.put(out/c.relative(name),body)for name,body in sorted(output.items())}
    _,units,summary=builder.check_sources(manifest,out/PREFIX,bind)
    external=sum(sum(x.decode()in parsed["imports"]for x in builder.CALL.findall(raw))for _,raw,parsed in units)
    c.need(summary["functions"]==3941 and len(units)==42 and external==32687 and builder.LIMITS==idx["limits"],"exact final census and original14limits")
    c.need({str(p.relative_to(out))for p in out.rglob("*")if p.is_file()}==set(output),"exact target membership after restore")
    for name,pin in produced.items():
        _,now=c.read(out/c.relative(name),pin);c.need(now==pin,"created source identity unchanged")
    c.unchanged()
    report={"schema":"heptatorch.complex-rankn-alias64.restore.r40.v1","status":"PASS_COMPLETE_ALIAS64_SOURCE_DELTA","source_files":44,"restored_files":59,"client_modules":13,"build_helpers":2,"functions":3941,"units":42,"external_calls":external,"headroom":81,"limits":builder.LIMITS,"whole_function_changes":3,"ownership_changes":moved,"full_inverse_matches_published_basis":True,"all_source_bytes_and_nine_physical_fields_unchanged":True,"basis_index_sha256":SOURCE_SHA,"input_sha256":a.inputs_sha256,"outputs":produced,"compiler_executed":False,"full_pytorch_rewrite_complete":False}
    rp=c.put(out/"restore-report.json",c.encoded(report));print(c.encoded({"status":report["status"],"report":rp,"source_files":59,"external_calls":external}).decode(),end="",flush=True)
if __name__=="__main__":main()

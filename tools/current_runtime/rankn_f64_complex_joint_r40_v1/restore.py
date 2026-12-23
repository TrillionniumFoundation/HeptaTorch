"""Restore joint F64 and complex source from published numeric32 and six complete function deltas."""
import argparse,ast,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).absolute().parent))
import public_common as c
SOURCE_NS="tools/current_runtime/f64_rankn_numeric32_r40_v1"
SOURCE_SHA="d9c0be027d65bb37f88ba0520619164ed8d66acc9dddebd399cddeaa2504b435"
PREFIX="tools/current_runtime/source/"
def main():
    c.guard();ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repository",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);ap.add_argument("--inputs-sha256",required=True)
    a=ap.parse_args();pkg=c.direct(Path(__file__).absolute().parent);repo=c.direct(a.repository);out=c.direct(a.output);basis=out.with_name(out.name+".basis");work=out.with_name(out.name+".restore-work")
    c.need(not out.exists()and not basis.exists()and not work.exists()and out.parent.is_dir()and pkg not in out.parents,"absent outputs outside package")
    idx=c.index(pkg,a.inputs_sha256);delta=c.parse(c.read(pkg/"SOURCE_DELTA.json")[0]);layout=c.parse(c.read(pkg/"UNIT_LAYOUT.json")[0])
    for name,pin in idx["repository_inputs"].items():c.read(repo/c.relative(name),pin)
    raw,_=c.read(repo/SOURCE_NS/"INPUTS.json",idx["basis_index"]);c.need(c.sha(raw)==SOURCE_SHA,"published numeric32 source basis")
    parent_index=c.parse(raw);expected_basis=parent_index["source_outputs"];c.need(expected_basis==idx["basis_outputs"]and len(expected_basis)==60,"complete published60-file basis")
    c.unchanged();work.mkdir(mode=0o700)
    phases=[c.phase(work,"restore-published-numeric32",[sys.executable,"-I","-S","-B",repo/SOURCE_NS/"restore.py","--repository",repo,"--output",basis,"--inputs-sha256",SOURCE_SHA],600)]
    parent={name:c.read(basis/c.relative(name),pin)[0]for name,pin in expected_basis.items()}
    builder=c.module(basis/"tools/current_runtime/build.py",expected_basis["tools/current_runtime/build.py"],"joint_fixed_builder")
    def bind(path,digest):
        data,_=c.read(path);c.need(c.sha(data)==digest,"manifest input hash");return data
    oldraw,oldunits,oldsummary=builder.check_sources(c.parse(parent[PREFIX+"manifest.json"]),basis/PREFIX,bind)
    oldparsed=builder.parse_source(oldraw);c.need(oldparsed["functions"]==3950 and len(oldunits)==42,"fixed3950/42 basis")
    newraw=oldraw;changes={}
    for row in delta["functions"]:
        name=row["name"];old=c.read(pkg/c.relative(row["old"]),row["old_pin"])[0];new=c.read(pkg/c.relative(row["new"]),row["new_pin"])[0]
        c.need(name not in changes and oldparsed["definitions"][name]==old and old.splitlines()[0]==new.splitlines()[0],"exact whole-function delta and header")
        c.need(newraw.count(old)==1 and old!=new,"unique changed function")
        c.need([x.decode()for x in builder.CALL.findall(old)]==row["old_calls"]and[x.decode()for x in builder.CALL.findall(new)]==row["new_calls"],"complete ordered call delta")
        newraw=newraw.replace(old,new,1);changes[name]=(old,new)
    c.need(set(changes)=={"rankn_create_from_wire","rankn_views_geometry_valid","complex_command_refusal_v1","complex_same_dtype_view_state_v1","complex_element_address_v1","complex_fill_v1"},"exact six-function change")
    fresh=builder.parse_source(newraw);c.need(fresh["signatures"]==oldparsed["signatures"],"complete function signatures unchanged")
    c.need({name for name,body in fresh["definitions"].items()if body!=oldparsed["definitions"][name]}==set(changes),"all other3944 complete functions unchanged")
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
    c.need(layout["schema"]=="heptatorch.rankn-f64-complex-joint.unit-layout.r40.v1"and[row["name"]for row in layout["units"]]==[entry["name"]for entry in manifest["units"]]and len(layout["units"])==42,"exact ordered42-unit population")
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
    c.need(new_owners.keys()==old_owners.keys()==fresh["definitions"].keys(),"complete3950 core coverage")
    moved={name:{"before":old_owners[name],"after":new_owners[name]}for name in old_owners if old_owners[name]!=new_owners[name]}
    c.need(moved==layout["ownership_changes"],"complete exact ownership changes")
    fd=c.parse(c.read(pkg/"FRONTEND_DELTA.json")[0]);changes_by_name={row["name"]:row for row in fd["changes"]}
    c.need(len(changes_by_name)==len(fd["changes"])==2 and set(changes_by_name)=={"_rankn.py","_tensor.py"},"exact complete paired frontend changes")
    for name,pin in fd["before_modules"].items():
        key="client/heptatorch/"+name;body=parent[key];c.need(len(body)==pin["bytes"]and c.sha(body)==pin["sha256"],"paired frontend predecessor")
        if name in changes_by_name:
            row=changes_by_name[name];old=c.read(pkg/c.relative(row["old"]),row["old_pin"])[0];new=c.read(pkg/c.relative(row["new"]),row["new_pin"])[0]
            c.need(body==old and old!=new,"complete frontend inverse predecessor");body=new
        ast.parse(body);target=fd["after_modules"][name];c.need(len(body)==target["bytes"]and c.sha(body)==target["sha256"],"complete target frontend")
        output[key]=body
    c.need(fd["after_modules"]==idx["modules"]and len(idx["modules"])==13,"all13 joint modules")
    output["CLIENT_INPUTS.json"]=c.encoded(idx["modules"])
    c.need(set(output)==set(idx["source_outputs"])and len(output)==60,"exact60 target source/client/helper files")
    for name,pin in idx["source_outputs"].items():
        body=output[name];c.need(len(body)==pin["bytes"]and c.sha(body)==pin["sha256"],"complete qualified output: "+name)
    c.unchanged();out.mkdir(mode=0o700);produced={name:c.put(out/c.relative(name),body)for name,body in sorted(output.items())}
    _,units,summary=builder.check_sources(manifest,out/PREFIX,bind)
    external=sum(sum(x.decode()in parsed["imports"]for x in builder.CALL.findall(raw))for _,raw,parsed in units)
    c.need(summary["functions"]==3950 and len(units)==42 and external==32767 and builder.LIMITS==idx["limits"],"exact final census and original14limits")
    c.need({str(p.relative_to(out))for p in out.rglob("*")if p.is_file()}==set(output),"exact target membership after restore")
    for name,pin in produced.items():
        _,now=c.read(out/c.relative(name),pin);c.need(now==pin,"created source identity unchanged")
    c.unchanged()
    report={"schema":"heptatorch.rankn-f64-complex-joint.restore.r40.v1","status":"PASS_EXACT_60_FILE_JOINT_RECONSTRUCTION","source_files":44,"restored_files":60,"client_modules":13,"build_helpers":2,"functions":3950,"units":42,"external_calls":external,"headroom":1,"limits":builder.LIMITS,"whole_function_changes":6,"ownership_changes":moved,"full_inverse_matches_published_basis":True,"all_source_bytes_and_nine_physical_fields_unchanged":True,"basis_index_sha256":SOURCE_SHA,"input_sha256":a.inputs_sha256,"outputs":produced,"complete_frontend_inverse":True,"phases":phases,"compiler_executed":False,"full_pytorch_rewrite_complete":False}
    rp=c.put(out/"restore-report.json",c.encoded(report));print(c.encoded({"status":report["status"],"report":rp,"source_files":60,"external_calls":external}).decode(),end="",flush=True)
if __name__=="__main__":main()

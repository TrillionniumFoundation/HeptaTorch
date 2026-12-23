"""Restore the qualified complex fill implementation as one reversible whole-function change."""
import argparse,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).absolute().parent))
import public_common as c
PREFIX="tools/current_runtime/source/"
BASIS="tools/current_runtime/complex_rankn_alias64_r40_v1"
def main():
    c.guard();ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repository",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);ap.add_argument("--inputs-sha256",required=True)
    a=ap.parse_args();pkg=c.direct(Path(__file__).absolute().parent);repo=c.direct(a.repository);out=c.direct(a.output)
    basis=out.with_name(out.name+".basis");work=out.with_name(out.name+".work")
    c.need(all(not p.exists()for p in(out,basis,work))and out.parent.is_dir()and pkg not in out.parents,"absent outputs outside package")
    idx=c.index(pkg,a.inputs_sha256)
    for name,pin in idx["basis_resources"].items():c.read(repo/c.relative(name),pin)
    parent=c.parse(c.read(repo/BASIS/"INPUTS.json",idx["basis_index"])[0])
    c.need(len(parent["source_outputs"])==59,"entire published 59-file basis")
    c.unchanged();work.mkdir(mode=0o700)
    phase=c.phase(work,"restore-published-basis",[sys.executable,"-I","-S","-B",repo/BASIS/"restore.py","--repository",repo,"--output",basis,"--inputs-sha256",idx["basis_index"]["sha256"]],240)
    original={name:c.read(basis/c.relative(name),pin)[0]for name,pin in parent["source_outputs"].items()}
    builder=c.module(basis/"tools/current_runtime/build.py",parent["source_outputs"]["tools/current_runtime/build.py"],"fill_capacity_fixed_builder")
    def bind(path,digest):
        raw,_=c.read(path);c.need(c.sha(raw)==digest,"whole manifest input");return raw
    before_manifest=c.parse(original[PREFIX+"manifest.json"])
    raw,units,summary=builder.check_sources(before_manifest,basis/PREFIX,bind)
    parsed=builder.parse_source(raw)
    c.need(summary["functions"]==3941 and len(units)==42 and builder.LIMITS==idx["limits"],"qualified parent source and original limits")
    delta=c.parse(c.read(pkg/"SOURCE_DELTA.json",idx["files"]["SOURCE_DELTA.json"])[0])
    c.need(delta["name"]=="complex_fill_v1"and delta["changed_functions"]==1,"one complete function")
    old=c.read(pkg/"patch/old/complex_fill_v1.hepta",delta["old"])[0]
    new=c.read(pkg/"patch/new/complex_fill_v1.hepta",delta["new"])[0]
    c.need(parsed["definitions"][delta["name"]]==old and old!=new and old.splitlines()[0]==new.splitlines()[0],"exact original whole function and unchanged header")
    c.need(builder.CALL.findall(old)==builder.CALL.findall(new),"entire ordered call sequence unchanged")
    c.need(raw.count(old)==1,"unique original aggregate function")
    updated=raw.replace(old,new,1);fresh=builder.parse_source(updated)
    c.need(fresh["signatures"]==parsed["signatures"],"all signatures unchanged")
    c.need({name for name,body in fresh["definitions"].items()if body!=parsed["definitions"][name]}=={delta["name"]},"all other 3940 functions unchanged")
    c.need(updated.count(new)==1 and updated.replace(new,old,1)==raw,"complete aggregate inverse")
    owners=[(entry,data,tree)for entry,data,tree in units if delta["name"]in tree["definitions"]]
    c.need(len(owners)==1,"one exact source owner")
    entry,unit,tree=owners[0]
    c.need(entry["name"]==delta["owner"]and tree["definitions"][delta["name"]]==old and unit.count(old)==1,"original complete owner unit")
    changed_unit=unit.replace(old,new,1);new_tree=builder.parse_source(changed_unit,unit=True)
    c.need(new_tree["imports"]==tree["imports"]and new_tree["exports"]==tree["exports"]and new_tree["signatures"]==tree["signatures"],"owner ABI unchanged")
    c.need(changed_unit.count(new)==1 and changed_unit.replace(new,old,1)==unit,"whole owner inverse")
    output=dict(original);output[PREFIX+"runtime.hepta"]=updated
    output[PREFIX+entry["path"]]=changed_unit
    output[PREFIX+"manifest.json"]=c.read(pkg/"manifest.json",idx["source_outputs"][PREFIX+"manifest.json"])[0]
    c.need({name for name in original if original[name]!=output[name]}=={PREFIX+"runtime.hepta",PREFIX+"manifest.json",PREFIX+entry["path"]},"exact three-file source delta")
    c.need(set(output)==set(idx["source_outputs"])and len(output)==59,"complete target population")
    for name,pin in idx["source_outputs"].items():
        data=output[name];c.need(len(data)==pin["bytes"]and c.sha(data)==pin["sha256"],"exact complete target "+name)
    c.unchanged();out.mkdir(mode=0o700)
    products={name:c.put(out/c.relative(name),data)for name,data in sorted(output.items())}
    manifest=c.parse(output[PREFIX+"manifest.json"]);_,final_units,final_summary=builder.check_sources(manifest,out/PREFIX,bind)
    calls=sum(sum(x.decode()in tree["imports"]for x in builder.CALL.findall(data))for _,data,tree in final_units)
    c.need(final_summary["functions"]==3941 and len(final_units)==42 and calls==32687 and builder.LIMITS==idx["limits"],"complete final source and unchanged limits")
    c.need({str(p.relative_to(out))for p in out.rglob("*")if p.is_file()}==set(products),"exact created membership")
    for name,pin in products.items():c.need(c.read(out/c.relative(name),pin)[1]==pin,"written source identity unchanged")
    c.unchanged()
    report={"schema":"heptatorch.complex-fill-capacity72.restore.r40.v1","status":"PASS_ONE_FUNCTION_COMPLEX_FILL_CAPACITY_SOURCE","restored_files":59,"source_files":44,"client_modules":13,"build_helpers":2,"functions":3941,"units":42,"external_calls":calls,"remaining_call_capacity":81,"whole_function_changes":1,"all_other_3940_functions_unchanged":True,"complete_aggregate_and_owner_inverse":True,"all_input_bytes_and_nine_physical_fields_unchanged":True,"limits":builder.LIMITS,"phase":phase,"products":products,"compiler_executed":False,"full_pytorch_rewrite_complete":False}
    rp=c.put(out/"restore-report.json",c.encoded(report));print(c.encoded({"status":report["status"],"report":rp}).decode(),end="",flush=True)
if __name__=="__main__":main()

"""Restore the published 59-file F64 basis and deterministically reproduce its 42-unit placement."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).absolute().parent))
import public_common as c
UNION="tools/current_runtime/rankn_empty_untracked_nograd_union20_r40_v2"
AUDIT="tools/current_runtime/rankn_two_pass_audit8_delta_r40_v1"
PREFIX="tools/current_runtime/source/"
def main():
    c.guard()
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repository",type=Path,required=True);ap.add_argument("--output",type=Path,required=True)
    ap.add_argument("--inputs-sha256",required=True)
    a=ap.parse_args();pkg=c.direct(Path(__file__).absolute().parent);repo=c.direct(a.repository);out=c.direct(a.output);work=out.with_name(out.name+".work")
    c.need(not out.exists()and not work.exists()and out.parent.is_dir()and pkg not in out.parents and pkg not in work.parents,"absent outputs outside package")
    idx=c.index(pkg,a.inputs_sha256)
    for name,pin in idx["repository_inputs"].items():c.read(repo/c.relative(name),pin)
    c.unchanged();work.mkdir(mode=0o700);(work/"parent").mkdir()
    python=[sys.executable,"-I","-S","-B"];phases=[]
    phases.append(c.phase(work,"restore-published-union",python+[repo/UNION/"restore.py","--index","SOURCE_INDEX.json","--index-sha256",idx["union_source_index"]["sha256"],"--output",work/"union"],180))
    phases.append(c.phase(work,"apply-published-audit8",python+[repo/AUDIT/"apply_delta.py","--base",work/"union","--output",work/"parent/candidate","--contract-sha256",idx["audit8_contract"]["sha256"]],180))
    parent=work/"parent/candidate"
    for name,pin in idx["basis_outputs"].items():c.read(parent/c.relative(name),pin)
    c.need({str(p.relative_to(parent))for p in parent.rglob("*")if p.is_file()}==set(idx["basis_outputs"]),"all59 published basis files")
    code=c.read(pkg/"placement.py",idx["files"]["placement.py"])[0]
    query=c.parse(c.read(pkg/"placement-input.json",idx["files"]["placement-input.json"])[0])
    c.need(query["driver_source"].encode()==code,"unchanged original placement controller")
    original=dict(query);query["parent"]=str(work/"parent");query["output"]=str(work/"placement")
    c.need({k:v for k,v in query.items()if k not in("parent","output")}=={k:v for k,v in original.items()if k not in("parent","output")},"only placement paths rebound")
    qp=c.put(work/"placement-input.json",c.encoded(query))
    phases.append(c.phase(work,"reproduce-original-placement",python+[pkg/"invoke_json.py","--program",pkg/"placement.py","--program-sha256",idx["files"]["placement.py"]["sha256"],"--input",work/"placement-input.json","--input-sha256",qp["sha256"]],180))
    placed=work/"placement/candidate"
    c.read(work/"placement/owner-plan.json",idx["owner_plan"])
    pr=c.parse(c.read(work/"placement/report.json")[0])
    c.need(pr["runtime_unchanged"]and pr["functions"]==3941 and pr["units"]==42 and pr["external_calls_before"]==32759 and pr["external_calls_after"]==32712 and pr["saved_external_calls"]==47,"fixed original placement result")
    data={}
    for name,pin in idx["source_outputs"].items():
        path=placed/c.relative(name)if name.startswith("tools/")else parent/c.relative(name)
        data[name]=c.read(path,pin)[0]
    c.need(len(data)==60 and {str(p.relative_to(placed))for p in placed.rglob("*")if p.is_file()}=={n for n in data if n.startswith("tools/")},"exact60 output files and46 placed source/helper files")
    c.need(data[PREFIX+"runtime.hepta"]==c.read(parent/PREFIX/"runtime.hepta",idx["basis_outputs"][PREFIX+"runtime.hepta"])[0],"whole runtime byte unchanged")
    builder=c.module(placed/"tools/current_runtime/build.py",idx["source_outputs"]["tools/current_runtime/build.py"],"capacity_fixed_builder")
    def bind(path,digest):
        raw,_=c.read(path);c.need(c.sha(raw)==digest,"manifest source identity");return raw
    runtime,units,summary=builder.check_sources(c.parse(data[PREFIX+"manifest.json"]),placed/PREFIX,bind)
    c.need(builder.LIMITS==idx["limits"]and summary["functions"]==3941 and len(units)==42,"same14 compiler limits and complete3941/42 source")
    external=sum(sum(x.decode()in parsed["imports"]for x in builder.CALL.findall(raw))for _,raw,parsed in units)
    c.need(external==32712,"source external calls32712")
    c.unchanged();out.mkdir(mode=0o700)
    pins={name:c.put(out/c.relative(name),raw)for name,raw in sorted(data.items())}
    c.need({str(p.relative_to(out))for p in out.rglob("*")if p.is_file()}==set(data),"exact60 restored membership")
    for name,pin in pins.items():
        _,now=c.read(out/c.relative(name),pin);c.need(now==pin,"created source identity")
    c.unchanged()
    report={"schema":"heptatorch.f64-numeric-capacity.restore.r40.v1","status":"PASS_EXACT_60_FILE_CAPACITY_RECONSTRUCTION","files":60,"native_source_files":44,"client_modules":13,"build_helpers":2,"client_index":1,"functions":3941,"units":42,"external_calls_before":32759,"external_calls_after":32712,"saved_external_calls":47,"headroom":56,"whole_runtime_and_all_function_bodies_unchanged":True,"original_placement_controller_unchanged":True,"owner_plan_byte_identical":True,"only_placement_parent_output_paths_rebound":True,"all_input_bytes_and_nine_physical_fields_unchanged":True,"limits":idx["limits"],"phases":phases,"outputs":pins,"compiler_executed":False,"torch_executed":False,"full_pytorch_rewrite_complete":False}
    rp=c.put(out/"restore-report.json",c.encoded(report))
    print(c.encoded({"status":report["status"],"report":rp,"files":60,"external_calls":32712}).decode(),end="",flush=True)
if __name__=="__main__":main()

#!/usr/bin/env python3
"""Read all original F64 SGD source versions and original 32-case records."""
import argparse, collections, hashlib, importlib.util, json, re, sys
from pathlib import Path
def need(c, msg):
    if not c: raise ValueError(msg)
def pin(b):
    if isinstance(b,str): b=b.encode()
    return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
PATTERN=r"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n"
def functions(raw):
    text=raw.decode() if isinstance(raw,bytes) else raw
    ms=list(re.finditer(PATTERN,text,re.M))
    out={m[1]:m[0] for m in ms}
    need(len(out)==len(ms)==len(re.findall(r"^fn ",text,re.M)),"complete unique functions")
    return out
def graph(before,after):
    ar={n:(len(re.match(r"^fn \w+\(([^)]*)\)",b)[1].split(",")) if re.match(r"^fn \w+\(([^)]*)\)",b)[1] else 0) for n,b in after.items()}
    edges={n:set() for n in after}; ext=set(); oldext=set()
    for n,b in after.items():
        for m in re.finditer(r'\bcall\(([^\n)]*)\) \{"function":"(\w+)"\}',b):
            count=len(m[1].split(",")) if m[1] else 0
            if m[2] in after:
                need(ar[m[2]]==count,("arity",n,m[2]))
                edges[n].add(m[2])
            else: ext.add((m[2],count))
    for b in before.values():
        for m in re.finditer(r'\bcall\(([^\n)]*)\) \{"function":"(\w+)"\}',b):
            if m[2] not in before: oldext.add((m[2],len(m[1].split(",")) if m[1] else 0))
    need(ext==oldext,"external ABI unchanged")
    active=set();done=set()
    def walk(n):
        need(n not in active,("cycle",n))
        if n in done:return
        active.add(n)
        for t in edges[n]:walk(t)
        active.remove(n);done.add(n)
    for n in edges:walk(n)
    return {"functions":len(after),"internal_edges":sum(map(len,edges.values())),"external_signatures":sorted([list(x) for x in ext]),"acyclic":True}
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--root",type=Path,required=True);ap.add_argument("--output",type=Path,required=True)
    a=ap.parse_args();need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and __debug__,"real isolated Python")
    root=a.root.resolve();work=root/"f64_sgd_work";repo=root/"HeptaTorch"; inputs={}
    def read(p):
        b=p.read_bytes();inputs[str(p)]=pin(b);return b
    aggs={};details=[]
    for version,changed in (("source2975-v1",("command_argument","sgd")),("source2976-v2",("command_argument","sgd")),("source2977-v3",("f64ad_step",))):
        base=work/version;b=read(base/"aggregate.hepta");rec=json.loads(read(base/"source-admission.json"));delta=read(base/"complete-delta.hepta")
        need(pin(b)==rec["source"],("exact original aggregate",version));fs=functions(b);need(len(fs)==rec["functions"],"count")
        need(rec["changed_functions"]==list(changed),"changed names")
        added=rec["added_functions"];tail="".join(fs[n] for n in added);text=b.decode();need(text.endswith(tail),"exact appended tail")
        recovered=text[:-len(tail)]; old={}
        for n in changed:
            alias=("f64clone_seed_previous_" if version=="source2977-v3" else "f64sgd2971_previous_")+n
            old[n]=fs[alias].replace("fn "+alias+"(","fn "+n+"(",1)
            need(recovered.count(fs[n])==1,"unique full replacement")
            recovered=recovered.replace(fs[n],old[n],1)
        need(pin(recovered)==rec["parent"],"exact whole parent inverse")
        bf=functions(recovered)
        need({n for n in bf if fs[n]!=bf[n]}==set(changed),"all and only originals changed")
        need(set(fs)-set(bf)==set(added),"all and only added functions")
        df=functions(delta)
        need(all(fs[n]==body for n,body in df.items()),"every entire delta function")
        if version=="source2977-v3":
            need(recovered.encode()==aggs["source2976-v2"],"2977 exact 2976 parent")
            original=read(base/"original-function.hepta");need(original.decode()==old["f64ad_step"],"entire original step")
        else:
            need(pin(recovered)=={"bytes":9709380,"sha256":"e5678a0dce4cf6c7d7db67fc0b369532eab7b779233ff9f4208365e573a540fa"},"exact original 2971")
        details.append({"version":version,"aggregate":pin(b),"delta":pin(delta),"parent":pin(recovered),"changed":list(changed),"added":added,"whole_inverse":True,"graph":graph(bf,fs)})
        aggs[version]=b
        if version=="source2976-v2": original_parent=recovered.encode()
    f75=functions(aggs["source2975-v1"]);f76=functions(aggs["source2976-v2"]);f77=functions(aggs["source2977-v3"])
    need(set(f76)-set(f75)=={"f64sgd2971_value"},"2976 only value function added")
    need({n for n in f75 if f75[n]!=f76[n]}=={"f64sgd2971_step"},"2976 only original step body differs")
    compose=repo/"tools/current_runtime/f64_sgd_lowrank_v1/compose.py"
    c=read(compose);need(pin(c)=={"bytes":13065,"sha256":"00de75e56b9fcd43e9e6eb6cedfd551a7a3b79040a68057bb0f8155922ec244c"},"exact observed production composer")
    dsl=read(repo/"tools/current_runtime/f64_unary_input_matmul_ad_v1/basis-hia-dsl.py")
    need(pin(dsl)["sha256"]=="22d882f38c00fed7d62746eb9d5c7f59826d900a4ba9f0cd84e7d7998a7c1e77","exact emitter")
    spec=importlib.util.spec_from_file_location("f64sgd_original_production",compose);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    rebuilt,dd,rr=m.generate(original_parent)
    need(rebuilt.encode()==aggs["source2976-v2"],"original production emits complete exact 2976")
    need(dd.encode()==(work/"source2976-v2/complete-delta.hepta").read_bytes(),"complete emitted delta")
    cases_raw=read(repo/"tests/typed_training_optimizer_application_v1/cases.json")
    need(pin(cases_raw)=={"bytes":12759,"sha256":"ca522b8d24b96d0fee3f01fd2d5fb7c5ed7fb450954ec517c76d25024cec5485"},"case population original")
    driver=read(repo/"tests/typed_training_optimizer_application_v1/run.py")
    native_raw=read(work/"native2975-application32-v1/report.json");n=json.loads(native_raw)
    ref_raw=read(work/"reference32-v1/report.json");r=json.loads(ref_raw);cases=json.loads(cases_raw)["cases"]
    need(pin(native_raw)=={"bytes":4189856,"sha256":"5b712f17af1dab5e275ab3448acfdf83959e8be6a8aaceba2c5be93695f9f7b0"},"original full native report")
    need(pin(ref_raw)=={"bytes":610241,"sha256":"b5f93bdf2df4e4aaa0b81daca0f6d90eb54cc0229a518d4be4e2cdb3e4efe0a0"},"original full reference")
    need(len(cases)==n["cases"]==n["full_population"]==r["cases"]==len(n["rows"])==len(r["rows"])==32,"whole original32")
    need(n["case_source"]==r["case_source"]==pin(cases_raw) and n["fixed_reference"]==pin(ref_raw),"cases and reference binding")
    need(n["source"]==pin(aggs["source2975-v1"]),"native actual2975 only")
    need([x["name"] for x in cases]==[x["name"] for x in n["rows"]]==[x["name"] for x in r["rows"]],"same literal case ordering")
    need(n["selected_indices"]==list(range(32)),"all original indices")
    failed=[x["name"] for x in n["rows"] if x["status"]!="PASS"];need(failed==n["failed"],"failure census")
    need(len(failed)==26 and n["status"]=="FAIL" and r["status"]=="PASS","preserve original outcomes")
    need(all(x["status"]=="PASS" for x in r["rows"]),"reference row status")
    need(len(r["provenance"]["checks"])==11 and all(r["provenance"]["checks"].values()),"original reported11")
    diffs=collections.Counter();contexts=collections.Counter()
    rows=[]
    for x in n["rows"]:
        need(x["error"] is None and x["native_exit_code"]==0 and "finish_error" not in x,"original native process outcomes")
        need((x["status"]=="PASS") == (not bool(x["differences"])),"reported differences unchanged")
        for d in x["differences"]:diffs[d.get("field","<object>")]+=1;contexts[d["context"]]+=1
        rows.append({k:x[k] for k in ("name","status","phase","frames","complete_owner_endpoints","actual_native_pid","native_exit_code","differences")})
    need(sum(x["frames"] for x in n["rows"])==n["frames"]==4138,"all frames")
    need(sum(x["complete_owner_endpoints"] for x in n["rows"])==n["complete_owner_endpoints"]==8276,"all Owner endpoints")
    oracle_path=root/"reference-fixed215-v2/source/tests/pytorch_oracle.py";oracle=read(oracle_path);need(pin(oracle)==r["original_oracle"],"whole original oracle")
    lock=read(root/"reference-fixed215-v2/source/compatibility/pytorch-oracle-lock.json");need(pin(lock)["sha256"]==r["provenance"]["lock_sha256"],"whole original lock")
    for p,expected in list(inputs.items()):need(pin(Path(p).read_bytes())==expected,"all original input bytes remain exact")
    report={"schema":"heptatorch.f64-sgd-original2975-2977-complete-source-audit.v1","status":"PASS_SOURCE_INVERSES_AND_ORIGINAL_RECORD_PRESERVATION","source_versions":details,"original_producer_regenerated2976":True,"source2975_to2976_changed":["f64sgd2971_step"],"source2975_to2976_added":["f64sgd2971_value"],"original_native":{"status":"FAIL","cases":32,"passed":6,"failed":26,"frames":4138,"complete_owner_endpoints":8276,"report":pin(native_raw),"native":n["native"],"difference_fields":dict(diffs),"complete_differences":rows},"original_reference":{"report":pin(ref_raw),"reported_original11":True,"new_Torch_executed":False,"original_PID_argv_or_whole_installation_custody_claimed":False,"scope":"This original report has no worker receipt or full installation before/after inventory. Preserve it as observed; no stronger custody or current-image qualification is inferred."},"driver_observed_now":pin(driver),"driver_original_report_binds_self_source":False,"inputs":inputs,"native_executed":False,"Torch_imported":"torch" in sys.modules,"qualification_transferred":False,"full_pytorch_rewrite_complete":False}
    need(not report["Torch_imported"],"no Torch")
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open("x") as f:json.dump(report,f,sort_keys=True,indent=2);f.write("\n")
    print(json.dumps({"status":report["status"],"versions":3,"native32":"FAIL26_PASS6","difference_fields":dict(diffs),"report":pin(a.output.read_bytes())}),flush=True)
if __name__=="__main__":main()

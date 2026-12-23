"""Verify the preserved 40 case observations and all160 old/new complete wire-stream pairs."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).absolute().parent))
import public_common as c
def main():
    c.guard();ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--evidence",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);ap.add_argument("--inputs-sha256",required=True)
    a=ap.parse_args();pkg=c.direct(Path(__file__).absolute().parent);idx=c.index(pkg,a.inputs_sha256);root=c.direct(a.evidence);out=c.direct(a.output)
    c.need(not out.exists()and out.parent.is_dir(),"absent evidence-verification output")
    def obj(p):return c.parse(c.read(p)[0])
    def equal(a,b):
        ab,ap=c.read(a);bb,bp=c.read(b);c.need(ab==bb,"whole preserved bytes differ: "+str(a))
        return{"old":ap,"new":bp,"equal":True}
    original=obj(root/"old32/report.json");fresh=obj(root/"new32/report.json");old8=obj(root/"old8/report.json");new8=obj(root/"new8/report.json")
    c.need(original["passed"]==fresh["passed"]==20 and original["lifetime_passed"]==fresh["lifetime_passed"]==32 and original["failed"]==fresh["failed"]==12,"unchanged20/12 semantics and32 lifetime")
    c.need(old8["passed"]==new8["passed"]==8 and old8["rows"]==new8["rows"],"unchanged8case result")
    c.need(original["all_wire_equal"]and fresh["all_wire_equal"]and old8["all_wire_replay_equal"]and new8["all_wire_replay_equal"],"all original replay qualifications")
    cases=[];pairs=[];semantic_pairs=wire_pairs=0
    for oldname,newname,count,names in(("old32","new32",32,("observation.json","lifetime.json")),("old8","new8",8,("result.json",))):
        old=root/oldname;new=root/newname
        ids=sorted(p.name for p in(old/"cases").iterdir())
        c.need(ids==sorted(p.name for p in(new/"cases").iterdir())and len(ids)==count,"complete fixed case populations")
        for cid in ids:
            row={"case_id":cid,"population":count,"semantic_and_lifetime":[],"wire":[],"transports":[]}
            for name in names:
                row["semantic_and_lifetime"].append(equal(old/"cases"/cid/name,new/"cases"/cid/name));semantic_pairs+=1
            for mode in("native","replay"):
                for name in("requests.frames.bin","responses.frames.bin"):
                    row["wire"].append(equal(old/"cases"/cid/mode/name,new/"cases"/cid/mode/name));wire_pairs+=1
                for path in(old,new):
                    tr=obj(path/"cases"/cid/mode/"transport.json")
                    c.need(tr["clean_eof"]and tr["exit_code"]==0,"original native/replay clean termination")
                    row["transports"].append({"clean_eof":True,"exit_code":0})
            cases.append(row)
        pairs.append(equal(old/"source.py",new/"source.py"))
        oldmods=sorted((old/"client/heptatorch").glob("*.py"));newmods=sorted((new/"client/heptatorch").glob("*.py"))
        c.need([p.name for p in oldmods]==[p.name for p in newmods]and len(oldmods)==13,"exact13 original paired modules")
        for a,b in zip(oldmods,newmods):pairs.append(equal(a,b))
    for name in("case-results.jsonl","differences.json"):pairs.append(equal(root/"old32"/name,root/"new32"/name))
    c.read(root/"new32/differences.json",idx["unchanged_differences"])
    pairs.append(equal(root/"old8/PLAN.json",root/"new8/PLAN.json"))
    qa=obj(root/"old32/case-qualification.json");qb=obj(root/"new32/case-qualification.json")
    c.need(len(qa)==len(qb)==32,"all32 qualifications")
    for x,y in zip(qa,qb):c.need(set(x)==set(y)and all(x[k]==y[k]for k in x if k!="transport"),"original qualification fields unchanged")
    for oldname,newname,name in(("old32","new32","request-input.json"),("old8","new8","request.json")):
        a=obj(root/oldname/name);b=obj(root/newname/name);a.pop("output");b.pop("output");a["profile"].pop("products");b["profile"].pop("products")
        c.need(a==b,"only original output/products changed")
    c.need(len(cases)==40 and semantic_pairs==72 and wire_pairs==160,"complete byte comparison counts")
    c.unchanged();out.mkdir(mode=0o700);cp=c.put(out/"case-comparisons.json",c.encoded(cases));pp=c.put(out/"source-client-comparisons.json",c.encoded(pairs))
    report={"schema":"heptatorch.f64-numeric-capacity.preserved-evidence-check.r40.v1","status":"PASS_PRESERVED_CAPACITY_REGRESSION_EVIDENCE","case_observations":40,"semantic_and_lifetime_file_pairs":72,"old_new_native_and_replay_stream_pairs":160,"original32_semantic_passed":20,"original32_existing_semantic_failures":12,"original32_lifetime_passed":32,"original8_passed":8,"complete_differences_bytes_unchanged":True,"original_controllers_and_all13_client_modules_unchanged":True,"all_read_bytes_and_nine_fields_unchanged":True,"case_comparisons":cp,"source_client_comparisons":pp,"native_program_executed_this_check":False,"torch_executed_this_check":False,"added_semantic_coverage":False,"full_pytorch_rewrite_complete":False}
    rp=c.put(out/"report.json",c.encoded(report));print(c.encoded({"status":report["status"],"report":rp,"cases":40,"stream_pairs":160}).decode(),end="",flush=True)
if __name__=="__main__":main()

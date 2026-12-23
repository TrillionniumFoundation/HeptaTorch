"""Check all preserved fixed32/fixed8 observations and complete native/replay streams."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).absolute().parent))
import public_common as c
def verify(root,reference,other=None):
    def obj(p):return c.parse(c.read(p)[0])
    native=root/"native32";multi=root/"multiview8"
    n=obj(native/"report.json");m=obj(multi/"report.json")
    c.need(n["passed"]==n["semantic_equal"]==n["lifetime_passed"]==32 and n["all_wire_equal"],"all32 semantics/lifetimes/replays")
    c.need(m["passed"]==8 and m["all_wire_replay_equal"],"all8 multiview contracts/replays")
    c.need(c.read(native/"case-results.jsonl")[0]==c.read(reference)[0],"complete actual32 bytes equal fixed Torch reference")
    c.need(c.read(native/"differences.json")[0]==b"[]\n","no discarded differences")
    refs=[json.loads(line)for line in c.read(reference)[0].splitlines()];byid={v["case_id"]:v for v in refs}
    c.need(len(refs)==len(byid)==32,"unique fixed32 population")
    rows=[];streams=0;cross=0
    for directory,count in((native,32),(multi,8)):
        ids=sorted(p.name for p in(directory/"cases").iterdir());c.need(len(ids)==count,"complete case population")
        if count==32:c.need(set(ids)==set(byid),"exact fixed32 identities")
        for cid in ids:
            case=directory/"cases"/cid;row={"population":count,"case_id":cid}
            if count==32:
                c.need(obj(case/"observation.json")==byid[cid],"all actual observation fields")
                life=obj(case/"lifetime.json");c.need(life["status"]=="PASS"and life["audit_before"]and life["audit_after"],"complete lifetime audits")
                c.need(all(v["status"]==1 for v in life["revoked"]),"revoked owned references")
            else:
                result=obj(case/"result.json");c.need(result["semantic_lifetime"]=="PASS"and result["wire_replay"]and result["clean_native_and_replay_termination"],"all multiview semantics")
            for mode in("native","replay"):
                tr=obj(case/mode/"transport.json");c.need(tr["clean_eof"]and tr["exit_code"]==0,"clean native/replay termination")
            for name in("requests.frames.bin","responses.frames.bin"):
                left,lp=c.read(case/"native"/name);right,rp=c.read(case/"replay"/name);c.need(left==right,"complete native/replay bytes");streams+=1
                if other:
                    target=other/directory.name/"cases"/cid
                    for mode in("native","replay"):
                        old,_=c.read(target/mode/name);fresh,_=c.read(case/mode/name);c.need(old==fresh,"whole archived/fresh wire bytes");cross+=1
            rows.append(row)
    c.need(len(rows)==40 and streams==80 and(not other or cross==160),"exact whole-stream comparison counts")
    return {"cases":40,"semantic32":32,"lifetime32":32,"multiview8":8,"native_and_replay_sessions":80,"native_replay_stream_pairs":streams,"archived_fresh_stream_pairs":cross,"rows":rows}
def main():
    c.guard();ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--evidence",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);ap.add_argument("--inputs-sha256",required=True);ap.add_argument("--fresh",type=Path)
    a=ap.parse_args();pkg=c.direct(Path(__file__).absolute().parent);idx=c.index(pkg,a.inputs_sha256);root=c.direct(a.evidence);out=c.direct(a.output);c.need(not out.exists()and out.parent.is_dir(),"absent output")
    for name,pin in idx["evidence_reports"].items():c.read(root/c.relative(name),pin)
    ref=root/"torch-reference32/case-results.jsonl";c.read(ref,idx["reference_decoded"])
    old=c.parse(c.read(root/"baseline32/report.json")[0]);c.need(old["passed"]==20 and old["failed"]==12,"preserved baseline20/12")
    original=verify(root,ref)
    fresh=verify(c.direct(a.fresh),ref,root)if a.fresh else None
    for name in("numeric-v1","numeric-v2","numeric-v3","numeric-v4"):c.need((root/"failed"/name/"controller.py").is_file()and(root/"failed"/name/"request.json").is_file(),"preserved failed source attempt")
    c.unchanged();out.mkdir(mode=0o700);rp=c.put(out/"report.json",c.encoded({"schema":"heptatorch.f64-rankn-numeric32.evidence-comparison.r40.v1","status":"PASS_COMPLETE_FIXED32_8_EVIDENCE_AND_FRESH_COMPARISON"if fresh else"PASS_COMPLETE_FIXED32_8_PRESERVED_EVIDENCE","preserved":original,"fresh":fresh,"closed_fixed_tracked_f64_cases":12,"all_failed_attempts_preserved":True,"all_read_bytes_and_nine_fields_unchanged":True,"native_executed_by_this_checker":False,"torch_executed_by_this_checker":False,"full_pytorch_rewrite_complete":False}));print(c.encoded({"report":rp,"preserved_cases":40,"fresh_cases":40 if fresh else 0}).decode(),end="",flush=True)
if __name__=="__main__":main()

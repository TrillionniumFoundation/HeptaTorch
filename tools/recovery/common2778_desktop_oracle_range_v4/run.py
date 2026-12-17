"""Fixed five missing ranges; all prior195 successes and all failures remain intact."""
import argparse,hashlib,importlib.util,json,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
PREVIOUS=Path("/tmp/HeptaTorch-common2778-desktop-range-source-v3")
OUTPUT=Path("/tmp/HeptaTorch-common2778-desktop-oracle-inputs-v4")
PINS={
 "run.py":(4971,"1c56ff2a4be1da6de9e70449e02717bbbda6d94a923ac2188a90141d3bbc883b"),
 "recovery.py":(14442,"f09a32003b6a07787a3ab38727da50e164845335d3cd09837d6221721923a5d2"),
 "original-range.py":(13975,"510e73ce85bf55589c3f48df738630af59af54eef9d21538c3989f117f2bbf70"),
 "check.py":(7370,"56825855597121d8ccca6de31f3034e0a6559f96e774d5acbe7af02d8eabc9aa")}
STATUS="PASS_COMPLETE_V3_RECOVERY_INVERSE_AND_FIXED_FIVE_RANGE_CONTROLS"
def need(ok,message):
    if not ok:raise ValueError(message)
def load(path,name):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def source_paths():
    return [HERE/n for n in ("run.py","recovery.py","prior.py","original-range.py","check.py")]+[PREVIOUS/n for n in PINS]+[PREVIOUS/"source-check/report.json"]
def load_base():
    for name,(size,sha) in PINS.items():
        raw=(PREVIOUS/name).read_bytes()
        need(len(raw)==size and hashlib.sha256(raw).hexdigest()==sha,"entire frozen actual v3 producer")
    need((HERE/"original-range.py").read_bytes()==(PREVIOUS/"original-range.py").read_bytes(),"whole original v2 HTTP producer retained")
    previous=load(PREVIOUS/"run.py","whole_previous_actual_range_driver_v3")
    old,old_recovery,old_proof=previous.load_base()
    raw=(PREVIOUS/"original-range.py").read_bytes();text=raw.decode()
    for row in old_proof["changes"]:
        need(text.count(row["before"])==1,"one original v3 supervision derivation");text=text.replace(row["before"],row["after"])
    need(hashlib.sha256(text.encode()).hexdigest()==old_proof["effective_sha256"],"whole previously verified actual v3 supervisor")
    edits=[("timeout_seconds=7200))","timeout_seconds=900))"),
           ("receipt=module.execute(argv,directory,7200,cwd=output)","receipt=module.execute(argv,directory,900,cwd=output)")]
    current=text
    for a,b in edits:
        need(current.count(a)==1 and b not in current,"one explicit finite final-five deadline")
        current=current.replace(a,b)
    inverse=current
    for a,b in reversed(edits):inverse=inverse.replace(b,a)
    need(inverse==text,"whole actual W3 supervisor inverse")
    base=types.ModuleType("complete_original_range_supervisor_fixed_five")
    base.__file__=str(HERE/"run.py")
    exec(compile(current,str(PREVIOUS/"original-range.py")+":finite-five-v4","exec",dont_inherit=True,optimize=0),base.__dict__)
    base.WORKERS=5
    base.PROFILE=dict(old.PROFILE,schema="heptatorch.common2778.final-five-range.resources.v4",
        parent_deadline_seconds=900,workers=5,retained_v2_successful_parts=38,
        reused_complete_v3_ranges=195,maximum_new_request_count=10,missing_original_indices=[68,155,168,180,187],
        basis=dict(actual_W3_worker_seconds=1237.8848719061352,actual_W3_completed_ranges=195,
            actual_W3_terminal_failures=5,actual_W3_retries=29,actual_W3_failed_attempts=34,
            maximum_new_network_bytes=10*(1<<20),finite_network_phase_seconds=900,
            old_failed_W2_and_W3_preserved=True))
    maker=load(HERE/"recovery.py","whole_final_five_recovery_specialization")
    recovery,prior,recovery_proof=maker.build(base,old_recovery)
    proof=dict(schema="heptatorch.common2778.final-five.whole-source-inverses.v4",
        complete_actual_v3_supervisor_inverse=True,previous_v3_proof=old_proof,
        previous_effective_sha256=old_proof["effective_sha256"],
        current_effective_sha256=hashlib.sha256(current.encode()).hexdigest(),
        supervision_changes=edits,complete_actual_v3_recovery_inverse=recovery_proof,
        original_profile=old.PROFILE,explicit_final_five_profile=base.PROFILE,
        original_HTTP_URL_ETag_Range_length_and_45second_socket_unchanged=True,
        original_installation_and_numerical_deadlines_unchanged=True)
    base._PRIOR=prior
    return base,recovery,proof
def prior_controls(prior):
    summary=dict(expected_parts=200,retry_requests=29,reused_prior_successes=38,expected_new_ranges=162,
       max_new_attempts_per_missing_part=2,original_failed_v2_preserved=True,
       rows=[dict(index=i) for i in sorted(prior.COMPLETE)],
       failures=[dict(index=i,type="ValueError" if i in (155,168) else "TimeoutError",
                     error="range reached EOF at exact requested length" if i in (155,168) else "The read operation timed out")
                 for i in sorted(prior.FAILED)],all_attempt_failures={str(i):{} for i in range(34)})
    need(set(prior.metadata(summary))==prior.COMPLETE,"complete exact195 source fixture")
    result=[]
    import copy
    for name,change in (
       ("missing-original-success",lambda x:x["rows"].pop()),
       ("unlisted-failed-index",lambda x:x["failures"][0].update(index=69)),
       ("identity-failure-never-retried",lambda x:x["failures"][0].update(type="ValueError",error="changed ETag")),
       ("omitted-old-attempt",lambda x:x["all_attempt_failures"].pop("0"))):
        bad=copy.deepcopy(summary);change(bad)
        try:prior.metadata(bad)
        except ValueError as e:result.append(dict(name=name,status="EXPECTED_REJECTION",error=str(e)))
        else:raise ValueError("bad old failure metadata admitted")
    return result
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);m=p.add_mutually_exclusive_group(required=True)
    m.add_argument("--execute",action="store_true");m.add_argument("--worker",action="store_true")
    p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    need(a.output.absolute()==OUTPUT,"one fresh explicit finite-five namespace")
    b,r,proof=load_base()
    def inputs():
        rows=r.prepare_inputs(HERE,a.output,b,proof)
        rows.update({str(p):b.identity(p) for p in source_paths()})
        previous,_=r.read(r.PRIOR/"failure.json",b)
        rows.update(previous["source_inputs"])
        return rows
    b.EXTRA_SOURCE_INPUTS=inputs
    b.VERIFY_PRIOR_CENSUS=lambda:r.verify_prior(a.output,b)
    if a.worker:r.worker(a.output,b)
    else:
        check=json.loads((HERE/"source-check/report.json").read_bytes())
        need(check["status"]==STATUS and check["HTTP_requests"]==0 and len(check["prior_failure_controls"])==4,
             "actual full inverse and refusal controls before bounded new GETs")
        for path,pin in check["source_inputs"].items():need(b.identity(Path(path))==pin,"complete actual tested source unchanged")
        b.execute(a.output)
if __name__=="__main__":main()

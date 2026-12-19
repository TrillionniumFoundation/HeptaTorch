#!/usr/bin/env python3
"""Complete saved public MSE replay and fixed-Torch comparison; no execution."""
import argparse,hashlib,importlib.util,json,math,stat,struct,sys
from pathlib import Path
SOURCE={'bytes': 11677464, 'sha256': '5b59a4533856cb19be23f712406b87d8c45028aec45e3ae0cf0962bd15ca36ae'}
NATIVE={'bytes': 13201408, 'sha256': 'a2141e495b2f597e30d77a7fb70045fae51114ffa8a92926d7622ef7973b2796'}
REF_MANIFEST={"bytes":4133,"sha256":"35ecac0e9f1dc62dea1ac60ee10bdd2f786fbc0f3b97e4b13608063723d6f566"}
NATIVE_MANIFEST={'bytes': 58327, 'sha256': '73fff32a3c99c00fafde474a317b5ab457953a2a632c9a6e3f54eab53865fc7e'}
CANDIDATE_READY=True
FIELDS=("dtype","element_size","shape","strides","numel","storage_bytes","storage_offset","version","requires_grad","is_leaf","retains_grad","logical_hex")
BAD=("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup","resource_violation")
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,"ordinary complete input")
    b=p.read_bytes();z=p.lstat()
    need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input")
    return b
def module(p,name):
    s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def save(p,d):
    with p.open("x") as f:f.write(json.dumps(d,sort_keys=True,indent=2,allow_nan=False)+"\n")
def frames(raw,magic):
    rows=[];at=0
    while at<len(raw):
        need(at+16<=len(raw),"whole header");tag,n=struct.unpack_from("<8sQ",raw,at)
        need(tag==magic and 32<=n<=1<<20 and at+16+n<=len(raw),"whole bounded frame")
        rows.append(raw[at:at+16+n]);at+=16+n
    need(at==len(raw),"all bytes consumed")
    return rows
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated pure replay")
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for n in ("reference-root","native-root","native-source","reference-source","output"):ap.add_argument("--"+n,type=Path,required=True)
    for n in ("expected-reference-sha256","expected-native-report-sha256","expected-self-sha256"):ap.add_argument("--"+n,required=True)
    a=ap.parse_args();need(CANDIDATE_READY,"new full candidate admission remains pending");a.output.mkdir(parents=True,exist_ok=False);inputs={}
    def admit(path,want=None):
        raw=read(path);q=pin(raw)
        if want is not None:need(q==want,"full pinned input "+str(path))
        inputs[str(Path(path).resolve())]=q;return raw
    need(pin(admit(Path(__file__)))["sha256"]==a.expected_self_sha256,"complete frozen comparer")
    nm_raw=admit(a.native_source/"native-source-manifest.json",NATIVE_MANIFEST);nm=json.loads(nm_raw)
    rm_raw=admit(a.reference_source/"source-index.json",REF_MANIFEST);rm=json.loads(rm_raw)
    for folder,manifest in ((a.native_source,nm),(a.reference_source,rm)):
        for name,want in manifest["files"].items():admit(folder/name,want)
    cases_raw=admit(a.native_source/"cases.json")
    need(cases_raw==admit(a.reference_source/"cases.json"),"one complete frozen matrix")
    plan=json.loads(cases_raw)
    need(len(plan["cases"])==63 and plan["expected_cycle_count"]==126 and plan["expected_snapshot_count"]==756 and tuple(plan["public_tensor_fields"])==FIELDS,"all frozen cases and fields")
    policy=plan["comparison_policy"]
    need(policy==dict(exact_metadata=True,exact_nan_bits=True,exact_infinity_bits=True,exact_zero_bits=True,finite_absolute_tolerance=1e-6,finite_relative_tolerance=1e-5),"entire predeclared policy")
    ref_outer=json.loads(admit(a.reference_root/"report.json"))
    prov_raw=admit(a.reference_root/"actual-provenance/report.json");prov=json.loads(prov_raw)
    ref_raw=admit(a.reference_root/"actual-provenance/mse-loss-report.json");reference=json.loads(ref_raw)
    need(pin(ref_raw)["sha256"]==a.expected_reference_sha256 and ref_outer["actual_mse_report"]==pin(ref_raw),"complete explicit fixed reference")
    need(ref_outer["status"]=="PASS_FIXED_TORCH_MSE_LOSS_PUBLIC_AND_FULL_CUSTODY" and ref_outer["cases"]==63 and ref_outer["cycles"]==126 and ref_outer["snapshots"]==756 and ref_outer["entire_before_after_custody_equal"] and ref_outer["lock_released_before_native_join"],"whole fixed custody controller")
    before=admit(a.reference_root/"complete-private-before.json");after=admit(a.reference_root/"complete-private-after.json")
    need(before==after and len(before)==12636109,"complete original custody unchanged");del before,after
    need(prov["status"]=="PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES" and reference["original_eleven_report"]==pin(prov_raw) and reference["actual_process"]==prov["actual_process"] and reference["actual_process"]["pid"]==ref_outer["process"]["pid"] and reference["audit"]==reference["original_audit"]=={"process_attempts":0},"same original proven Torch process")
    need(reference["status"]=="OBSERVED_FIXED_TORCH_MSE_LOSS_PUBLIC" and reference["cases"]==63 and reference["cycles"]==126 and reference["snapshots"]==756 and reference["source_manifest"]==REF_MANIFEST and reference["case_source"]==pin(cases_raw) and reference["rng_unchanged"] and reference["inputs_unchanged"] and reference["runtime_profile"]["cpu_capability"]=="AVX2" and reference["runtime_profile"]["threads"]==1,"all fixed reference rows")
    outer_raw=admit(a.native_root/"report.json");outer=json.loads(outer_raw)
    actual_raw=admit(a.native_root/"native/report.json");actual=json.loads(actual_raw)
    need(pin(actual_raw)["sha256"]==a.expected_native_report_sha256 and outer["native_report"]==pin(actual_raw),"complete explicit native observation")
    need(outer["status"]=="PASS_RESOURCE_OBSERVED_PUBLIC_NATIVE_ONLY" and outer["source"]==SOURCE and outer["native"]==NATIVE and outer["native_manifest"]==NATIVE_MANIFEST and outer["original_resource_limits_unchanged"] and outer["whole_original_supervisor_preserved"] and outer["only_public_protocol_used"] and not outer["process_memory_accessed"],"complete original resource-supervised result")
    term=json.loads(admit(a.native_root/"control/terminal.json"))
    need(term==outer["process"] and term["started"] and term["exit_code"]==0 and term["stdout_EOF"] and term["stderr_EOF"] and term["stderr_bytes"]==0 and term["timeout_seconds"]==1800 and not any(term.get(k) for k in BAD),"complete actual native terminal")
    for ch in ("stdout","stderr"):
        need(pin(admit(a.native_root/"control"/("runner."+ch)))==dict(bytes=term[ch+"_bytes"],sha256=term[ch+"_sha256"]),"whole worker stream")
    resource_raw=admit(a.native_root/"control/resource-report.json");resource=json.loads(resource_raw)
    need(pin(resource_raw)==outer["resource_report"] and resource["sample_count"]>0 and resource["final_resource_violation"] is None and resource["actual_process_resource_violation"] is None,"complete sampled resource record")
    need(actual["status"]=="PASS_ALL_PUBLIC_NATIVE_OBSERVATIONS" and actual["cases"]==63 and actual["cycles"]==126 and actual["snapshots"]==756 and actual["frames"]==2646 and actual["failed_cases"]==[] and actual["source"]==SOURCE and actual["native"]==NATIVE and actual["cases_file"]==pin(cases_raw),"entire native matrix")
    N=module(a.native_source/"native.py","mse_unchanged_native_observer")
    W=module(a.native_source/"public_wire.py","mse_unchanged_public_transport")
    original_session=W.Session;need(tuple(W.FIELDS)==FIELDS,"same twelve public fields")
    replay_root=a.output/"replay";replay_root.mkdir();replayed=[];total_frames=0
    for index,(spec,observed) in enumerate(zip(plan["cases"],actual["rows"],strict=True)):
        directory=a.native_root/"native"/f"{index:02d}"
        requests_raw=admit(directory/"requests.frames.bin");responses_raw=admit(directory/"responses.frames.bin")
        requests=frames(requests_raw,b"HTOWNR01");responses=frames(responses_raw,b"HTOWNS01")
        transport=json.loads(admit(directory/"transport.json"));recorded_frames=json.loads(admit(directory/"frames.json"))
        row_raw=admit(directory/"report.json")
        need(json.loads(row_raw)==observed and observed["spec"]==spec and observed["status"]=="PASS_PUBLIC_NATIVE_OBSERVATION" and observed["normal_public_releases_complete"] and observed["only_public_protocol_used"] and not observed["process_memory_accessed"],"whole original observed row")
        need(len(requests)==len(responses)==transport["frames"]==observed["frames"]==len(recorded_frames) and transport["requests"]==pin(requests_raw) and transport["responses"]==pin(responses_raw) and transport["native"]==NATIVE and transport["exit_code"]==0 and transport["stdin_closed_normally"] and transport["stdout_EOF"] and transport["stderr_EOF"],"complete literal traffic")
        need(admit(directory/"stderr.bin")==admit(directory/"stdout-after-eof.bin")==b"","clean original EOF streams")
        class ReplaySession(original_session):
            def __init__(self,binary,out):
                self.binary=Path(binary);self.identity=NATIVE;self.out=Path(out);self.out.mkdir(parents=True,exist_ok=False)
                self.rows=[];self.identities={};self.snapshots=0;self.finished=False;self.cursor=0
            def issue(self,body,opcodes):
                need(self.cursor<len(requests),"recorded frame exists")
                request=b"HTOWNR01"+struct.pack("<Q",len(body))+body
                need(request==requests[self.cursor],"every complete original request reproduced")
                response=responses[self.cursor];rows=W.parse(response[16:])
                need([r["opcode"] for r in rows]==opcodes,"all exact requested responses")
                record=dict(frame=self.cursor+1,pid=transport["pid"],opcodes=opcodes,request=pin(request),response=pin(response))
                need(record==recorded_frames[self.cursor],"complete original frame identity")
                self.rows.append(record);self.cursor+=1;return rows
            def finish(self):
                need(not self.finished and self.cursor==len(requests) and self.rows==recorded_frames,"all original frames exhausted once")
                self.finished=True;return transport
        W.Session=ReplaySession;N.wire=lambda:W
        row=N.observe(Path("saved-image-never-executed"),replay_root/f"{index:02d}",spec)
        need(row==observed and read(replay_root/f"{index:02d}"/"report.json")==row_raw,"entire native row reconstructed byte for byte")
        replayed.append(row);total_frames+=len(requests)
    need(total_frames==2646 and len(replayed)==len(reference["rows"])==63,"complete reconstruction")
    differences=[];counts=dict(snapshots=0,fields=0,f32_words=0,exact_f32_words=0,tolerated_f32_words=0)
    def equal(path,x,y):
        if x!=y:differences.append(dict(path=path,native=x,reference=y))
    def snapshot(path,x,y):
        if x is None or y is None:equal(path,x,y);return
        need(set(x)==set(y)==set(FIELDS),"complete twelve-field snapshot")
        counts["snapshots"]+=1
        for field in FIELDS:
            counts["fields"]+=1
            if field!="logical_hex":equal(path+"."+field,x[field],y[field]);continue
            left=bytes.fromhex(x[field]);right=bytes.fromhex(y[field])
            need(len(left)==len(right)==y["numel"]*4 and y["dtype"]==0,"all actual F32 words")
            for i in range(y["numel"]):
                l=left[4*i:4*i+4];r=right[4*i:4*i+4];counts["f32_words"]+=1
                if l==r:counts["exact_f32_words"]+=1;continue
                lv=struct.unpack("<f",l)[0];rv=struct.unpack("<f",r)[0]
                good=math.isfinite(lv) and math.isfinite(rv) and lv!=0 and rv!=0 and abs(lv-rv)<=1e-6+1e-5*abs(rv)
                if good:counts["tolerated_f32_words"]+=1
                else:differences.append(dict(path=path+".logical_hex["+str(i)+"]",native=l.hex(),reference=r.hex(),policy="frozen F32; exact zero, infinity and NaN bits"))
    for spec,native,ref in zip(plan["cases"],replayed,reference["rows"],strict=True):
        need(ref["spec"]==spec and ref["name"]==spec["name"] and ref["status"]=="PASS_COMPLETE_REFERENCE_OBSERVATION","entire reference row")
        prefix=spec["name"]
        need(spec["same_parent"] is True and native["same_parent"] is True and ref["same_parent"] is True,"actual one-parent semantics")
        need(native["input_handles"]["input"]==native["input_handles"]["target"]>0,"same public handle in the recorded traffic")
        equal(prefix+".held_same_gradient",native["held_same_gradient"],ref["held_same_gradient"])
        for phase in ("inputs","gradients_before","inputs_after"):
            need(set(native[phase])==set(ref[phase])=={"input","target"},"all input roles")
            for role in ("input","target"):snapshot(prefix+"."+phase+"."+role,native[phase][role],ref[phase][role])
        for phase in ("loss","seed"):snapshot(prefix+"."+phase,native[phase],ref[phase])
        need(len(native["cycles"])==len(ref["cycles"])==spec["expected_cycles"],"all original backward cycles")
        for cycle,(n,r) in enumerate(zip(native["cycles"],ref["cycles"],strict=True)):
            equal(prefix+".cycle_index",n["index"],r["index"])
            equal(prefix+".cycles["+str(cycle)+"].same_gradient",n["same_gradient"],r["same_gradient"])
            need(set(n["gradients"])==set(r["gradients"])=={"input","target"},"complete gradient roles")
            for role in ("input","target"):
                x,y=n["gradients"][role],r["gradients"][role];label=prefix+".cycles["+str(cycle)+"]."+role
                equal(label+".same_as_previous",x["same_as_previous"],y["same_as_previous"])
                snapshot(label+".snapshot",x["snapshot"],y["snapshot"])
        need(set(native["held_gradients"])==set(ref["held_gradients"]),"all held gradients")
        for role in ref["held_gradients"]:snapshot(prefix+".held."+role,native["held_gradients"][role],ref["held_gradients"][role])
        equal(prefix+".snapshot_count",native["snapshot_count"],ref["snapshot_count"])
    need(counts["snapshots"]==756 and counts["fields"]==9072,"all declared fields compared")
    for path,want in inputs.items():need(pin(read(path))==want,"all complete replay inputs unchanged")
    result=dict(schema="heptatorch.mse-same-parent.same-parent63.complete-comparison.v1",
        status="PASS_MSE_SAME_PARENT63_COMPLETE_REPLAY_AND_NUMERICS" if not differences else "FAIL_MSE_SAME_PARENT63_EXACT_FIELDS",
        cases=63,cycles=126,frames=2646,counts=counts,differences=differences,difference_count=len(differences),
        policy=policy,reference=pin(ref_raw),native_report=pin(actual_raw),source=SOURCE,native=NATIVE,inputs=inputs,
        complete_original_traffic_and_native_rows_replayed=True,all_inputs_unchanged=True,
        HIA_native_executed=False,Torch_executed=False,process_memory_accessed=False,
        original_fourteen_field_qualification=False,full_PyTorch_rewrite_complete=False)
    save(a.output/"report.json",result)
    print(json.dumps({k:result[k] for k in ("status","cases","cycles","frames","counts","difference_count")}),flush=True)
    return int(bool(differences))
if __name__=="__main__":raise SystemExit(main())

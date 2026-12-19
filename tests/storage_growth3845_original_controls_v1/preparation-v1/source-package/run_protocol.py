#!/usr/bin/env python3
"""All140 original cumprod protocol cases, preserving their original expectations."""
import importlib.util,json,math,re,struct,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("cumprod3844_support",HERE/"support.py");S=importlib.util.module_from_spec(spec);spec.loader.exec_module(S)

def changed_domains():
    result={}
    for rank in(0,5,64):
        for dtype in(0,4):
            for mode,dim in enumerate((0,-1,4,-5)):
                result["wrong-dtype-%d-%d-%d"%(rank,dtype,mode)]=0 if -max(rank,1)<=dim<max(rank,1)else 2
            result["dtype-before-axis-%d-%d"%(rank,dtype)]=2
    result["late-result-release-wrong-dtype"]=0
    S.need(len(result)==31,"exact30 newly supported float dtype cases and one corresponding late case")
    return result

def run_class(N):
    class Run(N.CapturedRun):
        def __init__(self,*args,**kwargs):
            super().__init__(*args,**kwargs);self.legacy_controls=[];self.domain_changes=[];self.extra_frames=0
        def call(self,commands,*,label,error=0,readonly=False):
            domains=changed_domains()
            if label not in domains:
                result=super().call(commands,label=label,error=error,readonly=readonly)
                if error:self.legacy_controls.append(dict(label=label,frame=self.session.frames,original_expected_status=error,
                    observed_status=error,unchanged_domain=True,whole_original_owner_rollback_checked=True))
                return result
            S.need(error==7 and not readonly,"exact preserved old dtype refusal")
            expected=domains[label]
            source=commands[-1][3]
            before=self.observe.Memory(self.owner(label+"-input-before",True)["bytes"]).tensor(source)
            width={0:4,4:8}[before["dtype"]]
            one=(0x3f800000 if width==4 else 0x3ff0000000000000).to_bytes(width,"little")
            S.need(bytes.fromhex(before["logical_hex"])==one*before["numel"],"all original new-domain inputs are exact ones")
            actual=super().call(commands,label=label,error=expected,readonly=False)
            frame=self.session.frames
            row=dict(label=label,frame=frame,original_expected_status=7,observed_status=expected,
                original_expectation_matched=False,changed_domain="new_f32_f64_cumprod_support",
                historical_refusal_qualification_transferred=False,actual_new_domain_expectation_met=True)
            if expected==0:
                output=actual[-1]
                S.need(output["opcode"]==194 and not output["payload"],"actual newly supported result")
                handle=output["value"]
                query,read=super().call([(147,1,2,handle),(147,1,3,handle)],label=label+"-new-domain-result",readonly=True)
                self.extra_frames+=1
                observed=self.observe.Memory(self.owner(label+"-new-domain-output",True)["bytes"]).tensor(handle)
                q=struct.unpack("<"+"Q"*(len(query["payload"])//8),query["payload"])
                S.need(query["value"]==read["value"]==handle and observed["dtype"]==before["dtype"]
                    and observed["shape"]==before["shape"]and observed["version"]==0
                    and q[6]==observed["storage"]and q[7]==observed["version_handle"]
                    and read["payload"]==one*before["numel"]
                    and observed["logical_hex"]==read["payload"].hex(),"independent exact multiplicative-identity output")
                release,=super().call([(147,1,5,handle)],label=label+"-release-new-result")
                self.extra_frames+=1;S.need(release["value"]==1,"release newly supported result")
                row.update(new_result=observed,independent_one_product_checked=True,extra_result_released=True)
            else:row["whole_original_owner_rollback_checked"]=True
            self.domain_changes.append(row);self.legacy_controls.append(row)
            return actual
        def raw_refusal(self,request,*,label,error):
            result=super().raw_refusal(request,label=label,error=error)
            self.legacy_controls.append(dict(label=label,frame=self.session.frames,original_expected_status=error,
                observed_status=error,unchanged_domain=True,whole_original_owner_rollback_checked=True))
            return result
    return Run

def main(a):
    out=Path(a.output);out.mkdir(parents=True,exist_ok=False);run=None;t=time.monotonic()
    try:
        binding=S.bind(a);S.save(out/"binding.json",binding)
        N,A,wire,observe,G=S.framework();recipes=S.load(HERE/"basis1437/cases.py","cumprod1437_original_cases")
        totals=G.counters();run=run_class(N)(wire,observe,Path(a.binary).resolve(),out/"protocol")
        final=G.protocol_controls(run,recipes.geometries(),totals);run.finish()
        S.need(totals["protocol_refusals"]==140 and totals["late_failure_transactions"]==8
            and len(run.legacy_controls)==140 and len(run.domain_changes)==31,"entire unchanged140 and8 input populations")
        S.need({r["label"]for r in run.domain_changes}==set(changed_domains()),"only explicit new floating domain changes")
        unchanged=[r for r in run.legacy_controls if r.get("unchanged_domain")]
        S.need(len(unchanged)==109 and all(r["original_expected_status"]==r["observed_status"]for r in unchanged),"all109 retained original refusals")
        S.need(sum(r["observed_status"]==0 for r in run.domain_changes)==21
            and sum(r["observed_status"]==2 for r in run.domain_changes)==10 and run.extra_frames==42,"all exact new-domain observations")
        S.recheck(binding["inputs"])
        report=dict(status="PASS_RETAINED109_PROTOCOL_CONTROLS_WITH31_EXPLICIT_DOMAIN_CHANGES",
            original_protocol_cases=140,original_late_failure_transactions=8,retained_original_refusals=109,
            retained_original_late_failure_transactions=7,changed_original_expectations=31,
            new_float_successes=21,new_float_axis_refusals=10,original_140_unchanged_expectations_passed=False,
            controls=run.legacy_controls,complete_cleanup=final,process=S.process_record(run,"protocol"),
            extra_public_observation_and_release_frames=42,complete_admission=binding["admission"],
            source_gate=binding["source_gate"],native=S.NATIVE,source=S.SOURCE,
            all_inputs_whole_bytes_and_identity_rechecked=True,
            original_session_timeout_seconds=120,Torch_executed=False,native_executed=True,
            whole_PyTorch_rewrite_complete=False,elapsed_seconds=time.monotonic()-t)
        S.save(out/"report.json",report);print(json.dumps({k:v for k,v in report.items()if k not in("controls","complete_cleanup")},sort_keys=True),flush=True)
    except BaseException:
        code=run.failure()if run else None
        S.save(out/"failure.json",dict(status="FAIL",child_exit=code,
            completed_original_controls=[]if run is None else run.legacy_controls,traceback=traceback.format_exc()))
        raise
if __name__=="__main__":main(S.arguments(__doc__).parse_args())

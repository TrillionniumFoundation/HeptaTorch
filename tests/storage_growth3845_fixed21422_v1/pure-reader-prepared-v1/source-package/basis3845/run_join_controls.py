#!/usr/bin/env python3
"""Original public156 join matrix/controls on the separately admitted3845 image."""
import importlib.util,json,struct,sys,time,traceback,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("cumprod3844_support",HERE/"support.py");S=importlib.util.module_from_spec(spec);spec.loader.exec_module(S)
ORIGINAL=HERE/"legacy-repository/tests/rankn_join"

def framework():
    N,A,wire,observe,G=S.framework()
    s=S.load(ORIGINAL/"recovered_support.py","whole_original_join_support");s.pin_helpers()
    ds=dict(s=s,struct=struct)
    dpins=S.functions(ORIGINAL/"run_recovered.py",("create","command","execute"),ds)
    d=types.SimpleNamespace(**ds)
    cs=dict(s=s,d=d,Path=Path,struct=struct)
    cpins=S.functions(ORIGINAL/"controls_recovered.py",("lifetime","protocol","resources"),cs)
    return N,wire,observe,s,d,types.SimpleNamespace(**cs),dict(driver=dpins,controls=cpins)

def i64_to_f32_word(value):
    """Exact integer round-to-nearest ties-to-even, without a host float step."""
    S.need(-(1<<63)<=value<(1<<63),"signed original input")
    sign=int(value<0)<<31;n=abs(value)
    if not n:return sign
    exponent=n.bit_length()-1;shift=exponent-23
    if shift>0:
        q,r=divmod(n,1<<shift);half=1<<(shift-1)
        q+=int(r>half or(r==half and q&1))
    else:q=n<<(-shift)
    if q==(1<<24):q>>=1;exponent+=1
    S.need((1<<23)<=q<(1<<24),"normalized exact integer conversion")
    return sign|((exponent+127)<<23)|(q- (1<<23))

def run_class(N,s):
    class Run(N.CapturedRun):
        def __init__(self,*args,**kwargs):
            super().__init__(*args,**kwargs);self.legacy_controls=[];self.domain_changes=[];self.extra_frames=0
        def metadata(self,query,read,handle,expected,label=""):
            return s.metadata(query,read,handle,expected)
        def call(self,commands,*,label,error=0,readonly=False):
            if label!="protocol-mixed-dtype":
                actual=super().call(commands,label=label,error=error,readonly=readonly)
                if error:self.legacy_controls.append(dict(label=label,frame=self.session.frames,
                    original_expected_status=error,observed_status=error,unchanged_domain=True,
                    whole_original_owner_rollback_checked=True))
                return actual
            S.need(error==7 and not readonly and len(commands)==1,"sole preserved original mixed-dtype refusal")
            c=commands[0]
            S.need(c[:4]==(156,1,1,2)and c[5:]==(0,0,0),"exact original promotion control")
            handles=struct.unpack("<2Q",c[4].data)
            source_rows=[s.inputs.source(2,[2,3],"gapped"),s.inputs.source(0,[2,3])]
            before=self.observe.Memory(self.owner(label+"-input-before",True)["bytes"])
            inputs=[s.tensor(before,h,s.inputs.snapshot(row))for h,row in zip(handles,source_rows)]
            witnesses=[s.witness(before,h)for h in handles]
            signed=struct.unpack("<6q",s.inputs.logical(source_rows[0]))
            data=b"".join(i64_to_f32_word(v).to_bytes(4,"little")for v in signed)+s.inputs.logical(source_rows[1])
            expected=dict(dtype="torch.float32",width=4,shape=[4,3],strides=[3,1],offset=0,
                numel=12,storage_bytes=48,physical_hex=data.hex(),logical_hex=data.hex())
            actual=super().call(commands,label=label,error=0,readonly=False);frame=self.session.frames
            S.need(actual[0]["opcode"]==156 and not actual[0]["payload"],"actual promoted result")
            output=actual[0]["value"]
            query,read=super().call([(147,1,2,output),(147,1,3,output)],label=label+"-new-domain-result",readonly=True)
            self.extra_frames+=1;q=s.metadata(query,read,output,expected)
            after=self.observe.Memory(self.owner(label+"-new-domain-output",True)["bytes"])
            result=s.tensor(after,output,expected,q)
            S.need(witnesses==[s.witness(after,h)for h in handles],"all original input-owned bytes unchanged")
            for key in("token","storage","version_handle"):
                S.need(result[key]not in {x[key]for x in inputs},"fresh promoted output "+key)
            released,=super().call([(147,1,5,output)],label=label+"-release-new-result")
            self.extra_frames+=1;S.need(released["value"]==1,"promoted temporary fully released")
            row=dict(label=label,frame=frame,original_expected_status=7,observed_status=0,
                original_expectation_matched=False,changed_domain="existing_i64_f32_join_promotion",
                historical_refusal_qualification_transferred=False,actual_new_domain_expectation_met=True,
                oracle_kind="independent_exact_integer_to_float32_rounding_and_concatenation",
                original_source_rows=source_rows,independent_expected=expected,actual_result=result,
                input_owned_bytes_unchanged=True,extra_result_released=True)
            self.domain_changes.append(row);self.legacy_controls.append(row);return actual
    return Run

def main(a):
    S.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"isolated original observer settings")
    out=Path(a.output);out.mkdir(parents=True,exist_ok=False);run=None;t=time.monotonic();stage="admission";cases=[]
    try:
        binding=S.bind(a);S.save(out/"binding.json",binding)
        N,wire,observe,s,d,C,pins=framework();reference,rows=s.reference(Path(a.reference))
        reference_inputs={}
        for name in("observations.jsonl.gz","report.json","process.json","process.stdout","process.stderr","maps-before.txt","maps-after.txt"):
            p=Path(a.reference)/name;before=p.lstat();b=p.read_bytes()
            S.need(S.ident(before)==S.ident(p.lstat()),"stable complete original reference")
            reference_inputs[str(p.resolve())]=dict(**S.pin(b),mode=before.st_mode&0o777,physical=S.ident(before))
        S.save(out/"original-reference.json",dict(report=reference,inputs=reference_inputs,
            historical_scope="original three loaded module file identities before and after",
            complete_installation_custody_transferred=False,new_Torch_collection=False))
        Run=run_class(N,s);processes=[];allcontrols=[];changed=[];extra=0
        if a.mode=="matrix":
            stage="all3386";run=Run(wire,observe,Path(a.binary).resolve(),out/"numerical")
            for i,sample in enumerate(rows):
                cases.append(d.execute(run,sample))
                if(i+1)%250==0:print(json.dumps(dict(stage=stage,completed=i+1,total=len(rows))),flush=True)
            run.finish();S.need(len(cases)==3386 and run.session.frames==10158,"all original3386 inputs and three-frame lifecycle")
            processes.append(S.process_record(run,"numerical"));run=None
            population=dict(cases=3386,successes=2834,errors=552,frames=10158,
                complete_original_fixed_reference_bytes_used=True,all_original_matrix_expectations_matched=True)
            status="PASS_ORIGINAL3386_PUBLIC156_JOIN_REFERENCE_MATRIX_ON_CURRENT3845"
        else:
            samples={r["input"]["id"]:r for r in rows}
            stage="regular-controls";run=Run(wire,observe,Path(a.binary).resolve(),out/"controls")
            run.call([],label="initialize")
            for dtype in s.inputs.DTYPES:
                for action in(1,2):C.lifetime(run,samples["d%d-r05-a%d-dense"%(dtype,action)])
            C.protocol(run);run.finish()
            S.need(run.session.frames==111 and run.extra_frames==2,"original109 control frames plus two explicit promotion observations")
            processes.append(S.process_record(run,"controls"));allcontrols+=run.legacy_controls;changed+=run.domain_changes;extra+=run.extra_frames
            limited=types.SimpleNamespace(packet=wire.packet,parse=wire.parse,Payload=wire.Payload,reference=wire.reference,
                Session=lambda binary,directory:wire.Session(binary,directory=directory,address_limit=24<<20))
            stage="original24MiB-resource-controls";run=Run(limited,observe,Path(a.binary).resolve(),out/"resources")
            C.resources(run,samples);run.finish()
            S.need(run.session.frames==73,"all73 original bounded resource transactions")
            processes.append(S.process_record(run,"resources"));allcontrols+=run.legacy_controls
            S.need(len(allcontrols)==55 and len(changed)==1 and changed[0]["label"]=="protocol-mixed-dtype",
                "all55 original refusal inputs and only one changed domain")
            S.need(sum(r.get("unchanged_domain",False)for r in allcontrols)==54,"all54 retained exact refusals")
            run=None
            population=dict(original_refusal_cases=55,retained_original_refusals=54,changed_original_expectations=1,
                original_55_unchanged_expectations_passed=False,lifetime_cases=12,actual_allocation_failures=12,
                recovery_cases=12,address_limit_bytes=24<<20,original_regular_frames=109,
                extra_public_observation_and_release_frames=extra,regular_frames=111,resource_frames=73,
                original_late_failure_transactions=6,all_retained_original_expectations_matched=True)
            status="PASS_ORIGINAL156_JOIN_CONTROLS_WITH_ONE_EXPLICIT_PROMOTION_DOMAIN_CHANGE"
        S.recheck(binding["inputs"]);S.recheck(reference_inputs)
        S.save(out/"cases.json",cases);S.save(out/"controls.json",allcontrols);S.save(out/"processes.json",processes)
        report=dict(status=status,mode=a.mode,**population,processes=processes,whole_original_function_pins=pins,
            native=S.NATIVE,source=S.SOURCE,complete_admission=binding["admission"],source_gate=binding["source_gate"],
            reference_observations_sha256=s.REFERENCE_SHA,reference_inputs=reference_inputs,
            historical_reference_custody_scope="three actual loaded module files before/after; full installation not asserted",
            all_inputs_whole_bytes_and_identity_rechecked=True,original_session_timeout_seconds=120,
            Torch_executed=False,native_executed=True,whole_PyTorch_rewrite_complete=False,elapsed_seconds=time.monotonic()-t)
        S.save(out/"report.json",report);print(json.dumps({k:v for k,v in report.items()if k not in("reference_inputs","whole_original_function_pins")},sort_keys=True),flush=True)
    except BaseException:
        code=run.failure()if run else None
        S.save(out/"failure.json",dict(status="FAIL",stage=stage,child_exit=code,completed_cases=cases,
            completed_original_controls=[]if run is None else run.legacy_controls,traceback=traceback.format_exc()))
        raise

if __name__=="__main__":
    p=S.arguments(__doc__);p.add_argument("--reference",required=True);p.add_argument("--mode",choices=("matrix","controls"),required=True);main(p.parse_args())

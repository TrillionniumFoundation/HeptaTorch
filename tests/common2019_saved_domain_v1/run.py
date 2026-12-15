"""Reapply preserved original gates and add the missing true Saved offset proof."""
import argparse,hashlib,json,lzma,os,stat,sys,traceback,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASE=Path("/home/qian-qi/heptatorch-1b03-saved-domain-correction-v1")
SUMROOT=Path("/data/heptatorch-1b03-sumf32-common2019-v3/repository")
BUILD=Path("/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native")
BUILD_SHA="1d921763bdf6b848bfb155420547b9466716cfdf7dadbab2a726f1d9b5f9dbae"
OFFSET_SHA="0a1b088241b61ae649d39bdfe27b209fe4e837eed80dd90d49c90130ba84280b"
PROFILE_SHA="566dddd2c038a5228df44a034211c61a59012a8094dd091e03c3a298f43ed640"
CUSTODY=None
def need(ok,label):
    if not ok:raise ValueError(label)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def stable(path,pin=None):
    p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink(),"single-link original input")
    raw=p.read_bytes();b=p.lstat()
    fields=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    need(fields(a)==fields(b)and(pin is None or sha(raw)==pin),"whole stable input: "+str(p));return raw
def load(path,name,custody=None,pin=None):
    p=Path(path);raw=stable(p,pin)if custody is None else custody.bind(p,pin)
    m=types.ModuleType(name);m.__file__=str(p);sys.modules[name]=m
    exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def dump(path,value):
    with Path(path).open("x")as f:json.dump(value,f,indent=2,sort_keys=True,allow_nan=False);f.write("\n")
def unchanged(c):
    value=c.unchanged()
    need(value is True or(isinstance(value,dict)and value and all(v is True for v in value.values())),"every original physical input unchanged")
    return value
def producer_census():
    return {p.name:dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(p.stat().st_mode))
            for p in sorted(HERE.iterdir())if p.is_file()for raw in(stable(p),)}
def full_current(c,profile=None):
    p=profile or load(SUMROOT/"tests/common2019_sum_f32_v1/profile.py","saved_domain_actual_current_profile",c,PROFILE_SHA)
    _,bound=p.complete_binding(BUILD,c.bind,BUILD_SHA)
    return p,bound
def offsets(c):
    return load(HERE/"offsets.py","saved_domain_correct_role_offsets",c,OFFSET_SHA)
def source_relation(c,d):
    return d.source_contract(c.bind(BUILD/"runtime.hepta",d.SOURCE),
        c.bind(SUMROOT/"tools/current_runtime/source/runtime.hepta",d.BASELINE))
def totals():
    return dict(observations=0,empty_owners=0,observations_with_live_Saved=0,
        live_Tensor_rows_across_observations=0,live_Saved_rows_across_observations=0,
        live_Weak_rows_across_observations=0,maximum_Tensor_byte_offset=0,
        maximum_Saved_byte_offset=0,maximum_Tensor_or_Saved_byte_offset=0)
def accumulate(t,v):
    t["observations"]+=1;t["empty_owners"]+=int(v["empty_owner"])
    t["observations_with_live_Saved"]+=int(v["saved_rows"]>0)
    for role,key in (("Tensor","tensor_rows"),("Saved","saved_rows"),("Weak","weak_rows")):
        t["live_"+role+"_rows_across_observations"]+=v[key]
    for key in ("maximum_Tensor_byte_offset","maximum_Saved_byte_offset","maximum_Tensor_or_Saved_byte_offset"):
        t[key]=max(t[key],v[key])
def scan_captures(c,d,owner,oldbinding,directory,capture_path,output,expected_unique):
    captures=json.loads(c.bind(capture_path));rows=captures["captures"];need(rows,"all original observations")
    seen=set();cache={};result=totals()
    with (output/"corrected-observations.jsonl").open("x")as stream:
        for index,row in enumerate(rows):
            need(row["index"]==index,"exact complete ordered capture population")
            ref=row["owner_reference"]
            need(set(ref)=={"label","frame","pointer","length","sha256","verified_summary"}
                and ref["label"]==row["label"]and ref["length"]==row["raw_bytes"]
                and ref["sha256"]==row["raw_sha256"],"every original full Owner reference")
            session=Path(row["record_directory"]).resolve(strict=True)
            need(session.is_relative_to(directory.resolve(strict=True)),"recorded original session remains in exact native output")
            raw_path=session/"complete-owner"/(row["raw_sha256"]+".bin.xz")
            seen.add(raw_path);key=(raw_path,ref["pointer"])
            if key not in cache:
                packed=c.bind(raw_path);decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
                raw=decoder.decompress(packed)
                need(decoder.eof and not decoder.unused_data and len(raw)==row["raw_bytes"]
                     and sha(raw)==row["raw_sha256"],"entire old Owner bytes, CRC and exact EOF")
                snapshot=owner.decode_owner(raw,ref["pointer"])
                summary=owner.verify_snapshot(snapshot)
                old=oldbinding.verify_observed_domain(snapshot)
                corrected=d.verify_offsets(snapshot)
                cache[key]=(summary,old,corrected)
            summary,old,corrected=cache[key]
            need(summary==ref["verified_summary"]and old==row["domain"],
                 "original full Owner and frozen old additional observation independently reproduced")
            accumulate(result,corrected)
            item=dict(index=index,label=row["label"],frame=ref["frame"],pointer=ref["pointer"],
                raw_path=str(raw_path),raw_bytes=row["raw_bytes"],raw_sha256=row["raw_sha256"],
                original_domain_sha256=sha((json.dumps(old,sort_keys=True,separators=(",",":"))+"\n").encode()),
                corrected_offsets=corrected)
            stream.write(json.dumps(item,sort_keys=True,separators=(",",":"))+"\n")
    need(seen==set(directory.rglob("complete-owner/*.bin.xz"))and len(seen)==expected_unique,
         "every original complete Owner CAS consumed exactly by its old capture references")
    result.update(unique_original_Owner_files=len(seen),all_original_complete_Owner_predicates_reexecuted=True,
        all_original_captured_domains_preserved=True,all_true_Saved_fields_checked=True,Weak_used_as_Saved=False)
    return result
def run_sum(output):
    global CUSTODY
    r=load(Path("/data/heptatorch-1b03-sumf32-recovery-v1/source/tests/common2019_sum_f32_recovery_v1/recover.py"),
        "saved_domain_frozen_original_sum_recovery",pin="de5a2c0fe4fe8c56522c037323f4bf5452d96571e5f6cbf8be2fdfd14f9b3a90")
    fixed=r.configure(SUMROOT);c=r.R.inputs();CUSTODY=c
    c.bind(Path(r.__file__),"de5a2c0fe4fe8c56522c037323f4bf5452d96571e5f6cbf8be2fdfd14f9b3a90")
    inherited_inventory=r.inventory();d=offsets(c)
    prior=json.loads(c.bind(Path("/data/heptatorch-1b03-sumf32-recovery-v1/actual-v1/report.json"),
        "22bf20db004d7ebb0edf5a7dd6bd250edbf61479b91b3bdf2e773ec71284e84e"))
    need(prior["status"]=="PASS_RECOVERED_COMMON2019_ORIGINAL_SUM17_AND_BOOL2","whole prior genuine recovery")
    record=Path(prior["original_record"]);need(str(record)=="/data/heptatorch-1b03-sumf32-common2019-v3/actual-v1","exact native record")
    authority=r.bind_native_authority(Path("/data/heptatorch-1b03-sumf32-recovery-v1/authority"),c,record)
    request=json.loads(c.bind(record/"arguments.json"));need(request["producer_files"]==fixed["sum_producer_files"],"unchanged original source inventory")
    p,before=full_current(c,r.P);dump(output/"build-before.json",before)
    relation=source_relation(c,d)
    qualified=output/"qualified-fusion-report.json"
    rebuilt=r.rebuild_original_fusion(c,record,qualified)
    qualification=r.repeat_original_reader(c,record,qualified)
    need(qualification["counts"]==prior["counts"],"all original17/33/control denominators")
    dump(output/"complete-original-pure-qualification.json",qualification)
    _,support,binding,_=r.A.load_fusion()
    _,_,adapter=support.load_reader(Path(request["arguments"]["reader_directory"]))
    _,owner,owner_proof=adapter.make_observer(SUMROOT,c,p.SOURCE,p.IMAGE)
    corrected=scan_captures(c,d,owner,binding,record/"fusion",
        record/"fusion/current-source-captures.json",output,qualification["complete_unique_Owner_blobs_redecoded"])
    _,after=full_current(c,p);dump(output/"build-after.json",after)
    need(before==after and r.inventory()==inherited_inventory and r.A.inventory()==fixed["sum_producer_files"],
         "all117 artifacts, complete ancestry and frozen producers unchanged")
    return dict(suite="sum17",status="PASS_ORIGINAL_FULL_REPLAY_AND_CORRECT_SAVED_DOMAIN",
        counts=qualification["counts"],original_failed_authority=authority,original_record=str(record),
        original_recovery_report_sha256="22bf20db004d7ebb0edf5a7dd6bd250edbf61479b91b3bdf2e773ec71284e84e",
        original_recovery_source_proofs=r.PROOFS,owner_derivation=owner_proof,
        source_contract=relation,corrected_domain=corrected,complete_build_before_after_equal=True)

def run_bool_integral(suite,output):
    global CUSTODY
    root=Path("/data/heptatorch-1b03-bool-integral-current2019-v1")
    repo=root/"repository";record=root/("actual-"+suite+"-v1")
    support_path=repo/"tests/common2019_bool_integral_v1/support.py"
    s=load(support_path,"support",pin="a13ea3ff0955e2caf81c681b7f7b3bb7c89c748bcced97300d57865e1edb0431")
    q=load(repo/"tests/common2019_bool_integral_v1/read_record.py","saved_domain_frozen_bool_integral_reader",
        pin="0ee812bb780311b0a1a47ab04db105975bbe4a38cdadd25f98f6c4f170cac5ec")
    need(q.S is s,"exact independently selected frozen original support module")
    c=s.inputs();CUSTODY=c;s.verify_sources();frozen=s.inventory();d=offsets(c)
    for path,pin in ((support_path,"a13ea3ff0955e2caf81c681b7f7b3bb7c89c748bcced97300d57865e1edb0431"),
        (Path(q.__file__),"0ee812bb780311b0a1a47ab04db105975bbe4a38cdadd25f98f6c4f170cac5ec")):c.bind(path,pin)
    pure_pin={"bool27":"67caa05b21ef759947fe92376c18bf7f7a812d3b0ae5ad803e1c5796230ab9b6",
              "integral24":"b099a30257a740a7b323508f42c5564044ff2e9585be1f6335ab6edf48c09d28"}[suite]
    native_pin={"bool27":"d05b8748443453892be551b7801d7e622caa3ba9eb4bf7de06c49ca5159de31a",
                "integral24":"def45c41430afeff720797d8dd161c2d315b2813d5d6b98f8bf220aac9f3a3c9"}[suite]
    prior=json.loads(c.bind(root/("pure-"+suite+"-v1/report.json"),pure_pin))
    native=json.loads(c.bind(record/"report.json",native_pin))
    need(native["status"]=="PASS_CURRENT2019_ORIGINAL_BOOL_INTEGRAL_WITH_FAILURES_RETAINED"
         and native["native_executed"]is True and prior["status"]=="PASS_ORIGINAL_HISTORICAL_QUALIFIER_AND_FULL_OWNER_RAW",
         "whole original actual native and independent pure authorities")
    p,before=full_current(c,s.current_profile());dump(output/"build-before.json",before)
    relation=source_relation(c,d);qualified=q.qualify(record,c)
    need(qualified["counts"]==prior["counts"]and qualified["owner"]==prior["owner"],
         "complete original case/control/session and physical Owner denominator")
    dump(output/"complete-original-pure-qualification.json",qualified)
    directory=record/"historical";config=json.loads(c.bind(directory/"worker-config.json"))
    adapter=sys.modules["owner_adapter"];_,owner,owner_proof=adapter.make_observer(repo,c,p.SOURCE,p.IMAGE)
    corrected=scan_captures(c,d,owner,s.source_binding(),directory,
        directory/"current-source-captures.json",output,qualified["owner"]["unique_blobs"])
    _,after=full_current(c,p);dump(output/"build-after.json",after)
    need(before==after and s.inventory()==frozen,"all117 artifacts, whole ancestry and frozen source population")
    return dict(suite=suite,status="PASS_ORIGINAL_FULL_REPLAY_AND_CORRECT_SAVED_DOMAIN",
        counts=qualified["counts"],original_record=str(record),prior_native_report_sha256=native_pin,
        prior_pure_report_sha256=pure_pin,owner_derivation=owner_proof,source_contract=relation,
        corrected_domain=corrected,complete_build_before_after_equal=True)

def run_generator(output):
    global CUSTODY
    root=Path("/home/qian-qi/heptatorch-1b03-generator131-current2019-src-v5")
    oldout=Path("/home/qian-qi/heptatorch-1b03-generator131-current2019-run-v2")
    repo=root/"repository";package=root/"qualifier2019-v1";tool=root/"abi32-pair"
    g=load(repo/"tests/common2019_generator131_v1/run.py","saved_domain_frozen_generator_outer",
        pin="bb03896bd3e3782cec37e5931bfd0f0bd1e15b033708e9cdd0cc824f281b570b")
    admission=g.load(package/"admission.py","saved_domain_generator_complete_pure_admission")
    c=admission.Inputs();CUSTODY=c;d=offsets(c)
    c.bind(Path(g.__file__),"bb03896bd3e3782cec37e5931bfd0f0bd1e15b033708e9cdd0cc824f281b570b")
    original=json.loads(c.bind(oldout/"report.json","458292083df8c1843c1d60343852c45bca5eeec872ee782cf67a67ef1353ee40"))
    prior=json.loads(c.bind(oldout/"pure-readback.json","4edf3da1775e82c4943e06c743f9e30e1b6c0fa34113dfcab216e08ff9ea4f3b"))
    raw_report=json.loads(c.bind(oldout/"native-original131/report.json","0de933a1794e0800080f5ae574629c9222ae35554eee4b090fa5215f441b1251"))
    need(original["status"]=="PASS_COMMON2019_ORIGINAL_GENERATOR131"
         and prior["status"]=="PASS_COMPLETE_ORIGINAL131_PURE_READBACK"
         and raw_report["status"]=="PASS_CURRENT2019_GENERATOR131"and raw_report["cases"]==131,
         "three whole qualified original131 reports")
    source_before=g.source_census(root)
    need(source_before==original["source_before"]==original["source_after"],"complete original394 producer population")
    context=json.loads(c.bind(repo/"tests/common2019_generator131_v1/context.json"));stack=Path(context["pair_first"])
    pure=g.load(package/"original_reader.py","saved_domain_generator_original_pure")
    p,before=full_current(c);dump(output/"build-before.json",before);relation=source_relation(c,d)
    counts=pure.qualify_generator131(raw_report,repo,BUILD,BUILD_SHA,oldout/"native-original131",package,
        root/"candidate712",root/"original26",tool,stack,c)
    need(counts==prior["counts"]==original["counts"]and counts["cases"]==131,"all original131 numerical/ABI/dispatch/control comparisons")
    oldbinding=load(repo/"tests/common2019_sum_f32_v1/source_binding.py","saved_domain_frozen_generator_domain",c,d.FROZEN_BINDING)
    result=totals();seen=[];old_domains=[]
    with(output/"corrected-observations.jsonl").open("x")as stream:
        for group in ("oracle24","native11","entry59","dispatch"):
            for child_record in raw_report["groups"][group]["native_children"]:
                for frame in child_record["frames"]:
                    for phase in ("owner_before","owner_after"):
                        row=frame[phase]
                        if row["family"]!="tensor":continue
                        snapshot=json.loads(pure.payload(oldout/"native-original131"/group/"native",
                                                        row["decoded"],c,compressed=True))
                        old=oldbinding.verify_observed_domain(snapshot);old_domains.append(old)
                        corrected=d.verify_offsets(snapshot);accumulate(result,corrected)
                        item=dict(index=len(seen),group=group,phase=phase,owner_record=row,corrected_offsets=corrected)
                        stream.write(json.dumps(item,sort_keys=True,separators=(",",":"))+"\n");seen.append(item)
    need(old_domains==prior["observed_tensor_domains"]and len(seen)==original["tensor_domain_observations"]==13,
         "all thirteen and only original Tensor Owner observations, old domains unchanged")
    _,after=full_current(c,p);dump(output/"build-after.json",after)
    need(before==after and g.source_census(root)==source_before,"entire117 current binding and394 frozen source files unchanged")
    dump(output/"complete-original-pure-qualification.json",dict(status="PASS_COMPLETE_ORIGINAL131_PURE_READBACK",
        counts=counts,original_observed_tensor_domains=old_domains,native_executed=False))
    result.update(all_original_complete_Owner_predicates_reexecuted=True,
        all_original_captured_domains_preserved=True,all_true_Saved_fields_checked=True,Weak_used_as_Saved=False)
    return dict(suite="generator131",status="PASS_ORIGINAL_FULL_REPLAY_AND_CORRECT_SAVED_DOMAIN",counts=counts,
        original_record=str(oldout),original_native_report_sha256="0de933a1794e0800080f5ae574629c9222ae35554eee4b090fa5215f441b1251",
        original_pure_report_sha256="4edf3da1775e82c4943e06c743f9e30e1b6c0fa34113dfcab216e08ff9ea4f3b",
        source_contract=relation,corrected_domain=result,complete_build_before_after_equal=True,
        original_actual_ABI_and_dispatch_processes_replayed=True,source_files=394)

def generator_context(output):
    saved=sys.path[:]
    try:
        sys.path.insert(0,"/home/qian-qi/heptatorch-1b03-generator131-current2019-src-v5/repository/tests")
        return run_generator(output)
    finally:
        sys.path[:]=saved

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite",choices=("sum17","bool27","integral24","generator131"),required=True)
    parser.add_argument("--output",type=Path,required=True);args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"isolated original assertions")
    need(not args.output.exists()and not args.output.is_relative_to(HERE),"fresh output outside frozen source")
    space=os.statvfs(args.output.parent);need(space.f_bavail*space.f_frsize>=10*(1<<30),"tenGiB complete evidence reserve")
    source_before=producer_census();args.output.mkdir()
    result=dict(schema="heptatorch.common2019.saved-domain.complete-correction.v1",status="FAIL",suite=args.suite,
        native_executed=False,Torch_executed=False,original_numerical_PASS_relabelled=False,
        historical_FAIL_relabelled=False,frozen_producers_or_reports_modified=False,
        additional_source_applicability_only=True,full_pytorch_rewrite_complete=False,original35_count_increment=0)
    try:
        value=run_sum(args.output)if args.suite=="sum17"else(generator_context(args.output)if args.suite=="generator131"else run_bool_integral(args.suite,args.output))
        result.update(value)
    except BaseException as error:
        result.update(status="FAIL",error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
    finally:
        if CUSTODY is not None:
            try:result["original_inputs_unchanged"]=unchanged(CUSTODY)
            except BaseException as error:result.update(status="FAIL",input_recheck_error=str(error))
            result["inputs"]=CUSTODY.rows
        try:
            after=producer_census();need(after==source_before,"all complete new correction sources unchanged")
            result["producer_files"]=source_before;result["new_producer_before_after_equal"]=True
        except BaseException as error:result.update(status="FAIL",producer_recheck_error=str(error))
        dump(args.output/"report.json",result)
    print(json.dumps({k:result.get(k)for k in("status","suite","counts","corrected_domain","error")},sort_keys=True),flush=True)
    return 0 if result["status"]=="PASS_ORIGINAL_FULL_REPLAY_AND_CORRECT_SAVED_DOMAIN"else 1
if __name__=="__main__":raise SystemExit(main())

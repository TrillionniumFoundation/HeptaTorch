#!/usr/bin/env python3
"""Compare exact captured HIA reports with independently executed fixed Torch.
This reader does not rerun either model and does not claim raw Owner decoding.
"""
import argparse,hashlib,json,os,resource,signal,time
from pathlib import Path
SOURCE={0: (413394, '9b4e74c851271add1128348e052a784adf8a5b918c8822ada8c10c76d23ed7d5'), 1: (422310, 'ad9abc5a0ee26fd2b77efe33dce32dd383b808108739c6ee16202f2f72b26008'), 2: (423107, '9fa10bda4a6e4bc5c26ecf527e062f5f7caf2499413ac8a415e34db97186d508'), 3: (423104, '3f822d7532f1eb90349e0cfad0bead5e1fcd7ddf5e7c4897391d10179f75aa09'), 4: (425279, 'e58b766609bafbd31b71b6b581dd6b8fb97b7fec384f6c76eb7a8ad6cae41e3c'), 5: (434205, 'd11c62533b24626855f9b43fbd1333407cf8a2cded6d59fd6cb9cd575c79e774'), 6: (435009, 'c6a647009d98277184a809a4bf00c662589e73ccc3bb1a075a54e3669aef553a'), 7: (435007, '9a3080191ac5a81a598a9da4f8f596cf8e8b9637c52973a9eeeab9a83039930a'), 8: (471684, '040b9e3ee7779e2e5132c968519addfeb021ccd64c1ea6078343d7a3b4cd2d71'), 9: (480639, '3c95218279085c921fa0d3aacc289079fc810a2f8661035040fe1b689f9a4d82'), 10: (481454, '36dcf1d6e5eea70b29e1d224b22dd47947580f89a7c6318092a38cfeedc1cade'), 11: (481452, 'e65c0ad3d527eb33964b5c65378057a6ea4882b3572f118461cbc95cd10454c6'), 12: (418494, 'c1e3ab45617c8ca2990120826ef01f497dd7875afaf4c2192623f5940d271039'), 13: (429982, 'c97ca8bf71a380378610218817871c2c582a2aecb87efc8322158fc84afdbb8d'), 14: (430772, 'f096e7ec602968c66b33751d1045934ae5c284114c28bbf5ba6345b34f884d92'), 15: (430770, '1f6121ffbada0aedeeafc707a77c975570dc31eaf3cba385458dfee6289fb2c8'), 16: (430372, '5a596735b7da92dec504ae25631633f4863161ee22ac60a0eabea25a40192c8d'), 17: (441875, '4383d8f80ecae2c81370401a5a37db468ef773e45b082e42f6b143387ab65a3d'), 18: (442676, '4cac08dbb595d5d58d3c2096d2c674605bf6a086a86ed456df40ccf7ef5b4aa3'), 19: (442679, '3ecd6178395d4448298bd77b1eee3df1152fce01715cdaf789b36c8e35a74311'), 20: (476792, '7c59453f7c4c8ffdfe4e78145503221b38a971156c2b28a65d1dac8011ee9255'), 21: (488312, '488d6d3115748e64fb8a8f13a5b331e5f6f9479eca31b2987f29ae461eb00b6e'), 22: (489199, '58fde0821db6e99a38970f5f6b4a344378e6f17595b13f5d0896710000fd31df'), 23: (489205, '7daae9bfc3f7560ca692f3b93f80115464125edfee12c352e4c59622d7056210'), 24: (414743, 'e7b9240d421d79f610d9362636286e3c0720a2992e88dbeb90bbbaaabb2d147b'), 25: (417722, '10fe6260ef0f17327fcb5eb81357f2de7ab38b1fce920ab6d3436cc380be5bac'), 26: (422610, 'abfd45707aa8c6998a52ad95cf73dc6bd5395334829b6b8ff75d2695e6d613f5'), 27: (425585, '35db138ff2426e1376d6ec1aef32c016579cd17f673e72fd0245de08b4c2aa80')}
TERMINALS={0: (1853, 'aefddc0ed495f0a5ea38f7bb9826b79cc9258b6c54dbd2fc0c41a9f70564cbf0'), 1: (1854, '5f458c369a7fdb2680164a2f117d24400cd896acab4fc8d12c301b1e4cc825e2'), 2: (1854, 'e98a4e54468c7df736edc4ed82311cd551810c743f54887e4fa11e851e27c9f0'), 3: (1863, '4e9faa073d7332852bd8cdeae11aa296b4b8575e2638bf460128a52a2ae886bc'), 4: (1854, 'fc89029ddafdfe18b5766e0f7e754de6a61323de29cb0c052b9878d79ad9be02'), 5: (1854, 'c4a06e03cd9a8f279cbfb27dfa57c0c0708fb6c985e9eb1af0df5699bbc69fb0'), 6: (1863, '1a206ad1af9ed0f64af6c85c0dbb4813087a978289ce9d42558226df816edc53'), 7: (1854, '207e237f5ea2da2c3de256abc67b16ca5209317f261ec59ac399f56223a70401'), 8: (1853, '3b7d414e4dbfda7b86ff238bc432f1560a45253713c09d04201b117f0ded85e1'), 9: (1854, '70eeca95418ed4e95fe1d389d6b13be4d83762034154aa97ba4e55b710751c6a'), 10: (1855, 'c8b164024becd3e9994a0c388177cc1a55a0a4e7dcea924cb0211681fee3cf41'), 11: (1855, '3636a7c40647f199a5fb1e90ee6b66ceae6f5efc450b653597bb8556e94be0ae'), 12: (1856, '8f0616a00847bac5f828e80921827902a660c1eceab1afa5ddd08de510c87543'), 13: (1855, 'e06c0693c53886b35b44532767573b22a8ca08039296997b5769389cfa281213'), 14: (1855, '816659ed7821f8392179febc2e79b49a6a8dd17d95eb817c277b7d9c028c73f3'), 15: (1855, '95917f81c8a7c0a315e4a125cfeb92dd3f2b2777fa0cee7612e3a599d16b308f'), 16: (1854, '7f57b2aaa49279741fb6b135d2a845cea850d4dc3e49cd6378bd071155896776'), 17: (1863, 'b2b9082e2d46e177b57bc24a3aa0e9a10740d29f5f1f67bf9fac0d3fc0468326'), 18: (1855, '4fc5c0d0aad213832ac178e1c785f2bdcec1450c6459d2e27b34b759698c95ca'), 19: (1856, '425c46fc5e498461e877d512047982b4931d639c4d679d4a948a6f623f76f45f'), 20: (1855, '2e0cceb01d999f5097ef6cd29a528db2163ae841a20ef52d4caf8f40cf395bae'), 21: (1855, 'ad41a70c042fface5571365444b96f93e4b23982894a1daa737b8c2d416ed146'), 22: (1864, 'e7f749d520128dea6173b64bd7196e8ec38424cff8411505ca9127761d237888'), 23: (1858, 'e2e1d324bbc65094af17d100deed107441922ddde104fa0f486dddd03ac1c912'), 24: (1856, '2da12d5c3d9a40e5d30af29e9008b3f8721a16fa7a85a0b1536c93996799485e'), 25: (1865, '6665613c74857788384e5aeb9bb09d9933cc6edacdea4ced0cc22a095ee5357b'), 26: (1856, 'f501188f3895d00a65da163ef120a3fcc239f44fa46e86013e4e74e2dcd73184'), 27: (1854, 'e5579d135a50e658add05edf6a47a3774ec75df90dff0081cc46016e66d0dd00')}
BATCH=(33648, 'bf4bb26328987b9eedaf3982812704d4f7f998765e8430597c57c46ea164d634')
REF=(10679,"33991a5e12040224ac81a02624fdabfe4e4bf38b303a3e6c65a417881d899dd8")
TERMINAL=(1500,"7586871736043c037afeabfb76d2508c057a311c03e2a54e5db4478f926b357a")
CASES=(37254,"5128ca6a166dca9287937e4af118f564516bf8caf53e608a11490e1303330aa7")
LABELS={"undefined-gradient-no-op":"undefined-gradient","candidate-version4-plain":"plain",
 "momentum-first":"momentum-first","momentum-continued-dampening":"momentum-continued",
 "nesterov-first":"nesterov-first","decay-maximize-first":"decay-maximize-first"}
def need(ok,s):
    if not ok:raise AssertionError(s)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def fixed(p,w):
    b=p.read_bytes();need((len(b),hashlib.sha256(b).hexdigest())==w,"fixed complete "+str(p));return b
def enc(d):return (json.dumps(d,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
"""Read every complete captured carrier without executing HIA or Torch."""
import gzip,io,stat,struct,sys
def fullpin(body):
    return dict(bytes=len(body),sha256=hashlib.sha256(body).hexdigest(),
        git_blob_sha=hashlib.sha1(b"blob "+str(len(body)).encode()+b"\0"+body).hexdigest())
def physical(path):
    s=path.lstat()
    need(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not any(p.is_symlink() for p in (path,*path.parents)),"ordinary physical captured file")
    return {k:getattr(s,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")}
def fixed_full(path,want):
    before=physical(path);body=path.read_bytes();after=physical(path)
    need(before==after and fullpin(body)=={k:want[k] for k in ("bytes","sha256","git_blob_sha")},"whole stable captured body "+str(path))
    return body
def bind_common_inputs(records):
    need(len(records)==116 and len({r["role"] for r in records})==116,"complete113 plus original three inputs")
    for r in records:
        p=Path(r["path"]);need(p.is_absolute(),"absolute original input")
        need(physical(p)==r["physical_before"]==r["physical_after"],"original complete physical version retained")
        fixed_full(p,r["content"])
    return records
def audit_capture(root,i,src,terminal_pin):
    result=root/("actual/case-%02d-v1/result"%i)
    records={r["path"]:r for r in src["files"]}
    need(len(records)==len(src["files"]),"unique complete carrier names")
    need(all(not Path(n).is_absolute() and ".." not in Path(n).parts for n in records),"relative carrier names")
    names={p.relative_to(result).as_posix() for p in result.rglob("*") if p.is_file()}
    need(names==set(records)|{"REPORT.json"},"complete result-directory membership")
    observations={r["label"]:r for r in src["observations"]}
    snapshots={r["label"]:r["values"] for r in src["snapshots"]}
    traces={k+".complete-trace.json.gz":("public",v)for k,v in observations.items()}
    traces.update({k+".snapshot-trace.json.gz":("snapshot",v)for k,v in snapshots.items()})
    decoded_count=decoded_bytes=encoded_bytes=public_traces=snapshot_traces=endpoint_count=0
    for name,r in sorted(records.items()):
        body=fixed_full(result/name,r);encoded_bytes+=len(body)
        if "decoded" not in r:continue
        want=r["decoded"];h=hashlib.sha256();g=hashlib.sha1(b"blob "+str(want["bytes"]).encode()+b"\0")
        count=0;parts=[];retain=name in traces or name.endswith(".response.after.gz") or name.endswith(".trial-owner.after.gz")
        with gzip.GzipFile(fileobj=io.BytesIO(body),mode="rb") as z:
            while True:
                block=z.read(1048576)
                if not block:break
                h.update(block);g.update(block);count+=len(block)
                need(count<=want["bytes"],"decoded carrier cannot exceed fixed length")
                if retain:parts.append(block)
        need(dict(bytes=count,sha256=h.hexdigest(),git_blob_sha=g.hexdigest())==want,"complete gzip CRC/EOF/SHA/Git "+name)
        decoded_count+=1;decoded_bytes+=count
        raw=b"".join(parts) if retain else None
        if name in traces:
            role,obs=traces[name];trace=json.loads(raw)
            if role=="public":
                for k in ("label","result","exception","steps","calls"):
                    need(trace[k]==obs[k],"entire public trace relation "+name+"/"+k)
                need(isinstance(trace["returns"],list) and isinstance(trace["stores"],list),"complete return/store traces retained")
                public_traces+=1
            else:
                label=name[:-len(".snapshot-trace.json.gz")]
                need(trace["label"]==label and trace["result"]==obs and trace["stores"]==[] and trace["exception"] is None,"complete read-only snapshot trace relation")
                snapshot_traces+=1
            need(trace["steps"]<=20000000,"original per-VM step budget in complete trace")
        if name.endswith(".response.after.gz"):
            label=name[:-len(".response.after.gz")]
            need(list(struct.unpack_from("<10Q",raw))==observations[label]["reply_words"],"actual complete response words")
        if name.endswith(".trial-owner.after.gz"):
            label=name[:-len(".trial-owner.after.gz")]
            need(struct.unpack_from("<Q",raw)[0]==observations[label]["state_status"],"actual Owner status word")
    for label,obs in observations.items():
        need(obs["complete_trace"]==records[label+".complete-trace.json.gz"],"exact public full trace carrier")
        for moment,key in (("before","all_before"),("after","all_after")):
            need(len(obs[key])==4,"all four distinct endpoint buffers")
            for role,p in zip(("request","response","trial-owner","scratch"),obs[key]):
                need(records[label+"."+role+"."+moment+".gz"]["decoded"]==p,"whole endpoint binding")
                endpoint_count+=1
        for index in (0,3):
            need(obs["all_before"][index]==obs["all_after"][index],"original immutable request/scratch")
    for role in ("request","response","trial-owner","scratch"):
        for moment in ("before","after"):
            need(records["original-version3."+role+"."+moment+".gz"]["decoded"]==records["candidate-unchanged-version3."+role+"."+moment+".gz"]["decoded"],"entire original/candidate version3 buffers equal")
    need(public_traces==16 and snapshot_traces==14 and endpoint_count==128,"complete public trace/snapshot/endpoint populations")
    process=result.parent/"process";tb=fixed(process/"TERMINAL.json",terminal_pin);term=json.loads(tb)
    need(term["started"] and term["child_reaped"] and term["stdout_eof"] and term["stderr_eof"] and term["process_group_gone"] and not term["timed_out"] and term["retry_count"]==0,"original complete process lifecycle")
    for name in ("stdout.original.log","stderr.original.log"):
        p=term[name];fixed(process/name,(p["bytes"],p["sha256"]))
    req=term["request"];qb=fixed(process/"REQUEST.json",(req["bytes"],req["sha256"]));q=json.loads(qb)
    need(q["case"]==i and q["limits"]==dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False),"original case and complete limits retained")
    fixed(Path(q["worker"]["path"]),(q["worker"]["bytes"],q["worker"]["sha256"]))
    need(term["argv"][5:]==q["arguments"],"actual original child arguments")
    need(term["actual_child_CPU_within_original_bound"]==(term["actual_child_CPU_seconds"]<=90),"actual waited CPU admission")
    passed=src["status"]=="PASS_PREDECLARED_FINITE_PUBLIC_SOURCE_COHORT_ONLY"
    measured=(src["cpu_seconds"]<=90 and src["elapsed_seconds"]<=120 and all(src["observed_original_resource_admission"].values()) and term["actual_child_CPU_within_original_bound"])
    if passed:need(measured and term["exit_code"]==0,"all original resource predicates for passing cohort")
    else:
        need(src["status"]=="FAIL_OBSERVED_ORIGINAL_RESOURCE_BOUND" and src.get("semantic_predicates_status")=="PASS_PREDECLARED_FINITE_PUBLIC_SOURCE_COHORT_ONLY","recorded complete semantic observation with original resource failure")
        need(not measured and term["exit_code"]==1,"resource failure remains a failed original cohort")
    return dict(case=i,complete_files=len(records),encoded_bytes=encoded_bytes,decoded_carriers=decoded_count,decoded_bytes=decoded_bytes,
        public_traces=public_traces,snapshot_traces=snapshot_traces,endpoint_bindings=endpoint_count,
        original_status=src["status"],original_semantic_predicates_status=src.get("semantic_predicates_status",src["status"]),
        original_case_resource_passed=passed,actual_child_CPU_seconds=term["actual_child_CPU_seconds"],worker_CPU_seconds=src["cpu_seconds"],
        terminal=pin(tb),full_gzip_CRC_EOF_SHA1_SHA256_checked=True,actual_response_words_and_Owner_status_checked=True,
        all_complete_value_snapshots_match_actual_traces=True,raw_Owner_tensor_value_decoder_executed=False)

def main():
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--root",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
    signal.alarm(120);os.nice(max(0,19-os.nice(0)));start=time.monotonic()
    a.output.mkdir(parents=True,exist_ok=False)
    d=dict(schema="heptatorch.finalaf72.all28.complete-captured-readback.v1",status="STARTED",
      population_cases=list(range(28)),all_28_source_cases_passed=False,raw_owner_reader_executed=False,
      HIA_model_rerun=False,Torch_rerun=False,native_executed=False,
      full_SOURCE_admission=False,new_declaration_qualification=False,
      scope="Exact fields in frozen actual observer reports; their original complete buffers and traces remain in separate capsules.",
      inputs=[],comparisons=[],mismatches=[],complete_capture_audits=[])
    common=None
    bb=fixed(a.root/"actual/BATCH_REPORT.json",BATCH);batch=json.loads(bb)
    refroot=a.root/"reference/actual-v1"
    rb=fixed(refroot/"result/REPORT.json",REF);rr=json.loads(rb)
    tb=fixed(refroot/"process/TERMINAL.json",TERMINAL);term=json.loads(tb)
    need(rr["status"]=="PASS_ALL_28_ACTUAL_FIXED_TORCH_CASES_ONLY" and len(rr["cases"])==28,"complete actual reference")
    need(term["exit_code"]==0 and not term["timed_out"] and term["stdout_EOF"] and term["stderr_EOF"] and term["reaped"] and term["process_group_gone"],"actual reference terminal")
    cb=fixed(a.root/"frozen/CASES.json",CASES);spec=json.loads(cb)
    d["inputs"]=[dict(role="reference-report",**pin(rb)),dict(role="reference-terminal",**pin(tb)),dict(role="predeclared-cases",**pin(cb))]
    def compare(label,left,right):
        row=dict(label=label,HIA=left,Torch=right,equal=left==right)
        d["comparisons"].append(row)
        if not row["equal"]:d["mismatches"].append(row)
    for i,sp in SOURCE.items():
        sb=fixed(a.root/("actual/case-%02d-v1/result/REPORT.json"%i),sp);src=json.loads(sb)
        need(src["status"] in ("PASS_PREDECLARED_FINITE_PUBLIC_SOURCE_COHORT_ONLY","FAIL_OBSERVED_ORIGINAL_RESOURCE_BOUND") and len(src["observations"])==16,"complete actual source observations with recorded resource outcome")
        need(src["original_external_callees_executed"]==[],"no host cuts")
        need(src["case"]==i and not src["smoke"],"exact non-smoke source case")
        need({k:src["source"]["candidate"][k]for k in("bytes","sha256")}=={'bytes': 15733074, 'sha256': 'af72a8f9e8ce33239852cba3a1bc1c41428a5e4c12f1349006a90b51807de129'},"exact combined candidate source")
        need([x["label"]for x in src["observations"]]==['undefined-gradient-no-op', 'public92-gradient-assignment', 'original-version3', 'candidate-unchanged-version3', 'candidate-version4-plain', 'momentum-first', 'momentum-continued-dampening', 'nesterov-first', 'decay-maximize-first', 'negative-learning-rate', 'invalid-nesterov', 'invalid-maximize', 'reserved-word', 'misaligned-payload', 'truncated-payload', 'unknown-version'],"complete ordered sixteen-frame population")
        need(all(x["exception"] is None and x["steps"]<=20000000 for x in src["observations"]),"actual whole HIA frames and original step limit")
        need(src["complete_input_bindings_before"]==src["complete_input_bindings_after"],"every complete source input unchanged over original run")
        need(src["final_full_package_population"]==113 and src["final_complete_runtime_functions"]==4524,"exact complete final source population")
        if common is None:common=bind_common_inputs(src["complete_input_bindings_before"])
        else:need(common==src["complete_input_bindings_before"],"identical complete source inputs for all28 cases")
        audit=audit_capture(a.root,i,src,TERMINALS[i]);d["complete_capture_audits"].append(audit)
        print(json.dumps(dict(case=i,complete_capture_audit=True,original_status=src["status"],decoded_bytes=audit["decoded_bytes"])),flush=True)
        need(src["resource_observed"]["CPU"]==[90,90] and src["resource_observed"]["AS"]==[2147483648,2147483648] and src["resource_observed"]["nice"]==19,"original source process limits")
        rp=rr["cases"][i]["report"];rb2=fixed(refroot/("result/case-%02d.json"%i),(rp["bytes"],rp["sha256"]));ref=json.loads(rb2)
        need(src["spec"]==ref["exact_source_fixture_spec"]==spec["cases"][i],"whole fixed case relation")
        d["inputs"].extend([dict(role="HIA-case",case=i,**pin(sb)),dict(role="Torch-case",case=i,**pin(rb2))])
        pn=str(src["fixture"]["parameter"]);gn=str(src["fixture"]["gradient"])
        snaps={x["label"]:x["values"] for x in src["snapshots"]}
        need(len(snaps)==len(src["snapshots"])==14,"full unique source snapshot population")
        need({x["label"] for x in ref["scenarios"]}==set(LABELS) and len(ref["scenarios"])==6,"exact reference scenarios")
        for obs in ref["scenarios"]:
            label=obs["label"];sv=snaps[LABELS[label]];roles={"parameter":pn,"gradient":gn}
            if obs["after"]["buffer"] is not None:
                other=set(sv)-{pn,gn};need(len(other)==1,"one actual distinct momentum node");roles["buffer"]=next(iter(other))
            else:need(set(sv)=={pn,gn},"no hidden source buffer snapshot")
            for role,node in roles.items():
                s=sv[node];t=obs["after"][role];base="%02d/%s/%s"%(i,label,role)
                for sk,tk in (("shape","shape"),("strides","strides"),("rank","rank"),("dtype","dtype_code"),("count","numel"),("logical_bits","logical_bits")):
                    compare(base+"/"+sk,s[sk],t[tk])
                if role!="buffer":
                    previous="momentum-first" if label=="momentum-continued-dampening" else "fixture"
                    compare(base+"/version_delta",s["version"]-snaps[previous][node]["version"],t["version"]-obs["before"][role]["version"])
                elif label=="momentum-continued-dampening":
                    compare(base+"/version_delta",s["version"]-snaps["momentum-first"][node]["version"],t["version"]-obs["before"][role]["version"])
                else:compare(base+"/new_buffer_version",s["version"],t["version"])
            need(obs["step_return_is_none"] and obs["gradient_object_identity_retained"],"actual Torch identity/return")
        for obs in ref["configuration_errors"]:
            need(obs["exception"]["type"]=="ValueError","actual Torch API error class")
            source=[x for x in src["observations"] if x["label"]==obs["label"]]
            need(len(source)==1 and source[0]["reply_words"][3]==7,"source config status relation")
    d["comparison_count"]=len(d["comparisons"]);d["mismatch_count"]=len(d["mismatches"])
    d["status"]="PASS_COMPLETE_CAPTURED_FIELDS_WITH_RECORDED_RESOURCE_FAILURES" if not d["mismatches"] else "FAIL_ACTUAL_CAPTURED_DIFFERENCES"
    d["candidate_source"]={'bytes': 15733074, 'sha256': 'af72a8f9e8ce33239852cba3a1bc1c41428a5e4c12f1349006a90b51807de129'}
    d["original_resource_passed_cases"]=[r["case"]for r in d["complete_capture_audits"]if r["original_case_resource_passed"]]
    d["original_resource_failed_cases"]=[r["case"]for r in d["complete_capture_audits"]if not r["original_case_resource_passed"]]
    d["all_28_source_cases_passed"]=(not d["original_resource_failed_cases"] and not d["mismatches"])
    need(batch["complete_cases"]==28 and batch["passed_cases"]==len(d["original_resource_passed_cases"]) and batch["retries"]==0,"original complete batch retains resource outcome")
    for k in ("complete_files","decoded_carriers","decoded_bytes","encoded_bytes","public_traces","snapshot_traces","endpoint_bindings"):
        d["total_"+k]=sum(r[k]for r in d["complete_capture_audits"])
    d["original_batch_status"]=batch["status"];d["original_batch"]=pin(bb)
    need(bind_common_inputs(common)==common,"all complete source inputs unchanged after entire readback")
    d["complete_source_inputs_rechecked"]=116
    d["CPU_seconds"]=time.process_time();d["actual_resource_limits"]=dict(CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),AS=list(resource.getrlimit(resource.RLIMIT_AS)),nice=os.nice(0))
    d["elapsed_seconds"]=time.monotonic()-start;d["program"]=pin(Path(__file__).read_bytes())
    out=enc(d);p=a.output/"REPORT.json"
    with p.open("xb") as f:f.write(out);f.flush();os.fsync(f.fileno())
    need(p.read_bytes()==out,"whole output readback");signal.alarm(0)
    print(json.dumps(dict(status=d["status"],comparisons=d["comparison_count"],mismatches=d["mismatch_count"],report=pin(out)),sort_keys=True),flush=True)
    return 0 if not d["mismatches"] else 1
if __name__=="__main__":raise SystemExit(main())

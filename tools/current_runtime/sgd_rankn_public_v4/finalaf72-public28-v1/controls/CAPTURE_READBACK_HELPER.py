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

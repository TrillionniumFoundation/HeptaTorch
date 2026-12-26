"""Replay recorded native results; never execute a native image, compiler or Torch."""
import ast,hashlib,json,struct
def need(ok,why):
    if not ok:raise ValueError(why)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def identity(p):return {k:p[k]for k in("bytes","sha256")}
def parse(b):return json.loads(b)
def whole_inverse(row):
    b=row["whole_before_utf8"].encode();a=row["whole_after_utf8"].encode()
    need(pin(b)==row["before"]and pin(a)==row["after"],"inverse endpoints")
    i=row["before_offset"];j=row["after_offset"];x=row["removed_utf8"].encode();y=row["inserted_utf8"].encode()
    need(b[i:i+len(x)]==x and a[j:j+len(y)]==y,"inverse original offsets")
    need(b[:i]+y+b[i+len(x):]==a and a[:j]+x+a[j+len(y):]==b,"whole forward/inverse")
    return b,a
def original_inverse(row):
    b=row["whole_before"].encode();a=row["whole_after"].encode()
    need(pin(b)==row["before"]and pin(a)==row["after"],"original inverse endpoints")
    for reverse in(False,True):
        w=a if reverse else b
        for e in sorted(row["exact_edits"],key=lambda z:z["after_offset"]if reverse else z["before_offset"],reverse=True):
            i=e["after_offset"]if reverse else e["before_offset"]
            x=e["after"if reverse else"before"].encode();y=e["before"if reverse else"after"].encode()
            need(w[i:i+len(x)]==x,"original exact inverse");w=w[:i]+y+w[i+len(x):]
        need(w==(b if reverse else a),"original full inverse")
    return b,a
def functions(raw):
    s=raw.decode();lines=s.splitlines(keepends=True)
    return{n.name:"".join(lines[n.lineno-1:n.end_lineno]).encode()for n in ast.parse(s).body if isinstance(n,ast.FunctionDef)}
def authority(a):
    six={k:v.encode()for k,v in a["whole_six_utf8"].items()}
    need(set(six)=={"request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"},"six original files")
    run=parse(six["request.json"]);q=parse(six["stdin.bin"]);e=parse(six["exit.json"]);w=parse(six["exit.witness.json"])
    status=a["actual_api_status"];streams=a["actual_api_streams"]
    need(run["job_id"]==e["job_id"]==w["job_id"]==status["job_id"]==a["job_id"],"actual job identity")
    need(run["launch_nonce"]==e["launch_nonce"]==w["launch_nonce"]==status["launch_nonce"],"actual nonce")
    need(w["exit_sha256"]==pin(six["exit.json"])["sha256"],"actual terminal witness")
    need(all(status[k]==v for k,v in e.items()),"API versus actual exit")
    need(e["output_complete"]and e["output_durable"]and not e["cancelled"]and not e["timed_out"],"durable complete terminal")
    need(status["terminal_publication_confirmed"],"terminal publication")
    for key,file in(("stdout","stdout.log"),("stderr","stderr.log")):
        z=streams[key]
        need(z["eof"]and z["offset"]==0 and z["next_offset"]==len(six[file])and bytes.fromhex(z["bytes_hex"])==six[file],"actual whole API stream")
    need(not six["stderr.log"],"unexpected stderr")
    terminal=parse(six["stdout.log"].splitlines()[-1]);need(terminal==a["terminal"],"actual terminal JSON")
    return run,q,e,six,terminal
def native_terminal(t):
    need(t["exit_code"]==0 and t["clean_eof"]and t["process_stopped"]and t["error"]is None and t["cleanup_errors"]==[],"native terminal")
    need(t["stderr"]["bytes"]==t["stdout_after_responses"]["bytes"]==0,"native terminal trailing bytes")
def verify_dtype_rows(label,R,Q,read):
    kind="all680"if label.startswith("all680")else"half444"if label.startswith("half444")else"integer1464"
    need(R["native"]==Q["native"]and R["source_index"]==Q["source_index"]and R["client14"]==Q["client14"]and R["client_kind"]==Q["client_kind"],"exact observed endpoint")
    need(R["Torch_executed"]is False and R["Python_numerical_fallback"]is False and R["SOURCE_admission"]is False and R["full_PyTorch_qualification"]is False,"observed scope")
    need("error"not in R and "cleanup_error"not in R,"observer execution error")
    native_terminal(R["native_terminal"]);native_terminal(R["replay"]["terminal"])
    need(R["replay"]["all_wire_bytes_equal"]and R["replay"]["owner"]["status"]=="PASS","complete Owner/fresh replay")
    need(len(R["actual_children"])==2 and all(c["executable"]==Q["native"]["path"]and c["argv"]==[Q["native"]["path"]]for c in R["actual_children"]),"only two native children")
    rows=R["rows"];need(len(rows)==(680 if kind=="all680"else 444 if kind=="half444"else 1464),"original population")
    if kind=="all680":
        ref=parse(read(Q["reference"]));refs=ref["all_dtype_original_records"]
        need(ref["status"]=="PASS_ALL680_FILL_FIXED_REFERENCE"and ref["complete_method_executed"],"original complete reference")
        need(ref["all_dtype_original_fill_calls"]==680 and ref["all_dtype_original_assertion_calls"]==ref["complete_original_assertion_calls"]==1360,"original assertions")
        need(len(ref["eleven_checks"])==11 and all(ref["eleven_checks"].values()),"fixed eleven reference predicates")
        need(ref["original_method"]==Q["original_method"]and pin(ref["original_method"]["whole_method_utf8"].encode())==dict(bytes=815,sha256="74642dd78875dc9c3de29b4563e966e350a8a270b895519046b548f87426bf6b"),"original815 method")
        need([r["id"]for r in rows]==[r["id"]for r in refs]and len(refs)==680,"original680 ordered IDs")
        captured=matched=unsupported=calls=assertions=0
        for row,want in zip(rows,refs):
            if row["status"]=="UNSUPPORTED_PUBLIC_DTYPE":
                need(not row["native_fill_called"]and not row["matched"],"unexecuted dtype remains a gap");unsupported+=1;continue
            need(row["status"]=="CAPTURED"and row["native_fill_called"],"captured native fill")
            before=row["before"];after=row["after"];outcome=row["outcome"]
            checks=dict(original_value_bytes=after["raw"]==want["expected"],original_dtype_identity=after["public_dtype_identity"]and after["dtype_name"]==want["dtype"],
                before_bytes=before["raw"]==want["initial_hex"],before_shape=before["shape"]==want["shape"],after_shape=after["shape"]==want["shape"],
                before_strides=before["strides"]==want["strides"],after_strides=after["strides"]==want["strides"],
                storage_offset=before["storage_offset"]==after["storage_offset"]==want["storage_offset"],
                requires_grad=before["requires_grad"]==after["requires_grad"]==want["requires_grad"],
                before_version=before["version"]==want["version_before"],after_version=after["version"]==want["version_after"],
                version_increment=after["version"]==before["version"]+1,stable_storage=before["storage"]==after["storage"],
                stable_version_object=before["version_id"]==after["version_id"],same_object=outcome==dict(kind="value",same_object=True),no_warnings=row["warnings"]==[])
            need(row["checks"]==checks and row["matched"]==all(checks.values())and row["matched"],"all original680 fields")
            need(row["original_assertions_matched"]==int(checks["original_value_bytes"])+int(checks["original_dtype_identity"]),"two original assertions")
            captured+=1;matched+=1;calls+=1;assertions+=row["original_assertions_matched"]
        need((captured,matched,unsupported,calls,assertions)==(480,480,200,480,960),"observed original680 scope")
        need(all(R[k]==v for k,v in dict(captured=captured,matched=matched,unsupported=unsupported,native_fill_calls=calls,original_assertions_matched=assertions,creation_failed=0,capture_failed=0).items()),"680 independent totals")
        need(R["status"]=="FAIL_ALL680_FILL_NATIVE_GAPS","680 gaps remain failure")
        return dict(cases=680,matched=480,unsupported=200,original_assertions=960,expected_exit_code=1)
    ref=parse(read(Q["boundary_reference"]));plan=parse(read(Q["boundary_plan"]))
    need(ref["status"]==("PASS_FIXED_REDUCED_BOUNDARY_REFERENCE"if kind=="half444"else"PASS_FIXED_INTEGER_BOUNDARY_REFERENCE"),"boundary reference")
    need(len(ref["eleven_checks"])==11 and all(ref["eleven_checks"].values()),"boundary eleven predicates")
    need(ref["plan"]==Q["boundary_plan"]and ref["observed"]==plan["count"]==len(rows)==len(ref["rows"])==len(plan["cases"]),"boundary ordered population")
    for row,want,case in zip(rows,ref["rows"],plan["cases"]):
        need(row["case"]==want["case"]==case and row["id"]==want["id"]==case["id"],"original boundary ID/case")
        checks={k:row[k]==want[k]for k in("id","case","before","after","outcome","warnings")}
        need(row["checks"]==checks and row["matched"]==all(checks.values())and row["matched"],"all boundary result fields")
    need(R["observed"]==R["matched"]==len(rows),"boundary totals")
    need(R["status"]==("PASS_REDUCED_BOUNDARY_NATIVE"if kind=="half444"else"PASS_INTEGER_BOUNDARY_NATIVE"),"boundary native status")
    return dict(cases=len(rows),matched=len(rows),unsupported=0,expected_exit_code=0)
def verify_six(read,contract):
    plan=parse(read(contract["requests"]));A=parse(read(contract["actual_authorities"]))
    need(set(plan)==set(A)=={"all680-canonical","all680-matching","half444-canonical","half444-matching","integer1464-canonical","integer1464-matching"},"six ordered jobs")
    observed={}
    for label,row in plan.items():
        a=A[label];run,Q,e,six,term=authority(a);L=parse(read(row["launch"]))
        need(six["stdin.bin"]==read(row["request"])and run["args"]==L["args"]and run["executable"]==L["executable"],"actual launch/request")
        need(run["args"]==["-I","-S","-B",row["controller"]["path"]],"original interpreter flags")
        for k,v in row["original_resources"].items():need(run[k]==v==L.get(k),"original resources:"+k)
        need(run["memory_max_bytes"]==4294967296 and run["timeout_seconds"]==(300 if label.startswith("all680")else 600),"original budgets")
        X=parse(read(row["inverse"]));C=parse(read(X["controller_inverse"]))
        cb,ca=whole_inverse(C["inverse"]);qb,qa=whole_inverse(X["request"]);lb,la=whole_inverse(X["runtime_request_to_launch"])
        need(ca==read(row["controller"])and qa==six["stdin.bin"]and la==read(row["launch"]),"executed C/Q/L whole inverses")
        fb=functions(cb);fa=functions(ca)
        need(set(fa)==set(fb)|{"_verify_historical_endpoint"}and all(fb[k]==fa[k]for k in fb),"all original test functions unchanged")
        oldQ=parse(qb)
        allowed={"worker","combined_handoff","source_index","cold_report","cold_authority","native","client_root","client14","output"}
        need(set(Q)==set(oldQ)|{"historical_native_request","current_binding_module","current_binding_request"},"explicit binding additions")
        need(all(Q[k]==oldQ[k]for k in oldQ if k not in allowed),"original test/reference/Owner inputs")
        need({r:identity(p)for r,p in Q["client14"].items()}=={r:identity(p)for r,p in oldQ["client14"].items()},"unchanged P1 client bytes")
        need(identity(Q["native"])==identity(contract["native"]),"single native identity")
        R=parse(read(term["report"]));s=verify_dtype_rows(label,R,Q,read)
        need(e["exit_code"]==s["expected_exit_code"],"honest original process outcome")
        observed[label]=dict(**s,job_id=e["job_id"],nonce=e["launch_nonce"],report=term["report"],
            resources=row["original_resources"],frames=R["replay"]["frames"],owner_reads=R["replay"]["owner_reads"],
            artifact_count=len(R["artifacts"]),native_terminal_clean=True,original_functions_unchanged=True)
    return observed

def verify3918(read,handoff_pin,native):
    H=parse(read(handoff_pin));R=parse(read(H["report"]));A=parse(read(H["actual_authority"]))
    X=parse(read(H["complete31_control_inverses"]));Y=parse(read(H["old976a_control_inverses"]));G=parse(read(H["full19_comparisons"]))
    need(len(A)==len(X)==len(Y)==31 and set(A)==set(X)==set(Y),"31 actual jobs and93 inverses")
    need(identity(H["native"])==identity(R["native"])==identity(native),"single3918 native")
    need(H["actual_SOURCE"]is None and R["actual_SOURCE"]is None and R["full_pytorch_rewrite_complete"]is False,"3918 scope")
    reports={}
    for name,a in A.items():
        run,Q,e,six,term=authority(a)
        need(e["exit_code"]==0,"3918 actual success")
        need(a["resources"]==a["original_resources"],"unchanged3918 resources")
        for key,value in a["original_resources"].items():need(run[key]==value,"3918 actual original budget")
        cb,ca=original_inverse(X[name]["controller"]);qb,qa=original_inverse(X[name]["request"]);rb,ra=original_inverse(X[name]["runtime_request"])
        need(qa==six["stdin.bin"]and ra==six["request.json"]and run["args"][-1].encode()==ca,"3918 actual complete CQL")
        for field,actual in(("controller",ca),("request",qa),("runtime_request",ra)):
            before,after=original_inverse(Y[name][field]);need(after==actual,"976a complete CQL endpoint")
            if field=="controller":need(before==after,"all3918 controller bodies remain976a")
        report_raw=read(term["report"]);need(report_raw.decode()==a["whole_report_utf8"],"complete3918 reports")
        reports[name]=parse(report_raw)
    need(len(G)==19 and len({g["group"]for g in G})==19,"19 complete groups")
    cases=passed=0;summary=[]
    for g in G:
        need(identity(g["source_native"])==identity(native)and g["actual_SOURCE"]is None,"group native/source boundary")
        c_raw=read(g["comparison"]);need(c_raw.decode()==g["whole_comparison_utf8"],"complete original comparison")
        c=parse(c_raw);count=g["cases"];need(c["passed"]==g["passed"]==count and g["failed"]==0,"all group cases passed")
        rows=c.get("rows")if isinstance(c.get("rows"),list)else c.get("cases")if isinstance(c.get("cases"),list)else None
        if rows is not None:
            need(len(rows)==count and sum(bool(z["passed"]if"passed"in z else z["pass"])for z in rows)==count,"every comparison row")
        else:need(g["group"]=="messages42"and len(c["compared"])==42 and not c["errors"],"messages42 original comparison")
        for key in("original_worker","actual_worker","original_comparator","original_plan","reference"):read(g[key])
        if g["worker_exact_adapter_inverse"]is not None:read(g["worker_exact_adapter_inverse"])
        need(g["capture_job"]in A and(g["comparison_job"]is None or g["comparison_job"]in A),"actual group jobs")
        read(g["actual_report"]);cases+=count;passed+=c["passed"]
        summary.append({k:g[k]for k in("group","cases","passed","failed","owner_replay_summary")})
    need(cases==passed==H["cases"]==H["passed"]==R["cases"]==R["passed"]==3918 and H["failed"]==R["failed"]==0,"complete3918 totals")
    need(R["original_frac168_exact_three_frame_adapter_preserved"]and R["original_messages42_single_link_provenance_preserved"],"existing finite adapters")
    need(R["original_976a_six_mish_failures_preserved"]and R["no_cross_image_result_addition"],"original failures and same-image boundary")
    read(H["original_failures"])
    return dict(cases=cases,passed=passed,groups=summary,actual_jobs=31,original_resources_preserved=True,
                original_comparators_preserved=True,recorded_owner_and_wire_results_preserved=True,
                actual_SOURCE=None,full_PyTorch_qualification=False)

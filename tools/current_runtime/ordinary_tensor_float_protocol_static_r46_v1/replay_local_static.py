#!/usr/bin/env python3
"""Offline replay of recorded scalar-float behavior, complete frames and Owner states."""
import argparse,ast,base64,hashlib,json,lzma,pathlib,struct,sys,types,zlib
ROOT=pathlib.Path(__file__).resolve().parent
def require(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def raw(rel):
    p=ROOT/rel;s=p.lstat();require(p.is_file() and not p.is_symlink() and s.st_nlink==1,"regular package member");return p.read_bytes()
def js(rel):return json.loads(raw(rel))
def load(name,rel):
    m=types.ModuleType(name);m.__file__=str(ROOT/rel);sys.modules[name]=m
    exec(compile(raw(rel),str(ROOT/rel),"exec"),m.__dict__);return m
BUNDLES={}
def artifact(group,rel):
    e=INDEX[group][rel];name=e["bundle"]
    if name not in BUNDLES:BUNDLES[name]=js(name)["files"]
    row=BUNDLES[name][rel]
    require({k:row[k] for k in ("original","published")}=={k:e[k] for k in ("original","published")},"artifact index identity")
    d=zlib.decompressobj();b=d.decompress(base64.b64decode(row["data"],validate=True))+d.flush()
    require(d.eof and not d.unused_data and not d.unconsumed_tail and pin(b)==e["published"],"whole logical artifact")
    return b
def obj(group,rel):return json.loads(artifact(group,rel))
def frames(b,magic):
    at=0;result=[]
    while at<len(b):
        require(b[at:at+8]==magic and at+16<=len(b),"complete owned frame")
        n=struct.unpack_from("<Q",b,at+8)[0]
        require(32<=n<=1048576 and at+16+n<=len(b),"bounded owned body")
        result.append(b[at+16:at+16+n]);at+=16+n
    require(at==len(b),"no stream tail");return result
MESSAGE="Converting a tensor with requires_grad=True to a scalar may lead to unexpected behavior.\nConsider using tensor.detach() first."
SUFFIX=" (Triggered internally at /__w/pytorch/pytorch/torch/csrc/autograd/generated/python_variable_methods.cpp:820.)"
def normalized(event):
    v=json.loads(json.dumps(event))
    for w in v["warnings"]:
        if w["type"]=="builtins.UserWarning":
            require(w["text"]==MESSAGE+SUFFIX,"complete pinned reference warning origin");w["text"]=MESSAGE
    if v.get("exception",{}).get("type")=="builtins.UserWarning":
        require(v["exception"]["text"]==MESSAGE+SUFFIX,"complete pinned warning exception origin");v["exception"]["text"]=MESSAGE
    return v

def check_inverse(d):
    before=d["whole_before"].encode();after=d["whole_after"].encode();cur=before
    for e in reversed(d["exact_edits"]):
        at=e["before_offset"];old=e["whole_before"].encode()
        require(cur[at:at+len(old)]==old,"complete control forward span");cur=cur[:at]+e["whole_after"].encode()+cur[at+len(old):]
    require(cur==after,"whole repaired control")
    for e in reversed(d["exact_edits"]):
        at=e["after_offset"];old=e["whole_after"].encode()
        require(cur[at:at+len(old)]==old,"complete control inverse span");cur=cur[:at]+e["whole_before"].encode()+cur[at+len(old):]
    require(cur==before,"complete original control restored")

def main():
    global INDEX
    ap=argparse.ArgumentParser();ap.add_argument("--output",required=True);args=ap.parse_args();out=pathlib.Path(args.output).resolve()
    require(not out.exists() and ROOT not in out.parents and out!=ROOT,"fresh output outside package")
    lock=js("LOCK.json");members=lock["files"];actual={str(p.relative_to(ROOT)) for p in ROOT.rglob("*") if p.is_file()}
    require(actual==set(members)|{"LOCK.json","MANIFEST.json"},"complete package membership")
    for rel,e in members.items():
        b=raw(rel);require(pin(b)=={k:e[k] for k in ("bytes","sha256")} and git(b)==e["git_blob_sha1"],"complete member "+rel)
    require(js("MANIFEST.json")["files"]==dict(members,**{"LOCK.json":dict(**pin(raw("LOCK.json")),git_blob_sha1=git(raw("LOCK.json")))}),"full manifest")
    dependencies=js("DEPENDENCIES.json")
    for dep in dependencies["files"]:
        p=ROOT.parents[2]/dep["path"];s=p.lstat();b=p.read_bytes()
        require(p.is_file() and not p.is_symlink() and s.st_nlink==1 and pin(b)=={k:dep[k] for k in ("bytes","sha256")} and git(b)==dep["git_blob_sha1"],"pinned existing repository dependency")
        require(b"def assertEqual(" in b,"whole original comparison implementation")
    def audit(event,args):
        if event=="import" and (args[0]=="torch" or str(args[0]).startswith("torch.")):raise RuntimeError("offline replay has no Torch")
        if event=="subprocess.Popen" or event in ("os.system","os.fork","os.forkpty") or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("offline replay has no child or network")
    sys.addaudithook(audit);INDEX=js("ARTIFACTS.json")
    for group,rows in INDEX.items():
        for rel in rows:artifact(group,rel)
    S=js("static/PROPOSAL_REPORT.json");T=load("float_public_T","code/TRANSFORM.py");V=load("float_public_V","code/INDEPENDENT_VERIFIER.py")
    before=raw("client/before/heptatorch/_tensor.py");after=raw("client/after/heptatorch/_tensor.py")
    cpp=raw("upstream/tools/autograd/templates/python_variable_methods.cpp")
    cast=raw("upstream/torch/headeronly/util/TypeCast.h");overflows=raw("upstream/torch/headeronly/util/overflows.h")
    require(T.transform(before)==after and T.inverse(after)==before,"whole exact product inverse")
    facts=V.verify(before,after,cpp,cast,overflows);require(facts==S["facts"],"independent complete product verifier")
    iv=js("static/COMPLETE_SOURCE_FORWARD_INVERSE.json")
    require(iv["before"].encode()==before and iv["after"].encode()==after and iv["restored"].encode()==before,"original full inverse bytes")
    require(len(S["client14_before"])==len(S["client14_after"])==14,"complete canonical14")
    for rel,b in S["client14_before"].items():
        original=raw("client/before/"+rel);require(pin(original)=={k:b[k] for k in ("bytes","sha256")},"full original client")
        value=after if rel=="heptatorch/_tensor.py" else original
        require(pin(value)=={k:S["client14_after"][rel][k] for k in ("bytes","sha256")},"full candidate and identical other13")
    negative=[]
    for name,bad in [
        ("wrong_complex_error",after.replace(b"value cannot be converted to type double without overflow",b"complex conversion refused",1)),
        ("wrong_numel_error",after.replace(b"only one element tensors can be converted to Python scalars",b"wrong scalar error",1)),
        ("warning_flag_not_consumed",after.replace(b"_SCALAR_REQUIRES_GRAD_WARNED = True",b"_SCALAR_REQUIRES_GRAD_WARNED = False",1)),
        ("outside_method_changed",after.replace(b"return bool(self.item())",b"return True",1)),
        ("warning_under_wrong_grad_condition",after.replace(b"metadata.requires_grad and is_grad_enabled()",b"metadata.requires_grad",1))]:
        require(bad!=after,"real negative control")
        try:V.verify(before,bad,cpp,cast,overflows)
        except (AssertionError,ValueError):negative.append(dict(name=name,rejected=True))
        else:raise ValueError("accepted negative "+name)
    try:T.transform(after)
    except ValueError:negative.append(dict(name="duplicate_transform",rejected=True))
    else:raise ValueError("duplicate insertion accepted")
    require(negative==S["negative_controls"],"six original static rejection controls")
    for repair in js("static/FIRST_CLI_FAILURE_AND_COMPLETE_REPAIR.json")["repairs"]:check_inverse(repair)
    original_native=raw("client/before/heptatorch/_native.py")
    require(b"[(60130, int(enabled))]" in original_native and b"set_native_mode(False)" in original_native
        and b"set_native_mode(True)" in original_native and b"if is_grad_enabled():" in original_native,"unchanged native grad-mode request contract")
    common=load("ITEM_COMMON","code/ITEM_COMMON.py");native=load("float_public_native_decode","client/before/heptatorch/_native.py")
    owner=load("float_public_owner","code/owner/owner_observer.py")
    catalog=js("static/CASES.json");require(len(catalog["groups"]["normal"])==106 and len(catalog["groups"]["warning_error_first"])==3,"fixed109")
    expected_counts={"before_normal":(106,666,214,106),"after_normal":(106,1062,214,0),
        "before_warning_error_first":(3,20,8,3),"after_warning_error_first":(3,29,8,0)}
    summaries={}
    for group,rows in catalog["groups"].items():
        ref=obj("reference_"+group,"REPORT.json")
        require(ref["status"]=="PASS_FLOAT_PROTOCOL_FIXED_REFERENCE_CAPTURE" and ref["case_group"]==group
            and ref["cases"]==len(rows)==len(ref["events"]) and len(ref["eleven_checks"])==11 and all(ref["eleven_checks"].values()),"whole actual reference")
        require(ref["reference_torch_version"]=="2.15.0+cpu" and ref["reference_torch_git"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e","exact reference wheel")
        require(not ref["Dynamo_executed"] and not ref["original_full_test_methods_executed"] and not ref["full_PyTorch_qualification"],"explicit reference scope")
        for spec,event in zip(rows,ref["events"]):
            require(spec["id"]==event["id"] and spec["label"]==event["label"] and event["dtype"]=="torch."+spec["dtype"],"fixed input order")
            require(event["input_logical_bytes_before"]==event["input_logical_bytes_after"],"reference input preserved")
            require(event["requires_grad"]==spec["requires_grad"],"actual gradient metadata")
        for version in ("before","after"):
            key=version+"_"+group;r=obj(key,"REPORT.json");count,nframes,nowner,nfail=expected_counts[key]
            require(r["case_count"]==count and r["frames"]==nframes and r["failed_contracts"]==nfail,"actual finite counts")
            require(r["status"]==("FAIL_SCALAR_FLOAT_FINITE_NATIVE" if version=="before" else "PASS_SCALAR_FLOAT_FINITE_NATIVE"),"baseline retained")
            require(r["native"]["bytes"]==16433152 and r["native"]["sha256"]==lock["native_sha256"],"same original cold native image")
            require(len(r["events"])==len(r["checks"])==len(r["owner_checks"])==count,"all original events and checks")
            failed=0
            for expected,event,check in zip(ref["events"],r["events"],r["checks"]):
                good=event==normalized(expected);failed+=not good
                require(check["status"]==("PASS" if good else "FAIL") and check["id"]==event["id"],"independent full behavior comparison")
                require(event["input_logical_bytes_before"]==event["input_logical_bytes_after"],"native input bytes unchanged")
            require(failed==nfail,"all errors independently counted")
            req=artifact(key,"native/transport/requests.frames.bin");res=artifact(key,"native/transport/responses.frames.bin")
            require(req==artifact(key,"replay/requests.frames.bin") and res==artifact(key,"replay/responses.frames.bin"),"whole recorded streams")
            rf,sf=frames(req,b"HTOWNR01"),frames(res,b"HTOWNS01");require(len(rf)==len(sf)==nframes,"complete frame counts")
            for body in sf:native._parse_response(body)
            for terminal in (r["native_terminal"],r["replay_terminal"]):
                require(terminal["exit_code"]==0 and terminal["clean_eof"] and terminal["process_stopped"] and not terminal["cleanup_errors"]
                    and terminal["stderr"]["bytes"]==terminal["stdout_after_responses"]["bytes"]==0,"clean native children")
            observations=obj(key,"native/owners/index.json");replay=r["owner_replay"]
            require(len(observations)==replay["reads"]==replay["expected_reads"]==nowner and replay["status"]=="PASS","complete Owner replay")
            byraw={}
            for row,replayed in zip(observations,replay["records"]):
                if row["raw"] not in byraw:
                    d=lzma.LZMADecompressor();b=d.decompress(artifact(key,"native/owners/"+row["raw"]))
                    require(d.eof and not d.unused_data,"complete compressed Owner");byraw[row["raw"]]=b
                b=byraw[row["raw"]];require(len(b)==row["length"] and hashlib.sha256(b).hexdigest()==row["sha256"],"entire Owner bytes")
                require(replayed["equal"] is True and replayed["sha256"]==row["sha256"] and replayed["bytes"]==row["length"] and replayed["frame"]==row["frame"],"original fresh Owner comparison")
                mem=owner.Memory(b);census=obj(key,"native/owners/"+row["census"]["path"])
                tables={str(k):{str(t):list(v) for t,v in owner.live_rows(mem,k).items()} for k in range(1,9)}
                nodes={str(i):list(owner.indexed_node(mem,i)) for i in range(1,mem.q(8)) if owner.indexed_node(mem,i)[38]}
                require(census["all_eight_live_tables"]==tables and census["all_live_descriptors84"]==nodes and census["live_counts"]==mem.live_counts(),"every table and live84 descriptor")
            for check in r["owner_checks"]:
                spec=rows[check["id"]];require(spec["id"]==check["id"],"original case for mode control")
                bodies=[common.commands(body) for body in rf[check["frame_start"]:check["frame_end"]]]
                if version=="before":require(bodies==[],"missing protocol sends no numerical conversion")
                reads=bodies
                if not spec["grad_enabled"]:
                    require(len(bodies)%3==0,"complete original no-grad frame triples")
                    reads=[]
                    for offset in range(0,len(bodies),3):
                        require(bodies[offset]==[[60130,0,0,0,0,0,0,0]] and
                            bodies[offset+2]==[[60130,1,0,0,0,0,0,0]],"exact off/read/restore sequence")
                        for delta,flag in ((0,0),(2,1)):
                            reply=native._parse_response(sf[check["frame_start"]+offset+delta])
                            require(len(reply)==1 and reply[0].opcode==60130 and reply[0].value==flag
                                and not reply[0].payload,"complete original gradient-mode acknowledgement")
                        reads.append(bodies[offset+1])
                commands=[c for body in reads for c in body]
                for c in commands:
                    require(c[0] in (13,96,98,147),"only metadata and logical-value reads within original mode control")
                    if c[0]==147:require(c[1]==1 and c[2] in (2,3),"rank-N read-only protocol")
                previous=common.commands(rf[check["frame_start"]-1])[-1]
                require(previous[0]==98 or previous[:3]==[147,1,3],"actual preceding complete logical input read")
                handle=previous[1] if previous[0]==98 else previous[3]
                bm=owner.Memory(byraw[check["before"]["raw"]]);am=owner.Memory(byraw[check["after"]["raw"]])
                require(all(owner.live_rows(bm,k)==owner.live_rows(am,k) for k in range(1,9)) and bm.node(handle)==am.node(handle),"all8/input84 preserved by conversion")
            initial=owner.Memory(byraw[observations[0]["raw"]]);roots=owner.live_rows(initial,1);require(len(roots)==1,"first bound root")
            token,row=next(iter(roots.items()));node=initial.node(token)
            owner.descriptor_only_contract(byraw[observations[-1]["raw"]],row[6],node[27],node[28])
            summaries[key]=dict(cases=count,failures=nfail,frames=nframes,Owner_reads=nowner,all8_and_input84_checks=count,native_exit=0,replay_exit=0)
    comparison=obj("comparison","REPORT.json");require(comparison["status"]=="PASS_DIFFERENTIAL_SCALAR_FLOAT_ORIGINAL_COMPARISON" and comparison["original_comparison_calls"]==len(comparison["events"])==218,"all original comparison calls")
    require(len(comparison["provenance"]["checks"])==11 and all(comparison["provenance"]["checks"].values()),"original comparator provenance")
    for e in comparison["events"]:
        require(e["status"]==("FAIL_ORIGINAL_ASSERT_EQUAL" if e["client_version"]=="before" else "PASS"),"actual original assertion result")
    require(b"case.assertEqual(actual,expected_record(expected))" in raw("code/COMPARE.py"),"original comparison call unchanged")
    authorities=js("ACTUAL_AUTHORITIES.json");resources=js("RESOURCE_CONTRACT.json")
    for role,e in authorities.items():
        group="authority/"+role;request=obj(group,"request.json");start=obj(group,"started.json");ex=obj(group,"exit.json");witness=obj(group,"exit.witness.json")
        require(ex["exit_code"]==e["expected_exit"] and ex["output_complete"] and ex["output_durable"] and not ex["timed_out"] and not ex["cancelled"],"actual full terminal")
        require(ex["job_id"]==request["job_id"]==start["job_id"]==witness["job_id"] and ex["launch_nonce"]==request["launch_nonce"]==start["launch_nonce"]==witness["launch_nonce"],"same actual job/nonce")
        require(witness["exit_sha256"]==INDEX[group]["exit.json"]["original"]["sha256"],"original witness")
        for stream in ("stdout","stderr"):
            original=INDEX[group][stream+".log"]["original"]
            require(ex["log_bytes"][stream]["seen"]==ex["log_bytes"][stream]["stored"]==original["bytes"] and ex["log_synced"][stream] and not ex["log_truncated"][stream] and ex["log_errors"][stream] is None,"full actual logs")
        require(all(request.get(k)==resources[role][k] for k in ("executable","args","cwd","env","nice","timeout_seconds","memory_max_bytes","cpu_quota_percent")),"original resources")
        if e["status"] is None:
            require(e["kind"]=="packaging" and e["expected_exit"]==1 and not artifact(group,"stdout.log")
                and e["failure_signature"].encode() in artifact(group,"stderr.log"),"complete original checker failure")
            continue
        require(not artifact(group,"stderr.log"),"empty actual stderr")
        stdout=json.loads(artifact(group,"stdout.log"));require(stdout["status"]==e["status"],"actual worker result")
        if e["kind"]=="packaging":continue
        if role!="proposal":
            require(artifact(group,"stdin.bin")==artifact(role,"REQUEST.raw.json"),"complete actual worker input")
            require(stdout["report"]["sha256"]==INDEX[role]["REPORT.json"]["original"]["sha256"] and stdout["report"]["bytes"]==INDEX[role]["REPORT.json"]["original"]["bytes"],"original report bound by stdout")
    report=dict(status="PASS_PORTABLE_SCALAR_FLOAT_STATIC_REPLAY",package_files=len(actual),client_members=14,
        changed_methods=["Tensor.__float__"],added_warning_helpers=1,whole_inverse=True,unchanged_other13=True,
        contract_derived_cases=109,original_comparison_calls=218,recorded_actual=summaries,
        verifier_rejection_controls=negative,actual_authorities=len(authorities),fixed_reference_predicates=11,
        original_Dynamo_test_methods_executed=False,set_warn_always_API_implemented=False,
        exact_warning_suffix_projection_only=True,executed_now=dict(native=False,Torch=False,SOURCE=False,compiler=False,cold=False),
        HIA_native_image_unchanged=True,all17_closed=False)
    out.mkdir(parents=True,exist_ok=False);b=enc(report)
    with (out/"REPORT.json").open("xb") as f:f.write(b)
    require((out/"REPORT.json").read_bytes()==b,"complete report readback")
    print(json.dumps(dict(status=report["status"],report=dict(path=str(out/"REPORT.json"),**pin(b))),sort_keys=True),flush=True)
if __name__=="__main__":main()

#!/usr/bin/env python3
"""Complete existing196 byte readback; original strict diff/Owner decoders; no native execution."""
import argparse, ast, base64, hashlib, json, lzma, os, resource, signal, stat, struct, sys, time, zlib
from pathlib import Path
def require(ok, message):
    if not ok: raise AssertionError(message)
def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def definition(text,name):
    ns=[n for n in ast.parse(text).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name==name]
    require(len(ns)==1,"one complete original definition "+name)
    n=ns[0]
    return "".join(text.splitlines(keepends=True)[n.lineno-1:n.end_lineno])
def main():
    p=argparse.ArgumentParser();p.add_argument("--request",type=Path,required=True);args=p.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(120)
    started=time.monotonic();request_raw=args.request.read_bytes();q=json.loads(request_raw);watched={};reads={}
    def read(row):
        path=str(Path(row["path"]));fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
        try:
            a=os.fstat(fd);require(stat.S_ISREG(a.st_mode) and a.st_nlink==1,"single regular input "+path)
            with os.fdopen(fd,"rb",closefd=False) as f:raw=f.read()
            b=os.fstat(fd)
            require((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(b.st_dev,b.st_ino,b.st_size,b.st_mtime_ns,b.st_ctime_ns),"stable whole read "+path)
        finally:os.close(fd)
        identity={"path":path,**pin(raw)}
        require(pin(raw)=={k:row[k] for k in ("bytes","sha256")},"whole input pin "+path)
        require(path not in watched or watched[path]==identity,"repeated input identity")
        watched[path]=identity;reads[path]=reads.get(path,0)+1
        return raw
    require(read(q["controller"])==Path(__file__).read_bytes(),"executing pinned readback")
    def audit(event,arguments):
        if event in ("subprocess.Popen","os.system","os.fork","os.forkpty") or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("no process or network")
        if event=="import" and (arguments[0] in ("torch","numpy") or str(arguments[0]).startswith(("torch.","numpy."))):raise RuntimeError("no numerical runtime")
    sys.addaudithook(audit);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
    def put(name,value):
        raw=value if isinstance(value,bytes) else (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
        path=O/name
        with path.open("xb") as f:f.write(raw)
        require(path.read_bytes()==raw,"complete create-only output "+name)
        return {"path":str(path),**pin(raw)}
    put("REQUEST.json",request_raw)
    strict_source=read(q["strict_comparer"]).decode();strict_body=definition(strict_source,"diff");scope={}
    exec(compile(strict_body,"<unchanged-original-strict-diff>","exec"),scope);diff=scope["diff"]
    owner_source=read(q["owner_observer"]).decode();owner_names=("require","Memory","indexed_node","live_rows","descriptor_only_contract")
    owner_bodies={n:definition(owner_source,n) for n in owner_names};owner_scope={"struct":struct,"BASE":139264,"MASK":(1<<64)-1}
    for name in owner_names:exec(compile(owner_bodies[name],"<unchanged-original-owner-"+name+">","exec"),owner_scope)
    original_code=read(q["original_controller"]).decode();reference_code=read(q["fixed_reference_controller"]).decode()
    original_bodies={n:definition(reference_code,n) for n in ("need","atom","scalar","error","warnrows","observe")};original_bodies["diff"]=strict_body
    original_bodies.update({n:definition(original_code,n) for n in ("terminal","replay","NativeAPI","release_since","open_batch","close_batch")})
    common_raw=read(q["common"]);records=json.loads(read(q["original_records"]))
    require(records["selected_ids"]==q["case_ids"] and len(records["rows"])==196,"whole original196 population")
    expected=[]
    for rr in records["rows"]:
        rb=rr["reference"]["whole_utf8"].encode();require(pin(rb)=={k:rr["reference"][k] for k in ("bytes","sha256")},"whole original reference record");expected.append(json.loads(rb))
    del records
    require([x["case_id"] for x in expected]==q["case_ids"],"ordered original196 reference")
    old_report=json.loads(read(q["old_report"]));old_observations=json.loads(read(old_report["observations"]))
    require(old_report["status"]=="FAIL_ORIGINAL196_DIFFERENCES" and old_report["observed"]==196 and old_report["matched"]==192 and old_report["mismatched"]==4,"frozen actual failed196")
    old_differences=json.loads(read(old_report["differences"]))
    require([x["case"]["id"] for x in old_differences]==[2926,2927,2928,2929],"four actual historical failures")
    results={};observations={};observation_bytes={};released_bindings={}
    for kind in ("canonical","matching"):
        cr=q["clients"][kind];r=json.loads(read(cr["report"]));root=Path(cr["report"]["path"]).parent;artifacts=r["artifacts"]
        require(r["status"]=="PASS_ORIGINAL196_NUMERICAL_OWNER_AND_REPLAY" and r["client_kind"]==kind and r["observed"]==r["matched"]==196 and r["mismatched"]==0,"actual complete196 PASS")
        require(r["case_ids"]==q["case_ids"] and r["source_counts"]=={"complex64":98,"complex128":98} and r["original_reference_batch_size"]==128 and r["expected_sessions"]==7,"fixed196 population")
        require(r["source_index"]==q["source_index"] and r["native"]==q["native"] and r["cold_report"]==q["cold_report"],"actual new source/cold/native binding")
        require(r["complete_SOURCE_admission"] is None and r["full3043_qualification"] is False,"no wider qualification transfer")
        require(r["native_budget"]["wall_limit_seconds"]==1200 and r["native_budget"]["address_space_limit_bytes"]==4294967296 and r["native_budget"]["memory_max_bytes"]==4294967296,"original native limits")
        wanted_paths=set()
        for name,row in artifacts.items():
            require(not Path(name).is_absolute() and ".." not in Path(name).parts and Path(row["path"])==root/name,"exact artifact path")
            read(row);wanted_paths.add(str(root/name))
        require({str(p) for p in root.rglob("*") if p.is_file()}==wanted_paths|{str(root/"REPORT.json")},"all actual artifacts indexed")
        def artifact(path):
            name=str(Path(path).relative_to(root));require(name in artifacts and artifacts[name]["path"]==str(path),"indexed complete artifact")
            return read(artifacts[name])
        er=json.loads(read(cr["envelope_report"]));require(er["status"]=="PASS_EXACT_ZLIB_BASE64_TRANSPORT" and er["inputs"]==6,"six exact envelopes");six={}
        for ent in er["files"]:
            source=ent["source"];original_raw=read(source);envelope=json.loads(read(ent["envelope"]));packed=base64.b64decode(envelope["data_base64"],validate=True)
            require(pin(packed)==envelope["compressed"],"whole compressed bytes");dec=zlib.decompressobj();raw=dec.decompress(packed)+dec.flush()
            require(dec.eof and not dec.unused_data and not dec.unconsumed_tail and raw==original_raw and pin(raw)==envelope["uncompressed"]==ent["decompressed"],"whole exact original byte envelope")
            require(ent["complete_roundtrip_equal"] and ent["source_unchanged"] and ent["original_json_reserialized"] is False,"original bytes unmodified")
            six[source["name"]]={"source":source,"envelope":ent["envelope"],"compressed":ent["compressed"]}
        require(set(six)=={"REPORT.json","DIFFERENCES.json","OBSERVATIONS.json","EVIDENCE.json","AUTOGRAD_OWNER_CHECKPOINTS.json","ORIGINAL_FUNCTION_CUSTODY.json"},"six complete original files")
        observed_raw=read(r["observations"]);obs=json.loads(observed_raw)
        require([x["case_id"] for x in obs]==q["case_ids"] and not diff(expected,obs),"unchanged strict complete196 comparison")
        require(json.loads(read(r["differences"]))==[],"whole differences empty")
        evidence=json.loads(read(r["evidence"]));checkpoints=json.loads(read(r["checkpoints"]))
        custody=json.loads(artifact(root/"ORIGINAL_FUNCTION_CUSTODY.json"));req=json.loads(artifact(root/"REQUEST.json"))
        require(custody["whole_functions"]==original_bodies and custody["whole_common"].encode()==common_raw and custody["strict_comparison_changed"] is False and custody["Owner_capture_and_replay_changed"] is False and custody["selected_cases"]==q["case_ids"],"all13 exact original bodies/common")
        require(req==json.loads(read(cr["request"])) and req["native"]==q["native"] and req["source_index"]==q["source_index"],"actual request full identity")
        require(len(r["actual_children"])==14 and len(r["batches"])==7,"original7batches14children")
        for child in r["actual_children"]:require(child=={"executable":q["native"]["path"],"argv":[q["native"]["path"]],"cwd":None,"env":{"PATH":""}},"only exact native child")
        require([e["case_id"] for e in evidence]==q["case_ids"] and all(e["matched"] is True for e in evidence),"all196 evidence matched")
        require(len(checkpoints)==1372,"complete1372 checkpoints")
        all_records={};batch_results=[];capture_frames=owner_reads=unique_owners=0;wire_by_batch=[]
        for bi,b in enumerate(r["batches"]):
            base=Path(b["root"])
            require(base==root/"batches"/("%04d"%bi) and b["index"]==bi and b["first_child"]==2*bi and b["status"]=="PASS_NATIVE_OWNER_AND_WHOLE_REPLAY" and b["audit_after_release"] is True,"complete original batch")
            counts={};wires={}
            for role in ("native","replay"):
                terminal=json.loads(artifact(base/role/"transport.json"));saved=b["native_terminal"] if role=="native" else b["replay"]["terminal"]
                require(terminal==saved and terminal["exit_code"]==0 and terminal["error"] is None and terminal["clean_eof"] is True and terminal["process_stopped"] is True and terminal["automatic_request_retry"] is False and terminal["cleanup_errors"]==[] and terminal["binary_before"]==terminal["binary_after"]=={k:q["native"][k] for k in ("bytes","sha256")} and terminal["completed_frames"]==terminal["attempted_frames"],"complete clean original terminal")
                rw=artifact(base/role/"requests.frames.bin");sw=artifact(base/role/"responses.frames.bin");lines_raw=artifact(base/role/"frames.jsonl")
                require(pin(rw)==terminal["requests.frames.bin"] and pin(sw)==terminal["responses.frames.bin"] and pin(lines_raw)==terminal["frames.jsonl"],"full wire terminal pins")
                for filename,field in (("stderr.bin","stderr"),("stdout-after-responses.bin","stdout_after_responses")):
                    empty=artifact(base/role/filename);require(empty==b"" and pin(empty)==terminal[field],"empty stderr/extra stdout")
                at=bt=count=0
                for line in lines_raw.splitlines():
                    row=json.loads(line);require(row["frame"]==count+1 and at+16<=len(rw) and bt+16<=len(sw),"complete ordered frame header")
                    rm,rn=struct.unpack_from("<8sQ",rw,at);sm,sn=struct.unpack_from("<8sQ",sw,bt)
                    require(rm==b"HTOWNR01" and sm==b"HTOWNS01" and at+16+rn<=len(rw) and bt+16+sn<=len(sw),"complete original wire frame extent")
                    a=rw[at:at+16+rn];z=sw[bt:bt+16+sn]
                    require(pin(a)==row["request"] and pin(z)==row["response"],"every original frame exact bytes")
                    at+=len(a);bt+=len(z);count+=1
                require(at==len(rw) and bt==len(sw) and count==terminal["completed_frames"],"whole wire no suffix")
                counts[role]=count;wires[role]=(rw,sw)
            require(wires["native"]==wires["replay"] and counts["native"]==counts["replay"]==b["replay"]["frames"] and b["replay"]["all_wire_bytes_equal"] is True,"within-client full capture/replay identity")
            capture_frames+=counts["native"]
            wire_by_batch.append({"batch":bi,"capture_frames":counts["native"],"request":pin(wires["native"][0]),"response":pin(wires["native"][1])})
            del wires,rw,sw,lines_raw
            rows_raw=artifact(base/"native/owners/index.json");rows=json.loads(rows_raw);summary=json.loads(artifact(base/"native/owners/SUMMARY.json"))
            require(summary==b["owner_summary"] and summary["index"]==pin(rows_raw) and summary["all_eight_tables_checked"] is True and summary["only_descriptor_pages_remain"] is True and summary["full_owner_reads"]==len(rows),"complete original Owner summary")
            replay_owner=json.loads(artifact(base/"replay/full-owner-replay.json"))
            require(replay_owner==b["replay"]["owner"] and replay_owner["status"]=="PASS" and replay_owner["reads"]==replay_owner["expected_reads"]==len(rows)==b["replay"]["owner_reads"] and len(replay_owner["records"])==len(rows),"all original Owner replay records")
            decoded={};root_identity=None;labels={}
            for oi,(row,replay_row) in enumerate(zip(rows,replay_owner["records"])):
                require(row["label"] not in labels and row["live"]==1 and row["pointer"]>0 and 0<=row["frame"]<=counts["native"] and (oi==0 or row["frame"]>=rows[oi-1]["frame"]),"ordered full Owner capture")
                require(replay_row=={"frame":row["frame"],"sha256":row["sha256"],"bytes":row["length"],"equal":True},"each original full-byte Owner replay")
                owner_path=base/"native/owners"/row["raw"];require(row["raw"]==row["sha256"]+".owner.xz","exact Owner raw identity")
                raw=None
                if row["sha256"] not in decoded:
                    packed=artifact(owner_path);dec=lzma.LZMADecompressor();raw=dec.decompress(packed,max_length=row["length"]+1)
                    require(dec.eof and not dec.unused_data and pin(raw)=={"bytes":row["length"],"sha256":row["sha256"]},"whole original decoded Owner bytes")
                    memory=owner_scope["Memory"](raw)
                    tables={str(k):{str(token):list(v) for token,v in owner_scope["live_rows"](memory,k).items()} for k in range(1,9)};nodes={}
                    for index in range(1,memory.q(8)):
                        node=owner_scope["indexed_node"](memory,index);require(node[38] in (0,1),"complete descriptor live domain")
                        if node[38]:nodes[str(index)]=list(node)
                    for token,tr in tables["1"].items():
                        node=owner_scope["indexed_node"](memory,tr[6])
                        require(node[24]==int(token) and node[38]==node[30]==1 and list(tr[2:5])==list(node[27:30]),"all Tensor/Storage/Version/offset bindings")
                        memory.row(2,node[27]);memory.row(3,node[28])
                    decoded[row["sha256"]]={"slots":memory.slots,"next_node":memory.q(8),"live_counts":memory.live_counts(),"all_eight_live_tables":tables,"all_live_descriptors84":nodes}
                census_raw=artifact(base/"native/owners"/row["census"]["path"])
                require(pin(census_raw)=={k:row["census"][k] for k in ("bytes","sha256")},"complete original census pin")
                census=json.loads(census_raw)
                require(census=={**decoded[row["sha256"]],"frame":row["frame"],"label":row["label"]},"all census fields independently recomputed")
                if oi==0:
                    require(row["label"]=="root-created" and len(census["all_eight_live_tables"]["1"])==1,"one original root")
                    root_row=next(iter(census["all_eight_live_tables"]["1"].values()));node=census["all_live_descriptors84"][str(root_row[6])];root_identity=(root_row[6],node[27],node[28])
                if oi==len(rows)-1:
                    require(row["label"]=="all-public-handles-released" and row["frame"]==counts["native"],"final complete released Owner")
                    if raw is None:
                        packed=artifact(owner_path);dec=lzma.LZMADecompressor();raw=dec.decompress(packed,max_length=row["length"]+1)
                        require(dec.eof and not dec.unused_data and pin(raw)=={"bytes":row["length"],"sha256":row["sha256"]},"final whole Owner")
                    require(owner_scope["descriptor_only_contract"](raw,*root_identity),"unchanged original whole Owner release contract")
                labels[row["label"]]=row
            all_records[b["label"]]=labels;owner_reads+=len(rows);unique_owners+=len(decoded)
            batch_results.append({"batch":bi,"original_label":b["label"],"capture_frames":counts["native"],"replay_frames":counts["replay"],"owner_reads":len(rows),"unique_compressed_owners":len(decoded),"all_censuses_recomputed":True,"all_capture_replay_bytes_equal":True,"all_eight_tables_and_descriptors_checked":True,"final_descriptor_only_contract":True,"native_terminal":artifacts[str((base/"native/transport.json").relative_to(root))],"replay_terminal":artifacts[str((base/"replay/transport.json").relative_to(root))]})
            print(json.dumps({"stage":"batch_readback","client":kind,"batch":bi,"frames":counts["native"],"Owner_reads":len(rows)}),flush=True)
        released=[]
        for e in evidence:
            labels=all_records["reference-batch-"+str(e["case_id"]//128)]
            for field,suffix in (("owner_before","before"),("owner_after","after"),("owner_released","released")):require(e[field]==labels["case-"+str(e["case_id"])+"-"+suffix],"every original case Owner binding")
            require(e["frames"]["start"]==e["owner_before"]["frame"] and e["frames"]["end"]==e["owner_after"]["frame"] and e["owner_released"]["frame"]>=e["owner_after"]["frame"],"whole case frame/release order")
            released.append({"case_id":e["case_id"],"original_owner_released":e["owner_released"]})
        per_case={i:[] for i in q["case_ids"]}
        for cp in checkpoints:
            require(cp["case_id"] in per_case,"fixed checkpoint case");labels=all_records["reference-batch-"+str(cp["case_id"]//128)]
            require(cp["owner"]==labels["case-"+str(cp["case_id"])+"-"+cp["label"]] and cp["frame"]==cp["owner"]["frame"],"every original checkpoint Owner binding")
            per_case[cp["case_id"]].append(cp["label"])
        expected_labels=["before-to"]+[f"backward-{i}-{part}" for i in range(3) for part in ("before","after")]
        require(all(v==expected_labels for v in per_case.values()),"all seven original checkpoints per case")
        require(owner_reads==1974,"all1974 complete Owner reads")
        released_bindings[kind]={"derived_from_complete_original_evidence":True,"original_RELEASED_OWNERS_file_exists":False,"cases":released}
        observations[kind]=obs;observation_bytes[kind]=observed_raw
        results[kind]={"original_report":cr["report"],"original_six":six,"observed":196,"matched":196,"mismatched":0,"native_elapsed_seconds":r["elapsed_seconds"],"artifact_files":len(artifacts),"artifact_bytes":sum(x["bytes"] for x in artifacts.values()),"all_artifacts_fully_read":True,"batches":batch_results,"children":14,"capture_frames":capture_frames,"replay_frames":capture_frames,"owner_reads":owner_reads,"unique_compressed_owners":unique_owners,"owner_checkpoints":len(checkpoints),"all196_release_records_bound":True,"strict_reference_differences":[],"wire_by_batch":wire_by_batch}
    pair_diff=diff(observations["canonical"],observations["matching"])
    require(not pair_diff and observation_bytes["canonical"]==observation_bytes["matching"],"whole pair strict/byte observation equality")
    require([x["case_id"] for x in old_observations]==q["case_ids"],"whole original before population")
    delta=[]
    for before,after in zip(old_observations,observations["canonical"]):
        require(before["case_id"]==after["case_id"],"whole before/after order");fields=diff(before,after)
        if fields:delta.append({"case_id":after["case_id"],"fields":fields})
    require([d["case_id"] for d in delta]==[2926,2927,2928,2929],"only original four failed cases change")
    paths={"/backward/0/result/error/message","/backward/0/result/error/qualified_type","/backward/0/result/error/type"}
    require(all(len(d["fields"])==3 and {f["path"] for f in d["fields"]}==paths for d in delta),"only original three error fields")
    delta_pin=put("FULL_OBSERVATION_DELTA.json",{"schema":"r47.float8-seed-error4.full-original196-observation-delta.v1","original_failed_report":q["old_report"],"original_observations":old_report["observations"],"new_observations":{k:results[k]["original_six"]["OBSERVATIONS.json"]["source"] for k in results},"strict_comparer":q["strict_comparer"],"whole_strict_diff_body":strict_body,"all196_before_after_compared":True,"unchanged_cases":192,"changed_cases":4,"changed_fields":12,"differences":delta,"all_other_observation_fields_unchanged":True,"later_valid_backward_and_gradients_unchanged":True,"pair_differences":pair_diff,"pair_observation_bytes_equal":True})
    release_pin=put("DERIVED_OWNER_RELEASE_BINDINGS.json",released_bindings)
    for row in list(watched.values()):read(row)
    ledger_pin=put("COMPLETE_INPUT_READBACK.json",{"schema":"r47.original196-pair.complete-input-readback.v1","all_input_bytes_read_and_rechecked":True,"files":[{**v,"complete_reads":reads[k]} for k,v in sorted(watched.items())]})
    report={"schema":"r47.float8-seed-error4.original196-pair-readback.v1","status":"PASS_FULL196_PAIR_OWNER_WIRE_AND_EXACT_FOUR_CASE_DELTA","controller":q["controller"],"request":{"path":str(args.request),**pin(request_raw)},"clients":results,"strict_comparer":q["strict_comparer"],"original_strict_body_unchanged":True,"original_owner_decoder_bodies":{k:pin(v.encode()) for k,v in owner_bodies.items()},"full_observation_delta":delta_pin,"derived_owner_release_bindings":release_pin,"complete_readback_ledger":ledger_pin,"all_original_six_json_bytes_enveloped":True,"cross_client_observation_bytes_equal":True,"cross_client_wire_equality_asserted":False,"within_each_client_wire_replay_equal":True,"source_index":q["source_index"],"native":q["native"],"cold_report":q["cold_report"],"elapsed_seconds":time.monotonic()-started,"resource":{"cpu_limit_seconds":60,"wall_limit_seconds":120,"address_space_limit_bytes":1073741824},"complete_SOURCE_admission":None,"full3043_qualification":False,"native_or_model_execution_performed":False}
    rp=put("REPORT.json",report);print(json.dumps({"status":report["status"],"report":rp,"delta":delta_pin,"owner_release_bindings":release_pin,"readback":ledger_pin}),flush=True)
    return 0
if __name__=="__main__":raise SystemExit(main())

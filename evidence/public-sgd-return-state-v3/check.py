#!/usr/bin/env python3
"""Independently read every saved public SGD body and regenerate only source."""
import ast, base64, hashlib, json, lzma, os, stat, subprocess, sys, tarfile, time
from pathlib import Path

BUNDLE = (5185980, "a36149a6ae9b282838cb1feeadff789dd1d3ee90e39c1b49d752a764d297fa2e")
ROOT = Path(__file__).resolve().parent

def pin(raw):
    return {"bytes":len(raw), "sha256":hashlib.sha256(raw).hexdigest(),
            "git_blob_sha1":hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()}

def same(raw, expected):
    actual = pin(raw)
    for k in ("bytes", "sha256", "git_blob_sha1"):
        if k in expected:
            assert actual[k] == expected[k], (k, actual[k], expected[k])
    return actual

def load_json(raw):
    def unique(pairs):
        out = {}
        for k,v in pairs:
            assert k not in out, ("duplicate JSON field",k)
            out[k] = v
        return out
    return json.loads(raw, object_pairs_hook=unique,
                      parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))

def safe(name):
    assert name and not name.startswith("/") and all(p not in ("", ".", "..") for p in name.split("/"))
    return name

def file_pin(path):
    s = path.lstat()
    assert stat.S_ISREG(s.st_mode) and s.st_nlink == 1, str(path)
    fields=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_nlink,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
    h=hashlib.sha256(); g=hashlib.sha1(b"blob "+str(s.st_size).encode()+b"\0"); n=0
    with path.open("rb") as f:
        for b in iter(lambda:f.read(1<<20),b""):
            n+=len(b);h.update(b);g.update(b)
    assert n==s.st_size and fields(s)==fields(path.lstat()), str(path)
    return {"bytes":n,"sha256":h.hexdigest(),"git_blob_sha1":g.hexdigest(),
            "physical":list(fields(s))}

def replace_one(text, before, after):
    assert before and text.count(before)==1, ("unique source edit",len(before),text.count(before))
    return text.replace(before,after,1)

def assemble(label, expected, rows, bundle):
    out=ROOT/(label+".tar.xz"); n=0; checks=[]
    with out.open("xb") as f:
        for i,row in enumerate(rows):
            path=ROOT/"carriers"/(label+"-"+str(i).zfill(2)+".json")
            raw=path.read_bytes(); expected_carrier=bundle["carrier_pins"][label+"-"+str(i).zfill(2)+".json"]
            checked=same(raw,expected_carrier); value=load_json(raw)
            assert value["offset"]==n
            part=base64.b64decode(value["base64"],validate=True)
            expected_part=value["part"] if label=="new" else value["payload"]
            same(part,expected_part)
            declared=value["archive"] if label=="new" else value["whole"]
            for k in ("bytes","sha256"):
                assert declared[k]==expected[k]
            f.write(part);n+=len(part)
            checks.append({"path":str(path.relative_to(ROOT)),**checked,"offset":value["offset"],"part":pin(part)})
        f.flush();os.fsync(f.fileno())
    result=file_pin(out)
    for k,v in expected.items():
        if k in ("bytes","sha256","git_blob_sha1"):
            assert result[k]==v,(label,k)
    return out,result,checks

def archive_read(path, manifest, label, comparison_bodies):
    if label=="new":
        ordered=manifest["files"]; wanted={r["path"]:r for r in ordered}
        assert len(wanted)==670 and sum(r["bytes"] for r in ordered)==623942426
    else:
        wanted=manifest["files"];ordered=None
        assert len(wanted)==2032 and sum(r["bytes"] for r in wanted.values())==288044777
    seen=[];dirs=[];total=0;checks=[];selected={}
    with lzma.open(path,"rb") as f:
        with tarfile.open(fileobj=f,mode="r|") as t:
            for member in t:
                name=safe(member.name)
                if member.isdir():
                    assert label=="earlier" and name in manifest["directories"] and name not in dirs
                    dirs.append(name);continue
                assert member.isfile() and not member.issym() and not member.islnk()
                assert name in wanted and name not in seen,(label,name)
                r=wanted[name]
                assert (member.size,member.mode)==(r["bytes"],r["mode"]),(label,name)
                if label=="new":
                    assert member.uid==member.gid==0 and r["nlink"]==1
                    assert member.pax_headers["hepta.mtime_ns"]==str(r["mtime_ns"])
                    assert member.pax_headers["hepta.ctime_ns"]==str(r["ctime_ns"])
                h=hashlib.sha256();g=hashlib.sha1(b"blob "+str(member.size).encode()+b"\0");n=0
                collect=name in comparison_bodies or name.endswith("/case-report.json") or name=="actual-torch-isclose-v1/comparisons.json"
                pieces=[] if collect else None
                stream=t.extractfile(member)
                assert stream is not None
                for b in iter(lambda:stream.read(1<<20),b""):
                    n+=len(b);h.update(b);g.update(b)
                    if collect:pieces.append(b)
                actual={"bytes":n,"sha256":h.hexdigest(),"git_blob_sha1":g.hexdigest()}
                for k in ("bytes","sha256","git_blob_sha1"):
                    if k in r:assert actual[k]==r[k],(label,name,k)
                if collect:
                    body=b"".join(pieces)
                    if name in comparison_bodies:assert body==comparison_bodies[name],("archive exact source/result",name)
                    selected[name]=(actual,body)
                checks.append({"path":name,"mode":member.mode,**actual})
                seen.append(name);total+=n
    assert set(seen)==set(wanted)
    if label=="new":assert seen==[r["path"] for r in ordered]
    if label=="earlier":assert not dirs or set(dirs)==set(manifest["directories"])
    return {"files":len(seen),"bytes":total,"directories":len(dirs),"members":checks},selected

def main():
    started=time.monotonic()
    raw=(ROOT/"bundle.json").read_bytes()
    assert (len(raw),hashlib.sha256(raw).hexdigest())==BUNDLE
    bundle=load_json(raw)
    input_before={"bundle.json":file_pin(ROOT/"bundle.json"),"check.py":file_pin(Path(__file__).resolve())}
    docs={}
    for name,row in bundle["documents"].items():
        body=row["text"].encode();same(body,{**row,"bytes":row["size"]})
        docs[name]=load_json(body)
    bundle["carrier_pins"]={r["name"]:r for r in bundle["carrier_pins"]}
    assert len(bundle["carrier_pins"])==31
    for name,p in bundle["carrier_pins"].items():
        result=file_pin(ROOT/"carriers"/name)
        assert all(result[k]==p[k] for k in ("bytes","sha256","git_blob_sha1"))
        input_before["carriers/"+name]=result
    source_dir=ROOT/"source";source_dir.mkdir()
    source_rows={};comparison_bodies={};ast_rows=[]
    for row in bundle["sources"]:
        name=safe(row["path"]);assert name not in source_rows
        body=row["text"].encode();checked=same(body,{**row,"bytes":row["size"]})
        target=source_dir/name;target.parent.mkdir(parents=True,exist_ok=True)
        with target.open("xb") as f:f.write(body)
        source_rows[name]=checked;comparison_bodies[name]=body
        if name.endswith(".py"):
            parsed=ast.parse(body,filename=name)
            ast_rows.append({"path":name,"top_level_functions":sum(isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) for n in parsed.body)})
    assert len(source_rows)==67
    expected_members={r["path"]:r for r in docs["manifest"]["files"]}
    for path,p in source_rows.items():
        assert all(p[k]==expected_members[path][k] for k in ("bytes","sha256","git_blob_sha1"))
    parent={}
    for name,row in docs["original_core"]["parent_complete"].items():
        parent[name]=same(row["text"].encode(),row)
    assert len(parent)==43
    derivation=docs["original_core"]["schedule_derivation"]
    before=derivation["before"]["text"];after=derivation["after"]["text"]
    same(before.encode(),derivation["before"]);same(after.encode(),derivation["after"])
    text=before
    for e in derivation["edits"]:text=replace_one(text,e["before"],e["after"])
    assert text==after and len(derivation["edits"])==12
    for e in reversed(derivation["edits"]):text=replace_one(text,e["after"],e["before"])
    assert text==before
    assert after.encode()==comparison_bodies["repository/tests/public_sgd_owned_state_v1/schedule_native.py"]
    delta=docs["review"]["stream_replay_delta"]
    original=comparison_bodies[delta["original_parent"]].decode()
    derived=comparison_bodies[delta["path"]].decode()
    assert replace_one(original,delta["before"],delta["after"])==derived
    assert replace_one(derived,delta["after"],delta["before"])==original
    results={}
    for row in bundle["standalone_results"]:
        path=safe(row["path"]);body=row["text"].encode()
        results[path]=same(body,{**row,"bytes":row["size"]})
        if path in comparison_bodies:assert comparison_bodies[path]==body
        comparison_bodies[path]=body
        assert all(results[path][k]==expected_members[path][k] for k in ("bytes","sha256","git_blob_sha1"))
    generated=ROOT/"regenerated-defaults"
    command=[sys.executable,"-I","-B","-S",str(source_dir/"derive_default_consumers.py"),
             "--parent",str(source_dir/"default-derived-v1/pytorch_oracle.parent.py"),
             "--consumer",str(source_dir/"default-derived-v1/public_sgd_default_consumer.py"),
             "--output",str(generated)]
    process=subprocess.run(command,capture_output=True,timeout=60)
    actual_source_generation={"argv":command,"returncode":process.returncode,"stdout":process.stdout.decode(),"stderr":process.stderr.decode()}
    assert process.returncode==0,actual_source_generation
    generated_checks=[]
    for name in ("pytorch_oracle.parent.py","pytorch_oracle.migrated.py","public_sgd_default_consumer.py","whole-derivation.json"):
        body=(generated/name).read_bytes()
        expected=comparison_bodies["default-derived-v1/"+name]
        assert body==expected,("full generator output",name)
        generated_checks.append({"path":name,**pin(body)})
    master=docs["master"]
    archive_new={**master["new_archive"],"git_blob_sha1":master["new_archive"]["computed_binary_git"]}
    new_path,new_pin,new_carriers=assemble("new",archive_new,master["new_archive"]["carriers"],bundle)
    earlier=docs["earlier_master"]
    old_path,old_pin,old_carriers=assemble("earlier",earlier["archive"],earlier["carriers"],bundle)
    new_read,new_selected=archive_read(new_path,docs["manifest"],"new",comparison_bodies)
    old_read,old_selected=archive_read(old_path,docs["earlier_manifest"],"earlier",{})
    cases=[]
    for row in docs["manifest"]["five_pure_rows"]:
        i=row["index"]
        selected=old_selected["case-"+str(i)+"/case-report.json"] if i<5 else new_selected["case5-bounded-native-v1/case-report.json"]
        for k in ("bytes","sha256","git_blob_sha1"):assert selected[0][k]==row["case_report"][k]
        case=load_json(selected[1])
        assert case["status"]=="PASS_PUBLIC_STATE_MIGRATION_STRUCTURE_VERSION_PENDING_OFFICIAL_NUMERIC"
        assert len(case["steps"])==row["steps"]
        assert case["frames"]==row["frames"] and case["full_owner_captures"]==row["full_Owner_captures"]
        assert case["reclamation"]["complete_eight_tables_reclaimed"] is True
        cases.append({"index":i,"case":row["case"],"steps":row["steps"],"frames":row["frames"],"whole_Owner":row["full_Owner_captures"],"case_report":selected[0]})
    assert [sum(c[k] for c in cases) for k in ("steps","frames","whole_Owner")]==[288,27779,59414]
    numeric=load_json(comparison_bodies["actual-torch-isclose-v1/report.json"])
    assert numeric["status"]=="PASS_ACTUAL_FIXED_WHEEL_TORCH_ISCLOSE_ALL288_LOCAL_DIAGNOSTIC"
    assert (numeric["numeric_queries"],numeric["numeric_values"],numeric["failed_queries"],numeric["Version_exceptions_allowed"])==(3736,10632,0,0)
    assert numeric["qualification"] is False and numeric["original_private_reference_eleven_replayed"] is False
    assert numeric["reference_schedules_reexecuted"] is False and numeric["optimizer_algorithm_executed"] is False
    assert numeric["local_wheel_installation_not_original_private_environment"] is True
    assert earlier["status"]=="FOUR_COMPLETE_256_STEPS_AND_FIFTH_PARTIAL_EXIT137" and earlier["whole_288_pass"] is False
    assert master["earlier_four_complete_and_original_fifth_137"]["exit137_cause_proven"] is False
    for name,before_pin in input_before.items():assert file_pin(ROOT/name)==before_pin,("changed input",name)
    assert file_pin(new_path)==new_pin and file_pin(old_path)==old_pin
    report={"schema":"heptatorch.public-return-state.root-whole-source-and-archive-review.v588",
        "status":"PASS_COMPLETE_SOURCE_AND_BOTH_ARCHIVED_BODY_SETS",
        "source_files":len(source_rows),"source_bytes":sum(p["bytes"] for p in source_rows.values()),
        "source_pins":source_rows,"parent_complete_files":len(parent),"parent_pins":parent,
        "ast":ast_rows,"schedule_whole_edits":12,"schedule_full_inverse":True,"stream_full_inverse":True,
        "default_generator":actual_source_generation,"default_full_outputs":generated_checks,
        "archives":{"new":{"pin":new_pin,"carriers":new_carriers,**new_read},"earlier":{"pin":old_pin,"carriers":old_carriers,**old_read}},
        "cases":cases,"original_numeric_summary":{k:numeric[k] for k in ("status","numeric_queries","numeric_values","failed_queries","max_absolute_error","Version_exceptions_allowed","immutable_members","qualification","local_wheel_installation_not_original_private_environment")},
        "standalone_result_pins":results,"complete_inputs_before_after":input_before,
        "preserved_original_fifth_exit137":True,"exit137_cause_proven":False,
        "unknown_default_batch64866":"UNKNOWN: original process unavailable after environment recovery; not replayed",
        "new_native_executed":False,"new_Torch_executed":False,"new_cold_executed":False,
        "runtime_semantic_replay_executed_by_this_reader":False,
        "private_original_eleven_qualification":False,"original283":"OPEN_UNCHANGED_DIFFERENT_API",
        "extracted_original_inode_identity_claimed":False,
        "elapsed_seconds":time.monotonic()-started}
    body=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode()
    with (ROOT/"report.json").open("xb") as f:f.write(body)
    print(json.dumps({"status":report["status"],"source_files":67,"ast_files":len(ast_rows),
          "archives":{k:{"files":v["files"],"bytes":v["bytes"]} for k,v in report["archives"].items()},
          "steps":288,"frames":27779,"whole_Owner":59414,"report":pin(body),
          "new_native_executed":False,"new_Torch_executed":False,"elapsed_seconds":report["elapsed_seconds"]},sort_keys=True))

if __name__=="__main__":main()

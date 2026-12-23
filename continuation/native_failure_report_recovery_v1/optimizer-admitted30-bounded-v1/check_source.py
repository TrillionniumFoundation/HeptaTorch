#!/usr/bin/env python3
"""Actual source and local ZIP controls for one exact original optimizer artifact.
No network request, original process, native Tensor, Torch, or comparator is run.
"""
import argparse
import ast
import copy
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import traceback
import types

PREFIX = "continuation/native_failure_report_recovery_v1/optimizer-admitted30-bounded-v1"
SCHEMA = "heptatorch.optimizer-admitted30.artifact-recovery-source.v1"
WORKFLOW_PATH = ".github/workflows/hia-optimizer-admitted30-original-report-recovery.yml"
FIXED = json.loads(r'''[{"path":"continuation/native_failure_report_recovery_v1/optimizer-admitted30-bounded-v1/input.json","blob_sha":"4af31f8b57ab6fd88e99ae47fd8a652044a65b94","bytes":18340,"sha256":"da19165750670f08b791b2bf072499cb891dfc2fa06906e35bd124e2d5696625"},{"path":"continuation/native_failure_report_recovery_v1/optimizer-admitted30-bounded-v1/read_original_reports.py","blob_sha":"8d0b0ccc353afb4a22931e5c71a1f5e9219f9c89","bytes":46449,"sha256":"57d7a684d37ff606d60a04bb4f88fc721cf1dbe43854e9d09e315e5652c4e84e"},{"path":"continuation/native_failure_report_recovery_v1/optimizer-admitted30-bounded-v1/derivation-reader.json","blob_sha":"cf9a947eab87e8966598f8b46291bd29772f30b7","bytes":130490,"sha256":"c4c47709a3b8872b772c32ae23d229c8fcf8facf9f533d89e6ae752ac294ffa4"},{"path":"continuation/permute_gradient_version_artifact_readback_v1/read_original_reports.py","blob_sha":"a254e51aa880d3d8006ed30a72f6604119e09fa4","bytes":36491,"sha256":"831ba73e61edfd084570166969d611e9c61107b65465deb1a12678230c291562"},{"path":".github/workflows/hia-optimizer-admitted-generator-observation-native.yml","blob_sha":"56127835fc59f869ab5d04da02aee34cc95a401b","bytes":150560,"sha256":"0e4bc72aeca5aeeed7cb91c650c402cda348a5a9849eb6e86ee5e6ba6865b46e"},{"path":"continuation/optimizer_typed_load_v1/admitted-generator-observation-v1/native-qualification-v1/run_optimizer_candidate.py","blob_sha":"db9b1bd94b2c3547453d59d9dd12bf65db24c887","bytes":76168,"sha256":"6bcff943d57a41933465688b78fe17c7e672517669e4152a0fbcb078f2f2afba"},{"path":"continuation/optimizer_typed_load_v1/admitted-generator-observation-v1/native-qualification-v1/complete-inputs.json","blob_sha":"ccfa777e6e1fcaae68b68b892169de6a0085fe2d","bytes":43902,"sha256":"d23c8098d3e81e39c31c7661c660a75f7b03095a5931db8d0707179352795f80"},{"path":"continuation/optimizer_typed_load_v1/admitted-generator-observation-v1/native-qualification-v1/collector-supervision-input.json","blob_sha":"50f2384d0b771669015a9b5db326de78df9ac133","bytes":2830,"sha256":"2e4d026e905bc00061fa7bfe56030460c313ea3f4df046fe5aa0875b7552894f"},{"path":"continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py","blob_sha":"68fdaa77e091c9357d97de5adb90718eeee4fd92","bytes":31530,"sha256":"2e364fd0c4bdd03afcd0e41a18f7d619fff21c7d63bd6a83c09b0b77a93d3f9d"},{"path":"tests/current_runtime_process.py","blob_sha":"d4341ebeaea9423433f92b1ea19807445a843724","bytes":9586,"sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"},{"path":".github/workflows/hia-permute-version-original8-raw-case-recovery.yml","blob_sha":"ba2ded43e0bf54b2239cb67ac8f865d9b71b3200","bytes":54362,"sha256":"f581845199baf16a7b12a9ba90ada2c8841bbd1bf3bc0ba0b02e647427e4d735"},{"path":"continuation/actual_collector_terminal_recovery_v1/optimizer-admitted-generator-observation-native/ebdad1538bb040ede9f75b39df7f14b465750037/artifact-metadata-response.json","blob_sha":"dc83054d287a76b5345bc53c6378bea5fc4c8f00","bytes":2231,"sha256":"78cb72e86c1ffe1a36a6b6457ae0ac71e3f6e7778eec5d97db29c4704617c034"},{"path":"continuation/actual_collector_terminal_recovery_v1/optimizer-admitted-generator-observation-native/ebdad1538bb040ede9f75b39df7f14b465750037/root-actual-failure-findings.json","blob_sha":"5f336ca8f6dfa84ccdc217e576e222993ca46da5","bytes":8785,"sha256":"89d9c36dc0fe62f6a8aa173af732ceef3d675c6ab54ef2a72a689b05aa502bbc"},{"path":"continuation/actual_collector_terminal_recovery_v1/optimizer-admitted-generator-observation-native/ebdad1538bb040ede9f75b39df7f14b465750037/complete-terminal.txt.complete-parts.json","blob_sha":"d70335f074583f90dbd3bce76d66ffb6e58d02da","bytes":5046,"sha256":"ab21af024fdc73d38b551e44c64f8f5b61bc0ee9c2c68a5fd1b428c8fdd8f6e4"},{"path":"continuation/actual_collector_terminal_recovery_v1/optimizer-admitted-generator-observation-native/ebdad1538bb040ede9f75b39df7f14b465750037/capture.json","blob_sha":"8260b485ae6be4047135bbb3992d91f9d2f755ad","bytes":12819,"sha256":"51e8c05a71db4e323ccd99469e33badddbd8e59ec441454835566b45aa9ae5a7"},{"path":"continuation/actual_collector_terminal_recovery_v1/optimizer-admitted-generator-observation-native/ebdad1538bb040ede9f75b39df7f14b465750037/capture-intent.json","blob_sha":"1323d9924bad0698b670a318c61263b97cff28ae","bytes":52813,"sha256":"2d4e22e551ec761ed28630ad67ab077699726e50b94c43efd5048e93634dde26"}]''')
ROLES = json.loads(r'''{"input":{"path":"continuation/native_failure_report_recovery_v1/optimizer-admitted30-bounded-v1/input.json","blob_sha":"4af31f8b57ab6fd88e99ae47fd8a652044a65b94","bytes":18340,"sha256":"da19165750670f08b791b2bf072499cb891dfc2fa06906e35bd124e2d5696625"},"reader":{"path":"continuation/native_failure_report_recovery_v1/optimizer-admitted30-bounded-v1/read_original_reports.py","blob_sha":"8d0b0ccc353afb4a22931e5c71a1f5e9219f9c89","bytes":46449,"sha256":"57d7a684d37ff606d60a04bb4f88fc721cf1dbe43854e9d09e315e5652c4e84e"},"derivation":{"path":"continuation/native_failure_report_recovery_v1/optimizer-admitted30-bounded-v1/derivation-reader.json","blob_sha":"cf9a947eab87e8966598f8b46291bd29772f30b7","bytes":130490,"sha256":"c4c47709a3b8872b772c32ae23d229c8fcf8facf9f533d89e6ae752ac294ffa4"},"parent_reader":{"path":"continuation/permute_gradient_version_artifact_readback_v1/read_original_reports.py","blob_sha":"a254e51aa880d3d8006ed30a72f6604119e09fa4","bytes":36491,"sha256":"831ba73e61edfd084570166969d611e9c61107b65465deb1a12678230c291562"},"original_workflow":{"path":".github/workflows/hia-optimizer-admitted-generator-observation-native.yml","blob_sha":"56127835fc59f869ab5d04da02aee34cc95a401b","bytes":150560,"sha256":"0e4bc72aeca5aeeed7cb91c650c402cda348a5a9849eb6e86ee5e6ba6865b46e"},"original_collector":{"path":"continuation/optimizer_typed_load_v1/admitted-generator-observation-v1/native-qualification-v1/run_optimizer_candidate.py","blob_sha":"db9b1bd94b2c3547453d59d9dd12bf65db24c887","bytes":76168,"sha256":"6bcff943d57a41933465688b78fe17c7e672517669e4152a0fbcb078f2f2afba"},"original_input":{"path":"continuation/optimizer_typed_load_v1/admitted-generator-observation-v1/native-qualification-v1/complete-inputs.json","blob_sha":"ccfa777e6e1fcaae68b68b892169de6a0085fe2d","bytes":43902,"sha256":"d23c8098d3e81e39c31c7661c660a75f7b03095a5931db8d0707179352795f80"},"original_outer_input":{"path":"continuation/optimizer_typed_load_v1/admitted-generator-observation-v1/native-qualification-v1/collector-supervision-input.json","blob_sha":"50f2384d0b771669015a9b5db326de78df9ac133","bytes":2830,"sha256":"2e4d026e905bc00061fa7bfe56030460c313ea3f4df046fe5aa0875b7552894f"},"original_outer":{"path":"continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py","blob_sha":"68fdaa77e091c9357d97de5adb90718eeee4fd92","bytes":31530,"sha256":"2e364fd0c4bdd03afcd0e41a18f7d619fff21c7d63bd6a83c09b0b77a93d3f9d"},"original_process":{"path":"tests/current_runtime_process.py","blob_sha":"d4341ebeaea9423433f92b1ea19807445a843724","bytes":9586,"sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"},"emitter_workflow":{"path":".github/workflows/hia-permute-version-original8-raw-case-recovery.yml","blob_sha":"ba2ded43e0bf54b2239cb67ac8f865d9b71b3200","bytes":54362,"sha256":"f581845199baf16a7b12a9ba90ada2c8841bbd1bf3bc0ba0b02e647427e4d735"},"artifact_metadata":{"path":"continuation/actual_collector_terminal_recovery_v1/optimizer-admitted-generator-observation-native/ebdad1538bb040ede9f75b39df7f14b465750037/artifact-metadata-response.json","blob_sha":"dc83054d287a76b5345bc53c6378bea5fc4c8f00","bytes":2231,"sha256":"78cb72e86c1ffe1a36a6b6457ae0ac71e3f6e7778eec5d97db29c4704617c034"},"root_findings":{"path":"continuation/actual_collector_terminal_recovery_v1/optimizer-admitted-generator-observation-native/ebdad1538bb040ede9f75b39df7f14b465750037/root-actual-failure-findings.json","blob_sha":"5f336ca8f6dfa84ccdc217e576e222993ca46da5","bytes":8785,"sha256":"89d9c36dc0fe62f6a8aa173af732ceef3d675c6ab54ef2a72a689b05aa502bbc"},"terminal_manifest":{"path":"continuation/actual_collector_terminal_recovery_v1/optimizer-admitted-generator-observation-native/ebdad1538bb040ede9f75b39df7f14b465750037/complete-terminal.txt.complete-parts.json","blob_sha":"d70335f074583f90dbd3bce76d66ffb6e58d02da","bytes":5046,"sha256":"ab21af024fdc73d38b551e44c64f8f5b61bc0ee9c2c68a5fd1b428c8fdd8f6e4"},"capture":{"path":"continuation/actual_collector_terminal_recovery_v1/optimizer-admitted-generator-observation-native/ebdad1538bb040ede9f75b39df7f14b465750037/capture.json","blob_sha":"8260b485ae6be4047135bbb3992d91f9d2f755ad","bytes":12819,"sha256":"51e8c05a71db4e323ccd99469e33badddbd8e59ec441454835566b45aa9ae5a7"},"capture_intent":{"path":"continuation/actual_collector_terminal_recovery_v1/optimizer-admitted-generator-observation-native/ebdad1538bb040ede9f75b39df7f14b465750037/capture-intent.json","blob_sha":"1323d9924bad0698b670a318c61263b97cff28ae","bytes":52813,"sha256":"2d4e22e551ec761ed28630ad67ab077699726e50b94c43efd5048e93634dde26"}}''')
FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")


def need(value, message):
    if not value:
        raise ValueError("optimizer original-artifact SOURCE: " + message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def encode(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()


def decode(raw):
    def pairs(rows):
        result={}
        for key,value in rows:
            need(key not in result, "unique JSON keys")
            result[key]=value
        return result
    return json.loads(raw,object_pairs_hook=pairs,
        parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))


def whole(path, pin=None):
    path=Path(path).absolute()
    need(path.resolve(strict=True)==path and not path.is_symlink(),"canonical whole source")
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"one regular physical source")
    with path.open("rb") as stream:
        opened=os.fstat(stream.fileno())
        raw=stream.read()
        need(stream.read(1)==b"","whole EOF")
        after=os.fstat(stream.fileno())
    final=path.lstat()
    need(len(raw)==before.st_size and all(getattr(before,k)==getattr(opened,k)==
        getattr(after,k)==getattr(final,k) for k in FIELDS),"complete stable physical bytes")
    observed=identity(raw)
    if pin is not None:
        need(observed=={k:pin[k] for k in ("blob_sha","bytes","sha256")},"whole triple identity")
    return raw,dict(path=str(path),identity=observed,physical={k:getattr(final,k) for k in FIELDS})


def save(path, value):
    raw=encode(value)
    need(not path.exists() and not path.is_symlink(),"new complete source report")
    with path.open("xb") as stream:
        need(stream.write(raw)==len(raw),"whole source report write")
        stream.flush()
        os.fsync(stream.fileno())
    need(whole(path)[0]==raw,"whole source report readback")
    return whole(path)[1]


def definitions(raw):
    source=raw.decode("utf-8")
    tree=ast.parse(source)
    nodes=[node for node in tree.body if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))]
    lines=source.splitlines(keepends=True)
    starts=[min([node.lineno]+[x.lineno for x in node.decorator_list])-1 for node in nodes]
    return {node.name:"".join(lines[starts[i]:starts[i+1] if i+1<len(nodes) else len(lines)]).encode()
            for i,node in enumerate(nodes)}


def metadata(I, bodies):
    snapshot=decode(bodies[ROLES["capture_intent"]["path"]])
    run, jobs, job=(snapshot[k] for k in ("complete_run","complete_jobs","complete_target_job"))
    need(run["id"]==I["original_run"] and run["head_sha"]==I["original_head"]
         and run["path"]==I["original_workflow"] and run["run_attempt"]==1
         and run["status"]=="completed" and run["conclusion"]=="failure","original run snapshot")
    need(jobs["total_count"]==1 and jobs["jobs"]==[job]
         and job["id"]==I["original_job"] and job["run_id"]==I["original_run"]
         and job["head_sha"]==I["original_head"] and job["run_attempt"]==1
         and job["status"]=="completed" and job["conclusion"]=="failure"
         and job["name"]=="native","complete original job snapshot")
    failed=[step for step in job["steps"] if step["conclusion"]=="failure"]
    need(len(failed)==1 and failed[0]["number"]==48
         and failed[0]["name"]==I["original_failed_step"]["name"]
         and failed[0]["status"]=="completed","exact original failed step48")
    original=decode(bodies[ROLES["artifact_metadata"]["path"]])
    need(original["artifact_contents_read"] is False and original["archive_GET_count"]==0,
         "zero previous original archive-body reads")
    rows=original["whole_received_API_value"]["artifacts"]
    selected=[a for a in rows if a["id"]==I["original_artifact"]]
    need(len(selected)==1,"one selected original optimizer artifact")
    artifact=selected[0]
    need(artifact["name"]==I["original_artifact_name"]
         and artifact["size_in_bytes"]==I["original_artifact_bytes"]
         and artifact["digest"]==I["original_artifact_declared_digest"]
         and artifact["expired"] is False
         and artifact["workflow_run"]["id"]==I["original_run"]
         and artifact["workflow_run"]["head_sha"]==I["original_head"],"exact original artifact snapshot")
    sibling=[a for a in rows if a["id"]==17647709824]
    need(len(sibling)==1 and sibling[0] not in selected,"baseline artifact stays excluded")
    finding=decode(bodies[ROLES["root_findings"]["path"]])
    capture=decode(bodies[ROLES["capture"]["path"]])
    manifest=decode(bodies[ROLES["terminal_manifest"]["path"]])
    need(finding["run"]==capture["run"]==I["original_run"]
         and finding["job"]==capture["job"]==I["original_job"]
         and finding["head"]==capture["head"]==I["original_head"]
         and finding["raw_artifact_bytes_downloaded_by_root"]==0
         and finding["original_failure_preserved"] is True and finding["numeric_PASS_claimed"] is False
         and finding["selected_optimizer_artifact"]==artifact
         and finding["original_failure_steps"]==failed
         and capture["original_failure_steps"]==failed and capture["log_GET_count"]==1
         and capture["original_run_conclusion"]=="failure"
         and capture["original_job_conclusion"]=="failure"
         and manifest["identity"]==capture["terminal"]["identity"]
         and manifest["part_count"]==12 and manifest["identity"]["bytes"]==6320573,
         "complete archived terminal custody remains original failure, without another log read")
    return dict(original_failed_step=failed[0],original_artifact=artifact,
                excluded_sibling_artifact=sibling[0],previous_archive_HTTP_attempt_count=0,
                previous_selected_bytes=0,previous_reserved_HTTP_bytes=0,
                original_log_endpoint_read_by_this_program=False)


def source(args):
    root=args.repository.absolute()
    need(root.resolve(strict=True)==root and Path.cwd().resolve(strict=True)==root,
         "canonical same repository and cwd")
    out=args.output.absolute()
    need(out.resolve()==out and not out.exists() and not out.is_symlink(),"fresh source output")
    out.mkdir(parents=True)
    report=dict(schema=SCHEMA,status="ENTERED",actual_CPython=True,actual_HTTP=False,
        actual_native=False,actual_Torch=False,actual_comparator=False,
        original_failure_reclassified=False,numerical_qualification=False,
        complete_inputs=[],complete_compiled_python=[],controls=[],error=None)
    primary=None
    try:
        need(not os.environ.get("GH_TOKEN"),"SOURCE controls run before receiving the read-only token")
        self_path=root/PREFIX/"check_source.py"
        self_raw,self_fact=whole(self_path)
        need(Path(__file__).resolve(strict=True)==self_path
             and self_fact["identity"]["sha256"]==args.self_sha256,"whole current source checker")
        compile(self_raw,str(self_path),"exec",dont_inherit=True,optimize=0)
        report["self"]=self_fact
        report["complete_compiled_python"].append(dict(path=str(self_path),identity=identity(self_raw)))
        need(len(FIXED)==16 and len({p["path"] for p in FIXED})==16,"closed16 complete source inputs")
        bodies={}
        for pin in FIXED:
            raw,fact=whole(root/pin["path"],pin)
            bodies[pin["path"]]=raw
            report["complete_inputs"].append(dict(declared=pin,actual=fact))
            if pin["path"].endswith(".py"):
                compile(raw,str(root/pin["path"]),"exec",dont_inherit=True,optimize=0)
                report["complete_compiled_python"].append(dict(path=pin["path"],identity=identity(raw)))
        need(len(report["complete_compiled_python"])==6,"all six complete Python programs")
        I=decode(bodies[ROLES["input"]["path"]])
        D=decode(bodies[ROLES["derivation"]["path"]])
        before=bodies[ROLES["parent_reader"]["path"]]
        after=bodies[ROLES["reader"]["path"]]
        need(D["before"]["pin"]==ROLES["parent_reader"] and D["after"]["pin"]==ROLES["reader"]
             and D["input"]==ROLES["input"] and D["before"]["source"].encode()==before
             and D["after"]["source"].encode()==after,"complete original and successor reader endpoints")
        current=before
        need(len(D["literal_edits"])==11,"closed eleven literal edits")
        for edit in D["literal_edits"]:
            left,right=edit["before"].encode(),edit["after"].encode()
            offset=edit["offset_bytes"]
            need(current.count(left)==1 and current[offset:offset+len(left)]==left,"whole forward edit")
            current=current[:offset]+right+current[offset+len(left):]
        need(current==after,"entire successor reader forward equality")
        for edit in reversed(D["literal_edits"]):
            left,right=edit["before"].encode(),edit["after"].encode()
            offset=edit["offset_bytes"]
            need(current.count(right)==1 and current[offset:offset+len(right)]==right,"whole inverse edit")
            current=current[:offset]+left+current[offset+len(right):]
        need(current==before,"entire original reader inverse equality")
        old_defs,new_defs=definitions(before),definitions(after)
        need(old_defs.keys()==new_defs.keys(),"all original top-level definitions retained")
        changed=[name for name in old_defs if old_defs[name]!=new_defs[name]]
        need(changed==["admit_original","main"],"only explicit admission and main metadata/scope literals differ")
        report["complete_protected_original_definitions"]=[]
        for row in D["protected_complete_original_definitions"]:
            name=row["name"]
            need(old_defs[name]==new_defs[name] and identity(old_defs[name])==
                 {key:row[key] for key in ("blob_sha","bytes","sha256")},"whole unchanged "+name)
            report["complete_protected_original_definitions"].append(row)
        need(len(report["complete_protected_original_definitions"])==14,"fourteen unchanged original definitions")
        report["whole_forward_inverse"]=True
        workflow_raw,workflow_fact=whole(root/WORKFLOW_PATH)
        lines=workflow_raw.decode().splitlines()
        embedded=[]
        index=0
        while index<len(lines):
            match=re.fullmatch(r"\s*python3[.]12 -I -S -B - <<'([A-Z_]+)'",lines[index])
            if match:
                end=index+1
                while end<len(lines) and lines[end]!="          "+match.group(1):
                    end+=1
                need(end<len(lines),"complete embedded Python terminator")
                need(all(not line or line.startswith("          ") for line in lines[index+1:end]),
                     "complete embedded indentation")
                code=("\n".join(line[10:] if line else "" for line in lines[index+1:end])+"\n").encode()
                compile(code,str(root/WORKFLOW_PATH)+":embedded:"+str(index+1),
                        "exec",dont_inherit=True,optimize=0)
                embedded.append(dict(start_line=index+1,identity=identity(code)))
                source=code.decode()
                span=source[source.index("def packet("):source.index("\ndirectory=")+1]
                parent=bodies[ROLES["emitter_workflow"]["path"]].decode()
                before_span=parent[parent.index("          def packet("):
                    parent.index("\n          directory=")+1]
                before_span="".join(line[10:] if line.startswith("          ") else line
                                    for line in before_span.splitlines(keepends=True))
                need(span==before_span and len(span.encode())==7236,
                     "all complete original bounded emitter functions unchanged")
                index=end+1
                continue
            index+=1
        need(len(embedded)==1,"one complete actual bounded post-stop Python program")
        report["complete_embedded_python"]=embedded
        report["complete_workflow"]=workflow_fact
        report["whole_original_emitter_functions_unchanged"]=True
        need(I["program_identity"]==identity(after),"whole actual executing reader pin")
        report["complete_original_metadata_join"]=metadata(I,bodies)
        need(len(I["selectors"])==30 and len({row["role"] for row in I["selectors"]})==30
             and len({row["suffix"] for row in I["selectors"]})==30,"thirty unique exact selectors")
        need(I["required_roles"]==["outer-receipt","collector-stderr","collector-report"],
             "three required complete primary error-chain members")
        scope=I["original_scope_directory"]
        workflow=bodies[ROLES["original_workflow"]["path"]].decode()
        for key in ("env_literal","collect_output","outer_output","raw_artifact_path"):
            need(D["original_scope_proof"][key] in workflow,"actual original workflow scope writer "+key)
        report["complete_selector_path_proofs"]=[]
        for selector,proof in zip(I["selectors"],D["path_proofs"]):
            need(selector["role"]==proof["role"] and selector["suffix"]==scope+"/"+proof["relative"]
                 and proof["scope"]==scope
                 and proof["evidence"]["literal"] in bodies[proof["evidence"]["pin"]["path"]].decode(),
                 "every selected path derives from its complete original producer")
            need("/cases/" not in selector["suffix"] and "/cas/" not in selector["suffix"].lower(),
                 "no per-case or CAS population selected")
            report["complete_selector_path_proofs"].append(proof)
        need(len(report["complete_selector_path_proofs"])==30,"complete exact path proof population")
        original_outer=decode(bodies[ROLES["original_outer_input"]["path"]])
        need(original_outer["wrapper"]==ROLES["original_outer"]
             and original_outer["original_process"]==ROLES["original_process"]
             and original_outer["collectors"][0]["driver"]==ROLES["original_collector"]
             and original_outer["collectors"][0]["fixture"]==ROLES["original_input"],
             "original outer invocation and complete original source inputs")
        reader=types.ModuleType("actual_optimizer_original_artifact_reader_SOURCE")
        reader.__file__=str(root/ROLES["reader"]["path"])
        exec(compile(after,reader.__file__,"exec",dont_inherit=True,optimize=0),reader.__dict__)
        reader.admit_original(I)
        report["controls"].append(dict(name="exact_original_optimizer_tuple_and_limits",status="PASS_ACCEPTED"))
        variants=[]
        for key in ("repository","original_run","original_job","original_head","original_workflow",
                    "original_artifact","original_artifact_name","original_artifact_bytes","original_artifact_declared_digest"):
            bad=copy.deepcopy(I)
            bad[key]=(bad[key]+1 if type(bad[key]) is int else bad[key]+"-changed")
            variants.append(("wrong-"+key,bad))
        bad=copy.deepcopy(I);del bad["original_job"];variants.append(("missing-job",bad))
        for key in ("original_run","original_artifact"):
            bad=copy.deepcopy(I);bad[key]=True;variants.append(("bool-"+key,bad))
        bad=copy.deepcopy(I);bad["original_artifact"]=17647709824;variants.append(("excluded-baseline-artifact",bad))
        bad=copy.deepcopy(I);bad["original_run"]=51246376102;bad["original_job"]=158299689269
        variants.append(("unrelated-original-run-and-job",bad))
        for key in ("max_member_bytes","max_transferred_bytes","max_requests","max_selected_bytes"):
            bad=copy.deepcopy(I);bad["limits"][key]+=1;variants.append(("raised-"+key,bad))
        bad=copy.deepcopy(I);bad["selectors"][0]["suffix"]+="-changed";variants.append(("changed-exact-selector",bad))
        bad=copy.deepcopy(I);bad["required_roles"]=[];variants.append(("removed-required-error-chain",bad))
        bad=copy.deepcopy(I);bad["schema"]="unrelated";variants.append(("wrong-input-schema",bad))
        variants.append(("non-dictionary-input",[]))
        need(len(variants)==22,"twenty-two exact negative source admissions")
        for name,bad in variants:
            try:
                reader.admit_original(bad)
            except ValueError as error:
                report["controls"].append(dict(name=name,status="PASS_REJECTED",
                    complete_error=dict(type=type(error).__name__,message=str(error))))
            else:
                raise AssertionError("invalid fixed recovery input was admitted: "+name)
        need(len(report["controls"])==23,"one positive and twenty-two negative admission controls")
        range_controls=reader.selftest(I["limits"])
        need(range_controls["status"]=="PASS" and range_controls["actual_CPython"] is True
             and range_controls["actual_HTTP"] is False and range_controls["actual_native"] is False,
             "complete original actual local ZIP/range controls only")
        expected=["zip32","zip64"]+["invalid-range-%d"%i for i in range(6)]+[
            "network-budget-before-fetch","oversized-between-complete-diagnostics",
            "bad-crc-reserves-selected-budget-before-next-member","failed-fetch-reservations-and-request-slots"]
        need([row["case"] for row in range_controls["checks"]]==expected
             and all(row["status"] in ("PASS","REJECTED") for row in range_controls["checks"]),
             "all original twelve controls including failed reservations and CRC")
        report["complete_original_range_controls"]=range_controls
        report["admission_controls"]=23
        report["original_range_controls"]=12
        report["total_controls"]=35
        need(whole(self_path)[1]==self_fact,"whole current source checker unchanged")
        need(whole(root/WORKFLOW_PATH)[1]==workflow_fact,"whole current workflow unchanged")
        for row in report["complete_inputs"]:
            need(whole(root/row["declared"]["path"],row["declared"])[1]==row["actual"],
                 "all complete physical fixed inputs unchanged")
        report["status"]="PASS_ACTUAL_SOURCE35_EXACT_ORIGINAL_ARTIFACT_ONLY"
    except BaseException as error:
        primary=error
        report["status"]="FAIL_SOURCE"
        report["error"]=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
    finally:
        save(out/"source-report.json",report)
    if primary is not None:
        raise primary
    print(report["status"],flush=True)


def main():
    need(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize and __debug__,"actual isolated CPython3.12 SOURCE")
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository",type=Path,required=True)
    parser.add_argument("--self-sha256",required=True)
    parser.add_argument("--output",type=Path,required=True)
    source(parser.parse_args())


if __name__=="__main__":
    main()

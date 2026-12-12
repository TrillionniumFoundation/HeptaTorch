#!/usr/bin/env python3
"""Read every recorded public request/response and replay frozen owner predicates."""
import argparse
from collections import OrderedDict
import hashlib
import importlib.util
import json
import lzma
import os
from pathlib import Path
import stat
import struct
import sys
import traceback

HERE=Path(__file__).resolve().parent
COMPONENT=HERE.parent
QUALIFIER="9f5996a4020a146b441ecdc4340f3c9b88ffca2bb3abca42f421cfed359496e7"
FIXTURES="c6d5083c7aa9d57dfd88ba088c3cc36bb1994a07cc02af1be0355c3df0281bf7"
SOURCE="87bff1d98bd790374bebaff036945ed9f5d7b0a817dfbe80ec7eff157e12e685"
NATIVE="d0d3186aa178d03c45b9f89425ae5dcb4cf7e2bbb9e010f5d10e1700773c2817"
FILES={}

def need(value,message):
    if not value: raise AssertionError(message)

def sha(raw):return hashlib.sha256(raw).hexdigest()

def read(path,expected=None):
    p=Path(path).absolute()
    need(not p.is_symlink(),"symlink refused: "+str(p))
    descriptor=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
    try:
        before=os.fstat(descriptor)
        need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"regular single-link evidence: "+str(p))
        parts=[]
        while True:
            block=os.read(descriptor,1<<20)
            if not block:break
            parts.append(block)
        after=os.fstat(descriptor)
    finally:os.close(descriptor)
    need((before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns)
         ==(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns),"stable complete file read")
    raw=b"".join(parts)
    need(len(raw)==before.st_size and (expected is None or sha(raw)==expected),"complete bytes/SHA: "+str(p))
    record=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(before.st_mode))
    need(str(p) not in FILES or FILES[str(p)]==record,"evidence changed during replay")
    FILES[str(p)]=record
    return raw

def jsonfile(path,expected=None):return json.loads(read(path,expected))

def jsonlines(path):
    raw=read(path)
    need(raw.endswith(b"\n") and b"\n\n" not in raw,"complete nonempty JSONL")
    return [json.loads(line) for line in raw.splitlines()]

def inside(root,value):
    p=Path(value)
    need(not p.is_absolute() and p.parts and all(x not in ("..","") for x in p.parts),"relative evidence path")
    full=root/p
    need(full.resolve()==full.absolute(),"no symlink component in evidence path")
    return full

def module(path,name,expected):
    read(path,expected)
    s=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(s);sys.modules[name]=m;s.loader.exec_module(m)
    return m

def frames(raw,tag):
    rows=[];offset=0
    while offset<len(raw):
        need(len(raw)-offset>=16 and raw[offset:offset+8]==tag,"exact native envelope header")
        size=struct.unpack_from("<Q",raw,offset+8)[0];offset+=16
        need(size<=67108864 and size<=len(raw)-offset,"complete bounded native envelope")
        rows.append(raw[offset:offset+size]);offset+=size
    need(offset==len(raw),"both envelope streams consumed through exact EOF")
    return rows

class OwnerReader:
    def __init__(self,directory,manifest):
        self.directory=directory;self.rows=manifest["files"]
        self.cache=OrderedDict();self.observed=set()
        need(len(self.rows)==1844 and sum(x["bytes"] for x in self.rows.values())==1288301232,
             "original complete owner-capture census")
        actual={str(p.relative_to(directory)) for p in (directory/"owners").iterdir()}
        need(actual=={x["path"] for x in self.rows.values()},"no missing or extra owner archive")
    def decode(self,digest):
        need(digest in self.rows and len(digest)==64,"known owner snapshot")
        row=self.rows[digest]
        need(set(row)=={"path","bytes","sha256","compressed_bytes","compressed_sha256"}
             and row["sha256"]==digest,"complete owner manifest entry")
        if digest in self.cache:
            raw=self.cache.pop(digest);self.cache[digest]=raw;return raw
        packed=read(inside(self.directory,row["path"]),row["compressed_sha256"])
        need(len(packed)==row["compressed_bytes"] and row["bytes"]<=536870912,"bounded owner compressed/raw extent")
        decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
        raw=decoder.decompress(packed,max_length=row["bytes"]+1)
        need(decoder.eof and not decoder.unused_data and len(raw)==row["bytes"] and sha(raw)==digest,
             "one complete XZ stream, no trailing bytes, and full raw owner SHA")
        self.observed.add(digest);self.cache[digest]=raw
        while len(self.cache)>8:self.cache.popitem(last=False)
        return raw
    def owner(self,ref):
        need(set(ref)=={"path","bytes","sha256","compressed_bytes","compressed_sha256","pointer","length","live"},
             "complete original physical owner reference")
        need({k:v for k,v in ref.items() if k not in ("pointer","length","live")}==self.rows[ref["sha256"]],
             "event owner reference exactly matches immutable manifest")
        raw=self.decode(ref["sha256"])
        need(ref["length"]==len(raw) and type(ref["pointer"]) is int and ref["pointer"]>=0
             and (ref["pointer"]==0)==(len(raw)==0)
             and type(ref["live"]) is int and ref["live"]==1,"original owner descriptor fields")
        return dict(pointer=ref["pointer"],length=ref["length"],live=ref["live"],bytes=raw)

def replay_class(wire):
    class Replay(wire.Session):
        def __init__(self,directory,process,owners):
            self.directory=directory;self.process=process;self.owners=owners
            self.requests=frames(read(directory/"requests.frames.bin",process["requests_sha256"]),b"HTOWNR01")
            self.responses=frames(read(directory/"responses.frames.bin",process["responses_sha256"]),b"HTOWNS01")
            read(directory/"owner-events.jsonl",process["owner_events_sha256"])
            self.events=jsonlines(directory/"owner-events.jsonl")
            self.transport=jsonfile(directory/"transport.json",process["transport_sha256"])
            self.terminal=jsonfile(directory/"native-terminal.json",process["terminal_sha256"])
            self.pid=process["pid"];self.frames=0;self.phase="initialization";self.finished=False
            self.exit_code=None;self.refusals=0
            count=process["frames"]
            need(count==len(self.requests)==len(self.responses)==len(self.events),"all original frame/event counts")
            tr=self.transport
            need(set(tr)=={"pid","frames","executable_sha256","rows","exit_code","responses_before_stdin_eof"}
                 and tr["pid"]==self.pid and tr["frames"]==count and tr["executable_sha256"]==NATIVE
                 and tr["exit_code"]==0 and tr["responses_before_stdin_eof"] is True
                 and len(tr["rows"])==count,"complete actual native transport receipt")
            t=self.terminal
            need(t["pid"]==self.pid and t["frames"]==count and t["exit_code"]==0
                 and t["executable_sha256"]==NATIVE
                 and t["stdin_closed"] is True and t["stdout_EOF_observed_by_frozen_finish"] is True
                 and t["stderr_EOF_observed_by_frozen_finish"] is True
                 and t["frozen_finish_source_sha256"]=="71064c911c47b1563337217004bb8de1c35e9509c055917ddb0b361ead281072"
                 and t["owner_events_sha256"]==process["owner_events_sha256"]
                 and t["owner_events_bytes"]==len(read(directory/"owner-events.jsonl")),
                 "actual exit plus both EOF assertions bound to original unchanged transport finish")
            self.current=self.events[0]["before"]
        def owner(self):return self.owners.owner(self.current)
        def exchange(self,body):
            i=self.frames
            need(i<len(self.events),"no invented native command")
            event=self.events[i];request=self.requests[i];response=self.responses[i]
            need(body==request and event["frame"]==i+1 and event["pid"]==self.pid
                 and event["phase"]==self.phase
                 and event["request_bytes"]==len(request) and event["request_sha256"]==sha(request)
                 and event["response_bytes"]==len(response) and event["response_sha256"]==sha(response),
                 "exact frozen public request, actual response, PID, frame, phase, and byte identities")
            before=self.owner();after=self.owners.owner(event["after"])
            need(before==self.owners.owner(event["before"]),"all physical owner snapshots form one contiguous state sequence")
            tr=self.transport["rows"][i]
            need(tr==dict(frame=i+1,pid=self.pid,response_bytes=len(response),stdin_open=True),
                 "original response arrived in the same child before stdin EOF")
            status,records=wire.parse(response)
            if status!=0:
                need(not records and before==after,"every actual rejected public request has exact complete owner rollback")
                self.refusals+=1
            self.current=event["after"];self.frames+=1
            return response
        def finish(self):
            need(not self.finished and self.frames==len(self.events),"all native frames replayed exactly once")
            self.finished=True;self.exit_code=0
        def poll(self):return self.exit_code
    return Replay

def dump(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2)+"\n")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--directory",required=True,type=Path)
    p.add_argument("--expected-report-sha256",required=True)
    p.add_argument("--terminal",required=True,type=Path)
    p.add_argument("--expected-job-id",required=True)
    p.add_argument("--build-directory",required=True,type=Path)
    p.add_argument("--output",required=True,type=Path)
    a=p.parse_args();a.directory=a.directory.absolute();a.output=a.output.absolute()
    a.output.mkdir(parents=True,exist_ok=False)
    try:
        need(__debug__ and not sys.flags.optimize,"all frozen assertion predicates enabled")
        this=read(Path(__file__).resolve())
        terminal=jsonfile(a.terminal)
        need(terminal["job_id"]==a.expected_job_id and terminal["state"]=="succeeded"
             and terminal["exit_code"]==0 and terminal["output_complete"] is True
             and terminal["output_durable"] is True and terminal["terminal_publication_confirmed"] is True
             and terminal["cancelled"] is False and terminal["timed_out"] is False,
             "authoritative original native job is successful and durably complete")
        for channel in ("stdout","stderr"):
            need(terminal["log_bytes"][channel]["seen"]==terminal["log_bytes"][channel]["stored"]
                 and terminal["log_synced"][channel] is True
                 and terminal["log_truncated"][channel] is False and terminal["log_errors"][channel] is None,
                 "authoritative complete stdout/stderr logs")
        q=module(COMPONENT/"qualify.py","empty_saved_replay_frozen_qualifier",QUALIFIER)
        read(COMPONENT/"fixtures.py",FIXTURES);ctx=q.helpers()
        report=jsonfile(a.directory/"report.json",a.expected_report_sha256)
        need(report["status"]=="PASS_PUBLIC_LIFECYCLE_NATIVE_PREDICATES"
             and report["source_sha256"]==SOURCE and report["native_sha256"]==NATIVE
             and report["counts"]==q.fixtures.EXPECTED and report["frames"]==7794
             and report["native_processes"]==188 and report["all_source_inputs_unchanged"] is True,
             "exact completed 188-case native report")
        read(a.build_directory/"runtime.hepta",SOURCE);read(a.build_directory/"heptatorch",NATIVE)
        inputs=jsonfile(a.directory/"source-input-manifest.json")
        need(inputs==report["source_inputs"] and len(inputs)==20,"complete actual source snapshot inventory")
        for path,row in inputs.items():
            snapshot=read(inside(a.directory,row["snapshot"]),row["sha256"])
            need(len(snapshot)==row["bytes"] and read(Path(path),row["sha256"])==snapshot,
                 "every frozen executed source input and its current bytes")
        plan=jsonfile(a.directory/"cases.json",report["cases_sha256"])
        need(plan==json.loads(json.dumps(q.fixtures.cases())) and len(plan)==188,"all original fixed cases and order")
        read(a.directory/"case-results.jsonl",report["case_results_sha256"])
        cases=jsonlines(a.directory/"case-results.jsonl")
        processes=jsonfile(a.directory/"native-processes.json",report["native_processes_sha256"])
        need(len(cases)==len(processes)==188 and len({x["pid"] for x in processes})==188,
             "188 distinct actual native children")
        manifest=jsonfile(a.directory/"owner-manifest.json",report["owner_manifest_sha256"])
        need(manifest["raw_bytes"]==report["owner_raw_bytes"] and manifest["compressed_bytes"]==report["owner_compressed_bytes"],
             "complete owner compressed/raw totals")
        expected_files={"report.json","source-input-manifest.json","cases.json","case-results.jsonl",
                        "owner-manifest.json","native-processes.json","current-case.json"}
        expected_files.update(x["snapshot"] for x in inputs.values())
        expected_files.update(x["path"] for x in manifest["files"].values())
        for process in processes:
            expected_files.update(process["path"]+"/"+name for name in
                ("requests.frames.bin","responses.frames.bin","owner-events.jsonl","transport.json","native-terminal.json"))
        actual_files=set()
        for path in a.directory.rglob("*"):
            need(not path.is_symlink(),"execution-directory symlink refused")
            if path.is_file():actual_files.add(str(path.relative_to(a.directory)))
            else:need(path.is_dir(),"execution-directory special file refused")
        need(actual_files==expected_files,"entire original execution-directory file census")
        need(jsonfile(a.directory/"current-case.json")==dict(index=187,case=plan[-1]),
             "actual final fixture cursor")
        owners=OwnerReader(a.directory,manifest)
        for digest in owners.rows:owners.decode(digest)
        Replay=replay_class(ctx["wire"]);rows=[];refusals=0
        for index,(spec,expected,process) in enumerate(zip(plan,cases,processes)):
            need(expected["index"]==index and expected["name"]==spec["name"]
                 and expected["native_directory"]==process["path"]=="native/"+str(index).zfill(4)
                 and expected["pid"]==process["pid"] and expected["frames"]==process["frames"],
                 "complete case/process/stream index binding")
            replay=Replay(inside(a.directory,process["path"]),process,owners)
            actual=json.loads(json.dumps(q.run_case(spec,replay,ctx)))
            wanted={k:v for k,v in expected.items() if k not in ("index","native_directory","pid","frames")}
            need(actual==wanted and replay.finished,"all original numerical/metadata/lifetime/owner predicates and exact results")
            refusals+=replay.refusals
            rows.append(dict(index=index,name=spec["name"],frames=replay.frames,pid=replay.pid,
                             replayed_predicates=True,complete_physical_owner_sequence=True))
            if index%32==0:print(json.dumps(dict(stage="recorded-public-lifecycle-replay",completed=index+1,total=188)),flush=True)
        need(sum(x["frames"] for x in rows)==7794 and refusals==823 and owners.observed==set(owners.rows),
             "complete frame, rejected-request, and owner-file coverage")
        for path,row in list(FILES.items()):read(Path(path),row["sha256"])
        need(read(Path(__file__).resolve())==this,"reader itself unchanged")
        dump(a.output/"read-files.json",FILES)
        result=dict(schema="heptatorch.empty-view-lifecycle-recorded-replay.v1",
            status="PASS_COMPLETE_RECORDED_PUBLIC_LIFECYCLE_PREDICATES",
            native_report_sha256=a.expected_report_sha256,native_job_id=a.expected_job_id,
            source_sha256=SOURCE,native_sha256=NATIVE,qualifier_sha256=QUALIFIER,
            reader_sha256=sha(this),cases=188,frames=7794,refusal_frames=823,native_processes=188,
            physical_owner_files=len(owners.rows),physical_owner_bytes=sum(x["bytes"] for x in owners.rows.values()),
            all_recorded_requests_responses_and_physical_owner_states_consumed=True,
            original_predicates_reexecuted_from_frozen_qualifier=True,
            independently_reimplemented_all_predicates=False,
            new_native_or_torch_execution=False,fixed_torch_reference_compared=False,
            complete_execution_directory_verified=True,complete_archive_verified=False,
            all_read_files_manifest_sha256=sha((a.output/"read-files.json").read_bytes()),rows=rows)
        dump(a.output/"report.json",result)
        print(json.dumps(dict(status=result["status"],cases=188,frames=7794,owner_files=len(owners.rows),
                              report_sha256=sha((a.output/"report.json").read_bytes())),sort_keys=True),flush=True)
    except BaseException as e:
        dump(a.output/"failure.json",dict(status="FAIL",exception=type(e).__name__,message=str(e),
            traceback=traceback.format_exc(),completed_read_files=len(FILES),no_numeric_results_reclassified=True))
        raise

if __name__=="__main__":main()

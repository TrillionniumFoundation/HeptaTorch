#!/usr/bin/env python3
"""Recorded sessions for opcode152; no executable or Torch path."""
import collections,hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("dims152_pure_evidence",HERE/"evidence.py")
E=importlib.util.module_from_spec(spec);sys.modules[spec.name]=E;spec.loader.exec_module(E)
need=E.need;sha=E.sha
PRINCIPAL={"observations.json","events.json","owner-objects.json","transport/requests.frames.bin",
           "transport/responses.frames.bin","transport/transport.json"}
PROCESS_FIELDS={"name","path","geometry_index","frames","owner_observations","owner_objects","exit_code",
                "native_sha256","rollback_bytes","readonly_bytes","files","final"}
OWNER_FIELDS={"kind","label","frame","pointer","length","live","sha256","file"}
EXCHANGE_FIELDS={"kind","frame","request_bytes","response_bytes","request_sha256","response_sha256"}
CAS_FIELDS={"file","bytes","sha256","compressed_bytes","compressed_sha256"}
def positive_int(value):return type(value)is int and value>0
def nonnegative_int(value):return type(value)is int and value>=0
def valid_sha(value):
    return type(value)is str and len(value)==64 and all(x in"0123456789abcdef"for x in value)

class ReplaySession:
    def __init__(self,record,process,census,native_sha256):
        self.root=Path(record).absolute();self.row=process;self.census=census
        need(type(process)is dict and set(process)==PROCESS_FIELDS,"complete child process schema")
        need(type(process["name"])is str and process["path"]==process["name"],"one exact child name/path")
        self.directory=E.inside(self.root,process["path"])
        need(positive_int(process["frames"]) and positive_int(process["owner_observations"])
             and positive_int(process["owner_objects"]) and type(process["exit_code"])is int
             and process["exit_code"]==0 and process["native_sha256"]==native_sha256
             and nonnegative_int(process["rollback_bytes"]) and nonnegative_int(process["readonly_bytes"]),
             "exact successful child identity/counters")
        need(type(process["files"])is dict and set(process["files"])==PRINCIPAL,"six exact principal files")
        self.raws={name:self.bound(name)for name in sorted(PRINCIPAL)}
        self.recorded_observations=json.loads(self.raws["observations.json"])
        self.events=json.loads(self.raws["events.json"])
        self.objects=json.loads(self.raws["owner-objects.json"])
        self.transport=json.loads(self.raws["transport/transport.json"])
        need(type(self.events)is list and self.events and type(self.objects)is dict
             and len(self.objects)==process["owner_objects"],"all ordered events and complete CAS")
        self.requests=E.frames(self.raws["transport/requests.frames.bin"],b"HTOWNR01")
        self.responses=E.frames(self.raws["transport/responses.frames.bin"],b"HTOWNS01")
        need(len(self.requests)==len(self.responses)==process["frames"]
             and all(32<=len(x)<=1<<20 for x in self.requests+self.responses),"whole bounded frame populations")
        t=self.transport
        need(type(t)is dict and set(t)=={"pid","frames","executable_sha256","rows","exit_code","responses_before_stdin_eof"}
             and positive_int(t["pid"]) and type(t["frames"])is int and t["frames"]==process["frames"]
             and t["executable_sha256"]==native_sha256 and type(t["exit_code"])is int and t["exit_code"]==0
             and t["responses_before_stdin_eof"]is True,"actual transport and EOF identity")
        need(type(t["rows"])is list and len(t["rows"])==process["frames"],"all transport rows")
        for i,(row,response)in enumerate(zip(t["rows"],self.responses),1):
            need(type(row)is dict and set(row)=={"frame","pid","response_bytes","stdin_open"}
                 and type(row["frame"])is type(row["pid"])is type(row["response_bytes"])is int
                 and row==dict(frame=i,pid=t["pid"],response_bytes=len(response),stdin_open=True)
                 and row["stdin_open"]is True,"exact response-before-stdin-EOF row")
        self.pid=t["pid"];self.frames=0;self.event_index=0;self.owner_calls=0
        self.binary_sha256=native_sha256;self.exit_code=None;self.closed=False
        self.seen=set();self.cache=collections.OrderedDict();self.cache_bytes=0
        for key,row in self.objects.items():
            need(valid_sha(key)and type(row)is dict and set(row)==CAS_FIELDS
                 and row["sha256"]==key and row["file"]=="owners/"+key+".bin.gz"
                 and nonnegative_int(row["bytes"])and row["bytes"]<=64<<20
                 and positive_int(row["compressed_bytes"])and valid_sha(row["compressed_sha256"]),
                 "bounded complete gzip Owner CAS schema")
            rel=process["path"]+"/"+row["file"]
            need(rel in census,"each Owner CAS object in full global census")
            E.validate_file_record(census[rel])
            need(census[rel]["bytes"]==row["compressed_bytes"]
                 and census[rel]["sha256"]==row["compressed_sha256"],"CAS/census agreement")
        expected=PRINCIPAL|{row["file"]for row in self.objects.values()}
        need(E.file_census(self.directory)==expected,"exact child transport/observations/CAS census")
    def bound(self,name):
        need(name in self.row["files"] and self.row["path"]+"/"+name in self.census,"bound principal file")
        row=self.row["files"][name];global_row=self.census[self.row["path"]+"/"+name]
        need(row==global_row,"whole child/global file record")
        E.validate_file_record(row)
        raw=E.read(E.inside(self.directory,name),row["sha256"])
        E.compare_file_record(E.FILES[str(E.inside(self.directory,name))],row)
        return raw
    def take(self,kind):
        need(not self.closed and self.event_index<len(self.events),"no observation after EOF")
        row=self.events[self.event_index];self.event_index+=1
        need(type(row)is dict and row.get("kind")==kind,"exact owner/exchange schedule")
        return row
    def owner(self):
        row=self.take("owner")
        need(set(row)==OWNER_FIELDS and type(row["label"])is str and row["label"]
             and type(row["frame"])is int and row["frame"]==self.frames
             and nonnegative_int(row["pointer"])and nonnegative_int(row["length"])
             and row["length"]<=64<<20 and(row["pointer"]==0)==(row["length"]==0)
             and type(row["live"])is int and row["live"]==1
             and valid_sha(row["sha256"])and row["sha256"]in self.objects,"complete scheduled Owner")
        item=self.objects[row["sha256"]]
        need(row["file"]==item["file"] and row["length"]==item["bytes"],"Owner exact object identity")
        key=row["sha256"]
        if key in self.cache:
            raw=self.cache.pop(key);self.cache[key]=raw
        else:
            path=E.inside(self.directory,item["file"])
            raw=E.decode_gzip(path,item["bytes"],key,item["compressed_bytes"],item["compressed_sha256"],64<<20)
            E.compare_file_record(E.FILES[str(path)],self.census[self.row["path"]+"/"+item["file"]])
            self.cache[key]=raw;self.cache_bytes+=len(raw)
            while self.cache_bytes>64<<20 and len(self.cache)>1:
                _,old=self.cache.popitem(last=False);self.cache_bytes-=len(old)
        self.seen.add(key);self.owner_calls+=1
        return dict(pointer=row["pointer"],length=row["length"],bytes=raw,live=row["live"])
    def exchange(self,body):
        need(type(body)is bytes,"literal reconstructed protocol request")
        row=self.take("exchange")
        need(set(row)==EXCHANGE_FIELDS and type(row["frame"])is int and row["frame"]==self.frames+1
             and self.frames<len(self.requests),"exact exchange ordinal")
        request=self.requests[self.frames];response=self.responses[self.frames]
        need(request==body and row==dict(kind="exchange",frame=self.frames+1,request_bytes=len(body),
             response_bytes=len(response),request_sha256=sha(body),response_sha256=sha(response)),
             "whole reconstructed request and original response")
        self.frames+=1
        return response
    def poll(self):return self.exit_code
    def close_input(self):
        need(not self.closed,"stdin closes exactly once")
        self.closed=True
    def finish(self):
        need(not self.closed and self.frames==len(self.requests)==len(self.responses)==self.row["frames"]
             and self.event_index==len(self.events)and self.owner_calls==self.row["owner_observations"]
             and self.seen==set(self.objects),"all frames, ordered events and every Owner object consumed")
        self.close_input();self.exit_code=0
    def check_reconstruction(self,run,final,geometry_index):
        need(self.closed and self.exit_code==0,"complete recorded terminal")
        observations=dict(frames=run.frames,owners=run.owners,structural=run.structural,
                          rollback_bytes=run.rollback_bytes,readonly_bytes=run.readonly_bytes)
        need(E.canonical(observations)==self.raws["observations.json"],"whole original Run observations")
        need(E.canonical(run.events)==self.raws["events.json"],"every event including label and pointer")
        need(E.canonical(run.owner_objects)==self.raws["owner-objects.json"],"all regenerated gzip-CAS identities")
        expected=dict(name=self.row["name"],path=self.row["path"],geometry_index=geometry_index,
          frames=self.frames,owner_observations=len(run.owners),owner_objects=len(run.owner_objects),
          exit_code=0,native_sha256=self.binary_sha256,rollback_bytes=run.rollback_bytes,
          readonly_bytes=run.readonly_bytes,files=self.row["files"],final=final)
        need(expected==self.row,"whole child summary and final physical audit")
        return expected

def compare_actual_row(raw,observed,expected):
    need(type(expected)is dict and observed==expected,"all complete actual case fields")
    need(raw==(json.dumps(expected,sort_keys=True,allow_nan=False)+"\n").encode(),"entire canonical actual row bytes")

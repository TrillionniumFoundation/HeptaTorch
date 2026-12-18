"""Independently replay every recorded wire frame and whole physical Owner through the unchanged observer."""
import gzip,hashlib,importlib.util,json,stat,struct,types,zlib
from pathlib import Path
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(path):
    p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary complete replay input")
    raw=p.read_bytes();z=p.lstat();need(len(raw)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_nlink","st_mtime_ns","st_ctime_ns")),"stable complete replay input");return raw
def load_source(name,path):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def frames(raw,magic):
    at=0;result=[]
    while at<len(raw):
        need(at+16<=len(raw),"full original framed header")
        found,size=struct.unpack_from("<8sQ",raw,at);at+=16
        need(found==magic and 32<=size<=1<<20 and at+size<=len(raw),"original magic and exact one MiB frame bound")
        result.append(raw[at:at+size]);at+=size
    need(at==len(raw),"whole framed stream EOF");return result
def without_archive_paths(value):
    if type(value) is dict:
        return {k:without_archive_paths(v) for k,v in value.items() if not (k=="path" and set(value)=={"path","bytes","sha256"})}
    if type(value) is list:return [without_archive_paths(x) for x in value]
    return value
class Replay:
    def __init__(self,root,expected_native):
        self.root=Path(root);self.expected_native=expected_native;self.inputs={}
        def take(p):
            raw=read(p);self.inputs[str(p)]=pin(raw);return raw
        self.take=take
        self.original_frames=json.loads(take(self.root/"frames.json"))
        self.requests=frames(take(self.root/"raw/requests.frames.bin"),b"HTOWNR01")
        self.responses=frames(take(self.root/"raw/responses.frames.bin"),b"HTOWNS01")
        self.transport=json.loads(take(self.root/"raw/transport.json"))
        need(len(self.original_frames)==len(self.requests)==len(self.responses)==self.transport["frames"]==len(self.transport["rows"]),"all actual requests, responses, Owner records and process observations")
        need(type(self.transport["pid"]) is int and self.transport["pid"]>0 and self.transport["exit_code"]==0 and self.transport["responses_before_stdin_eof"] is True and self.transport["executable_sha256"]==expected_native["sha256"],"original successful actual native process and image")
        for i,(request,response,owner,transport) in enumerate(zip(self.requests,self.responses,self.original_frames,self.transport["rows"],strict=True)):
            need(owner["frame"]==i+1 and owner["request"]==pin(request) and owner["response"]==pin(response),"every whole actual frame identity")
            need(transport==dict(frame=i+1,pid=self.transport["pid"],response_bytes=len(response),stdin_open=True),"exact original per-frame live PID and open input")
        self.at=0;self.stage=0;self.cache={};self.seen=set();self.session=None
    def owner(self,item):
        a=item["archive"];p=Path(a["path"])
        need(p.parent==self.root/"owners" and p.name==item["raw"]["sha256"]+".gz","exact physical case Owner archive path")
        if str(p) not in self.cache:
            compressed=self.take(p);need(pin(compressed)==dict(bytes=a["bytes"],sha256=a["sha256"]),"whole original Owner gzip")
            d=zlib.decompressobj(31);raw=d.decompress(compressed)+d.flush()
            need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==item["raw"] and len(raw)==item["length"]<=64*(1<<20),"whole original Owner CRC, EOF, raw bytes and original64MiB limit")
            self.cache[str(p)]=raw
        raw=self.cache[str(p)]
        need(type(item["pointer"]) is int and item["pointer"]>=0 and (item["pointer"]==0)==(item["length"]==0) and item["live"]==1,"complete original live Owner mapping")
        self.seen.add(str(p));return dict(pointer=item["pointer"],length=item["length"],live=item["live"],bytes=raw)
    def wire(self,protocol):
        owner=self
        class Session:
            def __init__(self,executable,*,directory):
                need(owner.session is None,"exactly one replay session for one actual process")
                owner.session=self;self.pid=owner.transport["pid"];self.exit_code=None
                self.directory=Path(directory);self.directory.mkdir(parents=True,exist_ok=False)
                need(hashlib.sha256(read(executable)).hexdigest()==owner.expected_native["sha256"],"current actual pinned native file is read only")
            def owner(self):
                need(owner.at<len(owner.original_frames) and owner.stage in (0,2),"exact original before/after Owner schedule")
                frame=owner.original_frames[owner.at]
                if owner.stage==0:owner.stage=1;return owner.owner(frame["before"])
                result=owner.owner(frame["after"]);owner.stage=0;owner.at+=1;return result
            def exchange(self,packet):
                need(owner.stage==1 and owner.at<len(owner.requests),"one exchange after one complete before Owner")
                need(packet==owner.requests[owner.at],"new observer independently reconstructed every original request byte")
                owner.stage=2;return owner.responses[owner.at]
            def finish(self):
                need(owner.stage==0 and owner.at==len(owner.requests),"entire original transcript consumed without unobserved or added requests")
                need({str(p) for p in (owner.root/"owners").iterdir()}==owner.seen,"every actual physical Owner archive consumed, no omitted or extra files")
                for p,wanted in owner.inputs.items():need(pin(read(p))==wanted,"all original frame, process and Owner inputs unchanged after replay")
                self.exit_code=owner.transport["exit_code"]
                for name in ("requests.frames.bin","responses.frames.bin","transport.json"):
                    (self.directory/name).write_bytes(owner.take(owner.root/"raw"/name))
        return types.SimpleNamespace(Session=Session,packet=protocol.packet,parse=protocol.parse,meta=protocol.meta,Payload=protocol.Payload)
def run_case(source,binary,original,out,spec,fixture,expected_native,rejection=False):
    source=Path(source);original=Path(original);out=Path(out)
    protocol=load_source("class_ce_pure_protocol",source/"protocol.py")
    driver=load_source("class_ce_pure_exact_native_driver",source/"driver.py")
    replay=Replay(original,expected_native)
    result=(driver.rejection if rejection else driver.observe)(binary,out,spec,fixture,wire_override=replay.wire(protocol))
    actual_raw=replay.take(original/"report.json");actual=json.loads(actual_raw)
    regenerated=json.loads(read(out/"report.json"))
    need(regenerated==result,"complete pure result serialization")
    actual_compare=dict(actual);pure_compare=dict(result)
    need(actual_compare.pop("native_executed") is True and pure_compare.pop("native_executed") is False,"actual execution and pure replay remain explicitly distinct")
    need(without_archive_paths(actual_compare)==without_archive_paths(pure_compare),"entire independently regenerated observation/lifetime result")
    pure_frames=json.loads(read(out/"frames.json"))
    need(without_archive_paths(pure_frames)==without_archive_paths(replay.original_frames),"all regenerated status and complete Owner/frame metadata agree")
    return dict(name=spec["name"],status="PASS_COMPLETE_INDEPENDENT_PHYSICAL_REPLAY",
        actual_report=pin(actual_raw),replayed_report=pin(read(out/"report.json")),frames=len(replay.requests),
        complete_Owner_endpoints=2*len(replay.requests),complete_unique_Owner_archives=len(replay.seen),
        actual_process=replay.transport,complete_inputs=replay.inputs,native_executed=False,Torch_executed=False,
        observed=result)

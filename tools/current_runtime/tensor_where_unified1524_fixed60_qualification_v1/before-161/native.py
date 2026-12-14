#!/usr/bin/env python3
"""Native transport/physical observation; the original Run predicates are retained."""
import gzip,hashlib,importlib.util,json,struct,sys,time,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(ok,message):
    if not ok:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def digest(value):return sha(json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode())
def module(path,name,pin):
    raw=Path(path).read_bytes();need(sha(raw)==pin,"complete support source "+str(path))
    spec=importlib.util.spec_from_file_location(name,path);result=importlib.util.module_from_spec(spec)
    sys.modules[name]=result;exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),result.__dict__);return result
def framework():
    wire=module(HERE/"wire/protocol.py","dims152_fixed_wire","7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9")
    observe=module(HERE/"observer.py","dims152_fixed_observer","59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547")
    return wire,observe

def geometry(row):
    words = [row["dtype"], len(row["shape"]), row["offset"], row["storage_elements"],
             *row["shape"], *row["strides"]]
    return struct.pack("<" + "Q" * len(words), *words)

inputs=types.SimpleNamespace(geometry=geometry)

def words(raw):
    need(len(raw) % 8 == 0, "complete little-endian words")
    return struct.unpack("<" + "Q" * (len(raw)//8), raw)

def input_witness(memory, handle):
    """All input-owned bytes, excluding unrelated global allocator metadata."""
    public = memory.row(1, handle)
    node = memory.node(public[6])
    data_row, data = memory.storage(node[27])
    result = dict(public=list(public), descriptor=list(node), data_row=list(data_row),
                  data_hex=data.hex(), version_row=list(memory.row(3, node[28])))
    if node[0] > 4:
        hold = memory.row(6, node[13])
        row, geometry = memory.storage(hold[2])
        result.update(geometry_hold=list(hold), geometry_storage=list(row), geometry_hex=geometry.hex())
    return result

class Run:
    def __init__(self, wire, observe, binary, directory):
        self.wire, self.observe = wire, observe
        self.path = directory
        directory.mkdir()
        self.session = wire.Session(binary, directory=directory / "transport")
        self.frames, self.owners, self.structural = [], [], []
        self.rollback_bytes = self.readonly_bytes = 0

    def owner(self, label, persist=False):
        state = self.session.owner()
        if persist:
            digest = sha(state["bytes"])
            root = self.path / "owners"
            root.mkdir(exist_ok=True)
            target = root / (digest + ".bin.gz")
            if not target.exists():
                target.write_bytes(gzip.compress(state["bytes"], compresslevel=6, mtime=0))
            self.owners.append(dict(label=label, frame=self.session.frames, pointer=state["pointer"],
                                    length=state["length"], sha256=digest, file="owners/"+target.name))
        return state

    def call(self, commands, *, label, error=0, readonly=False):
        before = self.owner(label+"-before", True) if error or readonly else None
        request = self.wire.packet(commands)
        response = self.session.exchange(request)
        status, result = self.wire.parse(response)
        item = dict(frame=self.session.frames, label=label, expected_status=error, observed_status=status,
                    commands=len(commands), request_sha256=sha(request), response_sha256=sha(response))
        self.frames.append(item)
        need(status == error, (label, "status", status, error))
        if error or readonly:
            after = self.owner(label+"-after", True)
            need(before["length"] == after["length"] and before["bytes"] == after["bytes"],
                 (label, "complete Owner bytes unchanged"))
            if error:
                need(before == after and not result, (label, "rollback retains exact committed Owner"))
                self.rollback_bytes += before["length"]
            else:
                self.readonly_bytes += before["length"]
            item.update(owner_before_sha256=sha(before["bytes"]), owner_after_sha256=sha(after["bytes"]),
                        owner_length=before["length"], rollback=bool(error), readonly=readonly)
        if not error:
            need(len(result) == len(commands) and [r["opcode"] for r in result] == [c[0] for c in commands],
                 (label, "complete result count and opcode order"))
        return result

    def create(self, row):
        geometry, data = inputs.geometry(row), bytes.fromhex(row["physical_hex"])
        return (147, 1, 1, self.wire.Payload(geometry), len(geometry), self.wire.Payload(data), len(data), 0)

    def alias(self, handle, row):
        geometry = inputs.geometry(row)
        return (147, 1, 6, handle, self.wire.Payload(geometry), len(geometry), 0, 0)

    def metadata(self, query, read, handle, expected, label):
        q = words(query["payload"])
        rank = len(expected["shape"])
        dtype_widths = {"torch.float32": (0, 4), "torch.bool": (1, 1), "torch.int64": (2, 8),
                        "torch.float64": (4, 8), "torch.float16": (5, 2), "torch.bfloat16": (6, 2)}
        need(expected["dtype"] in dtype_widths, (label, "fixed public dtype"))
        dtype, width = dtype_widths[expected["dtype"]]
        need(expected["element_width"] == width and expected["storage_bytes"] % width == 0,
             (label, "exact element width and Storage extent"))
        need(query["opcode"] == read["opcode"] == 147 and query["value"] == read["value"] == handle,
             (label, "query/read real handle"))
        need(len(q) == 14 + 2*rank and q[:6] == (1, dtype, rank, expected["numel"], expected["offset"],
                                               expected["storage_bytes"]//width), (label, "query dimensions"))
        need(q[8:12] == (expected["version"], 0, 0, 0) and list(q[14:14+rank]) == expected["shape"]
             and list(q[14+rank:]) == expected["strides"], (label, "geometry and noAD/version fields"))
        need((handle >> 24 & 255) == 1 and (q[6] >> 24 & 255) == 2 and (q[7] >> 24 & 255) == 3,
             (label, "typed Tensor/Storage/Version identities"))
        need((q[12] == q[13] == 0) if rank <= 4 else
             ((q[12] >> 24 & 255) == 6 and q[13] == 64 + 16*rank), (label, "geometry ownership"))
        need(read["payload"].hex() == expected["logical_hex"], (label, "exact independent Torch bytes"))
        return q

    def save(self):
        (self.path / "observations.json").write_text(json.dumps(dict(frames=self.frames, owners=self.owners,
            structural=self.structural, rollback_bytes=self.rollback_bytes, readonly_bytes=self.readonly_bytes),
            indent=2, sort_keys=True)+"\n")

    def finish(self):
        self.session.finish()
        self.save()

    def failure(self):
        self.save()
        if self.session.poll() is None:
            self.session.close_input()
            until = time.monotonic()+5
            while self.session.poll() is None and time.monotonic() < until:
                time.sleep(.001)
        return self.session.poll()

class EventSession:
    """Record order as well as the transport's complete original framed streams."""
    def __init__(self,session,events):self.session,self.events=session,events
    def __getattr__(self,name):return getattr(self.session,name)
    def exchange(self,request):
        response=self.session.exchange(request)
        self.events.append(dict(kind="exchange",frame=self.session.frames,request_bytes=len(request),
            response_bytes=len(response),request_sha256=sha(request),response_sha256=sha(response)))
        return response

class CapturedRun(Run):
    def __init__(self,wire,observe,binary,directory,*,session=None,persist=True):
        self.events=[];self.persist_files=persist;self.owner_objects={}
        if session is None:
            need(persist,"live native requires retained complete capture")
            super().__init__(wire,observe,binary,directory)
        else:
            need(not persist,"replay has no native process or output mutations")
            self.wire,self.observe,self.path=wire,observe,Path(directory)
            self.frames,self.owners,self.structural=[],[],[]
            self.rollback_bytes=self.readonly_bytes=0
            self.session=session
        self.session=EventSession(self.session,self.events)
    def owner(self,label,persist=False):
        state=self.session.owner()
        need(set(state)=={"pointer","length","bytes","live"} and state["live"]==1
             and len(state["bytes"])==state["length"],"complete original live Owner state")
        digest_value=sha(state["bytes"]);relative="owners/"+digest_value+".bin.gz"
        if digest_value not in self.owner_objects:
            compressed=gzip.compress(state["bytes"],compresslevel=1,mtime=0)
            row=dict(file=relative,bytes=len(state["bytes"]),sha256=digest_value,
                compressed_bytes=len(compressed),compressed_sha256=sha(compressed))
            self.owner_objects[digest_value]=row
            if self.persist_files:
                target=self.path/relative;target.parent.mkdir(exist_ok=True)
                with target.open("xb") as stream:stream.write(compressed)
        item=dict(label=label,frame=self.session.frames,pointer=state["pointer"],length=state["length"],
                  live=state["live"],sha256=digest_value,file=relative)
        self.owners.append(item);self.events.append(dict(kind="owner",**item))
        return state
    def call(self,commands,*,label,error=0,readonly=False):
        # The original error/read-only path already reads and compares both full Owners.
        if not(error or readonly):self.owner(label+"-before",True)
        result=super().call(commands,label=label,error=error,readonly=readonly)
        if not(error or readonly):self.owner(label+"-after",True)
        return result
    def raw_refusal(self,request,*,label,error):
        before=self.owner(label+"-before",True);response=self.session.exchange(request)
        status,result=self.wire.parse(response)
        self.frames.append(dict(frame=self.session.frames,label=label,expected_status=error,
            observed_status=status,commands=None,request_sha256=sha(request),response_sha256=sha(response)))
        need(status==error and not result,(label,"exact malformed-packet refusal",status,error))
        after=self.owner(label+"-after",True)
        need(before==after,(label,"whole Owner including pointer unchanged"))
        self.rollback_bytes+=before["length"]
    def save(self):
        if not self.persist_files:return
        super().save()
        for name,value in (("events.json",self.events),("owner-objects.json",self.owner_objects)):
            target=self.path/name;raw=(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
            if target.exists():need(target.read_bytes()==raw,"completed capture cannot be changed")
            else:
                with target.open("xb") as stream:stream.write(raw)
    def finish(self):
        self.session.finish();self.save()

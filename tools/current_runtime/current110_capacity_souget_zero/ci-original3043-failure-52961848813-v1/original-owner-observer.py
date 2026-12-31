"""Own-child full-byte ownership observation; original decoders are copied unchanged."""
import hashlib
import json
import lzma
from pathlib import Path
import struct
import types

BASE=139264
MASK=(1<<64)-1
def require(value,message):
    if not value:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def pin(raw):return {"bytes":len(raw),"sha256":sha(raw)}
def put_json(path,value):
    raw=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    with Path(path).open("xb")as stream:stream.write(raw)
    require(Path(path).read_bytes()==raw,"complete observation write/readback")
    return pin(raw)
_TRANSPORT_PATH=Path(__file__).with_name("owner_client.py")
_TRANSPORT_RAW=_TRANSPORT_PATH.read_bytes()
require(len(_TRANSPORT_RAW)==9780 and sha(_TRANSPORT_RAW)=="dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b",
        "unchanged original own-child transport")
transport=types.ModuleType("saved_error_fixed_owner_transport")
transport.__file__=str(_TRANSPORT_PATH)
exec(compile(_TRANSPORT_RAW,str(_TRANSPORT_PATH),"exec"),transport.__dict__)

class Memory:
    """Decode the complete 84-word Tensor and actual Storage/Version objects."""
    def __init__(self, raw):
        self.raw = raw
        require(len(raw) >= BASE + 144 and raw[64:72] == b'HTSINT02'
                and raw[BASE:BASE + 8] == b'HTOSIN02', 'actual current complete owner format')
        self.slots, self.pool = self.q(BASE + 16), self.q(BASE + 24)
        require(self.q(BASE + 8) == 2 and self.q(BASE + 48) == 1
                and 4 <= self.slots <= 65536 and self.slots & (self.slots - 1) == 0
                and 16 <= self.pool <= 1 << 30 and self.pool % 16 == 0,
                'current so_state_header and so_state_size constraints')
        self.start = BASE + 144 + 552 * self.slots
        require(self.start + self.pool == len(raw), 'actual complete owner extent')

    def q(self, offset):
        require(0 <= offset <= len(self.raw) - 8, 'owner word bounds')
        return struct.unpack_from('<Q', self.raw, offset)[0]

    def row(self, kind, token):
        slot = token & 0xffffff
        require(1 <= kind <= 8 and token >> 24 & 255 == kind and 0 < slot <= self.slots,
                'typed live handle extent')
        row = struct.unpack_from('<8Q', self.raw, BASE + 128 + ((kind - 1) * self.slots + slot - 1) * 64)
        require(row[0] == token >> 32 > 0 and row[1] == 1, 'typed live handle generation')
        return row

    def node(self, token):
        index = self.row(1, token)[6]
        require(0 < index < self.q(8), 'public_node descriptor index extent')
        address = self.q(4096 + (index >> 8) * 8)
        require(address >> 63 == 1, 'relative descriptor page address')
        at = self.start + (address & (MASK >> 1)) + (index & 255) * 672
        require(at <= len(self.raw) - 672, 'complete 84-word descriptor')
        values = struct.unpack_from('<84Q', self.raw, at)
        require(values[24] == token and values[25] == 1 and values[30] == 1 and values[38] > 0,
                'public Tensor descriptor bound to live owner handle')
        return values

    def live_counts(self):
        return [sum(self.q(BASE + 128 + ((kind - 1) * self.slots + slot) * 64 + 8)
                    for slot in range(self.slots)) for kind in range(1, 9)]


def indexed_node(memory, index):
    require(0 < index < memory.q(8), 'retained descriptor index inside complete owner')
    page = memory.q(4096 + (index >> 8) * 8)
    require(page >> 63 == 1, 'relative descriptor page')
    at = memory.start + (page & (MASK >> 1)) + (index & 255) * 672
    require(at + 672 <= len(memory.raw), 'complete retained descriptor extent')
    return struct.unpack_from('<84Q', memory.raw, at)


def live_rows(memory, kind):
    result = {}
    for slot in range(memory.slots):
        at = 139264 + 128 + ((kind - 1) * memory.slots + slot) * 64
        row = struct.unpack_from('<8Q', memory.raw, at)
        require(row[1] in (0, 1), 'complete owner row state domain')
        if row[1]:
            token = (row[0] << 32) | (kind << 24) | (slot + 1)
            result[token] = row
    return result


def descriptor_only_contract(raw, root_index, root_storage, root_version):
    memory = Memory(raw)
    pages = (memory.q(8) + 255) // 256
    require(memory.live_counts() == [0, pages, 0, 0, 0, pages, 0, 0], 'only descriptor pages remain')
    storages, buffers = set(), set()
    for index in range(pages):
        buffer = memory.q(6144 + index * 8)
        buffer_row = memory.row(6, buffer)
        storage = buffer_row[2]
        storage_row = memory.row(2, storage)
        page = memory.q(4096 + index * 8)
        require(page >> 63 == 1 and list(storage_row[2:]) == [page & (MASK >> 1), 172032, 172032, 1, 1, 0]
                and buffer_row[3] == 1 and list(buffer_row[4:]) == [0, 0, 0, 0],
                'exact descriptor-page Buffer and Storage geometry')
        storages.add(storage)
        buffers.add(buffer)
    require(len(storages) == len(buffers) == pages and set(live_rows(memory, 2)) == storages
            and set(live_rows(memory, 6)) == buffers,
            'all remaining live rows are exact unique descriptor-page pairs')
    root = indexed_node(memory, root_index)
    require(root[38] == root[75] == 0 and root_storage not in live_rows(memory, 2)
            and root_version not in live_rows(memory, 3), 'root, all root edges, original Storage and Version released')
    return True


def proxy(native):
    result=object.__new__(transport.OwnerSession)
    result.pid=native.pid
    result.base=None
    result.poll=lambda:native._process.poll()
    return result

class Collector:
    def __init__(self,native,directory):
        self.native=native
        self.source=proxy(native)
        self.directory=Path(directory)
        self.directory.mkdir(parents=True,exist_ok=False)
        self.records=[]
        self.root=None
        self.checks=0
        self.finished=False

    def capture(self,label):
        observed=self.source.owner()
        raw=observed["bytes"]
        memory=Memory(raw)
        digest=sha(raw)
        name=digest+".owner.xz"
        path=self.directory/name
        if not path.exists():
            packed=lzma.compress(raw,preset=1)
            with path.open("xb")as stream:stream.write(packed)
        decoder=lzma.LZMADecompressor()
        restored=decoder.decompress(path.read_bytes())
        require(decoder.eof and not decoder.unused_data and restored==raw,"complete compressed owner readback")
        tables={str(kind):{str(token):list(row)for token,row in live_rows(memory,kind).items()}for kind in range(1,9)}
        nodes={}
        for index in range(1,memory.q(8)):
            node=indexed_node(memory,index)
            require(node[38] in(0,1),"complete descriptor live flag domain")
            if node[38]:nodes[str(index)]=list(node)
        for token,row in tables["1"].items():
            node=indexed_node(memory,row[6])
            require(node[24]==int(token) and node[38]==node[30]==1,
                    "all live Tensor rows bind complete owned live descriptors")
            require(list(row[2:5])==list(node[27:30]),"all Tensor rows bind actual Storage/Version/offset")
            memory.row(2,node[27]);memory.row(3,node[28])
        census={"frame":self.native._completed,"label":label,"slots":memory.slots,"next_node":memory.q(8),
                "live_counts":memory.live_counts(),"all_eight_live_tables":tables,"all_live_descriptors84":nodes}
        cname="census-%04d.json"%len(self.records)
        cp=put_json(self.directory/cname,census)
        row={"frame":self.native._completed,"label":label,"pointer":observed["pointer"],
             "length":observed["length"],"live":observed["live"],"sha256":digest,"raw":name,
             "census":{"path":cname,**cp}}
        self.records.append(row)
        return {"raw":raw,"memory":memory,"record":row}

    def bind_root(self,handle):
        state=self.capture("root-created")
        memory=state["memory"]
        row=memory.row(1,handle);node=indexed_node(memory,row[6])
        self.root={"handle":handle,"index":row[6],"storage":node[27],"version":node[28]}
        return state["record"]

    def check_error(self,before,after,output,seed,leaf_gradient,mode,expected_status,transport_error):
        bm,am=before["memory"],after["memory"]
        if transport_error:
            require(before["raw"]==after["raw"] and before["record"]["pointer"]==after["record"]["pointer"],
                    "native refusal preserves complete original owner pointer/bytes")
            self.checks+=1
            return {"complete_owner_rollback":True,"checks":1}
        oi=bm.row(1,output)[6];bi=bm.row(1,self.root["handle"])[6];si=bm.row(1,seed)[6]
        before_output=indexed_node(bm,oi);after_output=indexed_node(am,oi)
        require(indexed_node(bm,bi)==indexed_node(am,bi),"all84 leaf words unchanged by terminal semantic error")
        require(indexed_node(bm,si)==indexed_node(am,si),"all84 explicit seed words unchanged by terminal semantic error")
        gi=bm.row(1,leaf_gradient)[6]
        require(indexed_node(bm,gi)==indexed_node(am,gi),"all84 held leaf-gradient words unchanged")
        checks=3
        if mode=="off":
            require(before_output==after_output,"all84 output words unchanged without retained gradient")
            checks+=1
        else:
            changed={i for i,(a,b)in enumerate(zip(before_output,after_output))if a!=b}
            require(changed<={45,48,49} and after_output[45]==1 and after_output[48]!=before_output[48]
                    and after_output[48]>0,"complete output descriptor changes only gradient binding")
            new=indexed_node(am,after_output[48])
            require(new[40]==after_output[49] and new[25]==0 and new[50]==1 and new[26]>=1,
                    "fresh unpublished gradient is retained by exactly one private binding")
            require(new[0]==after_output[0] and new[1]==after_output[1] and new[4]==new[5]==0 and new[72]==4,
                    "new private gradient has exact detached F64 rank/numel")
            require(new[27] not in live_rows(bm,2) and new[28] not in live_rows(bm,3),
                    "new retained gradient owns fresh Storage and Version")
            am.row(2,new[27]);am.row(3,new[28])
            checks+=4
            old=before_output[48]
            if old:
                old_before=indexed_node(bm,old);old_after=indexed_node(am,old)
                expected=list(old_before);expected[26]-=1;expected[50]-=1
                require(list(old_after)==expected,"all84 prior gradient words reflect only exact reference decrements")
                require(bm.row(2,old_before[27])==am.row(2,old_after[27])
                        and bm.row(3,old_before[28])==am.row(3,old_after[28]),
                        "prior retained alias Storage/Version rows stay unchanged")
                checks+=2
        self.checks+=checks
        return {"terminal_status":expected_status,"checks":checks,"full84_and_all8_tables_captured":True}

    def finish_after_release(self):
        state=self.capture("all-public-handles-released")
        self.index_pin=put_json(self.directory/"index.json",self.records)
        require(self.root is not None,"actual root identity bound")
        descriptor_only_contract(state["raw"],self.root["index"],self.root["storage"],self.root["version"])
        self.finished=True
        self.final={"full_owner_reads":len(self.records),"independent_field_checks":self.checks,
                    "only_descriptor_pages_remain":True,"all_eight_tables_checked":True,
                    "index":self.index_pin}
        put_json(self.directory/"SUMMARY.json",self.final)
        return self.final

    def summary(self):
        require(self.finished,"complete ownership qualification finished")
        return self.final

def replay_type(native_type):
    class OwnerReplay(native_type):
        def __init__(self,*args,**kwargs):
            self._owner_basis=Path(kwargs["trace_directory"]).parent/"native/owners"
            self._owner_rows=json.loads((self._owner_basis/"index.json").read_bytes())
            self._owner_at=0
            self._owner_results=[]
            super().__init__(*args,**kwargs)
            self._owner_source=proxy(self)

        def exchange(self,*args,**kwargs):
            try:return super().exchange(*args,**kwargs)
            finally:
                while self._owner_at<len(self._owner_rows) and self._owner_rows[self._owner_at]["frame"]==self._completed:
                    row=self._owner_rows[self._owner_at]
                    decoder=lzma.LZMADecompressor()
                    expected=decoder.decompress((self._owner_basis/row["raw"]).read_bytes())
                    require(decoder.eof and not decoder.unused_data and sha(expected)==row["sha256"]
                            and len(expected)==row["length"],"complete original owner capture")
                    actual=self._owner_source.owner()
                    require(actual["bytes"]==expected and actual["length"]==row["length"]
                            and actual["live"]==row["live"],"fresh deterministic replay compares every original owner byte")
                    self._owner_results.append({"frame":self._completed,"sha256":sha(actual["bytes"]),
                                                "bytes":actual["length"],"equal":True})
                    self._owner_at+=1

        def close(self):
            if getattr(self,"_owner_close_recorded",False):return super().close()
            self._owner_close_recorded=True
            complete=self._owner_at==len(self._owner_rows)
            try:super().close()
            finally:
                if self._trace is not None:
                    put_json(Path(self._trace)/"full-owner-replay.json",
                             {"status":"PASS"if complete else"FAIL","reads":self._owner_at,
                              "expected_reads":len(self._owner_rows),"records":self._owner_results})
            require(complete,"fresh replay consumes every complete owner observation")
    return OwnerReplay

#!/usr/bin/env python3
"""Read the original complete dtype and storage implementation without executing it."""
import argparse
import gzip
import hashlib
import itertools
import json
from pathlib import Path, PurePosixPath
import re
import stat
import struct
import sys
import tarfile
import zipfile

ARTIFACT = dict(id=16899278342,run_id=49578723593,job_id=152663889089,
    head_sha="18f28c6325528e8be244d58f450c9728b1302be2",bytes=167788969,
    sha256="7f33cee10f86cca2b8d0403c53ac1224b8f24c9bdb3e2ff26677321728ee15e2")
SOURCE_SHA = "da3c86a417e2a5a352aa4d38e524576a1817874868b44167e6e8e4417f1ac830"
BINARY_SHA = "920b2041be3ac9c022a25dd2f1da5f361d30e1d26f98dbd693c9d7a87a15ae1a"
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n",re.M)
CASE = "evidence/logical-native/grad-input-01/"
SELECTED = (
    "logical2322/report.json","logical2322/native/build.json","logical2322/native/runtime.hepta",
    "evidence/logical-native/report.json","evidence/logical-native/inputs.json",
    "evidence/logical-native/grad-input-00/observations.json",
    CASE+"observations.json",CASE+"transport/requests.frames.bin",CASE+"transport/responses.frames.bin",
    "evidence/logical-reference/grad-observations.json",
    "source/tests/rankn_logical_reduce230_v1/native.py",
    "source/tools/current_runtime/rankn_logical_reduce230_v1/profile.json",
)
HELPERS = (
    "dtype_width","rankn_make_descriptor","rankn_descriptor_valid",
    "tosgd_previous_descriptor_valid","rankn_flip_rawbool_store",
)
BASE = 139264
TAG = 1 << 63
WIDTH = {0:4,1:1,2:8,4:8,5:2,6:2}


def need(ok,message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def dump(path,value):
    with path.open("x") as stream:
        json.dump(value,stream,indent=2,sort_keys=True)
        stream.write("\n")


def words(raw):
    need(len(raw)%8==0,"whole little-endian words")
    return struct.unpack("<"+"Q"*(len(raw)//8),raw)


def frames(raw,magic):
    result,at = [],0
    while at<len(raw):
        need(at+16<=len(raw),"complete retained transport header")
        actual,size = struct.unpack_from("<8sQ",raw,at)
        at += 16
        need(actual==magic and 32<=size<=1<<20 and at+size<=len(raw),
             "complete bounded retained transport frame")
        result.append(raw[at:at+size])
        at += size
    need(at==len(raw),"entire retained transport consumed")
    return result


def request(raw):
    need(raw[:8]==b"HTORCH03","v3 native request")
    count,extent,reserved = struct.unpack_from("<3Q",raw,8)
    need(extent==len(raw) and reserved==0 and 32+64*count<=len(raw),
         "complete original command table and payload extent")
    return [list(struct.unpack_from("<8Q",raw,32+64*i)) for i in range(count)]


def response(raw):
    magic,version,count,status = struct.unpack_from("<8s3Q",raw)
    need(magic==b"HTORSP03" and version==3,"v3 native response")
    if status:
        need(count==0 and len(raw)==32,"whole atomic failure response")
        return status,[]
    result,at = [],32
    for _ in range(count):
        need(at+32<=len(raw),"complete result header")
        opcode,error,value,size = struct.unpack_from("<4Q",raw,at)
        at += 32
        need(error==0 and at+size<=len(raw),"complete native result payload")
        result.append(dict(opcode=opcode,value=value,payload_hex=raw[at:at+size].hex()))
        at += size
    need(at==len(raw),"entire native response consumed")
    return status,result


class Owner:
    """Read the original complete Owner without executing retained source."""
    def __init__(self,raw):
        self.raw = raw
        need(len(raw)>=BASE+144,"whole retained Owner header")
        self.slots,self.pool = self.q(BASE+16),self.q(BASE+24)
        self.start = BASE+144+552*self.slots
        need(0<self.slots<=4096 and self.start+self.pool==len(raw),"complete retained Owner extent")

    def q(self,offset):
        need(0<=offset<=len(self.raw)-8,"word in retained Owner")
        return struct.unpack_from("<Q",self.raw,offset)[0]

    def row(self,kind,handle):
        slot = handle&0xffffff
        need((handle>>24&255)==kind and 0<slot<=self.slots,"real typed handle and slot")
        offset = BASE+128+((kind-1)*self.slots+slot-1)*64
        need(offset+64<=self.start,"whole typed row before Owner pool")
        result = struct.unpack_from("<8Q",self.raw,offset)
        need(result[0]==handle>>32 and result[1]==1,"live retained generation")
        return result

    def node(self,index):
        need(0<index<self.q(8),"allocated descriptor index")
        page = self.q(4096+(index>>8)*8)
        need(page&TAG,"descriptor page in retained Owner arena")
        offset = self.start+(page&(TAG-1))+(index&255)*672
        need(offset<=len(self.raw)-672,"whole84-word retained descriptor")
        return struct.unpack_from("<84Q",self.raw,offset)

    def storage(self,handle):
        row = self.row(2,handle)
        offset = self.start+row[2]
        need(row[5]>0 and offset<=len(self.raw) and row[3]<=len(self.raw)-offset,
             "live complete Storage inside retained Owner")
        return row,self.raw[offset:offset+row[3]]

    def witness(self,handle):
        public = self.row(1,handle)
        node = self.node(public[6])
        need(node[24]==handle and node[25]!=0 and node[30]==node[38]==1,
             "real public Tensor owns live descriptor")
        rank,dtype = node[0],node[72]
        need(rank<=64 and dtype in WIDTH,"retained rank/dtype")
        data_row,physical = self.storage(node[27])
        version = self.row(3,node[28])
        result = dict(handle=handle,node_index=public[6],public=list(public),descriptor=list(node),
                      data_row=list(data_row),data_hex=physical.hex(),version_row=list(version))
        if rank<=4:
            shape,strides = list(node[12:12+rank]),list(node[16:16+rank])
        else:
            hold = self.row(6,node[13])
            grow,geometry = self.storage(hold[2])
            geo = words(geometry)
            need(len(geo)==8+2*rank and geo[:8]==
                 (5931051888428470065,1,rank,public[6],node[40],node[1],64+16*rank,0),
                 "whole retained geometry binds rank, descriptor, incarnation and count")
            shape,strides = list(geo[8:8+rank]),list(geo[8+rank:])
            result.update(geometry_hold=list(hold),geometry_storage=list(grow),geometry_hex=geometry.hex())
        width = WIDTH[dtype]
        need(node[29]%width==0,"aligned original element offset")
        offset,logical = node[29]//width,bytearray()
        need(node[1]<=262144,"bounded actual failing grad input")
        for coordinates in itertools.product(*(range(n) for n in shape)):
            at = width*(offset+sum(i*s for i,s in zip(coordinates,strides)))
            need(0<=at<=len(physical)-width,"each original logical element inside Storage")
            logical.extend(physical[at:at+width])
        need(len(logical)==node[1]*width,"complete original logical element census")
        result["snapshot"] = dict(dtype=dtype,shape=shape,strides=strides,offset=offset,numel=node[1],
            width=width,logical_hex=logical.hex(),storage_bytes=len(physical),version=version[2],
            requires_grad=bool(node[4]),is_view=bool(node[51]))
        return result


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zip",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    need(not args.output.exists(),"fresh read-only diagnostic output")
    before = args.zip.stat()
    need(stat.S_ISREG(before.st_mode) and before.st_size==ARTIFACT["bytes"],"exact original ZIP extent")
    digest = hashlib.sha256()
    with args.zip.open("rb") as stream:
        for chunk in iter(lambda:stream.read(1<<20),b""):
            digest.update(chunk)
    need(digest.hexdigest()==ARTIFACT["sha256"],"exact complete original ZIP digest")
    selected,members = {},[]
    with zipfile.ZipFile(args.zip) as zipped:
        entries = zipped.infolist()
        need(len(entries)==2 and {entry.filename for entry in entries}==
             {"evidence.tar.gz","evidence.tar.gz.json"} and not any(e.is_dir() for e in entries),
             "exact two-member original artifact ZIP")
        archive_receipt = json.loads(zipped.read("evidence.tar.gz.json"))
        with zipped.open("evidence.tar.gz") as packed:
            with tarfile.open(fileobj=packed,mode="r|gz") as archive:
                seen = set()
                for info in archive:
                    path = PurePosixPath(info.name)
                    need(not path.is_absolute() and ".." not in path.parts and info.name not in seen,
                         "unique contained original tar member")
                    seen.add(info.name)
                    members.append(dict(name=info.name,bytes=info.size,mode=info.mode,
                                        type=info.type.decode("ascii"),linkname=info.linkname))
                    if info.name in SELECTED or info.name.startswith(CASE+"owners/") and info.isfile():
                        need(info.isfile() and info.size<=9<<20,"bounded regular selected member")
                        payload = archive.extractfile(info)
                        need(payload is not None,"selected original payload exists")
                        raw = payload.read()
                        need(len(raw)==info.size,"whole original selected member")
                        selected[info.name] = raw
            for chunk in iter(lambda:packed.read(1<<20),b""):
                pass
    key = lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    need(key(before)==key(args.zip.stat()),"original ZIP unchanged")
    need(set(SELECTED)<=set(selected),"all fixed source, failure and transport members present")
    need(len(members)==archive_receipt["member_count"],"original archive member census")
    source = selected["logical2322/native/runtime.hepta"]
    need(identity(source)["sha256"]==SOURCE_SHA,"exact whole original2322 native source")
    matches = list(FUNCTION.finditer(source))
    functions = {m[1].decode():m[0] for m in matches}
    need(len(matches)==len(functions)==2322 and HEADER+b"".join(functions.values())==source,
         "complete unique2322-function original source extent")
    need(set(HELPERS)<=set(functions),"complete original lookup/validation helper population")
    need(identity(selected["source/tests/rankn_logical_reduce230_v1/native.py"])["sha256"]==
         "8832d65d9ff50625ee799f9f740843d880e1bbd702e30fe3e079081cb474800f",
         "exact original native harness data")
    failure = json.loads(selected["evidence/logical-native/report.json"])
    need(failure["status"]=="FAIL" and failure["cases_completed"]==failure["cases_planned"]==489
         and "d5-r5-grad-leaf-view-reduce-grad-inputs" in failure["error"],
         "original complete detached population and typed-grad failure remain unchanged")
    prior = json.loads(selected["evidence/logical-native/grad-input-00/observations.json"])
    need(len(prior["structural"])==1 and prior["structural"][0]["status"]=="PASS",
         "original F32 grad-pair structural predicates completed")
    observed = json.loads(selected[CASE+"observations.json"])
    requests = frames(selected[CASE+"transport/requests.frames.bin"],b"HTOWNR01")
    responses = frames(selected[CASE+"transport/responses.frames.bin"],b"HTOWNS01")
    need(len(requests)==len(responses)==len(observed["frames"])==4,"four complete original Half-grad exchanges")
    transcript = []
    for index,(req,res,row) in enumerate(zip(requests,responses,observed["frames"]),1):
        status,records = response(res)
        commands = request(req)
        need(row["frame"]==index and identity(req)["sha256"]==row["request_sha256"]
             and identity(res)["sha256"]==row["response_sha256"]
             and len(commands)==row["commands"] and status==row["observed_status"],
             "every original frame matches its full saved request/response receipts")
        transcript.append(dict(frame=index,label=row["label"],request=identity(req),response=identity(res),
                               commands=commands,status=status,results=records))
    need([row["status"] for row in transcript]==[0,0,0,9],"observed constructor/enable/view success and reduction failure")
    leaf = transcript[0]["results"][0]["value"]
    view = transcript[2]["results"][0]["value"]
    reductions = [c for c in transcript[3]["commands"] if c[0]==230]
    need([c[2] for c in reductions]==[1,2,3,1,2,3]
         and [c[3] for c in reductions]==[leaf]*3+[view]*3,
         "all six original grad reductions remained requested")
    owner_rows = [r for r in observed["owners"] if r["label"]=="d5-r5-grad-leaf-view-before"]
    need(len(owner_rows)==1 and owner_rows[0]["frame"]==3,"complete original pre-failure Owner receipt")
    owner_row = owner_rows[0]
    owner_raw = gzip.decompress(selected[CASE+owner_row["file"]])
    need(identity(owner_raw)==dict(bytes=owner_row["length"],sha256=owner_row["sha256"]),
         "whole original Owner bytes match retained receipt")
    memory = Owner(owner_raw)
    witnesses = [memory.witness(h) for h in (leaf,view)]
    reference = json.loads(selected["evidence/logical-reference/grad-observations.json"])[1]
    need(reference["input"]["id"]=="d5-r5-grad-leaf-view"
         and [w["snapshot"] for w in witnesses]==[reference["source"],reference["view"]],
         "both original native grad inputs match independently saved actual Torch metadata and bytes")
    helper_names = list(HELPERS)
    audit_prefixes = ("typed_", "rankn_tensor", "rankn_public", "rankn_query", "rankn_read",
        "rankn_views_admit", "rankn_views_base", "rankn_clone_common_available",
        "tvalid", "tquery", "tread", "rankn_flip_rawbool_mode")
    helper_names.extend(n for n in functions if n.startswith(audit_prefixes) and n not in helper_names)
    helper_names.extend(n for n, body in functions.items() if n not in helper_names and
        ("dtype_audit" in n or "descriptor_valid" in n or n == "valid"
         or b'"function":"dtype_width"' in body or b'"function": "dtype_width"' in body))
    cursor = 0
    while cursor<len(helper_names):
        name = helper_names[cursor]
        cursor += 1
        for target in re.findall(rb'"function"\s*:\s*"([^"]+)"',functions[name]):
            target = target.decode()
            if target.startswith(("u1542_rankn_adview_","tosgd_")) and target in functions and target not in helper_names:
                helper_names.append(target)
    helpers = {name:dict(identity=identity(functions[name]),body=functions[name].decode())
               for name in helper_names}
    args.output.mkdir(parents=True)
    dump(args.output/"members.json",members)
    dump(args.output/"helpers.json",helpers)
    (args.output/"runtime.hepta").write_bytes(source)
    dump(args.output/"function-inventory.json",{name:identity(body) for name,body in functions.items()})
    dump(args.output/"dtype-width-callers.json",{name:identity(body) for name,body in functions.items()
        if b'"function":"dtype_width"' in body or b'"function": "dtype_width"' in body})
    dump(args.output/"transcript.json",transcript)
    dump(args.output/"owner-witnesses.json",witnesses)
    report = dict(schema="heptatorch.int32-dtype.original-source-audit.v1",
        status="READ_COMPLETE_RETAINED_FAILURE",original_conclusion="failure",artifact=ARTIFACT,
        archive_members=len(members),complete_zip_digest_verified=True,source=identity(source),
        original_native_sha256=BINARY_SHA,original_native_build=json.loads(selected["logical2322/native/build.json"]),
        original_failure=failure,original_f32_grad_structural=prior["structural"],
        original_half_grad_transcript=transcript,original_half_grad_owner=owner_row,
        original_half_grad_witnesses=witnesses,original_half_grad_reference=reference,
        helpers={name:value for name,value in helpers.items() if len(value["body"])<=40000},
        helper_identities={name:value["identity"] for name,value in helpers.items()},
        complete_function_identities={name:identity(body) for name,body in functions.items()},
        selected_members={name:identity(raw) for name,raw in selected.items()},
        files={name:identity((args.output/name).read_bytes()) for name in
               ("members.json","helpers.json","transcript.json","owner-witnesses.json",
               "runtime.hepta","function-inventory.json","dtype-width-callers.json")},
        compiler_or_native_executed=False,retained_source_executed=False,torch_executed=False,
        post_failure_owner_available=False,old_conclusion_modified=False,runtime_qualified=False,
        full_pytorch_rewrite_complete=False,producer=identity(Path(__file__).read_bytes()))
    dump(args.output/"report.json",report)
    print(json.dumps(report,sort_keys=True),flush=True)
    print(json.dumps(dict(schema="heptatorch.int32-dtype.complete-inventory.v1",
        function_names=list(functions),dtype_width_callers=[name for name,body in functions.items()
        if b'"function":"dtype_width"' in body or b'"function": "dtype_width"' in body]),sort_keys=True),flush=True)


if __name__=="__main__":
    main()

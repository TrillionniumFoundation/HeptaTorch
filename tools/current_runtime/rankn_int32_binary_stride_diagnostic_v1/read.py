#!/usr/bin/env python3
"""Read the exact failed binary2375 artifact without executing retained code."""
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

ARTIFACT = dict(id=16937632622,run_id=49657116019,job_id=152945419113,
    head_sha="2854c89bc3ccfa7c26ca20b755bf7a6d9bdee593",bytes=2823069685,
    sha256="3567a82f0bba0e12a368fc78264e525cf9fe7a0b609c212934705f1c6bb85624")
SOURCE_SHA = "6ef9da0805e89ec8ee556fddaeb8c985121dcd12861ea22b064d6a5fd0928ddd"
BINARY_SHA = "544f4fd372217a0bbd44676361a4fee0c3a2ca02710883d5418ae335ba0553d7"
TAR_SHA = "9d6490831a863688375d0a3e88ee40766ac385c5f889fafcc9eeeac0d2c53687"
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n",re.M)
ROOT = "runner-temp/hia-int32-binary2375/"
APPLICATION = ROOT+"application/"
EXECUTION = ROOT+"evidence/binary-twelve-stage/"
REFERENCE = EXECUTION+"references/int32-binary-huge/"
GEOMETRY = EXECUTION+"native/int32-binary-geometry/"
NATIVE = GEOMETRY+"native/"
LABEL = "generic-needed-byte-2pow63-empty-result-1"
SELECTED = (
    APPLICATION+"composed/aggregate.hepta",APPLICATION+"native/runtime.hepta",
    APPLICATION+"native/build.json",APPLICATION+"native/heptatorch",
    APPLICATION+"cold2/native/heptatorch",GEOMETRY+"report.json",
    NATIVE+"observations.json",NATIVE+"transport/requests.frames.bin",
    NATIVE+"transport/responses.frames.bin",
    *(REFERENCE+name for name in ("report.json","observations.jsonl","process.json",
                                  "process.stdout","process.stderr","provenance.json")),
    "workspace/tests/rankn_int32_binary_v1/huge_empty_reference.py",
    "workspace/tests/rankn_int32_binary_v1/collect_huge_empty_reference.py",
    "workspace/tests/rankn_int32_binary_v1/geometry_control.py",
    "workspace/tools/current_runtime/rankn_int32_binary_v1/kernels.hepta",
)
HELPERS = (
    "rankn_int32_binary_tensor","rankn_f32_binary_layout","rankn_f32_binary_reorder",
    "rankn_f32_binary_permutation","rankn_f32_binary_compare","rankn_f32_binary_byte_stride",
    "rankn_i64_default_permuted_strides","rankn_i64_empty_permuted_strides",
    "rankn_i64_empty_normalize_strides","rankn_i64_binary_strides","rankn_i64_binary_count",
    "rankn_geometry_count","rankn_wire_geometry_count",
)
BASE = 139264
TAG = 1 << 63
WIDTH = {0:4,1:1,2:8,4:8,5:2,6:2,7:4}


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


def safe(name):
    path=PurePosixPath(name)
    need(name and not path.is_absolute() and str(path)==name
         and not any(part in (".","..") for part in path.parts) and "\0" not in name,
         "normalized contained archive member")
    return path


class DigestReader:
    def __init__(self,stream):
        self.stream,self.digest,self.size=stream,hashlib.sha256(),0
    def read(self,size=-1):
        raw=self.stream.read(size)
        self.digest.update(raw)
        self.size+=len(raw)
        return raw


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
         "use Python -I -S -B without optimization")
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zip",type=Path,required=True)
    parser.add_argument("--metadata",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    need(not args.output.exists(),"fresh diagnostic output")
    before=args.zip.stat()
    need(stat.S_ISREG(before.st_mode) and before.st_size==ARTIFACT["bytes"],"exact original ZIP size")
    with args.zip.open("rb") as stream:
        digest=DigestReader(stream)
        while digest.read(1<<20):
            pass
    need(digest.digest.hexdigest()==ARTIFACT["sha256"],"complete original ZIP SHA-256")
    metadata=json.loads(args.metadata.read_bytes())
    need(metadata["id"]==ARTIFACT["id"] and metadata["size_in_bytes"]==ARTIFACT["bytes"]
         and metadata["digest"]=="sha256:"+ARTIFACT["sha256"] and not metadata["expired"]
         and metadata["workflow_run"]["id"]==ARTIFACT["run_id"]
         and metadata["workflow_run"]["head_sha"]==ARTIFACT["head_sha"],
         "official exact original run/head/artifact metadata")
    selected,records,seen={},[],set()
    captured_bytes=0
    with zipfile.ZipFile(args.zip) as zipped:
        infos=zipped.infolist()
        expected_zip={"native-evidence.tar","manifest.json","SHA256SUMS","native-member-readback.json"}
        need(len(infos)==len(expected_zip) and {i.filename for i in infos}==expected_zip
             and all(not i.is_dir() for i in infos),"complete original four-file archive bundle")
        need(zipped.getinfo("manifest.json").file_size<=64<<20,"bounded whole manifest")
        manifest_raw=zipped.read("manifest.json")
        manifest=json.loads(manifest_raw)
        checks=zipped.read("SHA256SUMS").decode("ascii").splitlines()
        need(checks==[TAR_SHA+"  native-evidence.tar",
                      identity(manifest_raw)["sha256"]+"  manifest.json"],
             "original full tar and full manifest checksums")
        need(manifest["schema"]=="heptatorch-evidence-archive-v1"
             and manifest["qualification"]=="transport-only"
             and manifest["archive"]["sha256"]==TAR_SHA and not manifest["missing_inputs"],
             "complete original evidence transport receipt")
        member_rows=manifest["members"]
        index={row["path"]:row for row in member_rows}
        need(len(index)==len(member_rows)==67315,"entire original member census")
        wanted=set(SELECTED)
        wanted.update(name for name in index if name.startswith(NATIVE+"owners/") and index[name]["kind"]=="file")
        pending=list(wanted)
        while pending:
            name=pending.pop()
            need(name in index,"selected original member present: "+name)
            link=index[name].get("hardlink_to")
            if link and link not in wanted:
                wanted.add(link);pending.append(link)
        with zipped.open("native-evidence.tar") as packed:
            streamed=DigestReader(packed)
            with tarfile.open(fileobj=streamed,mode="r|") as tar:
                for info in tar:
                    safe(info.name)
                    need(info.name not in seen and info.name in index,"unique whole manifested tar member")
                    seen.add(info.name)
                    row=index[info.name]
                    need(info.mode==int(row["mode"],8) and info.uid==row["uid"] and info.gid==row["gid"],
                         "all original member permissions and owner fields")
                    records.append(dict(path=info.name,bytes=info.size,mode=info.mode,
                                        type=info.type.decode("ascii"),linkname=info.linkname))
                    if info.isdir():
                        need(row["kind"]=="directory","original directory kind")
                    elif info.issym():
                        need(row["kind"]=="symlink" and info.linkname==row["target"],"original symbolic link identity")
                    elif info.islnk():
                        safe(info.linkname)
                        need(row["kind"]=="file" and info.linkname==row["hardlink_to"],"original hardlink identity")
                    else:
                        need(info.isfile() and row["kind"]=="file" and info.size==row["size"],
                             "complete original regular payload extent")
                        if info.name in wanted:
                            need(info.size<=16<<20,"bounded selected complete payload")
                            payload=tar.extractfile(info)
                            need(payload is not None,"selected original regular payload")
                            raw=payload.read()
                            captured_bytes+=len(raw)
                            need(captured_bytes<=192<<20 and identity(raw)==dict(bytes=row["size"],sha256=row["sha256"]),
                                 "whole original selected member bytes")
                            selected[info.name]=raw
            while streamed.read(1<<20):
                pass
            need(streamed.size==manifest["archive"]["size"]
                 and streamed.digest.hexdigest()==TAR_SHA,"complete sequential original tar readback")
        need(seen==set(index),"all original manifested paths visited once")
        for name in wanted:
            if name in selected:
                continue
            chain,at=set(),name
            while at not in selected:
                need(at not in chain and at in index and "hardlink_to" in index[at],
                     "retained selected hardlink resolves only within original archive")
                chain.add(at);at=index[at]["hardlink_to"]
            selected[name]=selected[at]
            need(identity(selected[name])==dict(bytes=index[name]["size"],sha256=index[name]["sha256"]),
                 "complete selected hardlink payload readback")
        native_readback=zipped.read("native-member-readback.json")
    key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    need(key(before)==key(args.zip.stat()),"original downloaded ZIP unchanged")
    need(set(SELECTED)<=set(selected),"all fixed original diagnostic inputs read")
    source=selected[APPLICATION+"composed/aggregate.hepta"]
    need(source==selected[APPLICATION+"native/runtime.hepta"]
         and identity(source)["sha256"]==SOURCE_SHA,"entire actual compiled original source")
    matches=list(FUNCTION.finditer(source))
    functions={m[1].decode():m[0] for m in matches}
    need(len(matches)==len(functions)==2375 and HEADER+b"".join(functions.values())==source,
         "all2375 original complete function bodies and source bytes")
    build=json.loads(selected[APPLICATION+"native/build.json"])
    need(build["source_sha256"]==SOURCE_SHA and build["native_sha256"]==BINARY_SHA
         and build["functions"]==2375,"original successful cold build identity")
    native_members={}
    for name in (APPLICATION+"native/heptatorch",APPLICATION+"cold2/native/heptatorch"):
        raw=selected[name]
        need(raw.startswith(b"\x7fELF") and identity(raw)==dict(bytes=8978432,sha256=BINARY_SHA)
             and int(index[name]["mode"],8)&0o111,"entire archived native bytes and original executable mode")
        native_members[name]=dict(**identity(raw),mode=index[name]["mode"])
    need(selected[APPLICATION+"native/heptatorch"]==selected[APPLICATION+"cold2/native/heptatorch"],
         "both entire original cold images are identical")
    report=json.loads(selected[REFERENCE+"report.json"])
    process=json.loads(selected[REFERENCE+"process.json"])
    rows_raw=selected[REFERENCE+"observations.jsonl"]
    rows=[json.loads(line) for line in rows_raw.splitlines()]
    need(report["status"]=="PASS_RANKN_INT32_HUGE_EMPTY_ORIGINAL_TORCH_CAPTURE"
         and report["torch_version"]=="2.15.0+cpu"
         and report["torch_git"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and (report["cases"],report["calls"],report["successes"],report["operation_errors"],
              report["construction_errors"])==(6,15,12,3,1)
         and report["observations_sha256"]==identity(rows_raw)["sha256"],
         "all six original actual pinned Torch cases and complete observation stream")
    need(identity(selected["workspace/tests/rankn_int32_binary_v1/huge_empty_reference.py"])["sha256"]
         ==report["sources"]["huge_empty_reference.py"]
         and identity(selected["workspace/tests/rankn_int32_binary_v1/collect_huge_empty_reference.py"])["sha256"]
         ==process["collector_sha256"] and process["exit_code"]==0
         and process["stdout_bytes"]==len(selected[REFERENCE+"process.stdout"])
         and process["stderr_bytes"]==len(selected[REFERENCE+"process.stderr"])==0
         and json.loads(selected[REFERENCE+"process.stdout"])==report
         and process["command"][1:3]==["-I","-B"]
         and Path(process["command"][3]).name=="huge_empty_reference.py",
         "actual original producer/collector bytes and clean original process streams")
    need([row["id"] for row in rows]==[
        "A-byte-2pow62","B-byte-2pow63","C-byte-2pow64","D-zero-before-products",
        "E-leading-zero-reverse","F-trailing-zero-reverse"],"entire original case order")
    failure_raw=selected[GEOMETRY+"report.json"]
    failure=json.loads(failure_raw)
    need(identity(failure_raw)["sha256"]=="b5ff834b22ae3e2cc14b3492eaff9325cf77e23d4694ad5a8506a0d38c3f7b70"
         and failure["status"]=="FAIL" and failure["native_executed"]
         and LABEL in failure["error"]["message"] and "'strides'" in failure["error"]["message"],
         "unchanged original actual failing assertion")
    observed=json.loads(selected[NATIVE+"observations.json"])
    requests=frames(selected[NATIVE+"transport/requests.frames.bin"],b"HTOWNR01")
    responses=frames(selected[NATIVE+"transport/responses.frames.bin"],b"HTOWNS01")
    need(len(requests)==len(responses)==len(observed["frames"]),"entire retained failed geometry transport")
    for req,res,row in zip(requests,responses,observed["frames"]):
        need(identity(req)["sha256"]==row["request_sha256"]
             and identity(res)["sha256"]==row["response_sha256"],"every retained frame identity")
    query=next(row for row in observed["frames"] if row["label"]==LABEL+"-query")
    at=query["frame"]-1
    commands=request(requests[at])
    status,records_at=response(responses[at])
    need(len(commands)==len(records_at)==1 and commands[0][:3]==[147,1,2]
         and status==0 and records_at[0]["opcode"]==147,
         "the exact original failing tensor query is a successful original native147 transaction")
    handle=commands[0][3]
    owner_row=next(row for row in observed["owners"] if row["label"]==LABEL+"-physical")
    raw_owner=gzip.decompress(selected[NATIVE+owner_row["archive"]])
    need(identity(raw_owner)==dict(bytes=owner_row["bytes"],sha256=owner_row["sha256"]),
         "the complete original physical Owner bytes of the failing tensor")
    tensor=Owner(raw_owner).witness(handle)
    wire=words(bytes.fromhex(records_at[0]["payload_hex"]))
    snapshot=tensor["snapshot"]
    need(wire[1]==7 and wire[2]==5 and list(wire[14:19])==snapshot["shape"]
         and list(wire[19:24])==snapshot["strides"]
         and snapshot["shape"]==[0,262144,262144,65536,256]
         and snapshot["strides"]==[262144,1,262144,68719476736,4503599627370496],
         "the original metadata query and independent full Owner decode agree")
    args.output.mkdir(parents=True)
    for name,raw in selected.items():
        if name.endswith("/heptatorch") or name.endswith("/runtime.hepta") or name.endswith("/aggregate.hepta"):
            continue
        path=args.output/"selected"/safe(name)
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(raw)
        need(path.read_bytes()==raw,"complete diagnostic payload readback")
    helpers={}
    for name in HELPERS:
        need(name in functions,"whole original compiled helper present")
        raw=functions[name]
        (args.output/(name+".hepta")).write_bytes(raw)
        helpers[name]=dict(**identity(raw),direct_calls=sorted(set(re.findall(
            rb'"function"\s*:\s*"([A-Za-z_][A-Za-z0-9_]*)"',raw))))
        helpers[name]["direct_calls"]=[name.decode() for name in helpers[name]["direct_calls"]]
    dump(args.output/"archive-members.json",records)
    dump(args.output/"original-manifest.json",manifest)
    (args.output/"original-native-member-readback.json").write_bytes(native_readback)
    dump(args.output/"official-artifact.json",metadata)
    dump(args.output/"failure-owner-witness.json",tensor)
    result=dict(schema="heptatorch.binary2375.empty-stride.original-diagnostic.v1",
        status="PASS_READ_ONLY_ORIGINAL_BINARY2375_EMPTY_STRIDE_DIAGNOSTIC",
        original_failure_unchanged=True,original_runtime_qualified=False,
        retained_code_executed=False,native_executed_here=False,Torch_executed_here=False,
        original_artifact=ARTIFACT,original_source=identity(source),
        original_binary_members=native_members,original_archive_members=len(seen),
        original_tar=dict(bytes=manifest["archive"]["size"],sha256=TAR_SHA),
        original_manifest=identity(manifest_raw),complete_selected_inputs={
            name:identity(raw) for name,raw in sorted(selected.items())},
        complete_original_compiled_helpers=helpers,original_fresh_Torch_rows=rows,
        original_reference_report=report,original_reference_process=process,
        original_failure_report=identity(failure_raw),original_error=failure["error"],
        original_failing_request=commands,original_failing_response=records_at,
        original_failing_Owner=owner_row,decoded_actual_tensor=snapshot,
        complete_original_frames=len(requests),
        source_input=identity(Path(__file__).read_bytes()))
    dump(args.output/"report.json",result)
    print(json.dumps(result,sort_keys=True),flush=True)


if __name__=="__main__":
    main()

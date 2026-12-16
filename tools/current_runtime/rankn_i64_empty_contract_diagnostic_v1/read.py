#!/usr/bin/env python3
"""Read all exact original1396 archive bytes and independently decode I64 B/C evidence."""
import argparse
import gzip
import hashlib
import io
import itertools
import json
from pathlib import Path, PurePosixPath
import re
import struct
import tarfile

MANIFEST_SHA = "4c116b8a88752a813566b2e5ae9aaccdfc8541f1c6c2c06b7d388d2ae0a4ca12"
NATIVE_REPORT_SHA = "2e60d0d3e23ca09fce1f8f6ced92e1bc41a08604e8c1ed9c8b358a97a5cd1636"
REPLAY_REPORT_SHA = "d7fa65327bb9582fc6d4a39d2516453bf627712fc5a5bde981b8bdb145222149"
SOURCE_SHA = "ace80b9cf3a390d0486a6092cbb149a6e8c9b946cca00eb163e13e2ccc08ddf8"
BINARY_SHA = "480b1967b8710dbe2d17f1a7ffb2b597be4b4b909a6a0fe1db022320066dce0b"
REFERENCE_SHA = "e0c0dd3308384e244ba799e69bfe247ce59e767ea965ec45428d15e5482b395a"
BASE = 139264
TAG = 1 << 63
WIDTH = {0:4,1:1,2:8,4:8,5:2,6:2,7:4}
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
HELPERS = {
    "rankn_i64_default_permuted_strides": {"bytes":4524,"sha256":"608ee880fe20354f996d6880d1757eb81a98e7262bf30192c041cddcf1daa0bc"},
    "rankn_i64_empty_permuted_strides": {"bytes":3273,"sha256":"6e327aadad42d8f7cfbc00522bfd327694acdb11e60cb8032ff58be123720a6c"},
    "rankn_i64_empty_normalize_strides": {"bytes":2954,"sha256":"5fe947450a2815f6ef46c684018623f37ef6557cebc79377c7b89d0ab3d13b0c"},
}


def need(ok, reason):
    if not ok:
        raise AssertionError(reason)


def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def dump(path, value):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("x") as stream:
        stream.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")


def safe(name):
    path = PurePosixPath(name)
    need(name and not path.is_absolute() and str(path)==name
         and not any(p in (".","..") for p in path.parts) and "\0" not in name,
         "ordinary normalized archive member")
    return path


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
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    evidence = args.evidence.resolve(strict=True)
    need(not args.output.exists(),"fresh read-only diagnostic output")
    manifest_raw = (evidence/"archive-manifest.json").read_bytes()
    need(identity(manifest_raw)["sha256"]==MANIFEST_SHA,"whole independently pinned original archive manifest")
    manifest = json.loads(manifest_raw)
    need(manifest["schema"]=="heptatorch.rankn-i64-empty-layout.originals.v1"
         and manifest["archive_bytes"]==10870024
         and manifest["archive_sha256"]=="ac383843305d8d8f88ef0bda6c8c23e39978f9263a4c10a819599c395638858f"
         and manifest["files"]==16292 and manifest["original_bytes"]==166514686
         and manifest["members_sha256"]=="ded2c9741a3440b0978ed43ff02ce486aef6335498fa15f1437c89edf58b3e0b"
         and len(manifest["parts"])==4,"exact entire original1396 archive extent")
    parts = []
    for index,row in enumerate(manifest["parts"]):
        need(row["ordinal"]==index and row["path"]=="actual-records.tar.xz.part%02d"%index,
             "four original ordered archive parts")
        path = evidence/row["path"]
        need(not path.is_symlink(),"ordinary original archive part")
        raw = path.read_bytes()
        need(identity(raw)=={key:row[key] for key in ("bytes","sha256")},"whole original archive part")
        parts.append(raw)
    archive = b"".join(parts)
    need(identity(archive)==dict(bytes=manifest["archive_bytes"],sha256=manifest["archive_sha256"]),
         "complete original compressed archive")
    with gzip.GzipFile(fileobj=io.BytesIO((evidence/"archive-members.json.gz").read_bytes())) as stream:
        index_raw = stream.read((16<<20)+1)
        need(len(index_raw)<=16<<20 and not stream.read(1),"bounded whole original member index")
    need(identity(index_raw)["sha256"]==manifest["members_sha256"],"entire independently fixed archive index")
    rows = json.loads(index_raw)
    entries = {row["path"]:row for row in rows}
    need(len(rows)==len(entries)==16292 and sum(row["bytes"] for row in rows)==166514686,
         "complete unique original archive population")
    selected,seen,member_facts = {},set(),{}
    selected_bytes = 0
    with tarfile.open(fileobj=io.BytesIO(archive),mode="r|xz") as tar:
        for member in tar:
            path = safe(member.name)
            need(member.name in entries and member.name not in seen and member.isfile(),
                 "one exact ordinary original file without links or extraction")
            row = entries[member.name]
            need(member.size==row["bytes"] and member.mode==row["mode"]
                 and member.size<=manifest["original_bytes"],"exact complete payload size and original mode")
            stream = tar.extractfile(member)
            digest,size,payload = hashlib.sha256(),0,[]
            keep = bool(set(path.parts)&{"reference-huge","corrected-control-v1"})
            keep = keep or member.name.endswith(("native-v1/heptatorch","native-v1/runtime.hepta",
                "native-v1/build.json","composed-v1/aggregate.hepta"))
            while True:
                chunk = stream.read(1<<20)
                if not chunk:
                    break
                digest.update(chunk)
                size += len(chunk)
                if keep:
                    payload.append(chunk)
            need(size==row["bytes"] and digest.hexdigest()==row["sha256"],
                 "every whole archived file payload has its original hash")
            seen.add(member.name)
            member_facts[member.name] = dict(bytes=size,sha256=digest.hexdigest(),mode=member.mode)
            if keep:
                selected_bytes += size
                need(selected_bytes<=64<<20,"bounded selected original observations")
                selected[member.name] = b"".join(payload)
    need(seen==set(entries),"all16292 complete original files read once")
    targets={
        "reference":REFERENCE_SHA,
        "reference_report":"50fa9e5c52b108504d82ff5639a30dcf12b28b521398f4d48fc6cb0dc3f38064",
        "reference_process":"2aa066def006a26b19b0deb422664cbbfc8e1259b6d9f54442eb74e30126a51f",
        "native_report":NATIVE_REPORT_SHA,"native_elf":BINARY_SHA,"native_source":SOURCE_SHA,
    }
    located={key:[dict(path=name,**fact) for name,fact in member_facts.items()
                  if fact["sha256"]==pin] for key,pin in targets.items()}
    checkpoint=dict(status="PASS_ENTIRE_FIXED_ORIGINAL1396_ARCHIVE_BYTES_HASH_AND_MODES",
        manifest=identity(manifest_raw),archive=identity(archive),index=identity(index_raw),
        files=len(seen),original_bytes=sum(row["bytes"] for row in member_facts.values()),
        all_members=member_facts,independently_pinned_member_locations=located,
        reference_suffix_matches=[name for name in selected
            if name=="reference-huge/reference/observations.jsonl" or name.endswith("/reference-huge/reference/observations.jsonl")],
        selected_paths=sorted(selected),retained_native_or_reference_executed=False)
    dump(args.output/"archive-walk-checkpoint.json",checkpoint)
    print(json.dumps(dict(status=checkpoint["status"],files=len(seen),
        independently_pinned_member_locations=located,
        reference_suffix_matches=checkpoint["reference_suffix_matches"]),sort_keys=True),flush=True)
    def find(suffix):
        names = [name for name in selected if name==suffix or name.endswith("/"+suffix)]
        need(len(names)==1,"one complete original evidence member: "+suffix+"; matches="+json.dumps(names,sort_keys=True))
        return names[0],selected[names[0]]
    def read(suffix,expected=None):
        name,raw = find(suffix)
        if expected is not None:
            need(identity(raw)["sha256"]==expected,"independent whole selected input: "+suffix)
        return raw
    native_raw = read("corrected-control-v1/report.json",NATIVE_REPORT_SHA)
    native = json.loads(native_raw)
    need(native_raw==(evidence/"corrected-native.json").read_bytes()
         and native["status"]=="PASS_NATIVE_HUGE_EMPTY_CORRECTION"
         and native["native_executed"] and not native["parent_control"]
         and native["frames"]==111 and native["matching_operations"]==12
         and native["both_reject_operations"]==3 and native["narrower_domain_operations"]==0,
         "exact retained successful historical1396 program, with its original scope")
    replay_raw = (evidence/"corrected-replay.json").read_bytes()
    need(identity(replay_raw)["sha256"]==REPLAY_REPORT_SHA,"whole original independent replay receipt")
    replay = json.loads(replay_raw)
    need(replay["status"]=="PASS_COMPLETE_HUGE_EMPTY_NATIVE_REPLAY"
         and replay["native_report_sha256"]==NATIVE_REPORT_SHA
         and replay["reference_sha256"]==REFERENCE_SHA
         and replay["frames"]==111 and replay["owner_observations"]==183
         and replay["original_native_execution_verified"]
         and replay["all_frames_and_owners_replayed"] and not replay["runtime_executed_here"],
         "the full retained original replay is bound to exactly these files")
    ref_raw = read("reference-huge/reference/observations.jsonl",REFERENCE_SHA)
    reference_raw = read("reference-huge/reference/report.json",native["reference"]["report_sha256"])
    process_raw = read("reference-huge/reference/process.json",native["reference"]["process_sha256"])
    reference,process = json.loads(reference_raw),json.loads(process_raw)
    stdout,stderr = read("reference-huge/reference/process.stdout"),read("reference-huge/reference/process.stderr")
    need(reference["status"]=="PASS_RANKN_HUGE_EMPTY_ORIGINAL_TORCH_CAPTURE"
         and reference["observations_sha256"]==REFERENCE_SHA
         and reference["torch_version"]=="2.15.0+cpu"
         and reference["torch_git"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and not reference["layout_conversion_used"] and reference["cases"]==6,
         "all six actual original Torch cases without layout conversion")
    need(process["exit_code"]==0 and process["command"][1:3]==["-I","-B"]
         and process["stdout_bytes"]==len(stdout)
         and process["stderr_bytes"]==len(stderr)==0 and json.loads(stdout)==reference,
         "actual original reference process and complete captured streams")
    root = Path(__file__).resolve().parents[3]
    producer = root/"tests/rankn_i64_default_binary/huge_empty_reference.py"
    collector = producer.with_name("collect_huge_empty_reference.py")
    need(identity(producer.read_bytes())["sha256"]==reference["sources"]["huge_empty_reference.py"]==
         "cc7cfe69a68c34bae10bbe3caabee79112ccf0c87f88dec85d32ab950357dbc8"
         and identity(collector.read_bytes())["sha256"]==process["collector_sha256"],
         "whole current copies equal the exact actual original reference producer and collector")
    oracle = [json.loads(line) for line in ref_raw.splitlines()]
    need(len(oracle)==6 and all(row["input"]["dtype"]==2 for row in oracle),
         "only the actual original complete I64 six-row oracle")
    source = read("composed-v1/aggregate.hepta",SOURCE_SHA)
    executable_name,executable = find("native-v1/heptatorch")
    need(identity(executable)==dict(bytes=5931008,sha256=BINARY_SHA) and executable[:4]==b"\x7fELF",
         "all bytes and indexed original mode of the historical native ELF")
    build = json.loads(read("native-v1/build.json",native["build"]["report_sha256"]))
    need(build["functions"]==1396 and build["source_sha256"]==SOURCE_SHA
         and build["native_sha256"]==BINARY_SHA
         and replay["actual_native_sha256"]==BINARY_SHA and replay["actual_source_sha256"]==SOURCE_SHA,
         "one original1396 source, build, image and full replay")
    pattern = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n",re.M)
    functions = {m.group(1).decode():m.group(0) for m in pattern.finditer(source)}
    need(len(functions)==1396 and HEADER+b"".join(functions.values())==source,
         "entire original1396 native source with every function")
    for name,fact in HELPERS.items():
        need(identity(functions[name])==fact,"whole historical helper equals the compiled2375 helper: "+name)
    observations = json.loads(read("corrected-control-v1/native/observations.json"))
    request_raw = read("corrected-control-v1/native/transport/requests.frames.bin",replay["requests_sha256"])
    response_raw = read("corrected-control-v1/native/transport/responses.frames.bin",replay["responses_sha256"])
    transport = json.loads(read("corrected-control-v1/native/transport/transport.json"))
    requests,responses = frames(request_raw,b"HTOWNR01"),frames(response_raw,b"HTOWNS01")
    need(len(requests)==len(responses)==len(observations["frames"])==native["frames"]==transport["frames"]==111
         and transport["exit_code"]==0 and transport["responses_before_stdin_eof"]
         and transport["executable_sha256"]==BINARY_SHA and len(transport["rows"])==111,
         "all original native transport frames and actual image/process identity")
    owners = {}
    for row in observations["owners"]:
        need(row["archive"].startswith("owners/") and row["archive"].endswith(".bin.gz"),
             "an ordinary complete Owner archive")
        safe(row["archive"])
        packed = read("corrected-control-v1/native/"+row["archive"])
        raw = gzip.decompress(packed)
        need(identity(raw)=={key:row[key] for key in ("bytes","sha256")},
             "every original complete Owner decompressed and hashed")
        need(0<row["frame"]<=111,"each Owner belongs to a retained actual frame")
        need(owners.setdefault(row["sha256"],raw)==raw,"identical complete Owner content address")
    need(len(observations["owners"])==183,"all183 original whole Owner observations")
    for index,(req,res,row,live) in enumerate(zip(requests,responses,observations["frames"],transport["rows"]),1):
        commands = request(req)
        status,records = response(res)
        need(row["frame"]==live["frame"]==index and live["stdin_open"]
             and row["request_sha256"]==identity(req)["sha256"]
             and row["response_sha256"]==identity(res)["sha256"]
             and len(commands)==row["commands"]==1 and status==row["expected_status"],
             "every original request and response obeys its complete recorded transaction")
        need(status or len(records)==1 and records[0]["opcode"]==commands[0][0],
             "original successful response count and opcode match")
    def labeled(rows,label):
        matches = [row for row in rows if row["label"]==label]
        need(len(matches)==1,"one exact selected original boundary label: "+label)
        return matches[0]
    by_oracle = {row["id"]:row for row in oracle}
    by_case = {row["id"]:row for row in native["cases"]}
    decoded = {}
    for name,expected_first in (("B-byte-2pow63",262144),("C-byte-2pow64",0)):
        row = by_oracle[name]
        need(row["construction_status"]=="success" and row["input"]["dtype"]==2
             and row["input"]["strides"]==[5,1,2,3,4],"original I64 input geometry")
        decoded[name] = []
        for action in (1,2,3):
            expected = row["results"][action-1]
            need(expected["action"]==action and expected["status"]=="success"
                 and expected["original"]["width"]==8
                 and expected["original"]["strides"][0]==expected_first,
                 "actual original Torch success and exact signed-byte boundary layout")
            operation = labeled(observations["frames"],name+"-action-"+str(action))
            index = operation["frame"]-1
            command = request(requests[index])
            status,result = response(responses[index])
            need(command[0][:3]==[150,1,action] and status==0
                 and len(result)==1 and result[0]["opcode"]==150
                 and result[0]["payload_hex"]=="","the actual original arithmetic succeeded")
            handle = result[0]["value"]
            label = name+"-result-"+str(action)
            query = labeled(observations["frames"],label+"-query")
            qindex = query["frame"]-1
            qcommand = request(requests[qindex])
            qstatus,qresult = response(responses[qindex])
            need(qcommand[0][:4]==[147,1,2,handle] and qstatus==0
                 and len(qresult)==1 and qresult[0]["opcode"]==147,
                 "the same actual output is independently queried")
            owner = labeled(observations["owners"],label+"-physical")
            witness = Owner(owners[owner["sha256"]]).witness(handle)
            snapshot = witness["snapshot"]
            metadata = words(bytes.fromhex(qresult[0]["payload_hex"]))
            need(metadata[1]==2 and metadata[2]==5
                 and list(metadata[14:19])==snapshot["shape"]
                 and list(metadata[19:24])==snapshot["strides"],
                 "original wire metadata and complete physical Owner independently agree")
            for field in ("shape","strides","offset","numel","width","storage_bytes","version","requires_grad","is_view"):
                need(snapshot[field]==expected["original"][field],
                     "complete archived physical I64 result equals actual original Torch: "+field)
            need(snapshot["dtype"]==2 and snapshot["logical_hex"]==""
                 and witness["data_hex"]=="","exact empty eight-byte storage dtype")
            recorded = by_case[name]["actions"][action-1]
            need(recorded["native_status"]==0 and recorded["torch_status"]=="success"
                 and recorded["output"]["token"]==handle
                 and recorded["output"]["strides"]==snapshot["strides"],
                 "the original native report is bound to these independently decoded actual bytes")
            decoded[name].append(dict(action=action,operation_frame=operation["frame"],
                query_frame=query["frame"],Owner=owner,snapshot=snapshot,
                actual_Torch_snapshot=expected["original"],complete_Owner_witness=witness))
    args.output.mkdir(parents=True,exist_ok=True)
    for name,raw in selected.items():
        if name.endswith(("/heptatorch","/runtime.hepta","/aggregate.hepta")):
            continue
        path = args.output/"selected"/safe(name)
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(raw)
        need(path.read_bytes()==raw,"whole selected original payload readback")
    for name in HELPERS:
        (args.output/(name+".hepta")).write_bytes(functions[name])
    dump(args.output/"all-original-members.json",member_facts)
    dump(args.output/"decoded-original-I64-boundaries.json",decoded)
    (args.output/"original-manifest.json").write_bytes(manifest_raw)
    (args.output/"original-replay-receipt.json").write_bytes(replay_raw)
    report = dict(schema="heptatorch.original-I64-empty-layout.read-only-contract.v1",
        status="PASS_READ_ONLY_ORIGINAL_I64_EMPTY_LAYOUT_CONTRACT",
        original_archive=identity(archive),all_original_files=len(seen),
        all_original_file_bytes=sum(row["bytes"] for row in member_facts.values()),
        every_archive_payload_and_mode_verified=True,original_source=identity(source),
        original_native=dict(**identity(executable),mode=member_facts[executable_name]["mode"]),
        original_compiled_helpers=HELPERS,original_Torch_rows=oracle,
        original_Torch_process=process,original_Torch_report=reference,
        original_native_report=identity(native_raw),original_full_replay_receipt=identity(replay_raw),
        original_frames=111,original_complete_Owner_observations=183,
        independently_decoded_boundary_results=6,boundaries=decoded,
        complete_selected_inputs={name:identity(raw) for name,raw in selected.items()},
        original_contract="I64 B and C are successes after the1396 empty-layout extension;1394 parent-control refuses them",
        retained_code_executed=False,native_executed_here=False,Torch_executed_here=False,
        current2375_or2378_numerical_qualification_transferred=False,
        source_reader=identity(Path(__file__).read_bytes()))
    dump(args.output/"report.json",report)
    visible = {key:value for key,value in report.items() if key not in ("boundaries","complete_selected_inputs")}
    visible["boundary_summaries"] = {name:[{key:row[key] for key in
        ("action","operation_frame","query_frame","Owner","snapshot","actual_Torch_snapshot")} for row in rows]
        for name,rows in decoded.items()}
    print(json.dumps(visible,sort_keys=True),flush=True)


if __name__=="__main__":
    main()

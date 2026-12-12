#!/usr/bin/env python3
"""Independent complete readback for the frozen native broadcast-shape gate."""
from pathlib import Path
import argparse,base64,hashlib,json,stat,struct,sys,types,zlib
N=Path(__file__).resolve().parent
SOURCE_PINS={
  "harness.hepta": {
    "bytes": 11198,
    "sha256": "b2a6d17afd1027d518103693d26f5de5e1a2a1f882d20a8a4dc22372b6b7c183"
  },
  "build.py": {
    "bytes": 10034,
    "sha256": "186d7f6b36f7a2e9ef1894ef364abd42abebfb33dbc9e655a042d0124c330ee2"
  },
  "shape.hepta": {
    "bytes": 4535,
    "sha256": "dfee16b7a0338bf7b62e540832a3a64ab4b76d2e9530c11007b299edcdc89403"
  },
  "original/harness.hepta": {
    "bytes": 8993,
    "sha256": "aa32d7fac8f555d1521e217aa85d4550653f4a33866bb17b28d4b9e147bcc20b"
  },
  "original/build.py": {
    "bytes": 10080,
    "sha256": "58989c36de02268921d1a598ceaee1ca21854241ac3c9883e48ffcaa2ee6b399"
  },
  "derivation.json": {
    "bytes": 43393,
    "sha256": "cf4e26f1bab728bf1c3d6c47eaa75b9f9edb01fc383114d68f058a413c466c11"
  },
  "qualify.py": {
    "bytes": 15143,
    "sha256": "3a422ed07906aa7cf06d3b6ed9967cad0727bf05603f0b7721a54e19d8eeede7"
  },
  "original/qualify.py": {
    "bytes": 13221,
    "sha256": "14e1deb1e6d0af95fdf1c68f27cd8446aa631b926520b3425624ae049802aa76"
  },
  "protocol.py": {
    "bytes": 2074,
    "sha256": "50bfc55bb6cae30088aedcb8a5fc5bf3e0ae5a7843b49e130ecb06901d4fb3d5"
  },
  "original/protocol.py": {
    "bytes": 5567,
    "sha256": "77cefae20761df2375e4044799c77fb887dda4c84b675a992489dff8d3a473ea"
  },
  "model.py": {
    "bytes": 11288,
    "sha256": "1d7060e19e6a76e36866a0d8bb6fe0f15c50a85bcb77928b1e3fee50c2f18cd9"
  },
  "qualification-derivation.json": {
    "bytes": 38817,
    "sha256": "2169a3b6197669f0423a8e40c14e2e14fe0540638300cb6c4e858298e9ca1c3b"
  }
}
CASE_SHA="807122cb9dce75ee409b1b75e9d83c5178866f02461d0541b1348ae7a37e5af5"
REQUEST_SHA="97bf87d54efca61b110f4872840b90c30fd777fb57bb3f6a8c02cbb913950b3b"
RESPONSE_SHA="b54ffa927b0db21c7c8a7a876f8221e6b7f083c5be7980905a3953ffcfba2d4d"
CONTROLS_SHA="1aca642ba70603d1e32cf8820a0d089bc3038de3b942036bd5ca737153305cc8"
PREPARATION_SHA="de26d89141fd7eb62ecfee3462987423d70c08daa7d53ad19f62f6fdf463785f"
BUILD_SHA="4e291e90506d00c72d02fe88f46a84a78d4a67a29ebdb7e890ba802e9ed845e7"
MODULE_SHA="48e4308a70f15781c039d4bcd7388328d8ad40980562739039ffe4ea366f7fc8"
IMAGE_SHA="79417f26794c8fd90c2d902c7713ba4c58a669ccadf68919744cff6e12aadd7f"
ORIGINAL_JOB="1a268b0535e-10ced-c72d"
ORIGINAL_KEY="heptatorch-root-broadcast-shape-all119182-plus61-native-v1-3a422ed0"
WATCH={}
def need(value,message):
    if not value: raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def js(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def stamp(path):
    value=path.lstat()
    need(stat.S_ISREG(value.st_mode)and value.st_nlink==1,"regular single-link input")
    return value
def same(a,b):
    return all(getattr(a,k)==getattr(b,k)for k in
               ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns","st_nlink"))
def remember(path,before,digest,count):
    after=stamp(path)
    need(same(before,after)and count==before.st_size,"stable complete input")
    value=dict(bytes=count,sha256=digest,mode=stat.S_IMODE(before.st_mode));key=str(path)
    need(key not in WATCH or WATCH[key]==value,"unchanged complete input");WATCH[key]=value
def read(path,digest=None,size=None,maximum=None):
    path=Path(path);before=stamp(path)
    need(size is None or before.st_size==size,"exact input byte count")
    need(maximum is None or before.st_size<=maximum,"bounded complete input")
    raw=path.read_bytes();need(digest is None or sha(raw)==digest,"complete input digest")
    remember(path,before,sha(raw),len(raw));return raw
def recheck_inputs():
    for name,wanted in list(WATCH.items()):
        path=Path(name);before=stamp(path);digest=hashlib.sha256();count=0
        with path.open("rb")as stream:
            for raw in iter(lambda:stream.read(1048576),b""):count+=len(raw);digest.update(raw)
        remember(path,before,digest.hexdigest(),count)
        need(WATCH[name]==wanted,"all original bytes and modes unchanged")
def module(filename,name):
    raw=read(N/filename,SOURCE_PINS[filename]["sha256"],SOURCE_PINS[filename]["bytes"])
    value=types.ModuleType(name);value.__file__=str(N/filename);sys.modules[name]=value
    exec(compile(raw,value.__file__,"exec",dont_inherit=True,optimize=0),value.__dict__)
    return value
def independent_packet(row):
 left,right,arank,brank=row;capacity=min(max(arank,brank),64)
 body=bytearray(96)
 def word(value):body.extend(struct.pack("<Q",value))
 word(0xA011A011A011A011);left_at=len(body)
 for value in left:word(value)
 word(0xA022A022A022A022);word(0xB011B011B011B011);right_at=len(body)
 for value in right:word(value)
 word(0xB022B022B022B022);word(0xC011C011C011C011);output_at=len(body)
 for index in range(capacity):word(0xF00D000000000000+index)
 word(0xC022C022C022C022)
 struct.pack_into("<8s11Q",body,0,b"HNBRSHP1",1,1,arank,brank,capacity,0,left_at,right_at,output_at,len(body),0)
 return bytes(body)


def load_jobs(preparation):
    for name,pin in SOURCE_PINS.items():read(N/name,pin["sha256"],pin["bytes"])
    preparation=Path(preparation)
    proof=json.loads(read(preparation/"report.json",PREPARATION_SHA))
    need(proof["original_cases"]==119182 and proof["protocol_controls"]==61
         and proof["complete_frame_count"]==119243 and not proof["native_executed"],
         "complete frozen source-only case admission")
    model=module("model.py","strict_shape_original_cases")
    protocol=module("protocol.py","strict_shape_independent_protocol")
    cases=model.build_cases()
    need(len(cases)==119182 and sha(json.dumps(cases,sort_keys=True,separators=(",",":"),
         allow_nan=False).encode())==CASE_SHA,"exact original ordered cases")
    jobs=[];success=refused=0
    for index,row in enumerate(cases):
        body=independent_packet(row);status,shape,_=protocol.expected(body)
        need(status==0 and shape==model.reference(*row),"independent original shape semantics")
        jobs.append(("case-"+str(index),body,row))
        success+=shape is not None;refused+=shape is None
    need((success,refused)==(27757,91425),"all original successful and refused cases")
    controls=json.loads(read(preparation/"protocol-controls.json",CONTROLS_SHA))
    counts={};names=set()
    for row in controls:
        label=row["name"];need(label not in names,"unique control label");names.add(label)
        body=base64.b64decode(row["request_base64"],validate=True)
        response=base64.b64decode(row["response_base64"],validate=True)
        status,shape,_=protocol.expected(body)
        need(len(body)==row["request_bytes"]and sha(body)==row["request_sha256"]
             and len(response)==row["response_bytes"]and sha(response)==row["response_sha256"]
             and status==row["status"]and(None if shape is None else list(shape))==row["shape"]
             and protocol.response(body)==response,"every frozen manual control byte and response")
        counts[status]=counts.get(status,0)+1;jobs.append((label,body,None))
    need(len(controls)==61 and counts=={0:11,1:18,2:28,3:4},"exact61 control classes")
    requests=hashlib.sha256();responses=hashlib.sha256()
    for _,body,_ in jobs:
        response=protocol.response(body)
        requests.update(struct.pack("<Q",len(body))+body)
        responses.update(struct.pack("<Q",len(response))+response)
    need(requests.hexdigest()==REQUEST_SHA and responses.hexdigest()==RESPONSE_SHA,
         "entire independent ordered frame commitments")
    return jobs,protocol
def expected_record(job,protocol):
    name,body,original=job
    status,shape,_=protocol.expected(body);response=protocol.response(body)
    encoded=0 if shape is None else len(shape)+1
    row=dict(name=name,status=status,actual=encoded,expected=encoded,
             expected_shape=shape,actual_shape=shape,request_sha256=sha(body),
             response_sha256=sha(response),complete_memory_image_checked=(status==0),
             refusal_complete_image_unchanged=(status==0 and shape is None))
    if original is not None:
        left,right,left_rank,right_rank=original
        row.update(left_shape=left,right_shape=right,left_rank=left_rank,right_rank=right_rank)
    line=(json.dumps(row,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
    return response,line
def envelope(magic,body):return magic+struct.pack("<Q",len(body))+body
def take_frame(raw,at,magic,expected):
    need(at+16<=len(raw),"complete outer header")
    marker,count=struct.unpack_from("<8sQ",raw,at);at+=16
    need(marker==magic and count==len(expected),"exact outer magic and expected frame length")
    need(at+count<=len(raw)and raw[at:at+count]==expected,"every frozen frame byte in original order")
    return at+count
def audit_batch(request,response,lines,jobs,protocol):
    left=right=0;wanted=[]
    for job in jobs:
        frame,line=expected_record(job,protocol)
        left=take_frame(request,left,b"HTOWNR01",job[1])
        right=take_frame(response,right,b"HTOWNS01",frame);wanted.append(line)
    need(left==len(request)and right==len(response),"no omitted or additional frames")
    need(lines==b"".join(wanted),"all complete canonical result records independently reconstructed")
    return len(jobs)
def unpack_gzip(raw,expected_bytes):
    need(expected_bytes>=0,"bounded expected raw length")
    decoder=zlib.decompressobj(16+zlib.MAX_WBITS)
    body=decoder.decompress(raw,expected_bytes+1)
    need(len(body)==expected_bytes and decoder.eof and not decoder.unconsumed_tail
         and not decoder.unused_data,"one complete bounded gzip member without extra data")
    return body

def self_test(jobs,protocol):
    valid=next(job for job in jobs if protocol.expected(job[1])[1])
    refused=next(job for job in jobs if job[2]is not None and protocol.expected(job[1])[1]is None)
    malformed=next(job for job in jobs if protocol.expected(job[1])[0]!=0)
    chosen=[valid,refused,malformed]
    frames=[expected_record(job,protocol)[0]for job in chosen]
    rows=[expected_record(job,protocol)[1]for job in chosen]
    request=b"".join(envelope(b"HTOWNR01",job[1])for job in chosen)
    response=b"".join(envelope(b"HTOWNS01",frame)for frame in frames);lines=b"".join(rows)
    need(audit_batch(request,response,lines,chosen,protocol)==3,"positive complete observer fixture")
    def flip(raw,index):
        changed=bytearray(raw);changed[index]^=1;return bytes(changed)
    def wrong_record(key,value):
        row=json.loads(rows[0]);row[key]=value
        return(json.dumps(row,sort_keys=True,separators=(",",":"))+"\n").encode()+b"".join(rows[1:])
    tests=[
        ("request-outer-magic",flip(request,0),response,lines),
        ("request-outer-length",flip(request,8),response,lines),
        ("original-body-mutated",flip(request,16+104),response,lines),
        ("request-missing-last",request[:-1],response,lines),
        ("request-trailing-byte",request+b"x",response,lines),
        ("request-reordered",envelope(b"HTOWNR01",refused[1])+envelope(b"HTOWNR01",valid[1])+envelope(b"HTOWNR01",malformed[1]),response,lines),
        ("response-outer-magic",request,flip(response,0),lines),
        ("response-outer-length",request,flip(response,8),lines),
        ("response-inner-status",request,flip(response,16+8),lines),
        ("response-encoded-rank",request,flip(response,16+16),lines),
        ("response-inner-length",request,flip(response,16+24),lines),
        ("response-full-image-guard",request,flip(response,16+32+96),lines),
        ("response-missing-last",request,response[:-1],lines),
        ("response-trailing-byte",request,response+b"x",lines),
        ("result-digest",request,response,wrong_record("request_sha256","0"*64)),
        ("result-original-rank",request,response,wrong_record("left_rank",65)),
        ("result-memory-check-flag",request,response,wrong_record("complete_memory_image_checked",False)),
        ("result-missing-last",request,response,lines[:-1]),
        ("result-reordered",request,response,rows[1]+rows[0]+rows[2]),
        ("refusal-body-mutated",request,response[:16+len(frames[0])]+envelope(b"HTOWNS01",flip(frames[1],32+96))+envelope(b"HTOWNS01",frames[2]),lines),
        ("protocol-refusal-body-appended",request,envelope(b"HTOWNS01",frames[0])+envelope(b"HTOWNS01",frames[1])+envelope(b"HTOWNS01",frames[2]+b"x"),lines)]
    rejected=[]
    for label,a,b,c in tests:
        try:audit_batch(a,b,c,chosen,protocol)
        except ValueError:rejected.append(label)
        else:raise ValueError("observer accepted damaged complete fixture: "+label)
    compressor=zlib.compressobj(wbits=16+zlib.MAX_WBITS)
    packed=compressor.compress(request)+compressor.flush()
    need(unpack_gzip(packed,len(request))==request,"positive bounded gzip fixture")
    for label,body,count in[("gzip-truncated",packed[:-1],len(request)),
                            ("gzip-concatenated",packed+packed,len(request)),
                            ("gzip-trailing",packed+b"x",len(request)),
                            ("gzip-expansion-length",packed,len(request)-1)]:
        try:unpack_gzip(body,count)
        except(ValueError,zlib.error):rejected.append(label)
        else:raise ValueError("observer accepted damaged gzip: "+label)
    need(len(rejected)==25,"all25 fixed independent reader controls")
    return rejected
def unwrap(raw):
    if isinstance(raw,str):return json.loads(raw)
    need(isinstance(raw,dict)and not raw.get("isError",False),"actual receipt must not be an error")
    if "content"not in raw:return raw
    return raw.get("structuredContent")or json.loads(next(row["text"]for row in raw["content"]if row["type"]=="text"))
def actual_authority(raw,report,expected_job,expected_key):
    authority=json.loads(raw)
    need(authority["job_id"]==expected_job,"independently pinned actual native job")
    request=authority["launch_request"]
    need(request["idempotency_key"]==expected_key and request["host"]=="ai395"
         and len(request["args"])==8 and request["args"][:3]==["-I","-S","-B"]
         and request["args"][3]==str(N/"qualify.py")
         and request["cwd"]==str(N.parents[2])and request["env"]=={}
         and request["executable"]=="/home/qq/heptatorch-work/20261210-96be4b2d/native-activation-oracle-v1/python-base/bin/python3.12"
         and request["timeout_seconds"]==3600 and request["cpu_quota_percent"]==100
         and request["memory_max_bytes"]==2147483648,"exact actual native launch and resource budgets")
    terminal=unwrap(authority["status_raw"])
    need(terminal["job_id"]==expected_job and terminal["state"]=="succeeded"
         and terminal["exit_code"]==0 and terminal["output_complete"]and terminal["output_durable"]
         and not terminal["timed_out"]and not terminal["cancelled"],
         "real successful durable native terminal required")
    output=unwrap(authority["output_raw"]);need(output["job_id"]==expected_job,"actual output job identity")
    for name in("stdout","stderr"):
        stream=output[name];body=stream["text"].encode()
        need(stream["eof"]and stream["offset"]==0 and stream["size"]==len(body)
             and stream["next_offset"]==len(body)and stream["bytes_hex"]==body.hex()
             and terminal["log_bytes"][name]==dict(seen=len(body),stored=len(body))
             and terminal["log_synced"][name]and not terminal["log_truncated"][name]
             and terminal["log_errors"][name]is None,"complete durable native output")
    need(output["stderr"]["text"]=="","native stderr empty")
    lines=output["stdout"]["text"].splitlines()
    need(len(lines)==24,"all23 progress rows and one actual final summary")
    for index,line in enumerate(lines[:-1],1):
        need(json.loads(line)=={"native_cases_passed":index*5120},"complete actual native progress")
    wanted={key:report[key]for key in("status","cases_passed","controls_passed","successful_shapes",
                                      "shape_refusals","native_sha256","seconds")}
    need(json.loads(lines[-1])==wanted,"complete final actual native output bound to report")
    return authority

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in("input","build","preparation","authority","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    for name in("expected-self-sha256","expected-native-job","expected-native-key"):
        parser.add_argument("--"+name,required=True)
    args=parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize,"fixed isolated standard-library reader")
    read(Path(__file__),args.expected_self_sha256)
    source=args.input.resolve(strict=True);out=args.output.resolve()
    need(not out.exists()and source not in out.parents,"fresh output outside native source")
    jobs,protocol=load_jobs(args.preparation);rejected=self_test(jobs,protocol)
    build_raw=read(args.build/"build.json",BUILD_SHA);build=json.loads(build_raw)
    need(build["status"]=="PASS_NATIVE_BUILD_ONLY"and build["native_sha256"]==IMAGE_SHA
         and build["source_sha256"]==MODULE_SHA,"exact independently cold-built shape module")
    read(args.build/build["native_basename"],IMAGE_SHA,28672)
    module_raw=read(args.build/"module.hepta",MODULE_SHA,19919)
    need(read(source/"build.json")==build_raw and read(source/"module.hepta")==module_raw
         and read(source/"original-model.py")==read(N/"model.py"),"entire native source/build copies")
    report_raw=read(source/"report.json",maximum=1048576);report=json.loads(report_raw)
    need(report["status"]=="PASS_EXACT_HIA_RANKN_CHECKED_BROADCAST_SHAPE_NATIVE"
         and report["cases_passed"]==119182 and report["controls_passed"]==61
         and report["successful_shapes"]==27757 and report["shape_refusals"]==91425
         and report["native_sha256"]==IMAGE_SHA and report["source_sha256"]==MODULE_SHA
         and report["original_case_sequence_sha256"]==CASE_SHA
         and report["all_source_and_image_inputs_unchanged"]and report["original_cases_unchanged"]
         and report["native_executed"]and not report["Torch_executed"]
         and not report["Tensor_ABI_integrated"]and not report["full_pytorch_rewrite_complete"],
         "complete exact native gate required")
    authority=actual_authority(read(args.authority),report,args.expected_native_job,args.expected_native_key)
    need(authority["launch_request"]["args"][4:]==["--build",str(args.build.resolve()),"--output",str(source)],
         "actual native input and output directories")
    need(len(report["batches"])==233,"all233 original batches")
    expected_names={"report.json","build.json","module.hepta","original-model.py","results.jsonl"}
    for index in range(233):
        expected_names.update("batch-"+str(index).zfill(3)+suffix for suffix in
                              (".requests.bin.gz",".responses.bin.gz",".stderr"))
    if args.authority.resolve().parent==source:expected_names.add(args.authority.name)
    need({p.name for p in source.iterdir()}==expected_names,"complete exact native directory census")
    result_path=source/"results.jsonl";result_stat=stamp(result_path)
    result_hash=hashlib.sha256();result_bytes=0;raw_bytes=0;frames=0
    with result_path.open("rb")as result_stream:
        for index,start in enumerate(range(0,len(jobs),512)):
            selected=jobs[start:start+512];row=report["batches"][index]
            response_records=[expected_record(job,protocol)for job in selected]
            wanted_lines=b"".join(item[1]for item in response_records)
            request_bytes=sum(16+len(job[1])for job in selected)
            response_bytes=sum(16+len(item[0])for item in response_records)
            stem="batch-"+str(index).zfill(3)
            request=unpack_gzip(read(source/(stem+".requests.bin.gz"),maximum=request_bytes+65536),request_bytes)
            response=unpack_gzip(read(source/(stem+".responses.bin.gz"),maximum=response_bytes+65536),response_bytes)
            stderr=read(source/(stem+".stderr"),sha(b""),0)
            lines=result_stream.read(len(wanted_lines))
            need(row["id"]==index and row["cases"]==len(selected)and row["exit_code"]==0
                 and row["stdout_EOF"]and row["stderr_EOF"]
                 and row["request_bytes"]==len(request)and row["request_sha256"]==sha(request)
                 and row["response_bytes"]==len(response)and row["response_sha256"]==sha(response)
                 and row["stderr_bytes"]==0 and row["stderr_sha256"]==sha(stderr),
                 "every original complete batch report")
            frames+=audit_batch(request,response,lines,selected,protocol)
            result_hash.update(lines);result_bytes+=len(lines);raw_bytes+=len(request)+len(response)
        need(result_stream.read(1)==b"","no omitted or additional result rows")
    remember(result_path,result_stat,result_hash.hexdigest(),result_bytes)
    need(frames==119243 and result_bytes==report["results_bytes"]
         and result_hash.hexdigest()==report["results_sha256"],"entire actual result file and119243 frames")
    recheck_inputs()
    need({p.name for p in source.iterdir()}==expected_names,"unchanged native directory census")
    out.mkdir(parents=True)
    final=dict(status="PASS_ALL119182_FIXED_NATIVE_SHAPES_AND61_PROTOCOL_CONTROLS_STRICT_PURE",
               native_job_id=args.expected_native_job,original_cases=119182,protocol_controls=61,frames=frames,
               batches=233,successful_shapes=27757,shape_refusals=91425,raw_request_response_bytes=raw_bytes,
               results_bytes=result_bytes,results_sha256=result_hash.hexdigest(),
               whole_original_case_sequence_sha256=CASE_SHA,
               complete_request_sequence_sha256=REQUEST_SHA,complete_response_sequence_sha256=RESPONSE_SHA,
               damaged_reader_controls=rejected,complete_result_rows_independently_reconstructed=True,
               every_response_and_nonoutput_byte_verified=True,all_input_bytes_and_modes_unchanged=True,
               native_or_Torch_executed=False,Tensor_ABI_qualified=False,full_pytorch_rewrite_complete=False)
    with(out/"input-inventory.json").open("xb")as stream:stream.write(js(WATCH))
    with(out/"report.json").open("xb")as stream:stream.write(js(final))
    print(json.dumps(final,sort_keys=True),flush=True)
if __name__=="__main__":main()

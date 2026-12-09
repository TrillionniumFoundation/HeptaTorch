#!/usr/bin/env python3
"""Read frozen pooling source and physical frames; never execute native code or Torch."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import re
import stat
import struct

PARENT="54809adc2c64a2738d87da5aea8b1c25deceec8b8e5656641a28673a6c8e6b10"
CHILD="ab151c0b93e6a9ef5ecab15ee1426be2f684994a0a61eb6d65aa5890e0fb75a7"
OLD_REPORT="6f5d6db8b709aebaa66738479a31b5003ea7d4a95519ffcd70f06c87badac625"
NEW_REPORT="93e124f6174294763977342b6b0e686d0d30ee712dba8f5e9025aafb43657a1e"
READBACK="68f521759db3d374b2aa07518306f076830f767467ec7cdd92b233775eef7a49"
OLD_ROUTE=b'''  avg_mode:u64 = const() {"value":23}
  avg_only:bool = compare.eq(v634,avg_mode)
  avg_nograd:bool = bool.and(v758,avg_only)
  branch avg_nograd b45(v633,v646,v635,v634) b40(v633,v642,v646,v647,v656)
'''
NEW_ROUTE=b'''  branch v758 b45(v633,v646,v635,v634) b40(v633,v642,v646,v647,v656)
'''
def need(value,message):
    if not value:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def encoded(value):return (json.dumps(value,indent=2,sort_keys=True)+"\n").encode()
class Inputs:
    def __init__(self):self.files={}
    def read(self,path,expected=None):
        path=Path(path);a=path.lstat()
        need(stat.S_ISREG(a.st_mode) and not path.is_symlink(),"regular input "+str(path))
        raw=path.read_bytes();b=path.lstat()
        fields=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
        need(fields(a)==fields(b),"input changed while reading")
        row=dict(path=str(path.resolve()),bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(b.st_mode))
        need(expected is None or row["sha256"]==expected,"pinned input "+str(path))
        need(row["path"] not in self.files or self.files[row["path"]]==row,"input changed between reads")
        self.files[row["path"]]=row;return raw
    def finish(self):
        for path,row in list(self.files.items()):self.read(path,row["sha256"])
def functions(raw):
    matches=list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z_0-9]*)\(",raw,re.M));result={}
    need(matches and raw[:matches[0].start()]==b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n","aggregate envelope")
    for index,match in enumerate(matches):
        name=match.group(1).decode();stop=matches[index+1].start() if index+1<len(matches) else len(raw)
        need(name not in result,"unique function");result[name]=raw[match.start():stop]
        need(result[name].endswith(b"end\n"),"complete function")
    return result
def cfg(body):
    text=body.decode();matches=list(re.finditer(r"^block (b[0-9]+)\(([^)]*)\)\n",text,re.M));blocks={};definitions={}
    for i,m in enumerate(matches):
        end=matches[i+1].start() if i+1<len(matches) else text.rindex("end\n")
        code=text[m.end():end];params=[x.split(":")[0] for x in m.group(2).split(",") if x]
        last=code.strip().splitlines()[-1].strip()
        edges=[(n,args.split(",") if args else []) for n,args in re.findall(r"(b[0-9]+)\(([^)]*)\)",last)] if last.startswith(("branch ","jump ")) else []
        need((last.startswith("branch ") and len(edges)==2) or (last.startswith("jump ") and len(edges)==1) or (last.startswith("ret(") and not edges),"complete block terminator")
        blocks[m.group(1)]=dict(params=params,code=code,edges=edges)
        for name in re.findall(r"^  ([A-Za-z_][A-Za-z_0-9]*):[^ =]+ =",code,re.M):
            need(name not in definitions,"unique SSA definition");definitions[name]={"OTHER"}
    need("b0" in blocks and blocks["b0"]["params"][1]=="v1","original entry mode parameter")
    origins={name:set(value) for name,value in definitions.items()}
    for block in blocks.values():
        for name in block["params"]:origins[name]=set()
    for name in blocks["b0"]["params"]:origins[name]={"MODE" if name=="v1" else "OTHER"}
    incoming={name:[] for name in blocks}
    for name,block in blocks.items():
        for target,args in block["edges"]:
            need(target in blocks and len(args)==len(blocks[target]["params"]),"complete CFG target arity")
            incoming[target].append(name)
    changed=True
    while changed:
        changed=False
        for block in blocks.values():
            for target,args in block["edges"]:
                for param,arg in zip(blocks[target]["params"],args):
                    need(arg in origins,"defined SSA edge argument")
                    updated=origins[param]|origins[arg]
                    if updated!=origins[param]:origins[param]=updated;changed=True
    reachable=set();pending=["b0"]
    while pending:
        name=pending.pop()
        if name in reachable:continue
        reachable.add(name);pending.extend(n for n,_ in blocks[name]["edges"])
    dominators={name:({"b0"} if name=="b0" else set(reachable)) for name in reachable}
    changed=True
    while changed:
        changed=False
        for name in reachable-{"b0"}:
            preds=[x for x in incoming[name] if x in reachable];need(preds,"reachable predecessor")
            new={name}|set.intersection(*(dominators[p] for p in preds))
            if new!=dominators[name]:dominators[name]=new;changed=True
    need(origins["v20"]==origins["v634"]=={"MODE"},"mode SSA reaches b39 without substitution")
    need({"b2","b4"}<=dominators["b39"],"successful mode guard dominates b39")
    expected='''  v29:u64 = const() {"value":23}
  v30:bool = compare.ne(v20,v29)
  v31:u64 = const() {"value":24}
  v32:bool = compare.ne(v20,v31)
  v33:bool = bool.and(v30,v32)
  branch v33 b3(v19) b4(v19,v20,v21,v22,v23,v24,v25,v27)
'''
    need(blocks["b2"]["code"]==expected and not blocks["b3"]["edges"] and blocks["b3"]["code"].strip().endswith("ret(v53)"),"exact unsupported-mode rejection and accepted edge")
    return dict(block_count=len(blocks),route_block="b39",guard_block="b2",accepted_edge="b4",rejected_edge="b3",
                route_dominators=sorted(dominators["b39"],key=lambda s:int(s[1:])),
                original_mode_parameter="v1",guard_mode_value="v20",route_mode_value="v634",
                mode_origin_verified=True,allowed_modes_at_route=[23,24],
                unsupported_mode_returns_before_route=True,
                mode_edges=[dict(source=name,target=target,argument=arg,parameter=param)
                  for name,block in blocks.items() for target,args in block["edges"]
                  for param,arg in zip(blocks[target]["params"],args) if origins[param]=={"MODE"}])
def frames(raw,magic):
    result=[];at=0
    while at<len(raw):
        need(at+16<=len(raw),"complete frame envelope")
        observed,size=struct.unpack_from("<8sQ",raw,at)
        need(observed==magic and 32<=size<=1<<20 and at+16+size<=len(raw),"frame extent/magic")
        result.append(raw[at+16:at+16+size]);at+=16+size
    need(at==len(raw),"no trailing frame bytes");return result
def request(raw):
    need(len(raw)>=32,"request header");magic,count,size,reserved=struct.unpack_from("<8s3Q",raw)
    need(magic==b"HTORCH03" and size==len(raw) and reserved==0 and 32+64*count<=size,"complete request")
    return [list(struct.unpack_from("<8Q",raw,32+64*i)) for i in range(count)]
def response(raw):
    need(len(raw)>=32,"response header");magic,version,count,status=struct.unpack_from("<8s3Q",raw)
    need(magic==b"HTORSP03" and version==3,"response protocol")
    if status:
        need(count==0 and len(raw)==32,"complete failure response");return status,[]
    rows=[];at=32
    for _ in range(count):
        need(at+32<=len(raw),"response record header")
        opcode,error,value,size=struct.unpack_from("<4Q",raw,at);at+=32
        need(error==0 and at+size<=len(raw),"response record extent")
        rows.append(dict(opcode=opcode,value=value,payload=raw[at:at+size]));at+=size
    need(at==len(raw),"response no trailing data");return status,rows
def case_packets(directory,inputs):
    req=frames(inputs.read(directory/"raw/requests.frames.bin"),b"HTOWNR01")
    rsp=frames(inputs.read(directory/"raw/responses.frames.bin"),b"HTOWNS01")
    need(len(req)==len(rsp),"paired request/response census")
    matches=[]
    for index,(a,b) in enumerate(zip(req,rsp)):
        cmds=request(a);status,rows=response(b)
        for command in cmds:
            if command[:2]==[23,24]:matches.append((index,command,status,rows))
    need(len(matches)==1,"one public no-grad MaxPool command");return req,rsp,matches[0]
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--workspace-root",type=Path,required=True);p.add_argument("--output",type=Path,required=True);args=p.parse_args()
    need(not __import__("sys").flags.optimize,"all predicates enabled")
    B=args.workspace_root.resolve();Q=B/"spatial-nograd-maxpool-v3";A=B/"spatial-nograd-maxpool-v1";inputs=Inputs()
    inputs.read(Path(__file__).resolve())
    parent=inputs.read(B/"native933-full32-preflight-v1/candidate/native/runtime.hepta",PARENT)
    child=inputs.read(A/"native/runtime.hepta",CHILD);oldfn,newfn=functions(parent),functions(child)
    need(len(oldfn)==len(newfn)==933 and oldfn.keys()==newfn.keys(),"same933 complete function census")
    need([name for name in oldfn if oldfn[name]!=newfn[name]]==["pool2d"],"one changed function")
    before,after=oldfn["pool2d"],newfn["pool2d"]
    need(sha(before)=="b9f1a485edf24dbd42e70d02340d8fc06d662e99241425396ae86386a11fed05"
         and sha(after)=="e2c19eeb42c390a7998ffecf2a394f4fc1b79aa86b3ce9806240a9b30de50e5f","complete pooling bodies")
    need(before.count(OLD_ROUTE)==after.count(NEW_ROUTE)==1 and before.replace(OLD_ROUTE,NEW_ROUTE,1)==after
         and child.replace(after,before,1)==parent,"complete body and aggregate inverse")
    modes=cfg(before);need(modes==cfg(after),"same CFG domain and SSA mode before/after")
    comparison=inputs.read(B/"empty-saved-view-lifetime-source-v1/aggregate.hepta","3508db8b269ea0dd57d2d8a8cbe7d638ecbeff4278e0e96fff1a487ebe0aeaa9")
    compared=functions(comparison)
    need(len(compared)==938 and compared["pool2d"]==before,"empty-saved938 exact parent body")
    mode_report=dict(status="PASS_STATIC_MODE_DOMAIN_AND_WHOLE_SOURCE_INVERSE",parent_sha256=sha(parent),child_sha256=sha(child),
        original_pool2d_sha256=sha(before),successor_pool2d_sha256=sha(after),functions=933,other_bodies_unchanged=932,
        complete_source_inverse=True,cfg_and_mode_dataflow=modes,comparison938_pool2d_byte_identical=True,
        accepted_include_guard_unchanged=True,all_other_input_geometry_allocation_record_and_grad_blocks_unchanged=True,
        explicit_forward_helpers_unchanged=all(oldfn[n]==newfn[n] for n in ["pool_point_forward","pool_no_grad_forward"]),
        native_execution_performed=False,Torch_execution_performed=False)
    oldroot=B/"canonical933-original35-numeric-v4/spatial_forward";newroot=Q/"numeric"
    oldreport=json.loads(inputs.read(oldroot/"report.json",OLD_REPORT));newreport=json.loads(inputs.read(newroot/"report.json",NEW_REPORT))
    proof=json.loads(inputs.read(Q/"independent-readback.json",READBACK));indices=[48,50,52,66,68,70]
    need(set(oldreport["failures"])=={"case-%04d"%i for i in indices} and newreport["failures"]==[]
         and newreport["status"]=="PASS" and proof["status"]=="PASS_ORIGINAL_SPATIAL_PHYSICAL_READBACK"
         and proof["original_report_sha256"]==NEW_REPORT and proof["cases"]==344 and proof["native_sessions"]==347,"actual complete old/new numeric identities")
    results=[]
    for index in indices:
        name="case-%04d"%index
        a=inputs.read(oldroot/"reference"/(name+".json"));b=inputs.read(newroot/"reference"/(name+".json"))
        need(a==b,"fresh actual reference case byte-identical")
        reference=json.loads(b);need(reference["accepted"] and reference["spec"]["operation"]=="pool2d" and not reference["spec"]["inputs"][0]["requires_grad"],"accepted no-grad original input")
        oldobs=json.loads(inputs.read(oldroot/name/"observation.json"));newobs=json.loads(inputs.read(newroot/name/"observation.json"))
        need(oldobs["status"]=="FAIL" and newobs["status"]=="PASS" and newobs["result"]["status"]==0,"actual failure to pass transition")
        oldreq,oldrsp,oldhit=case_packets(oldroot/name,inputs);newreq,newrsp,newhit=case_packets(newroot/name,inputs)
        oi,oc,os,orr=oldhit;ni,nc,ns,nrr=newhit
        need(oi==ni and oc==nc and os==1 and ns==0 and len(nrr)==1 and nrr[0]["opcode"]==23
             and oldreq[:oi+1]==newreq[:ni+1],"identical complete physical request prefix through corrected operation")
        logical=reference["result"]["logical"];expected=inputs.read(newroot/"reference"/logical["path"],logical["sha256"])
        need(len(expected)==logical["bytes"] and inputs.read(oldroot/"reference"/logical["path"],logical["sha256"])==expected,"unchanged complete actual Torch output bytes")
        reads=[]
        for ordinal,(req,rsp) in enumerate(zip(newreq,newrsp)):
            commands=request(req);status,records=response(rsp)
            for pos,command in enumerate(commands):
                if command[0]==98 and command[1]==nrr[0]["value"]:
                    need(status==0 and len(records)==len(commands) and records[pos]["opcode"]==98
                         and records[pos]["payload"]==expected,"complete native MaxPool output bitwise equals actual Torch")
                    reads.append(dict(frame=ordinal+1,bytes=len(expected),sha256=sha(records[pos]["payload"])))
        need(reads,"actual public output read exists")
        results.append(dict(index=index,name=name,spec=reference["spec"],actual_Torch_shape=reference["result"]["shape"],
            original_reference_case_sha256=sha(a),new_reference_case_sha256=sha(b),fresh_reference_case_exactly_equal=True,
            original_observation=oldobs,new_observation=newobs,request_frame=oi+1,command=oc,
            complete_request_prefix_through_pool_byte_identical=True,original_status=os,new_status=ns,
            complete_pool_request_base64=base64.b64encode(oldreq[oi]).decode(),
            complete_original_response_base64=base64.b64encode(oldrsp[oi]).decode(),
            complete_successor_response_base64=base64.b64encode(newrsp[ni]).decode(),
            pool_request_sha256=sha(oldreq[oi]),original_response_sha256=sha(oldrsp[oi]),successor_response_sha256=sha(newrsp[ni]),
            actual_public_native_output_reads=reads,all_actual_output_bytes_exactly_equal_fresh_Torch=True))
    six=dict(status="PASS_SIX_ORIGINAL_PHYSICAL_REQUEST_TRANSITIONS",old_report_sha256=OLD_REPORT,new_report_sha256=NEW_REPORT,
        independent_full_readback_sha256=READBACK,cases=results,complete_original344_and347_native_sessions_preserved=True,
        native_execution_performed=False,Torch_execution_performed=False,scope="Pure physical comparison; the separately pinned original qualifier supplies full numerical/ownership/control replay.")
    inputs.finish();out=args.output.resolve();out.mkdir(parents=True,exist_ok=False);artifacts=[]
    for name,value in [("mode-domain.json",mode_report),("six-case-before-after.json",six)]:
        raw=encoded(value);path=out/name;path.write_bytes(raw);path.chmod(0o444);artifacts.append(dict(path=str(path),bytes=len(raw),sha256=sha(raw)))
    report=dict(schema="heptatorch.pool2d-no-grad-route.physical-comparison.v1",status="PASS",artifacts=artifacts,inputs=inputs.files,
                reader_sha256=sha(Path(__file__).read_bytes()),native_execution_performed=False,Torch_execution_performed=False,compiler_execution_performed=False)
    raw=encoded(report);path=out/"report.json";path.write_bytes(raw);path.chmod(0o444)
    print(json.dumps(dict(status="PASS",cases=len(results),artifacts=artifacts,report_path=str(path),report_bytes=len(raw),report_sha256=sha(raw),reader_sha256=report["reader_sha256"]),sort_keys=True))
if __name__=="__main__":main()

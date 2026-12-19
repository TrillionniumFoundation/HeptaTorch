#!/usr/bin/env python3
"""Full private-body inverses and pure header/dispatch checks, without native execution."""
import argparse,importlib.util,json,re,struct
from pathlib import Path
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("public_inspection_graft",HERE/"graft.py")
G=importlib.util.module_from_spec(spec);spec.loader.exec_module(G)
MASK=(1<<64)-1
def interpret(name,args,bodies,trace=None,depth=0):
    G.need(depth<16,"bounded pure source call depth")
    body=bodies[name].decode()
    head=body.splitlines()[0]
    entry=re.search(r" entry\((\w+)\)",head).group(1)
    matches=list(re.finditer(r"^block (\w+)\(([^)]*)\)\n",body,re.M))
    blocks={}
    for i,m in enumerate(matches):
        end=matches[i+1].start() if i+1<len(matches) else body.rfind("end\n")
        blocks[m[1]]=([x.split(":")[0] for x in m[2].split(",") if x],
                      [x.strip() for x in body[m.end():end].splitlines() if x.strip()])
    block=entry;arguments=args
    for step in range(512):
        parameters,lines=blocks[block];G.need(len(parameters)==len(arguments),"complete block arguments")
        env=dict(zip(parameters,arguments))
        def av(raw):
            return tuple(env[v.strip()] for v in raw.split(",") if v.strip())
        for line in lines:
            if line.startswith("ret("):return av(line[4:-1])[0]
            m=re.fullmatch(r"jump (\w+)\(([^)]*)\)",line)
            if m:block=m[1];arguments=av(m[2]);break
            m=re.fullmatch(r"branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)",line)
            if m:
                block=m[2] if env[m[1]] else m[4];arguments=av(m[3] if env[m[1]] else m[5]);break
            m=re.fullmatch(r"(\w+):\w+ = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?",line)
            G.need(m is not None,"complete supported pure instruction: "+line)
            target,op=m[1],m[2];values=av(m[3]);attrs=json.loads(m[4]) if m[4] else {}
            if op=="const":result=attrs["value"]
            elif op=="buffer.len":result=len(values[0])
            elif op=="int.cast":result=values[0]
            elif op.startswith("compare."):
                a,b=values;kind=op[8:]
                result={"eq":a==b,"ne":a!=b,"lt":a<b,"le":a<=b,"gt":a>b,"ge":a>=b}[kind]
            elif op=="bool.and":result=values[0] and values[1]
            elif op=="bool.or":result=values[0] or values[1]
            elif op=="int.sub.wrap":result=(values[0]-values[1])&MASK
            elif op=="int.add.wrap":result=(values[0]+values[1])&MASK
            elif op=="int.mul.wrap":result=(values[0]*values[1])&MASK
            elif op=="int.div.checked":
                G.need(values[1]!=0,"nonzero divisor");result=values[0]//values[1]
            elif op=="select":result=values[1] if values[0] else values[2]
            elif op=="call":
                called=attrs["function"]
                if called=="getr":
                    G.need(type(values[0]) is bytes and 0<=values[1]<=len(values[0])-8,"bounded pure packet read")
                    result=struct.unpack_from("<Q",values[0],values[1])[0]
                elif trace is not None and called in ("publicinspect_entry_v1","publicinspect_legacy_entry"):
                    trace.append((called,values));result=173
                else:
                    G.need(called in bodies,"pure checked callee "+called)
                    result=interpret(called,values,bodies,trace,depth+1)
            else:raise ValueError("unsupported pure operation "+op)
            env[target]=result
        else:raise ValueError("no complete block terminator")
    raise ValueError("pure instruction bound")
def frame(magic=b"HTORCH03",version=0,code=96,query=0,handle=1,count=1,total=96,reserved=0):
    return magic+struct.pack("<3Q",count,total,version)+struct.pack("<8Q",code,handle,query,reserved,0,0,0,0)
def check():
    inputs=G.package(HERE);original,changed,added,contract,inverses=G.targets(inputs)
    bodies={**original,**changed,**added};rows=[]
    old_packets=[frame(code=code,query=query,version=version) for code in (0,1,53,96,147,60121,60224,MASK)
                 for query in (0,1,2,3,MASK) for version in (0,1)]
    old_packets += [b"HTORCH03"[:n] for n in range(8)]
    old_packets += [frame(count=n,total=t) for n in (0,2,MASK) for t in (0,32,95,96,97,MASK)]
    old_packets += [b"NOTKNOWN"+bytes(88),frame()[:-1]]
    # The entire original frame_valid body is executed on each complete packet;
    # this is header admission, not a claim that the command itself succeeds.
    for i,packet in enumerate(old_packets):
        actual=interpret("frame_valid",(packet,),bodies)
        expected=interpret("publicinspect_legacy_frame_valid",(packet,),bodies)
        G.need(actual==expected,"old full header behavior "+str(i))
        opaque=(object(),object(),object());trace=[]
        result=interpret("entry",(packet,*opaque),bodies,trace)
        G.need(result==173 and len(trace)==1 and trace[0][0]=="publicinspect_legacy_entry" and
               all(a is b for a,b in zip(trace[0][1],(packet,*opaque))),"exact old entry delegation and arguments")
        rows.append({"name":"legacy_packet_"+str(i),"header_result":actual,"entire_legacy_entry_delegated":True})
    new=[("valid",frame(G.MAGIC,1,96,2),0)]
    for mode in (0,1,3,MASK):new.append(("unsupported_query_"+str(mode),frame(G.MAGIC,1,96,mode),7))
    for code in (0,1,100,147,60121,60224,MASK):new.append(("unsupported_opcode_"+str(code),frame(G.MAGIC,1,code,2),7))
    for version in (0,2,MASK):new.append(("wrong_version_"+str(version),frame(G.MAGIC,version,96,2),100))
    for count in (0,2,MASK):new.append(("not_single_command_"+str(count),frame(G.MAGIC,1,96,2,count=count),100))
    new.extend([("short",frame(G.MAGIC,1,96,2)[:-1],100),
                ("trailing_data",frame(G.MAGIC,1,96,2,total=97)+b"x",100)])
    for name,packet,expected in new:
        actual=interpret("frame_valid",(packet,),bodies)
        G.need(actual==expected,"complete versioned frame predicate "+name)
        rows.append({"name":name,"header_result":actual,"expected":expected})
    packet=frame(G.MAGIC,1,96,2);opaque=(object(),object(),object());trace=[]
    interpret("entry",(packet,*opaque),bodies,trace)
    G.need(len(trace)==1 and trace[0][0]=="publicinspect_entry_v1" and
           all(a is b for a,b in zip(trace[0][1],(packet,*opaque))),"explicit new entry delegation")
    G.need(added["publicinspect_legacy_entry"].replace(b"fn publicinspect_legacy_entry(",b"fn entry(",1)==original["entry"] and
           added["publicinspect_legacy_frame_valid"].replace(b"fn publicinspect_legacy_frame_valid(",b"fn frame_valid(",1)==original["frame_valid"],
           "all old entry/frame statements preserved")
    controls=[]
    for name in ("publicinspect_frame_v1","publicinspect_typed_body_v1","publicinspect_lookup_v1","publicinspect_view_v1"):
        bad=dict(inputs);x=json.loads(bad["added-functions.json"]);x[name]=x[name].replace("end\n","end\n\n",1)
        bad["added-functions.json"]=G.encode(x)
        try:G.targets(bad)
        except ValueError:controls.append({"name":"changed_entire_"+name,"status":"REJECTED"})
        else:raise ValueError("changed private definition admitted")
    return {"schema":"heptatorch.public-tensor-inspection.focused-source.v1","status":"PASS_SOURCE_ONLY",
            "source_inputs":{n:G.pin(b) for n,b in inputs.items()},"complete_private_body_inverses":inverses,
            "legacy_packets_checked":len(old_packets),"new_header_cases_checked":len(new),
            "rows":rows,"negative_controls":controls,"pure_packet_byte_interpretation_only":True,
            "native_executed":False,"Torch_executed":False,"Owner_capture_executed":False,
            "old_query2_runtime_refusal_not_replayed":True,"numerical_qualification":False}
def main():
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    report=check();a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open("xb") as f:f.write(G.encode(report))
    print(json.dumps({"status":report["status"],"legacy":report["legacy_packets_checked"],
                     "versioned":report["new_header_cases_checked"],"full_inverses":len(report["complete_private_body_inverses"]),
                     "controls":len(report["negative_controls"]),"report":G.pin(G.read(a.output))},sort_keys=True))
if __name__=="__main__":main()

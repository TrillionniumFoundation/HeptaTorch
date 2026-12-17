#!/usr/bin/env python3
"""Finite fresh-Torch and native observations for scalar and inline direct views.

This is a new diagnostic population. It does not replace the complete original
direct-view96 gate or assert full fixed-environment or PyTorch qualification.
"""
import argparse
import gzip
import gc
import hashlib
import importlib.util
import itertools
import json
import math
import os
from pathlib import Path
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
def need(value, message):
    if not value:
        raise AssertionError(message)
def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(path,value):
    path.write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def load(path,name):
    before=path.read_bytes()
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    need(path.read_bytes()==before,"whole imported source unchanged")
    return module
def cases():
    pairs=[(33,1),(65,1),(257,1),(65,3),(65,4),(257,31),(257,32),(257,33)]
    pairs += [(extent,tail) for extent in (1025,4097) for tail in (1,3,4,31,32,33)]
    rows=[]
    for dtype in (5,6):
        for extent,tail in pairs:
            rows.append(dict(id=f"d{dtype}-e{extent}-tail{tail}-cascade-boundary",
                dtype=dtype,rank=3,shape=[1,1,tail+1],
                base_strides=[tail+1,tail+1,1],view_shape=[1,extent,tail],
                view_strides=[tail,0,1],offset=1,depth=1,hidden=False,clear=True,
                geometry="contiguous-single-zero-axis-boundary",
                axis=1,extent=extent,tail=tail,suite="finite-route-boundary"))
    need(len(rows)==40 and len({r["id"] for r in rows})==40,
         "complete predeclared bounded40 route population")
    need(all(math.prod(r["view_shape"])<=262144 for r in rows),
         "all reference inputs remain inside the production count bound")
    return rows

def seed_words(case,step):
    dtype,extent,tail=case["dtype"],case["extent"],case["tail"]
    large=0x7bff if dtype==5 else 0x4b80
    sequences=[]
    for group in range(3):
        small=(0x0400 if dtype==5 else 0x3f80)+group
        if step==0:
            words=[large,small,large|0x8000]+[small]*(extent-3)
        elif step==1:
            words=[small]*extent
            words[max(0,extent//2-1)]=large
            words[min(extent-1,extent//2+1)]=large|0x8000
        else:
            words=[small if i%2==0 else small|0x8000 for i in range(extent)]
            words[0]=large
            words[min(15,extent-2)]=large|0x8000
            words[-1]=small
        sequences.append(words)
    result=[sequences[column%3][index] for index in range(extent) for column in range(tail)]
    need(len(result)==math.prod(case["view_shape"]),"all exact original route seed words")
    return result

def raw_geometry(dtype,shape,strides,offset,storage):
    words=[dtype,len(shape),offset,storage,*shape,*strides]
    return struct.pack("<"+"Q"*len(words),*words)

def reference(output,case_index=None):
    selected_cases=cases() if case_index is None else [cases()[case_index]]
    import torch
    torch.set_num_threads(1);torch.set_num_interop_threads(1)
    fixed=load(HERE/"source/reference_identity.py","inline_view_frozen_three_loaded_members")
    wheel=dict(members={name:dict(bytes=size,sha256=sha) for name,(size,sha) in fixed.MEMBERS.items()})
    before=fixed.loaded_members(torch,wheel)
    def raw(tensor):
        return bytes(tensor.detach().contiguous().reshape(-1).view(torch.uint8).tolist()).hex()
    def value(tensor):
        return None if tensor is None else dict(hex=raw(tensor),version=int(tensor._version))
    rows_path=output/"complete-reference-rows.jsonl.gz"
    rows_stream=gzip.open(rows_path,"xb",compresslevel=1)
    rows_hasher=hashlib.sha256()
    rows_bytes=case_count=0
    for case in selected_cases:
        dtype={5:torch.float16,6:torch.bfloat16}[case["dtype"]]
        count=math.prod(case["shape"])
        leaf=torch.tensor([[1,-2,3.5,0.25][i%4] for i in range(count)],dtype=dtype).reshape(case["shape"]).clone().requires_grad_()
        view=torch.as_strided(leaf,case["view_shape"],case["view_strides"],case["offset"])
        clones=[];current=view
        for unused in range(case["depth"]):
            current=current.clone(memory_format=torch.preserve_format)
            current.retain_grad();clones.append(current)
        n=math.prod(case["view_shape"])
        seeds=[torch.tensor(seed_words(case,step),dtype=torch.uint16).view(dtype).reshape(case["view_shape"])
               for step in range(3)]
        row=dict(case=case,leaf=raw(leaf),seeds=[raw(x) for x in seeds],
                 view=raw(view),clones=[raw(x) for x in clones],steps=[])
        if case["hidden"]:view=None
        held=[]
        for index,seed in enumerate(seeds):
            current.backward(seed,retain_graph=True)
            held.extend([leaf.grad]+[x.grad for x in clones])
            step=dict(index=index,leaf=value(leaf.grad),clones=[value(x.grad) for x in clones],
                      held=[value(x) for x in held])
            if case["clear"] and index==1:
                leaf.grad=None
                for x in clones:x.grad=None
                step["cleared"]=True
            row["steps"].append(step)
        row["held_final"]=[value(x) for x in held]
        encoded_row=(json.dumps(row,sort_keys=True,allow_nan=False)+"\n").encode()
        rows_stream.write(encoded_row)
        rows_stream.flush()
        rows_hasher.update(encoded_row)
        rows_bytes+=len(encoded_row)
        case_count+=1
        save(output/"reference-progress.json",dict(completed_cases=case_count,planned_cases=len(selected_cases),reference_case_index=case_index))
        del encoded_row,row,held,clones,current,seeds,view,leaf,step,seed
        gc.collect()
    rows_stream.close()
    need(case_count==len(selected_cases),"every selected original boundary case was fully captured")
    after=fixed.loaded_members(torch,wheel)
    need(before==after,"all three complete pinned loaded files unchanged")
    result=dict(status="PASS_FRESH_PINNED_LOADED_TORCH_ZERO_AXIS40_REFERENCE_SHARD" if case_index is not None else "PASS_FRESH_PINNED_LOADED_TORCH_ZERO_AXIS40_REFERENCE",
        source=pin(Path(__file__).read_bytes()),cases=len(selected_cases),backward_calls=3*len(selected_cases),
        reference_selection=dict(case_index=case_index,planned_population=40),
        torch_version=str(torch.__version__),torch_git=torch.version.git_version,
        cpu_capability=torch.backends.cpu.get_cpu_capability(),
        threads=torch.get_num_threads(),interop_threads=torch.get_num_interop_threads(),
        loaded_members_before=before,loaded_members_after=after,
        actual_Torch_executed=True,native_executed=False,
        complete_fixed_private_environment_verified=False,full_pytorch_rewrite_complete=False)
    result["complete_streamed_rows"]=dict(cases=case_count,bytes=rows_bytes,
        sha256=rows_hasher.hexdigest(),all_original_case_fields_retained=True)
    read_hasher=hashlib.sha256()
    read_rows=read_bytes=0
    header=json.dumps(result,sort_keys=True,allow_nan=False).encode()
    with (output/"report.json").open("xb") as report_stream:
        report_stream.write(header[:-1]+b', "rows": [')
        with gzip.open(rows_path,"rb") as row_reader:
            for raw_row in row_reader:
                need(raw_row.endswith(b"\n"),"one complete original serialized reference case")
                read_hasher.update(raw_row)
                read_bytes+=len(raw_row)
                if read_rows:
                    report_stream.write(b",")
                report_stream.write(raw_row)
                read_rows+=1
        report_stream.write(b"]}\n")
    need(read_rows==case_count and read_bytes==rows_bytes
         and read_hasher.hexdigest()==rows_hasher.hexdigest(),
         "every full reference case read unchanged through gzip CRC and EOF")
    print(json.dumps({k:result[k] for k in ("status","cases","backward_calls","torch_version")}),flush=True)

def native(binary,reference_path,output):
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "native observer runs under -I -S -B")
    wire=load(HERE/"source/protocol.py","inline_view_original_wire")
    decoder=load(HERE/"source/owner_memory.py","inline_view_original_owner_geometry")
    original_reference=reference_path.read_bytes();reference_data=json.loads(original_reference)
    need(reference_data["status"]=="PASS_FRESH_PINNED_LOADED_TORCH_ZERO_AXIS40_REFERENCE"
         and [x["case"] for x in reference_data["rows"]]==cases()
         and reference_data["source"]==pin(Path(__file__).read_bytes()),
         "one entire fresh new-population reference from this exact source")
    binary_before=pin(binary.read_bytes())
    sources={str(p):pin(p.read_bytes()) for p in [Path(__file__).resolve(),
        HERE/"source/protocol.py",HERE/"source/owner_client.py",HERE/"source/owner_memory.py"]}
    cas=output/"owners";cas.mkdir()
    snapshots=[];results=[];failures=[];total_frames=0
    def tensor(memory,token):
        row=memory.row(1,token);node=memory.node(row[6])
        need(node[24]==token and node[25]&0xffffffff>0 and node[30]==node[38]==1,
             "whole live public descriptor generation and ownership")
        rank,count,dtype=node[0],node[1],node[72]
        need(rank<=4 and dtype in (5,6),"finite inline typed descriptor")
        shape=list(node[12:12+rank]);strides=list(node[16:16+rank])
        need(math.prod(shape)==count,"complete scalar or inline shape")
        storage,physical=memory.storage(node[27]);version=memory.row(3,node[28])
        need(node[29]%2==0,"complete aligned typed offset")
        data=bytearray()
        for coordinates in itertools.product(*(range(x) for x in shape)):
            at=node[29]+2*sum(i*s for i,s in zip(coordinates,strides))
            need(0<=at<=len(physical)-2,"each actual physical typed address")
            data.extend(physical[at:at+2])
        return dict(hex=data.hex(),version=version[2],descriptor_words=list(node),
            tensor_row_words=list(row),storage_row_words=list(storage),
            version_row_words=list(version),shape=shape,strides=strides,
            token=token,node=row[6])
    for index,expected in enumerate(reference_data["rows"]):
        case=expected["case"];directory=output/("case-%04d"%index);directory.mkdir()
        session=wire.Session(binary,directory=directory/"transport")
        events=[];held=[];clones=[];seeds=[]
        def owner(label):
            raw=session.owner();identity=pin(raw["bytes"]);key=identity["sha256"]
            target=cas/(key+".bin.gz")
            if not target.exists():
                with gzip.open(target,"wb") as f:f.write(raw["bytes"])
            else:
                with gzip.open(target,"rb") as f:need(f.read()==raw["bytes"],"whole exact repeated Owner")
            record=dict(case=index,label=label,pointer=raw["pointer"],**identity)
            snapshots.append(record);events.append(dict(owner=record))
            if not raw["bytes"]:
                need(raw["pointer"] == 0 and session.frames == 0,
                     "only the pristine native process has an absent Owner")
                return None,raw
            return decoder.Memory(raw["bytes"]),raw
        def call(command,label,readonly=False):
            before_mem,before=owner(label+":before")
            response=session.run([command])[0]
            after_mem,after=owner(label+":after")
            if readonly:
                need(all(before[k] == after[k] for k in ("bytes", "length", "live")),
                     "every Owner byte, length and liveness unchanged by readonly operation")
            events.append(dict(command_label=label,opcode=response["opcode"],value=response["value"],
                payload_hex=response["payload"].hex()))
            return response
        def create(shape,strides,data,label):
            g=raw_geometry(case["dtype"],shape,strides,0,len(bytes.fromhex(data))//2)
            b=bytes.fromhex(data)
            answer=call((147,1,1,wire.Payload(g),len(g),wire.Payload(b),len(b),0),label)
            need(answer["value"]>0 and not answer["payload"],"fresh native typed factory")
            return answer["value"]
        def read_value(token):
            memory,_=owner("observe-value")
            return tensor(memory,token)
        try:
            leaf=create(case["shape"],case["base_strides"],expected["leaf"],"leaf")
            contiguous=[];stride=1
            for size in reversed(case["view_shape"]):
                contiguous.insert(0,stride);stride*=size
            seeds=[create(case["view_shape"],contiguous,data,"seed-%d"%i)
                   for i,data in enumerate(expected["seeds"])]
            call((202,1,1,leaf),"enable-grad")
            geo=raw_geometry(case["dtype"],case["view_shape"],case["view_strides"],
                             case["offset"],math.prod(case["shape"]))
            view=call((211,1,1,leaf,wire.Payload(geo),len(geo),0,0),"direct-view")["value"]
            need(read_value(view)["hex"]==expected["view"],"actual direct-view values")
            current=view
            for j in range(case["depth"]):
                current=call((60020,1,1,current,0,0,0,0),"clone-%d"%j)["value"];clones.append(current)
                need(read_value(current)["hex"]==expected["clones"][j],"actual clone values")
                call((60025,1,8,current,0,0,0,0),"retain-%d"%j)
                need(call((60025,1,9,current,0,0,0,0),"retained-query-%d"%j,True)["value"]==1,
                     "retained flag and readonly complete Owner")
            if case["hidden"]:
                call((211,1,4,view,0,0,0,0),"release-public-view")
            observations=[]
            for step in expected["steps"]:
                i=step["index"]
                need(call((60025,1,2,current,seeds[i],1,0,0),"backward-%d"%i)["value"]==1,
                     "real retained typed-clone backward")
                tokens=[]
                for j,target in enumerate([leaf]+clones):
                    family=60020 if j==0 else 60025
                    token=call((family,1,3,target,0,0,0,0),"get-gradient-%d-%d"%(i,j))["value"]
                    need(token>0,"actual bound gradient exists")
                    tokens.append(token);held.append(token)
                wanted=[step["leaf"]]+step["clones"]
                observed=[]
                for token,want in zip(tokens,wanted):
                    actual=read_value(token)
                    need({k:actual[k] for k in ("hex","version")}==want,
                         ("actual gradient values and Version",case["id"],i,want,
                          {k:actual[k] for k in ("hex","version")}))
                    observed.append(actual)
                held_values=[{k:read_value(token)[k] for k in ("hex","version")} for token in held]
                need(held_values==step["held"],"all held old gradient objects and alias updates")
                observations.append(dict(index=i,gradients=observed,held=held_values))
                if step.get("cleared"):
                    for j,target in enumerate([leaf]+clones):
                        family=60020 if j==0 else 60025
                        need(call((family,1,4,target,0,0,0,0),"clear-gradient-%d"%j)["value"]==1,
                             "normal native gradient clear")
            need([{k:read_value(token)[k] for k in ("hex","version")} for token in held]==
                 expected["held_final"],"all public gradient values survive final clear or backward")
            for i,token in enumerate(reversed(held)):
                call((147,1,5,token,0,0,0,0),"release-held-%d"%i)
            for i,token in enumerate(reversed(clones)):
                call((60025,1,7,token,0,0,0,0),"release-clone-%d"%i)
            if not case["hidden"]:call((211,1,4,view,0,0,0,0),"release-view")
            call((211,1,4,leaf,0,0,0,0),"release-leaf")
            for i,token in enumerate(seeds):call((147,1,5,token,0,0,0,0),"release-seed-%d"%i)
            memory,raw=owner("all-public-and-graph-owned-objects-released")
            counts={str(kind):sum(memory.q(decoder.BASE+128+((kind-1)*memory.slots+slot-1)*64+8)==1
                                 for slot in range(1,memory.slots+1)) for kind in range(1,9)}
            # descriptor_page stores its owned page hold at 6144+8*page and
            # its tagged pool offset at4096+8*page; each page contains256*672B.
            page_holds=set();page_storages=set();page_records=[]
            for page in range(256):
                address=memory.q(4096+8*page);hold=memory.q(6144+8*page)
                if not address:
                    need(hold==0,"absent descriptor page has no hold")
                    continue
                need(address & decoder.TAG and hold not in page_holds,
                     "one tagged actual descriptor page and unique owned hold")
                hold_row=memory.row(6,hold)
                need(hold_row[3:]==(1,0,0,0,0),"only the descriptor arena direct hold remains")
                storage_row,physical_page=memory.storage(hold_row[2])
                need(storage_row[2]==(address & (decoder.TAG-1)) and
                     storage_row[3:]==(256*672,256*672,1,1,0) and
                     len(physical_page)==256*672 and hold_row[2] not in page_storages,
                     "exact descriptor page storage and sole strong ownership")
                page_holds.add(hold);page_storages.add(hold_row[2])
                page_records.append(dict(page=page,hold=hold,hold_words=list(hold_row),
                    storage=hold_row[2],storage_words=list(storage_row)))
            live_tokens={kind:{memory.q(decoder.BASE+128+((kind-1)*memory.slots+slot-1)*64)<<32 |
                              kind<<24 | slot for slot in range(1,memory.slots+1)
                              if memory.q(decoder.BASE+128+((kind-1)*memory.slots+slot-1)*64+8)==1}
                         for kind in range(1,9)}
            need(all(live_tokens[kind] == (page_storages if kind==2 else page_holds if kind==6 else set())
                     for kind in range(1,9)),
                 ("all eight object tables contain only precisely owned descriptor arena pages",counts))
            result=dict(case=case,status="PASS_FINITE_INLINE_VIEW_CLONE_LIFECYCLE",
                observations=observations,final_live_object_counts=counts,
                final_descriptor_arena_pages=page_records,all_public_and_autograd_objects_released=True,
                frames=session.frames,actual_native_executed=True)
            results.append(result);save(directory/"result.json",result)
        except BaseException as error:
            failure=dict(case=case,error_type=type(error).__name__,error=str(error),
                traceback=traceback.format_exc(),completed_native_frames=session.frames)
            failures.append(failure);save(directory/"failure.json",failure)
        finally:
            save(directory/"events.json",events)
            session.finish();total_frames+=session.frames
        save(output/"progress.json",dict(cases_completed=len(results),failures=failures,frames=total_frames))
        if failures:
            break
    save(output/"owner-snapshots.json",snapshots)
    need(binary_before==pin(binary.read_bytes()) and reference_path.read_bytes()==original_reference
        and sources=={p:pin(Path(p).read_bytes()) for p in sources},
        "all complete executable, reference and source bytes unchanged")
    report=dict(status="PASS_FINITE_ZERO_AXIS40_NATIVE_BOUNDARIES" if len(results)==40 and not failures
                else "FAIL_FINITE_ZERO_AXIS40_NATIVE_BOUNDARIES",
        cases=len(results),planned_cases=40,failures=failures,frames=total_frames,
        owner_snapshots=len(snapshots),owner_logical_bytes=sum(r["bytes"] for r in snapshots),
        complete_owner_files=len(list(cas.glob("*.bin.gz"))),native=binary_before,
        reference=pin(original_reference),sources=sources,actual_native_executed=True,
        Torch_executed=False,complete_original96_gate_replaced=False,
        complete_fixed_private_environment_verified=False,full_pytorch_rewrite_complete=False)
    save(output/"report.json",report)
    print(json.dumps({k:report[k] for k in ("status","cases","frames","owner_snapshots","failures")}),flush=True)
    need(not failures and len(results)==40,"all bounded route and cascade boundary cases")
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--mode",choices=("reference","native"),required=True)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--binary",type=Path);p.add_argument("--reference",type=Path)
    p.add_argument("--case-index",type=int)
    a=p.parse_args()
    need(a.case_index is None or (a.mode=="reference" and 0<=a.case_index<40),
         "case selection applies only to one exact reference case")
    a.output.mkdir(parents=True,exist_ok=False)
    if a.mode=="reference":reference(a.output,a.case_index)
    else:native(a.binary.resolve(strict=True),a.reference.resolve(strict=True),a.output)
if __name__=="__main__":
    main()

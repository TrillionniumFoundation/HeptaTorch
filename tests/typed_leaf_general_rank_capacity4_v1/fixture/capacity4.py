#!/usr/bin/env python3
"""Fresh pinned-Torch and complete native observations for18 active axes at the existing262144-element limit.

This is a new diagnostic population. It does not replace the complete original
direct-view96 gate or assert full fixed-environment or PyTorch qualification.
"""
import argparse
import gzip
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
    active=18;count=1<<active;offset=1
    active_shape=[2]*active
    active_strides=[2,3]+[1<<i for i in range(2,active)]
    addresses=[sum(i*s for i,s in zip(indices,active_strides))
               for indices in itertools.product(*(range(n)for n in active_shape))]
    need(len(addresses)==len(set(addresses))==count
         and sorted(addresses)==[0]+list(range(2,count))+[count+1],
         "all262144 complete logical addresses; holes1/count and final physical key count+1")
    span=sum(active_strides)
    need(span==count+1 and count==262144,
         "exact existing element limit, no enlarged runtime domain")
    old_span=0;old_sufficient=True
    for stride,size in sorted(zip(active_strides,active_shape)):
        old_sufficient=old_sufficient and stride>old_span;old_span+=(size-1)*stride
    need(not old_sufficient,"general injectivity route exercised by18 active axes")
    rows=[]
    for dtype in (5,6):
        for rank in (18,64):
            leading=0 if rank==18 else 23
            trailing=rank-leading-active
            shape=[1]*leading+active_shape+[1]*trailing
            strides=[1]*leading+active_strides+[1]*trailing
            view_shape=[1]*leading+[2]*6+[1]*(active-6)+[1]*trailing
            gradient=[];stride=1
            for size in reversed(shape):gradient.insert(0,stride);stride*=size
            need(len(shape)==len(strides)==len(gradient)==len(view_shape)==rank
                 and math.prod(shape)==count and math.prod(view_shape)==64,
                 "same full large leaf; bounded complete64-element direct view")
            rows.append(dict(id=f"d{dtype}-rank{rank}-active18-cap262144-direct_view",
                dtype=dtype,rank=rank,shape=shape,base_strides=strides,leaf_offset=offset,
                leaf_storage_elements=offset+span+4,view_shape=view_shape,view_strides=strides,offset=offset,
                expected_gradient_strides=gradient,route="direct_view",
                layout_name=f"rank{rank}-active18-cap262144",
                depth=2,hidden=False,clear=True,seed_layout="holes"))
    need(len(rows)==4 and len({r["id"]for r in rows})==4,
         "two dtypes times two ranks with all18 active axes at the original count cap")
    return rows

def encode(case,value):
    if case["dtype"]==5:return struct.unpack("<H",struct.pack("<e",value))[0]
    return struct.unpack("<I",struct.pack("<f",value))[0]>>16

def leaf_geometry(case):
    physical=[0x3555]*case["leaf_storage_elements"];seen=set()
    for i,coordinates in enumerate(itertools.product(*(range(n)for n in case["shape"]))):
        at=case["leaf_offset"]+sum(x*s for x,s in zip(coordinates,case["base_strides"]))
        need(0<=at<len(physical) and at not in seen,"complete injective input leaf addresses")
        physical[at]=encode(case,[1,-2,3.5,0.25][i%4]);seen.add(at)
    need(len(seen)==math.prod(case["shape"]),"all logical leaf elements placed exactly once")
    return dict(shape=case["shape"],strides=case["base_strides"],offset=case["leaf_offset"],
        physical_words=physical,physical_hex=struct.pack("<"+"H"*len(physical),*physical).hex())

def seed_words(case,step):
    count=math.prod(case["view_shape"])
    values=[i+1 if step==0 else ((i+1)/4)*(-1 if i%2 else 1) if step==1
            else (i+1)/8 for i in range(count)]
    return [encode(case,x)for x in values]

def seed_geometry(case,step):
    strides=[];stride=1
    for size in reversed(case["view_shape"]):strides.insert(0,2*stride);stride*=max(size,1)
    count=math.prod(case["view_shape"]);offset=1 if count else 0
    if count:
        span=offset+sum((n-1)*s for n,s in zip(case["view_shape"],strides))
        physical=[0x3555]*(span+4)
    else:physical=[]
    seen=set()
    for coordinates,word in zip(itertools.product(*(range(n)for n in case["view_shape"])),seed_words(case,step)):
        at=offset+sum(i*s for i,s in zip(coordinates,strides))
        need(at not in seen and 0<=at<len(physical),"complete injective physical seed addresses")
        seen.add(at);physical[at]=word
    need(len(seen)==count,"all logical seed words placed exactly once")
    return dict(shape=case["view_shape"],strides=strides,offset=offset,physical_words=physical,
        physical_hex=struct.pack("<"+"H"*len(physical),*physical).hex())

def raw_geometry(dtype,shape,strides,offset,storage):
    words=[dtype,len(shape),offset,storage,*shape,*strides]
    return struct.pack("<"+"Q"*len(words),*words)

def reference(output):
    import torch
    torch.set_num_threads(1);torch.set_num_interop_threads(1)
    fixed=load(HERE/"source/reference_identity.py","inline_view_frozen_three_loaded_members")
    wheel=dict(members={name:dict(bytes=size,sha256=sha) for name,(size,sha) in fixed.MEMBERS.items()})
    before=fixed.loaded_members(torch,wheel)
    def raw(tensor):
        return bytes(tensor.detach().contiguous().reshape(-1).view(torch.uint8).tolist()).hex()
    def value(tensor):
        return None if tensor is None else dict(hex=raw(tensor),version=int(tensor._version))
    def layout(tensor):
        return dict(shape=list(tensor.shape),strides=list(tensor.stride()),
            physical_offset=tensor.storage_offset(),full_storage_hex=bytes(tensor.untyped_storage()).hex())
    rows=[]
    for case in cases():
        dtype={5:torch.float16,6:torch.bfloat16}[case["dtype"]]
        count=math.prod(case["shape"])
        leaf_spec=leaf_geometry(case)
        backing=torch.tensor(leaf_spec["physical_words"],dtype=torch.uint16).view(dtype)
        leaf=torch.as_strided(backing,case["shape"],case["base_strides"],case["leaf_offset"]).detach().requires_grad_()
        need(leaf.is_leaf and list(leaf.stride())==case["base_strides"] and leaf.storage_offset()==case["leaf_offset"],
             "actual detached strided leaf and complete offset")
        view=leaf if case["route"]=="identity" else torch.as_strided(leaf,case["view_shape"],case["view_strides"],case["offset"])
        clones=[];current=view
        for unused in range(case["depth"]):
            current=current.clone(memory_format=torch.preserve_format)
            current.retain_grad();clones.append(current)
        n=math.prod(case["view_shape"])
        seed_specs=[seed_geometry(case,step) for step in range(3)]
        seeds=[torch.as_strided(torch.tensor(spec["physical_words"],dtype=torch.uint16).view(dtype),
                               spec["shape"],spec["strides"],spec["offset"])
               for spec in seed_specs]
        need(all(list(seed.stride())==spec["strides"] and seed.storage_offset()==spec["offset"]
                 for seed,spec in zip(seeds,seed_specs)),"actual physical Torch seed geometry")
        row=dict(case=case,leaf=raw(leaf),seeds=[raw(x) for x in seeds],
                 view=raw(view),clones=[raw(x) for x in clones],steps=[],seed_specs=seed_specs,leaf_spec=leaf_spec)
        if case["hidden"]:view=None
        held=[]
        for index,seed in enumerate(seeds):
            current.backward(seed,retain_graph=True)
            held.extend([leaf.grad]+[x.grad for x in clones])
            step=dict(index=index,leaf=value(leaf.grad),clones=[value(x.grad) for x in clones],
                      held=[value(x) for x in held],leaf_layout=layout(leaf.grad))
            need(step["leaf_layout"]["shape"]==case["shape"] and step["leaf_layout"]["strides"]==case["expected_gradient_strides"]
                 and step["leaf_layout"]["physical_offset"]==0
                 and len(bytes.fromhex(step["leaf_layout"]["full_storage_hex"]))==2*count,
                 "actual Torch leaf gradient layout and exact fresh storage extent")
            if case["clear"] and index==1:
                leaf.grad=None
                for x in clones:x.grad=None
                step["cleared"]=True
            row["steps"].append(step)
        row["held_final"]=[value(x) for x in held]
        need(bytes(backing.untyped_storage()).hex()==leaf_spec["physical_hex"],"all original physical leaf bytes including holes unchanged")
        rows.append(row)
    after=fixed.loaded_members(torch,wheel)
    need(before==after,"all three complete pinned loaded files unchanged")
    result=dict(status="PASS_FRESH_PINNED_LOADED_TORCH_GENERAL_RANK_CAPACITY_LEAF4_REFERENCE",
        source=pin(Path(__file__).read_bytes()),rows=rows,cases=4,layout_dtype_pairs=4,backward_calls=12,
        torch_version=str(torch.__version__),torch_git=torch.version.git_version,
        cpu_capability=torch.backends.cpu.get_cpu_capability(),
        threads=torch.get_num_threads(),interop_threads=torch.get_num_interop_threads(),
        loaded_members_before=before,loaded_members_after=after,
        actual_Torch_executed=True,native_executed=False,
        complete_fixed_private_environment_verified=False,full_pytorch_rewrite_complete=False)
    save(output/"report.json",result)
    print(json.dumps({k:result[k] for k in ("status","cases","backward_calls","torch_version")}),flush=True)

def native(binary,reference_path,output):
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "native observer runs under -I -S -B")
    wire=load(HERE/"source/protocol.py","inline_view_original_wire")
    decoder=load(HERE/"source/owner_memory.py","inline_view_original_owner_geometry")
    original_reference=reference_path.read_bytes();reference_data=json.loads(original_reference)
    need(reference_data["status"]=="PASS_FRESH_PINNED_LOADED_TORCH_GENERAL_RANK_CAPACITY_LEAF4_REFERENCE"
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
        need(rank<=64 and dtype in (5,6),"finite rank-N typed descriptor")
        if rank<=4:
            shape=list(node[12:12+rank]);strides=list(node[16:16+rank])
        else:
            index=row[6]
            need(node[12]==decoder.UNION_TAG and node[15:20]==(index,node[40],rank,0,0),
                 "complete rank-N geometry union identity")
            geometry_hold,geometry_bytes=node[13:15]
            need(geometry_bytes==64+16*rank,"exact rank-N geometry allocation length")
            hold=memory.row(6,geometry_hold)
            need(hold[3:]==(1,4,index,node[40],geometry_bytes),"complete private geometry hold")
            geometry_storage,geometry_raw=memory.storage(hold[2])
            need(geometry_storage[3]==geometry_bytes and geometry_storage[5]==geometry_storage[6]==1
                 and geometry_storage[7]==0,"one strong geometry owner and its implicit weak reference")
            words=struct.unpack("<"+"Q"*(geometry_bytes//8),geometry_raw)
            need(words[:8]==(decoder.GEOMETRY_MAGIC,1,rank,index,node[40],count,geometry_bytes,0),
                 "complete geometry header binds exact descriptor and incarnation")
            shape=list(words[8:8+rank]);strides=list(words[8+rank:])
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
            token=token,node=row[6],full_storage_hex=physical.hex(),physical_offset=node[29]//2)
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
        def create(shape,strides,data,label,offset=0):
            g=raw_geometry(case["dtype"],shape,strides,offset,len(bytes.fromhex(data))//2)
            b=bytes.fromhex(data)
            answer=call((147,1,1,wire.Payload(g),len(g),wire.Payload(b),len(b),0),label)
            need(answer["value"]>0 and not answer["payload"],"fresh native typed factory")
            return answer["value"]
        def read_value(token):
            memory,_=owner("observe-value")
            return tensor(memory,token)
        try:
            leaf_spec=expected["leaf_spec"]
            need(leaf_spec==leaf_geometry(case),"entire fixed physical leaf geometry")
            leaf=create(case["shape"],case["base_strides"],leaf_spec["physical_hex"],"leaf",case["leaf_offset"])
            original_leaf=read_value(leaf)
            need(original_leaf["hex"]==expected["leaf"] and original_leaf["shape"]==case["shape"]
                 and original_leaf["strides"]==case["base_strides"] and original_leaf["physical_offset"]==case["leaf_offset"]
                 and original_leaf["full_storage_hex"]==leaf_spec["physical_hex"],"all initial physical leaf bytes and layout")
            contiguous=[];stride=1
            for size in reversed(case["view_shape"]):
                contiguous.insert(0,stride);stride*=size
            seed_specs=expected["seed_specs"]
            need(seed_specs==[seed_geometry(case,i)for i in range(3)],"entire fixed seed storage and geometry")
            seeds=[create(spec["shape"],spec["strides"],spec["physical_hex"],"seed-%d"%i,spec["offset"])
                   for i,spec in enumerate(seed_specs)]
            for token,data,spec in zip(seeds,expected["seeds"],seed_specs):
                actual=read_value(token)
                need(actual["hex"]==data and actual["shape"]==spec["shape"]
                     and actual["strides"]==spec["strides"] and actual["physical_offset"]==spec["offset"]
                     and actual["full_storage_hex"]==spec["physical_hex"],"all actual physical seed bytes and geometry")
            call((202,1,1,leaf),"enable-grad")
            if case["route"]=="identity":
                view=None;current=leaf
                need(read_value(current)["hex"]==expected["view"],"actual identity clone input values")
            else:
                geo=raw_geometry(case["dtype"],case["view_shape"],case["view_strides"],
                                 case["offset"],case["leaf_storage_elements"])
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
                need({k:observed[0][k] for k in ("shape","strides","physical_offset","full_storage_hex")}==step["leaf_layout"],
                     ("complete actual leaf gradient physical layout",case["id"],i,step["leaf_layout"],observed[0]))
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
            for token,data,spec in zip(seeds,expected["seeds"],seed_specs):
                actual=read_value(token)
                need(actual["hex"]==data and actual["full_storage_hex"]==spec["physical_hex"]
                     and actual["strides"]==spec["strides"] and actual["physical_offset"]==spec["offset"],
                     "all input seed bytes including unaddressed canaries survive all backwards")
            final_leaf=read_value(leaf)
            need(all(final_leaf[k]==original_leaf[k]for k in ("hex","shape","strides","physical_offset","full_storage_hex")),
                 "all leaf bytes including holes and original layout survive all backwards")
            for i,token in enumerate(reversed(held)):
                call((147,1,5,token,0,0,0,0),"release-held-%d"%i)
            for i,token in enumerate(reversed(clones)):
                call((60025,1,7,token,0,0,0,0),"release-clone-%d"%i)
            if view is not None and not case["hidden"]:call((211,1,4,view,0,0,0,0),"release-view")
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
    report=dict(status="PASS_GENERAL_RANK_CAPACITY_LEAF4_NATIVE_LIFECYCLE" if len(results)==4 and not failures
                else "FAIL_GENERAL_RANK_CAPACITY_LEAF4_NATIVE_LIFECYCLE",
        cases=len(results),planned_cases=4,layout_dtype_pairs=4,failures=failures,frames=total_frames,
        owner_snapshots=len(snapshots),owner_logical_bytes=sum(r["bytes"] for r in snapshots),
        complete_owner_files=len(list(cas.glob("*.bin.gz"))),native=binary_before,
        reference=pin(original_reference),sources=sources,actual_native_executed=True,
        Torch_executed=False,complete_original96_gate_replaced=False,
        complete_fixed_private_environment_verified=False,full_pytorch_rewrite_complete=False)
    save(output/"report.json",report)
    print(json.dumps({k:report[k] for k in ("status","cases","frames","owner_snapshots","failures")}),flush=True)
    need(not failures and len(results)==4,"all new bounded stress cases")
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--mode",choices=("reference","native"),required=True)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--binary",type=Path);p.add_argument("--reference",type=Path)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    if a.mode=="reference":reference(a.output)
    else:native(a.binary.resolve(strict=True),a.reference.resolve(strict=True),a.output)
if __name__=="__main__":
    main()

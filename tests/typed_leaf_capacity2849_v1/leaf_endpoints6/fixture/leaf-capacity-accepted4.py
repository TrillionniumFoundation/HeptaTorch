#!/usr/bin/env python3
"""Finite fresh-Torch and native observations for scalar and inline direct views.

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
def geometry(dtype,rank,pattern,layout,suite):
    patterns={
        "one_triple":([3],[3,3],[1,1]),
        "two_holes":([3,3],[2,3],[2,2]),
        "three_triple":([2,3,5],[3,3],[1,1]),
        "separated_two":([3,17],[3,4],[2,1]),
    }
    extents,positive_sizes,positive_strides=patterns[pattern]
    if pattern=="separated_two":
        axes=[0,rank-2];positive_axes=[1,rank-1]
    else:
        axes=[i*(rank-3)//max(1,len(extents)-1)for i in range(len(extents))]
        positive_axes=[rank-2,rank-1]
    need(len(axes)==len(set(axes)) and axes==sorted(axes)
         and not set(axes).intersection(positive_axes),
         "distinct broadcast axes and disjoint two positive overlap axes")
    shape=[1]*rank
    for axis,extent in zip(axes,extents):shape[axis]=extent
    for axis,size in zip(positive_axes,positive_sizes):shape[axis]=size
    count=math.prod(shape)
    offset=1
    base_count=max(count+3,offset+sum((n-1)*s for n,s in zip(positive_sizes,positive_strides))+4)
    strides=[base_count+i for i in range(rank)]
    for axis in axes:strides[axis]=0
    for axis,stride in zip(positive_axes,positive_strides):strides[axis]=stride
    addresses=[sum(i*s for i,s in zip(x,positive_strides))
               for x in itertools.product(*(range(n)for n in positive_sizes))]
    need(len(set(addresses))<len(addresses) and all(s>0 for s in positive_strides),
         "actual residual positive-stride overlap remains after every zero reduction")
    return dict(id=f"d{dtype}-r{rank}-{pattern}-{layout}-{suite}",
        dtype=dtype,rank=rank,shape=[1]*(rank-1)+[base_count],
        base_strides=[base_count]*(rank-1)+[1],view_shape=shape,view_strides=strides,
        offset=offset,depth=3 if len(axes)>=2 else 1,hidden=len(axes)>=2,clear=True,
        geometry="zero-axis-with-residual-positive-overlap",zero_axes=axes,zero_extents=extents,
        positive_axes=positive_axes,positive_sizes=positive_sizes,positive_strides=positive_strides,
        axis=axes[0],extent=extents[0],suite=suite,prefix=1,tail=math.prod(positive_sizes),
        seed_layout=layout,pattern=pattern)

def cases():
    rows=[]
    for dtype in (5,6):
        for count in (262143,262144):
            row=geometry(dtype,3,"one_triple","holes","finite")
            row["id"]=f"d{dtype}-leaf{count}-zero-positive-overlap"
            row["shape"]=[1,1,count]
            row["base_strides"]=[count,count,1]
            row["leaf_elements"]=count
            need(math.prod(row["shape"])==count and max(row["shape"])<=262144,
                 "legal per-axis geometry at the independent leaf-count endpoints")
            need(row["view_shape"]==[3,3,3] and row["view_strides"]==[0,1,1]
                 and row["offset"]==1 and math.prod(row["view_shape"])==27,
                 "unchanged small legal zero-plus-positive-overlap view isolates leaf capacity")
            rows.append(row)
    need(len(rows)==4 and len({x["id"]for x in rows})==4,
         "both dtypes at both exact accepted leaf-capacity endpoints")
    return rows

def seed_words(case,step):
    half=case["dtype"]==5
    one=0x3c00 if half else 0x3f80
    large=0x6800 if half else 0x4380
    infinity=0x7c00 if half else 0x7f80
    quiet=0x7e00 if half else 0x7fc0
    payload_mask=0x1ff if half else 0x3f
    axes=case["zero_axes"];result=[]
    for coordinates in itertools.product(*(range(n)for n in case["view_shape"])):
        x=[coordinates[i]for i in axes]
        positive=[coordinates[i]for i in case["positive_axes"]]
        q=positive[0]*case["positive_sizes"][1]+positive[1]
        if case["suite"]=="finite":
            if step==0:
                if len(x)==1:
                    # At positive address two, ordered typed adds visit
                    # large, one, -large. Rounding each add differs from
                    # a flattened float32 scatter followed by one cast.
                    target=large if q==2 else large|0x8000 if q==6 else one
                    word=target if x[0]==0 else 0
                elif q%3==0:
                    # Complete each zero-axis reduction and cast before
                    # the next reduction or residual overlap scatter.
                    if any(x[1:-1]):word=0
                    elif x[0]==0 and x[-1]==0:word=large
                    elif x[0]==0 and x[-1]==1:word=one
                    elif x[0]==1 and x[-1]==0:word=large|0x8000
                    else:word=0
                else:
                    word=(one|(0x8000 if q%2 else 0))if not any(x)else 0
            elif step==1:
                word=0 if all(v==n-1 for v,n in zip(x,case["zero_extents"]))and q%2 else 0x8000
            else:
                word=(1+q%3)|(0x8000 if (sum(x)+q)%3==1 else 0)
        elif case["suite"]=="special":
            payload=1+((7*q+3*sum(x[:-1]))%(payload_mask-1))
            if step==0:
                if x[-1]==0:word=quiet|payload|(0x8000 if q%2 else 0)
                elif x[-1]==1:word=quiet|((payload+1)&payload_mask)|(0x8000 if q%2==0 else 0)
                else:word=0
            elif step==1:
                if x[-1]==0:word=infinity|(0x8000 if (x[0]+q)%2 else 0)
                elif x[-1]==1:word=infinity|(0 if (x[0]+q)%2 else 0x8000)
                else:word=0
            else:
                if x[-1]==0:word=infinity|payload
                elif x[-1]==case["zero_extents"][-1]-1:word=quiet|payload|0x8000
                else:word=0
        else:raise AssertionError("fixed independent zero-positive-overlap suite")
        result.append(word)
    need(len(result)==math.prod(case["view_shape"]),"complete seed word population")
    return result

def seed_geometry(case,step):
    strides=[];stride=1
    for size in reversed(case["view_shape"]):strides.insert(0,stride);stride*=size
    layout=case["seed_layout"]
    if layout=="holes":strides=[2*s for s in strides];offset=1
    elif layout=="offset_contiguous":offset=3
    else:raise AssertionError("fixed seed layout")
    span=offset+sum((n-1)*s for n,s in zip(case["view_shape"],strides))
    physical=[0x3555]*(span+4);seen=set()
    for coordinates,word in zip(itertools.product(*(range(n)for n in case["view_shape"])),seed_words(case,step)):
        at=offset+sum(i*s for i,s in zip(coordinates,strides))
        need(at not in seen and 0<=at<len(physical),"complete injective physical seed addresses")
        seen.add(at);physical[at]=word
    need(len(seen)==math.prod(case["view_shape"]),"all logical seed words placed exactly once")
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
    rows=[]
    for case in cases():
        dtype={5:torch.float16,6:torch.bfloat16}[case["dtype"]]
        count=math.prod(case["shape"])
        leaf=torch.tensor([[1,-2,3.5,0.25][i%4] for i in range(count)],dtype=dtype).reshape(case["shape"]).clone().requires_grad_()
        view=torch.as_strided(leaf,case["view_shape"],case["view_strides"],case["offset"])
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
                 view=raw(view),clones=[raw(x) for x in clones],steps=[],seed_specs=seed_specs)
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
        rows.append(row)
    after=fixed.loaded_members(torch,wheel)
    need(before==after,"all three complete pinned loaded files unchanged")
    result=dict(status="PASS_FRESH_PINNED_LOADED_TORCH_TYPED_LEAF_CAPACITY_ACCEPTED4_REFERENCE",
        source=pin(Path(__file__).read_bytes()),rows=rows,cases=4,backward_calls=12,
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
    need(reference_data["status"]=="PASS_FRESH_PINNED_LOADED_TORCH_TYPED_LEAF_CAPACITY_ACCEPTED4_REFERENCE"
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
            leaf=create(case["shape"],case["base_strides"],expected["leaf"],"leaf")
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
            for token,data,spec in zip(seeds,expected["seeds"],seed_specs):
                actual=read_value(token)
                need(actual["hex"]==data and actual["full_storage_hex"]==spec["physical_hex"]
                     and actual["strides"]==spec["strides"] and actual["physical_offset"]==spec["offset"],
                     "all input seed bytes including unaddressed canaries survive all backwards")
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
    report=dict(status="PASS_FINITE_TYPED_LEAF_CAPACITY_ACCEPTED4_NATIVE" if len(results)==4 and not failures
                else "FAIL_FINITE_TYPED_LEAF_CAPACITY_ACCEPTED4_NATIVE",
        cases=len(results),planned_cases=4,failures=failures,frames=total_frames,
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

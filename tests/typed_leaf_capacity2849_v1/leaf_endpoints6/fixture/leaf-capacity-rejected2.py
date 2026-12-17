#!/usr/bin/env python3
"""Exact typed clone capacity and one-element-over-limit rollback observations."""
import argparse
import gzip
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import sys
import traceback

EXPECTED_BINARY="a023fb12f4efea9bcaa8902c8bc2eb3c6f81b3b6741a8293d946c77c92df35aa"
def need(ok,message):
    if not ok:raise AssertionError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(path,value):path.write_text(json.dumps(value,indent=2,sort_keys=True)+"\n")
def load(path,name):
    before=path.read_bytes()
    spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    need(path.read_bytes()==before,"whole original observer source unchanged")
    return module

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


def released(memory,decoder):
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
    return dict(final_live_object_counts=counts,final_descriptor_arena_pages=page_records,all_public_and_autograd_objects_released=True)


def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--binary",type=Path,required=True)
    p.add_argument("--support",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated native capacity observer")
    a.output.mkdir(parents=True,exist_ok=False)
    binary=a.binary.resolve(strict=True);support=a.support.resolve(strict=True)
    before_binary=pin(binary.read_bytes());need(before_binary["sha256"]==EXPECTED_BINARY,"whole fixed2849 executable")
    source_paths=[Path(__file__).resolve(),support/"protocol.py",support/"owner_client.py",support/"owner_memory.py"]
    source_before={str(path):pin(path.read_bytes()) for path in source_paths}
    wire=load(support/"protocol.py","capacity_original_protocol")
    decoder=load(support/"owner_memory.py","capacity_original_whole_owner")
    cas=a.output/"owners";cas.mkdir()
    snapshots=[];rows=[];failures=[];total_frames=0
    for index,(dtype,count) in enumerate(itertools.product((5,6),(262145,))):
        case=dict(index=index,dtype=dtype,elements=count,expected_clone="accept" if count==262144 else "reject_status7")
        directory=a.output/("case-%02d"%index);directory.mkdir()
        session=wire.Session(binary,directory=directory/"transport");events=[]
        def owner(label):
            raw=session.owner();identity=pin(raw["bytes"]);path=cas/(identity["sha256"]+".bin.gz")
            if path.exists():
                with gzip.open(path,"rb") as stream:need(stream.read()==raw["bytes"],"entire exact repeated Owner")
            else:
                with gzip.open(path,"wb") as stream:stream.write(raw["bytes"])
            event=dict(case=index,label=label,pointer=raw["pointer"],**identity)
            snapshots.append(event);events.append(dict(owner=event))
            if not raw["bytes"]:
                need(raw["pointer"]==0 and session.frames==0,"only exact pristine Owner may be absent")
                return None,raw
            return decoder.Memory(raw["bytes"]),raw
        def call(command,label):
            owner(label+":before")
            result=session.run([command])[0]
            owner(label+":after")
            events.append(dict(label=label,opcode=result["opcode"],value=result["value"],payload_hex=result["payload"].hex()))
            return result
        try:
            import struct
            shape=[1,4033,65]
            storage=count
            need(count==262145 and math.prod(shape)==count and max(shape)<=262144,
                 "legal independent per-axis dimensions exceed only the selected leaf-count bound")
            geo=struct.pack("<10Q",dtype,3,0,storage,*shape,count,65,1)
            data=bytes.fromhex(("003c" if dtype==5 else "803f")*count)
            leaf=call((147,1,1,wire.Payload(geo),len(geo),wire.Payload(data),len(data),0),"create-base")["value"]
            need(leaf>0,"fresh typed base")
            need(call((202,1,1,leaf),"enable-grad")["value"]==leaf,"opcode202 returns the original live leaf handle")
            enabled_memory,_=owner("verify-enabled-leaf")
            need(tensor(enabled_memory,leaf)["descriptor_words"][4]==1,"whole public leaf descriptor requires_grad is enabled")
            actual_leaf=tensor(enabled_memory,leaf)
            need(actual_leaf["hex"]==data.hex() and actual_leaf["shape"]==shape
                 and actual_leaf["strides"]==[count,65,1]
                 and actual_leaf["descriptor_words"][1]==count
                 and actual_leaf["storage_row_words"][3]==2*count,
                 "entire legal overlimit leaf data, descriptor, canonical geometry and physical storage")
            view_geo=struct.pack("<10Q",dtype,3,1,storage,3,3,3,0,1,1)
            view=call((211,1,1,leaf,wire.Payload(view_geo),len(view_geo),0,0),"create-view")["value"]
            need(view>0,"entire legitimate zero-stride view")
            if count==262144:
                clone=call((60020,1,1,view,0,0,0,0),"clone-at-capacity")["value"]
                memory,_=owner("observe-entire-clone")
                actual=tensor(memory,clone)
                need(actual["hex"]=="0040"*count and actual["shape"]==[1,count,1],
                     "all262144 cloned typed values and full logical geometry")
                need(actual["descriptor_words"][1]==count and actual["descriptor_words"][72]==dtype,
                     "exact public typed descriptor count and dtype")
                need(actual["storage_row_words"][3]==count*2,"entire actual clone physical storage length")
                need(call((60025,1,7,clone,0,0,0,0),"release-clone")["value"]==1,"normal exact clone release")
                observation=dict(accepted=True,clone_values_sha256=pin(bytes.fromhex(actual["hex"]))["sha256"],
                                 clone_bytes=count*2,complete_values_compared=True,
                                 descriptor_words=actual["descriptor_words"],storage_row_words=actual["storage_row_words"])
            else:
                before_memory,before=owner("clone-overlimit:before")
                original_length=session.error([(60020,1,1,view,0,0,0,0)],7)
                after_memory,after=owner("clone-overlimit:after")
                need(before==after and original_length==before["length"],
                     "original error helper and every full Owner field/byte are unchanged on overlimit rejection")
                observation=dict(accepted=False,expected_status=7,original_error_helper_succeeded=True,
                                 full_before_after_owner_equal=True,owner_identity=pin(before["bytes"]))
                events.append(dict(overlimit=observation))
            need(call((211,1,4,view,0,0,0,0),"release-view")["value"]==1,"normal view release")
            need(call((211,1,4,leaf,0,0,0,0),"release-base")["value"]==1,"normal base release")
            memory,raw=owner("all-public-and-graph-owned-objects-released")
            cleanup=released(memory,decoder)
            result=dict(case=case,status="PASS_EXACT_CAPACITY_OR_OVERLIMIT_ROLLBACK",observation=observation,
                        cleanup=cleanup,frames=session.frames,actual_native_executed=True)
            save(directory/"result.json",result);rows.append(result)
        except BaseException as error:
            failure=dict(case=case,error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc(),frames=session.frames)
            save(directory/"failure.json",failure);failures.append(failure)
        finally:
            save(directory/"events.json",events)
            session.finish();total_frames+=session.frames
        save(a.output/"progress.json",dict(completed_cases=len(rows),failures=failures,frames=total_frames))
        if failures:break
    save(a.output/"owner-snapshots.json",snapshots)
    need(pin(binary.read_bytes())==before_binary and {str(path):pin(path.read_bytes()) for path in source_paths}==source_before,
         "whole fixed executable and all complete original observers unchanged")
    report=dict(status="PASS_EXACT_TYPED_LEAF_OVERLIMIT_ROLLBACK2" if len(rows)==2 and not failures
                else "FAIL_EXACT_TYPED_LEAF_OVERLIMIT_ROLLBACK2",
        cases=len(rows),planned_cases=2,failures=failures,rows=rows,frames=total_frames,
        owner_snapshots=len(snapshots),owner_logical_bytes=sum(x["bytes"] for x in snapshots),
        binary=before_binary,sources=source_before,original_whole_tensor_and_final_owner_assertions_retained=True,
        actual_native_executed=True,Torch_executed=False,backward_tested_by_this_population=False,
        full_pytorch_rewrite_complete=False)
    save(a.output/"report.json",report)
    print(json.dumps({k:report[k] for k in ("status","cases","frames","owner_snapshots","failures")}),flush=True)
    need(len(rows)==2 and not failures,"all exact-capacity and overlimit cases")

if __name__=="__main__":
    main()


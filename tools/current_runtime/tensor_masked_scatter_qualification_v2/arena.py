#!/usr/bin/env python3
"""Exact descriptor arena identity and final object reclamation.

The fixed descriptor_page/alloc/state_header own persistent256x672-byte pages.
They are distinguished by their actual4096/6144 page+hold tables, never by
ignoring a Storage/hold count or assuming an arbitrary flag0 allocation is safe.
"""
import hashlib,json,re,struct
from pathlib import Path
SOURCE="5c43e415e0a83df16c35dadba1f205bb2417db9fdd47d5a9db3d1eda44d73642"
ROOTS=("descriptor_page","alloc","state_header","private_hold","hold_release",
       "rankn_register_geometry_hold","rankn_geometry_hold_valid")
PAGE_BYTES=256*672
TAG=1<<63
BASE=139264
def need(ok,message):
    if not ok:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def source_functions(raw):
    text=raw.decode();starts=list(re.finditer(r"(?m)^fn ([A-Za-z0-9_]+)\(",text))
    need(len(starts)==1409,"exact original whole1409 function census")
    result={}
    for i,m in enumerate(starts):
        end=starts[i+1].start()if i+1<len(starts)else len(text)
        need(m.group(1)not in result,"unique whole function")
        result[m.group(1)]=text[m.start():end].encode()
    return result
def closure(functions):
    reached=set();todo=list(ROOTS)
    while todo:
        name=todo.pop()
        if name in reached:continue
        need(name in functions,"complete actual call target "+name);reached.add(name)
        calls=re.findall(r'"function"\s*:\s*"([A-Za-z0-9_]+)"',functions[name].decode())
        todo.extend(calls)
    return sorted(reached)
def verify_source(here):
    here=Path(here);record=json.loads((here/"arena-source-manifest.json").read_bytes())
    raw=Path(record["source"]["path"]).read_bytes()
    need(len(raw)==record["source"]["bytes"] and sha(raw)==record["source"]["sha256"]==SOURCE,
         "entire unchanged native image HIA source")
    functions=source_functions(raw);names=closure(functions)
    need(record["roots"]==list(ROOTS) and sorted(record["files"])==names,"complete actual allocation/validation call closure")
    for name in names:
        row=record["files"][name];body=(here/row["file"]).read_bytes()
        need(body==functions[name] and sha(body)==row["sha256"] and len(body)==row["bytes"],
             "complete actual HIA body "+name)
        need(row["calls"]==sorted(set(re.findall(r'"function"\s*:\s*"([A-Za-z0-9_]+)"',body.decode()))),
             "complete direct calls "+name)
    derivation=json.loads((here/"arena-framework-derivation.json").read_bytes())
    for name,row in derivation["files"].items():
        current=(here/name).read_bytes();old=(here/row["before_file"]).read_bytes()
        need(sha(current)==row["derived_sha256"] and sha(old)==row["original_sha256"],
             "complete before/after file identities")
        text=current.decode()
        for edit in reversed(row["edits"]):
            need(text.count(edit["after"])==edit["count"],"full-file inverse exact occurrences")
            text=text.replace(edit["after"],edit["before"],edit["count"])
        need(text.encode()==old,"full old qualification source recovered")
    return dict(source_sha256=SOURCE,whole_functions=1409,complete_arena_closure_functions=len(names),
                original_gate_full_inverse=True,numerical_or_native_sources_changed=False)
def live_tables(memory):
    result={}
    for kind in range(1,9):
        rows={}
        for slot in range(1,memory.slots+1):
            offset=BASE+128+((kind-1)*memory.slots+slot-1)*64
            row=struct.unpack_from("<8Q",memory.raw,offset)
            if row[1]==1:
                need(0<row[0]<(1<<32),"valid live generation")
                token=(row[0]<<32)|(kind<<24)|slot
                rows[token]=row
        result[str(kind)]=rows
    return result
def inspect(memory,*,reclaimed=False):
    tables=live_tables(memory)
    next_node=memory.q(8)
    need(1<=next_node<=65536,"original descriptor index bounds")
    needed=set(range((next_node+255)//256))if next_node>1 else set()
    arenas=[];page_indices=set();hold_tokens=set();storage_tokens=set();intervals=[]
    for index in range(256):
        pointer=memory.q(4096+8*index);hold_token=memory.q(6144+8*index)
        if not pointer:
            need(hold_token==0,"absent page has no orphan page hold")
            continue
        need(index in needed and pointer&TAG and hold_token,"exact allocated descriptor page index")
        need(hold_token not in hold_tokens,"one page per hold")
        hold=memory.row(6,hold_token)
        need(hold[3:]==(1,0,0,0,0),"descriptor page private hold refs1 and complete flag0 identity")
        storage_token=hold[2]
        need(storage_token not in storage_tokens,"one page per distinct Storage")
        storage,payload=memory.storage(storage_token)
        need(storage[3:]==(PAGE_BYTES,PAGE_BYTES,1,1,0),"exact descriptor page length/capacity/strong/weak/unexpired")
        need(storage[2]%16==0 and pointer==(TAG|storage[2]),"page pointer matches complete Storage offset")
        need(storage[2]<=memory.pool and PAGE_BYTES<=memory.pool-storage[2],"entire page in Owner pool")
        interval=(storage[2],storage[2]+PAGE_BYTES)
        need(all(interval[1]<=a or b<=interval[0]for a,b in intervals),"descriptor pages never overlap")
        intervals.append(interval);page_indices.add(index);hold_tokens.add(hold_token);storage_tokens.add(storage_token)
        arenas.append(dict(page=index,pointer=pointer,hold_token=hold_token,hold=list(hold),
            storage_token=storage_token,storage=list(storage),payload_sha256=sha(payload)))
    need(page_indices==needed,"every allocated descriptor index has exactly one actual page")
    remainder={kind:len(rows)for kind,rows in tables.items()}
    remainder["2"]-=len(storage_tokens);remainder["6"]-=len(hold_tokens)
    if reclaimed:
        # Preserve the exact old public/geometry cleanup conditions, then add
        # full table equality to the proven persistent allocator pages.
        need(memory.live_tensor_count()==0 and memory.geometry_holds()=={},
             "original public Tensor and extended geometry reclamation")
        need(set(tables["2"])==storage_tokens and set(tables["6"])==hold_tokens,
             "no extra Storage or private hold after complete release")
        need(all(not rows for kind,rows in tables.items()if kind not in("2","6")),
             "all Tensor/Version/Saved/other ownership tables reclaimed")
        need(all(x==0 for x in remainder.values()),"all non-arena live tables reclaimed")
        for index in range(1,next_node):
            node=memory.node(index)
            need(node[25]==0 and node[30]==0 and node[38]==0,
                 "all allocated descriptor public/storage/live flags cleared")
    return dict(descriptor_pages=arenas,descriptor_next_index=next_node,
                persistent_arena_storage=len(storage_tokens),persistent_arena_holds=len(hold_tokens),
                non_arena_live_tables=remainder,full_page_storage_hold_bijection_verified=True)

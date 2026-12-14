#!/usr/bin/env python3
"""Add byte-exact Bool flip opcode 206 while preserving the whole 1907 parent."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
BASE_SHA = "d6da1dcf40c35c5999602da0bfdc67e467f000932d00b2de11cecf32d21737dc"
FALLBACK = "rankn_flip_rawbool_previous_command"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n",re.M)


def need(ok,message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path):
    path=Path(path)
    before=path.stat()
    need(stat.S_ISREG(before.st_mode),"ordinary complete source file")
    raw=path.read_bytes()
    after=path.stat()
    key=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
    need(key(before)==key(after) and len(raw)==before.st_size,"unchanged complete source read")
    return raw


def functions(raw):
    matches=list(FUNCTION.finditer(raw))
    result={m[1].decode():m[0] for m in matches}
    need(len(result)==len(matches)==len(re.findall(rb"^fn ",raw,re.M)),"complete unique function population")
    return result


def once(raw,before,after):
    need(raw.count(before)==1,"one exact source substitution: "+repr(before[:80]))
    return raw.replace(before,after,1)


def rename(raw,old,new):
    return once(raw,("fn "+old+"(").encode(),("fn "+new+"(").encode())


def block_argument(raw,name,argument):
    rows=list(re.finditer(rb"^(block "+name.encode()+rb"\([^\n]*)(\))$",raw,re.M))
    need(len(rows)==1,"one named block signature")
    m=rows[0]
    return once(raw,m[0],m[1]+b","+argument.encode()+m[2])


def derive(base,mode):
    added={"rankn_flip_rawbool_mode":mode}
    store=rename(base["rankn_clone_common_store"],"rankn_clone_common_store","rankn_flip_rawbool_store")
    store=once(store,b"word:u64) ->",b"word:u64,raw:u64) ->")
    for name,arg in (("start","raw:u64"),("offset","of_raw:u64"),("write","wr_raw:u64")):
        store=block_argument(store,name,arg)
    store=once(store,b"offset(s,node,index,word,available)",b"offset(s,node,index,word,available,raw)")
    store=once(store,b"write(of_s,p,of_word,encoded)",b"write(of_s,p,of_word,encoded,of_raw)")
    store=once(store,b"  stored_word:u64 = select(is_bool,normalized,wr_word)\n",
        b"  canonical_word:u64 = select(is_bool,normalized,wr_word)\n"
        b"  raw_copy:bool = compare.ne(wr_raw,normalize_zero)\n"
        b"  stored_word:u64 = select(raw_copy,wr_word,canonical_word)\n")
    added["rankn_flip_rawbool_store"]=store
    fill=rename(base["rankn_flip_fill"],"rankn_flip_fill","rankn_flip_rawbool_fill")
    fill=once(fill,b"  first:u64 = const() {\"value\":0}\n",
        b"  copy_mode:u64 = call(me_s,me_source,me_output,me_action) {\"function\":\"rankn_flip_rawbool_mode\"}\n"
        b"  first:u64 = const() {\"value\":0}\n")
    for name,arg in (("loop","lo_mode:u64"),("offset","of_mode:u64"),("element","el_mode:u64")):
        fill=block_argument(fill,name,arg)
    replacements=(
        (b"loop(me_s,me_output,me_action,me_available,rank,shape,strides,data,count,first)",b"copy_mode"),
        (b"offset(lo_s,lo_output,lo_action,lo_available,lo_rank,lo_shape,lo_strides,lo_data,lo_count,lo_index)",b"lo_mode"),
        (b"element(of_s,of_output,of_action,of_available,of_rank,of_shape,of_strides,of_data,of_count,of_index,encoded)",b"of_mode"),
        (b"loop(el_s,el_output,el_action,el_available,el_rank,el_shape,el_strides,el_data,el_count,next)",b"el_mode"))
    for before,arg in replacements:
        fill=once(fill,before,before[:-1]+b","+arg+b")")
    fill=once(fill,b'call(el_s,el_output,el_index,word) {"function":"rankn_clone_common_store"}',
        b'call(el_s,el_output,el_index,word,el_mode) {"function":"rankn_flip_rawbool_store"}')
    added["rankn_flip_rawbool_fill"]=fill
    tensor=rename(base["rankn_flip_tensor"],"rankn_flip_tensor","rankn_flip_rawbool_tensor")
    need(tensor.count(b'"function":"rankn_flip_admit"')==2,"both original noAD admissions")
    tensor=tensor.replace(b'"function":"rankn_flip_admit"',b'"function":"rankn_views_admit"')
    tensor=once(tensor,b'"function":"rankn_flip_fill"',b'"function":"rankn_flip_rawbool_fill"')
    added["rankn_flip_rawbool_tensor"]=tensor
    command=rename(base["rankn_flip_command"],"rankn_flip_command","rankn_flip_rawbool_command")
    command=once(command,b'"function":"rankn_flip_tensor"',b'"function":"rankn_flip_rawbool_tensor"')
    need(command.count(b'"function":"rankn_flip_emit_response"')==2,"success and refusal response paths")
    command=command.replace(b'"function":"rankn_flip_emit_response"',b'"function":"rankn_flip_rawbool_emit_response"')
    added["rankn_flip_rawbool_command"]=command
    emit=rename(base["rankn_flip_emit_response"],"rankn_flip_emit_response","rankn_flip_rawbool_emit_response")
    added["rankn_flip_rawbool_emit_response"]=once(emit,b'{"value":205}',b'{"value":206}')
    return added


def compose(parent,baseline=None):
    inputs={}
    def capture(path):
        path=Path(path).resolve(strict=True)
        raw=read(path)
        inputs[str(path)]=dict(bytes=len(raw),sha256=sha(raw))
        return raw
    raw=capture(parent)
    if sha(raw)==BASE_SHA:
        base=raw
    else:
        need(baseline is not None,"compatible successors require explicit --baseline 1907 source")
        base=capture(baseline)
        need(sha(base)==BASE_SHA,"fixed complete 1907 baseline")
    original,base_functions=functions(raw),functions(base)
    need(len(base_functions)==1907 and len(original)>=1907,"complete 1907-compatible source")
    need(all(original.get(n)==body for n,body in base_functions.items() if n!="command"),
         "all 1906 original non-router functions remain unchanged")
    original_router=base_functions["command"]
    candidates=[rename(body,n,"command") for n,body in original.items()]
    need(original_router in candidates,"complete original public router retained")
    need(not any(re.search(rb'"value"\s*:\s*206\b',body) for n,body in original.items()
                 if "command" in n or "dispatch" in n),"opcode206 not previously routed")
    added=derive(base_functions,capture(HERE/"mode.hepta"))
    need(not (set(added)|{FALLBACK}).intersection(original),"fresh additive function names")
    for name,body in added.items():
        need(list(functions(body))==[name],"one exact new function body")
        assignments=re.findall(rb"^  ([A-Za-z_][A-Za-z0-9_]*):[A-Za-z0-9_]+ =",body,re.M)
        parameters=[p.split(b":",1)[0] for sig in re.findall(rb"^block \w+\(([^\n]*)\)$",body,re.M)
                    for p in sig.split(b",") if p]
        need(len(assignments+parameters)==len(set(assignments+parameters)),"unique new SSA definitions: "+name)
    flip_router=rename(base_functions["scalar_float_fill_previous_command"],"scalar_float_fill_previous_command","command")
    router=once(flip_router,b'{"value":205}',b'{"value":206}')
    router=once(router,b'"function":"rankn_flip_command"',b'"function":"rankn_flip_rawbool_command"')
    router=once(router,b'"function":"rankn_flip_previous_command"',('"function":"'+FALLBACK+'"').encode())
    previous=rename(original["command"],"command",FALLBACK)
    suffix=previous+b"".join(added.values())
    source=once(raw,original["command"],router)+suffix
    current=functions(source)
    need(set(current)==set(original)|set(added)|{FALLBACK},"exact additive function population")
    need([n for n in original if original[n]!=current[n]]==["command"],"only entry dispatcher changes")
    need(once(source[:-len(suffix)],router,original["command"])==raw,"whole source parent inverse")
    for body in [router,previous,*added.values()]:
        calls=re.findall(rb'\{"function":"([^"]+)"\}',body)
        need(all(n.decode() in current for n in calls),"every new direct call resolves")
    capture(Path(__file__))
    for path,entry in inputs.items():
        value=read(path)
        need(len(value)==entry["bytes"] and sha(value)==entry["sha256"],"all complete inputs unchanged")
    report=dict(schema="heptatorch.rankn-flip-rawbool.source.v2",status="PASS_COMPLETE_SOURCE_INVERSE",
        functions=len(current),parent_functions=len(original),unchanged_parent_functions=len(original)-1,
        changed_parent_functions=["command"],added_functions=[FALLBACK,*added],opcode=206,protocol_version=1,
        parent_source_sha256=sha(raw),baseline_source_sha256=BASE_SHA,source_sha256=sha(source),source_bytes=len(source),
        complete_parent_inverse=True,all_1906_baseline_non_router_functions_unchanged=True,
        dtype_ids=[0,1,2,4,5,6],maximum_rank=64,autograd=False,canonical_bool_only=False,
        bool_copy_mode_evaluated_once=True,parent_native_acceptance_inherited=False,
        native_executed=False,runtime_qualified=False,full_pytorch_rewrite_complete=False,inputs=inputs)
    return source,report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent",type=Path,required=True)
    parser.add_argument("--baseline",type=Path)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    source,report=compose(args.parent,args.baseline)
    args.output.mkdir(parents=True,exist_ok=False)
    (args.output/"aggregate.hepta").write_bytes(source)
    (args.output/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:v for k,v in report.items() if k!="inputs"},sort_keys=True))


if __name__=="__main__":
    main()

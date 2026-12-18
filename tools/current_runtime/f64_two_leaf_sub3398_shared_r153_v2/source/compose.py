#!/usr/bin/env python3
"""Exact-parent F64 two-leaf subtraction source producer; no native or Torch run."""
import argparse,base64,gzip,hashlib,json,re,stat,sys,types
from pathlib import Path
PARENT=dict(bytes=11127081,sha256="a38b5f15071959f8b092a04730012ce0266d1ab084c535908c036c7749305569")
HEADER=b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
CHANGED=("binary","f64binaryad_node_valid","f64binaryad_saved_check","f64binaryad_backward")
ADDED="f64subad_negate_seed"
BOUND={}
AUDIT=dict(process_attempts=0,network_attempts=0)
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path,expected=None):
    path=Path(path).absolute();a=path.lstat()
    need(path.resolve()==path and not path.is_symlink() and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"ordinary complete input "+str(path))
    raw=path.read_bytes();b=path.lstat()
    need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input "+str(path))
    actual=pin(raw);need(expected is None or actual==expected,"whole frozen input "+str(path))
    need(str(path) not in BOUND or BOUND[str(path)]==actual,"source input identity changed")
    BOUND[str(path)]=actual;return raw
def write(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as stream:stream.write(raw)
    need(path.read_bytes()==raw,"whole output readback "+str(path));return pin(raw)
def save(path,value):return write(path,(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
def functions(raw):
    need(raw.startswith(HEADER),"unchanged complete HIA header");result={};offset=len(HEADER)
    for m in re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n",raw,re.M|re.S):
        name=m[1].decode();need(m.start()==offset and name not in result,"contiguous unique complete functions")
        result[name]=m[0];offset=m.end()
    need(offset==len(raw) and HEADER+b"".join(result.values())==raw,"entire HIA source reconstruction");return result
def module(path,name,expected):
    raw=read(path,expected);value=types.ModuleType(name);value.__file__=str(path);sys.modules[name]=value
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__);return value
def audit(event,args):
    if event in ("subprocess.Popen","os.system","os.posix_spawn","os.posix_spawnp"):
        AUDIT["process_attempts"]+=1;raise RuntimeError("source-only producer forbids child execution")
    if event.startswith("socket."):
        AUDIT["network_attempts"]+=1;raise RuntimeError("source-only producer forbids network execution")

SUB_BLOCKS='''block sub_or_multiply(sub_route_s:mutbuf,sub_route_node:u64,sub_route_gradient:u64,sub_route_retain:u64,sub_route_left:u64,sub_route_right:u64,sub_route_operation:u64)
  sub_route_two:u64 = const() {"value":2}
  sub_route_selected:bool = compare.eq(sub_route_operation,sub_route_two)
  branch sub_route_selected sub_negate(sub_route_s,sub_route_node,sub_route_gradient,sub_route_retain,sub_route_left,sub_route_right) mul_left(sub_route_s,sub_route_node,sub_route_gradient,sub_route_retain,sub_route_left,sub_route_right)
block sub_negate(sub_negate_s:mutbuf,sub_negate_node:u64,sub_negate_gradient:u64,sub_negate_retain:u64,sub_negate_left:u64,sub_negate_right:u64)
  sub_negate_six:u64 = const() {"value":6}
  sub_negate_y:u64 = call(sub_negate_s,sub_negate_six,sub_negate_gradient) {"function":"f64subad_negate_seed"}
  sub_negate_zero:u64 = const() {"value":0}
  sub_negate_ok:bool = compare.ne(sub_negate_y,sub_negate_zero)
  branch sub_negate_ok sub_kind(sub_negate_s,sub_negate_node,sub_negate_gradient,sub_negate_retain,sub_negate_left,sub_negate_right,sub_negate_y) zero()
block sub_kind(sub_kind_s:mutbuf,sub_kind_node:u64,sub_kind_gradient:u64,sub_kind_retain:u64,sub_kind_left:u64,sub_kind_right:u64,sub_kind_negative:u64)
  sub_kind_shared:bool = compare.eq(sub_kind_left,sub_kind_right)
  branch sub_kind_shared sub_shared(sub_kind_s,sub_kind_node,sub_kind_gradient,sub_kind_retain,sub_kind_left,sub_kind_negative) sub_left(sub_kind_s,sub_kind_node,sub_kind_gradient,sub_kind_retain,sub_kind_left,sub_kind_right,sub_kind_negative)
block sub_shared(sub_shared_s:mutbuf,sub_shared_node:u64,sub_shared_gradient:u64,sub_shared_retain:u64,sub_shared_left:u64,sub_shared_negative:u64)
  sub_shared_one:u64 = const() {"value":1}
  sub_shared_sum:u64 = call(sub_shared_s,sub_shared_one,sub_shared_negative,sub_shared_gradient) {"function":"f64binaryad_add_tensor"}
  sub_shared_zero:u64 = const() {"value":0}
  sub_shared_ok:bool = compare.ne(sub_shared_sum,sub_shared_zero)
  branch sub_shared_ok shared_leaf(sub_shared_s,sub_shared_node,sub_shared_retain,sub_shared_left,sub_shared_sum) zero()
block sub_left(sub_left_s:mutbuf,sub_left_node:u64,sub_left_gradient:u64,sub_left_retain:u64,sub_left_left:u64,sub_left_right:u64,sub_left_negative:u64)
  sub_left_done:u64 = call(sub_left_s,sub_left_left,sub_left_gradient) {"function":"f64binaryad_add_leaf"}
  sub_left_one:u64 = const() {"value":1}
  sub_left_ok:bool = compare.eq(sub_left_done,sub_left_one)
  branch sub_left_ok sub_right(sub_left_s,sub_left_node,sub_left_retain,sub_left_right,sub_left_negative) zero()
block sub_right(sub_right_s:mutbuf,sub_right_node:u64,sub_right_retain:u64,sub_right_right:u64,sub_right_negative:u64)
  sub_right_done:u64 = call(sub_right_s,sub_right_right,sub_right_negative) {"function":"f64binaryad_computed_leaf"}
  sub_right_one:u64 = const() {"value":1}
  sub_right_ok:bool = compare.eq(sub_right_done,sub_right_one)
  branch sub_right_ok release(sub_right_s,sub_right_node,sub_right_retain) zero()
'''

def derive(original):
    current=dict(original);proofs={}
    def edit(name,before,after):
        old=current[name].decode();need(before!=after and old.count(before)==1,"one complete source edit "+name)
        new=old.replace(before,after,1)
        need(new.count(after)==1 and new.replace(after,before,1)==old,"one exact inverse edit "+name)
        current[name]=new.encode();proofs.setdefault(name,[]).append(dict(before=before,after=after,count=1))
    edit("binary",'  v13:bool = bool.or(v10,v12)\n',
         '  sub_two:u64 = const() {"value":2}\n  sub_selected:bool = compare.eq(kind_operation,sub_two)\n  sub_addmul:bool = bool.or(v10,v12)\n  v13:bool = bool.or(sub_addmul,sub_selected)\n')
    edit("binary",'  v47:u64 = const() {"value":1}\n  v48:bool = compare.eq(compute_operation,v47)\n',
         '  v47:u64 = const() {"value":2}\n  v48:bool = compare.le(compute_operation,v47)\n')
    edit("f64binaryad_node_valid",'  v213:bool = bool.or(v210,v212)\n',
         '  sub_node_two:u64 = const() {"value":2}\n  sub_node_selected:bool = compare.eq(v206,sub_node_two)\n  sub_node_addmul:bool = bool.or(v210,v212)\n  v213:bool = bool.or(sub_node_addmul,sub_node_selected)\n')
    edit("f64binaryad_node_valid",'  v322:u64 = const() {"value":1}\n  v323:bool = compare.eq(saved_op,v322)\n',
         '  v322:u64 = const() {"value":3}\n  v323:bool = compare.ne(saved_op,v322)\n')
    edit("f64binaryad_saved_check",'  v8:u64 = const() {"value":1}\n  v9:bool = compare.eq(v7,v8)\n',
         '  v8:u64 = const() {"value":3}\n  v9:bool = compare.ne(v7,v8)\n')
    edit("f64binaryad_backward",
         '  branch v43 add(operation_s,operation_node,operation_gradient,operation_retain,v38,v41) mul_left(operation_s,operation_node,operation_gradient,operation_retain,v38,v41)\n',
         '  branch v43 add(operation_s,operation_node,operation_gradient,operation_retain,v38,v41) sub_or_multiply(operation_s,operation_node,operation_gradient,operation_retain,v38,v41,v35)\n')
    boundary='block add(add_s:mutbuf,add_node:u64,add_gradient:u64,add_retain:u64,add_left:u64,add_right:u64)\n'
    edit("f64binaryad_backward",boundary,SUB_BLOCKS+boundary)
    need(ADDED not in original,"one new helper");current[ADDED]=original["wide_neg_tensor"]
    edit(ADDED,'fn wide_neg_tensor(','fn '+ADDED+'(')
    edit(ADDED,'  requires_grad2:bool = compare.ne(grad2,zero2)\n',
         '  sub_seed_limit:u64 = const() {"value":1}\n  requires_grad2:bool = compare.gt(grad2,sub_seed_limit)\n')
    report={}
    for name,edits in proofs.items():
        basis=original["wide_neg_tensor" if name==ADDED else name];inverse=current[name].decode()
        for change in reversed(edits):
            need(inverse.count(change["after"])==change["count"],"whole inverse count "+name)
            inverse=inverse.replace(change["after"],change["before"])
        need(inverse.encode()==basis,"every original function byte restored "+name)
        report[name]=dict(original=pin(basis),effective=pin(current[name]),edits=edits,original_text=basis.decode(),effective_text=current[name].decode(),complete_inverse=True,added=name==ADDED)
    need(set(proofs)==set(CHANGED)|{ADDED},"only four existing bodies and one new helper")
    need([n for n in original if original[n]!=current[n]]==[n for n in original if n in CHANGED],"all3393 other complete parent functions unchanged")
    return current,report

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated checked source admission")
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--config",type=Path,required=True);p.add_argument("--config-sha256",required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    config_raw=read(a.config);need(pin(config_raw)["sha256"]==a.config_sha256,"entire frozen producer configuration")
    c=json.loads(config_raw);here=Path(__file__).resolve().parent;read(Path(__file__).resolve(),c["producer"])
    need(c["schema"]=="heptatorch.f64-two-leaf-subtraction.source-config.r152.v1","separate HIA candidate scope")
    for name,wanted in c["files"].items():
        need(not Path(name).is_absolute() and ".." not in Path(name).parts,"bounded source input member");read(here/name,wanted)
    source_raw=read(Path(c["parent_path"]),PARENT);old=functions(source_raw);need(len(old)==3397,"complete frozen a38 parent")
    sys.addaudithook(audit);current,inverses=derive(old);result_raw=HEADER+b"".join(current.values())
    parsed_current=functions(result_raw)
    need(len(parsed_current)==3398 and list(parsed_current)==[*old,ADDED],"one complete isolated3398 candidate")
    restored=HEADER+b"".join(inverses[n]["original_text"].encode() if n in CHANGED else current[n] for n in old)
    need(restored==source_raw,"every original parent byte restored")
    def gate(filename,name):return module(here/"gates"/filename,name,c["files"]["gates/"+filename])
    S=gate("basis-source-checker.py","sub_r152_original_ssa");A=gate("basis-call-checker.py","sub_r152_original_calls")
    P=gate("basis-dense-parser.py","sub_r152_original_parser");V=gate("basis-ssa-slot-checker.py","sub_r152_original_slots")
    provenance=[]
    for name,body in current.items():
        S.check_function(name,body);highest=V.highest_slot(body);need(highest<=2047,"original native slot bound "+name)
        provenance.append(dict(function=name,before=pin(old[name]) if name in old else None,after=pin(body),changed=name not in old or body!=old[name],highest_ssa_slot=highest))
    parsed=P.parse_source(result_raw)
    need(parsed["definitions"]==current and not parsed["imports"] and not parsed["exports"],"whole original standalone dense parser")
    calls=A.check_calls({n:b.decode() for n,b in old.items()},{n:b.decode() for n,b in current.items()})
    new_calls=set(x.decode() for x in re.findall(rb'\{"function":"([A-Za-z_][A-Za-z0-9_]*)"\}',current[ADDED]))
    need(new_calls<=set(old) and all(current[n]==old[n] for n in new_calls),"all new negation helper callees unchanged")
    for n in ("record_body","ranknmmad3128_previous_tensor_row_release","ranknmmad3128_previous_dtype_original_graph_node_release"):
        need(current[n]==old[n],"original complete two-edge recording and graph release "+n)
    out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
    inverse_pin=save(out/"whole-function-inverses.json",inverses);provenance_pin=save(out/"function-provenance.json",provenance)
    source_pin=write(out/"aggregate.hepta",result_raw);archive=gzip.compress(result_raw,compresslevel=9,mtime=0)
    need(gzip.decompress(archive)==result_raw,"whole candidate archive round trip")
    archive_pin=write(out/"aggregate.hepta.gz.b64",base64.b64encode(archive)+b"\n")
    for path,wanted in list(BOUND.items()):need(pin(read(Path(path)))==wanted,"all source inputs reread unchanged")
    need(AUDIT==dict(process_attempts=0,network_attempts=0),"no source-stage execution or network")
    result=dict(schema="heptatorch.f64-two-leaf-subtraction.source-admission.r152.v1",status="PASS_FULL3398_SOURCE_AND_COMPLETE_PARENT_INVERSE",
        parent=PARENT,source=source_pin,parent_functions=3397,functions=3398,changed_functions=list(CHANGED),added_functions=[ADDED],unchanged_parent_functions=3393,
        whole_parent_inverse_exact=True,whole_function_inverses=inverse_pin,function_provenance=provenance_pin,all_original_SSA_function_checks=3398,
        highest_SSA_slot=max(row["highest_ssa_slot"] for row in provenance),original_call_ABI_and_DAG=calls,strict_original_parser={k:parsed[k] for k in ("functions","blocks","instructions")},
        new_helper_from_complete_original_wide_negation=True,no_new_primitive_opcode=True,source_archive=dict(base64=archive_pin,gzip=pin(archive),source=source_pin),
        input_domain=dict(dtype=4,both_requires_grad=True,same_shape=True,leaf_only=True,maximum_rank=4,maximum_numel=256,prior_full_leaf_admission_unchanged=True),
        source_contracts=c["contract_provenance"],inputs=BOUND,all_inputs_unchanged=True,audit=AUDIT,native_compilation_executed=False,native_executed=False,Torch_executed=False,
        numerical_qualification_transferred=False,default_runtime_promoted=False,full_pytorch_rewrite_complete=False,
        remaining="Actual fixed-compiler paired cold and full original-observer/reference differential validation, including shared-leaf gradient metadata, are still required.")
    save(out/"source-admission.json",result)
    print(json.dumps({k:result[k] for k in ("status","source","functions","changed_functions","added_functions")}),flush=True)

if __name__=="__main__":main()

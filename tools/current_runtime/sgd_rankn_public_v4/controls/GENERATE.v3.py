#!/usr/bin/env python3
"""Derive an isolated public 61130/version-4 rank-N SGD source candidate.

No compiler, linker, native executable, Torch, Owner transaction host, registry,
SOURCE grant or qualification is invoked. Original 61130 versions 1/2/3 remain
complete immutable bodies under the unchanged fallback dispatch.
"""
import argparse, hashlib, importlib.util, json, pathlib, re, resource, signal, time
PIN_RUNTIME=(15674964,"6e6f5e92532f2b72526d09a9d60b9f11d1323ba1d2bb311ebe482f14aa40defd")
PIN_HELPERS={
 "CUSTOM_HELPERS_FIRST.hepta":(7174,"1a719bffd34966a190fa7c48f41b4f1609c64b26844d5a1cc2a02d85aaa2b04f"),
 "CUSTOM_HELPERS_SECOND.hepta":(9636,"4f62c8eb0d59b080a784e30666a56fc56e1d0e7e4c91cebaf641691a70e7ec8d"),
 "CUSTOM_HELPERS_THIRD.hepta":(547,"94905d8c71bcce566439d98886ab7c89586a84e0f40bed0d35c8162f0b0d34a9")}
PIN_VM=(7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c")
CLONES={
 "r43_sgd_pair_valid_v2":"r56_sgd_rankn_pair_valid_v4",
 "r43_sgd_fill_v2":"r56_sgd_rankn_fill_v4",
 "r43_sgd_scale_tensor_v2":"r56_sgd_rankn_scale_tensor_v4",
 "r43_sgd_add_new_v2":"r56_sgd_rankn_add_new_v4",
 "r43_sgd_add_tensor_v2":"r56_sgd_rankn_add_tensor_v4",
 "r43_sgd_step_v2":"r56_sgd_rankn_step_v4",
 "r43_sgd_command_v3":"r56_sgd_rankn_command_v4",
 "publish_tensor":"r56_sgd_rankn_publish_tensor_v4",
 "retained_publish_original":"r56_sgd_rankn_retained_publish_v4",
 "r43_sgd_dispose_v2":"r56_sgd_rankn_dispose_v4"}
CALLEES={**CLONES,
 "r43_sgd_node_valid_v2":"r56_sgd_rankn_node_valid_v4",
 "r43_sgd_store_v2":"r56_sgd_rankn_store_v4",
 "r43_sgd_make_v2":"r56_sgd_rankn_make_v4",
 "tget":"r56_sgd_rankn_get_v4",
 "optimizer_effective_pointwise_layout":"r56_sgd_rankn_pointwise_layout_v4",
 "integer_inplace_overlap":"r56_sgd_rankn_overlap_v4",
 "incoming_same_shape":"u1555_rankn_typed_view_vjp_same_shape",
 "valid":"r56_sgd_rankn_publish_valid_v4",
 "drop_tensor":"rankn_drop_tensor"}
PATTERN=re.compile(rb"^fn (\w+)\([^\n]*\) -> [\s\S]*?^end\n",re.M)
PREFIX='''block rankn_dispatch(v4r:readbuf,v4o:mutbuf,v4s:mutbuf,v4rec:u64,v4at:u64)
  v4width:u64 = const() {"value":8}
  v4version_at:u64 = int.add.wrap(v4rec,v4width)
  v4version:u64 = call(v4r,v4version_at) {"function":"getr"}
  v4four:u64 = const() {"value":4}
  v4selected:bool = compare.eq(v4version,v4four)
  branch v4selected rankn_selected(v4r,v4o,v4s,v4rec,v4at) semantic_dispatch(v4r,v4o,v4s,v4rec,v4at)
block rankn_selected(v4sr:readbuf,v4so:mutbuf,v4ss:mutbuf,v4srec:u64,v4sat:u64)
  v4reply:u64 = call(v4sr,v4so,v4ss,v4srec,v4sat) {"function":"r56_sgd_rankn_command_v4"}
  ret(v4reply)
'''
def need(condition,label):
    if not condition: raise AssertionError(label)
def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
      git_blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())
def read_fixed(path,expected):
    raw=path.read_bytes()
    need((len(raw),hashlib.sha256(raw).hexdigest())==expected,"fixed whole input "+str(path))
    return raw
def enc(value):
    return (json.dumps(value,sort_keys=True,indent=2,ensure_ascii=True)+"\n").encode()
def functions(raw):
    found=list(PATTERN.finditer(raw))
    result={m[1].decode():m[0].decode() for m in found}
    need(len(result)==len(found),"unique complete functions")
    return result
def signature(text):
    return text.splitlines()[0].split(" effects(")[0].split("(",1)[1]
def validate_typed(parsed,all_signatures):
    details=[]
    def compatible(got,want): return got==want or (got=="mutbuf" and want=="readbuf")
    for name,f in parsed.items():
        need(len(f["params"])<=16 and len(f["returns"])<=3,"original signature caps")
        need(len(f["blocks"])<=256,"original per-function block cap")
        need(f["entry"] in f["blocks"],"entry exists")
        need([t for _,t in f["params"]]==[t for _,t in f["blocks"][f["entry"]]["params"]],"entry ABI types")
        operations=0;terminators=0;calls=[]
        for label,b in f["blocks"].items():
            need(len(b["params"])<=16,"original block parameter cap")
            scope=dict(b["params"])
            need(len(scope)==len(b["params"]),"unique block parameters")
            need(b["code"] and b["code"][-1][0] in ("jump","branch","ret"),"block terminator")
            def types(ns):
                need(all(n in scope for n in ns),"SSA definition before use")
                return [scope[n] for n in ns]
            def edge(target,ns):
                need(target in f["blocks"],"edge target")
                wanted=[t for _,t in f["blocks"][target]["params"]]
                got=types(ns)
                need(len(got)==len(wanted) and all(compatible(x,y) for x,y in zip(got,wanted)),"typed edge")
            for position,inst in enumerate(b["code"]):
                k=inst[0]
                if k in ("jump","branch","ret"):
                    terminators+=1
                    need(position==len(b["code"])-1,"single final terminator")
                    if k=="jump": edge(inst[1],inst[2])
                    elif k=="branch":
                        need(types([inst[1]])==["bool"],"boolean branch")
                        edge(inst[2],inst[3]);edge(inst[4],inst[5])
                    else:
                        need(types(inst[1])==f["returns"],"typed result")
                    continue
                operations+=1
                _,outs,op,ns,attr=inst
                got=types(ns);wanted=None
                if op=="call":
                    callee=attr["function"];need(callee in all_signatures,"closed typed call")
                    cp,cr=all_signatures[callee]
                    need(len(got)==len(cp) and all(compatible(x,y) for x,y in zip(got,cp)),"callee ABI")
                    wanted=cr;calls.append(callee)
                elif op=="const":
                    need(not got and len(outs)==1,"constant arity")
                    kind=outs[0][1];value=attr["value"]
                    if kind=="bool":need(type(value) is bool,"boolean const")
                    else:need(type(value) is int and 0<=value<(1<<(64 if kind=="usize" else int(kind[1:]))),"integer const")
                    wanted=[kind]
                elif op.startswith("compare."):
                    need(len(got)==2 and got[0]==got[1],"comparison operands");wanted=["bool"]
                elif op.startswith("bool."):
                    need(all(t=="bool" for t in got),"boolean operands");wanted=["bool"]
                elif op=="select":
                    need(len(got)==3 and got[0]=="bool" and got[1]==got[2],"select operands");wanted=[got[1]]
                elif op=="int.cast":
                    need(len(got)==1 and len(outs)==1 and attr=={"mode":"wrap"},"cast");wanted=[outs[0][1]]
                elif op.startswith(("int.","bit.")):
                    need(len(got)==2 and got[0]==got[1] and got[0] in ("u8","u32","u64","usize"),"integer operands");wanted=[got[0]]
                elif op=="buffer.len":
                    need(len(got)==1 and got[0] in ("mutbuf","readbuf"),"buffer length");wanted=["usize"]
                else:raise AssertionError("unreviewed new operation "+op)
                need([t for _,t in outs]==wanted,"typed operation result")
                for n,t in outs:
                    need(n not in scope,"single SSA definition");scope[n]=t
        details.append(dict(function=name,blocks=len(f["blocks"]),assignment_instructions=operations,
          terminators=terminators,calls=calls))
    return details
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--runtime",type=pathlib.Path,required=True)
    ap.add_argument("--controls",type=pathlib.Path,required=True)
    ap.add_argument("--vm",type=pathlib.Path,required=True)
    ap.add_argument("--output",type=pathlib.Path,required=True)
    a=ap.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU,(90,90))
    resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
    signal.alarm(120);started=time.monotonic()
    raw=read_fixed(a.runtime,PIN_RUNTIME)
    original=functions(raw);need(len(original)==4483,"complete original 4483")
    vmraw=read_fixed(a.vm,PIN_VM)
    spec=importlib.util.spec_from_file_location("fixed_original_source_vm",a.vm)
    VM=importlib.util.module_from_spec(spec);spec.loader.exec_module(VM)
    custom_parts=[read_fixed(a.controls/name,expected) for name,expected in PIN_HELPERS.items()]
    custom=functions(b"\n".join(custom_parts));need(len(custom)==8,"eight custom functions")
    need(not(set(custom)&set(original)),"new names absent")
    derived={};relations=[]
    for old,new in CLONES.items():
        before=original[old]
        after=before.replace("fn "+old+"(","fn "+new+"(",1)
        edits=[dict(before="fn "+old+"(",after="fn "+new+"(",count=1)]
        for frm,to in CALLEES.items():
            old_call='"function":"'+frm+'"';new_call='"function":"'+to+'"'
            count=after.count(old_call)
            if count:
                after=after.replace(old_call,new_call)
                edits.append(dict(before=old_call,after=new_call,count=count))
        if old=="r43_sgd_command_v3":
            for variable in ("x39","x125"):
                frm='  '+variable+':u64 = const() {"value":3}'
                to='  '+variable+':u64 = const() {"value":4}'
                need(after.count(frm)==1,"two exact mode words")
                after=after.replace(frm,to)
                edits.append(dict(before=frm,after=to,count=1))
        inverse=after
        for e in reversed(edits):
            need(inverse.count(e["after"])==e["count"],"complete clone inverse count")
            inverse=inverse.replace(e["after"],e["before"])
        need(inverse==before,"complete clone inverse bytes")
        need(signature(before)==signature(after),"clone original ABI")
        derived[new]=after
        relations.append(dict(parent=old,candidate=new,before=before,after=after,
          edits=edits,whole_inverse_equal=True,before_pin=pin(before.encode()),after_pin=pin(after.encode())))
    public_name="sgd_scalar64_command_v1";public_before=original[public_name]
    need(public_before.count("entry(semantic_dispatch)")==1,"original public entry")
    head,rest=public_before.split("\n",1)
    public_after=head.replace("entry(semantic_dispatch)","entry(rankn_dispatch)")+"\n"+PREFIX+rest
    need(public_after.replace(PREFIX,"",1).replace("entry(rankn_dispatch)","entry(semantic_dispatch)",1)==public_before,"full public dispatch inverse")
    need(signature(public_before)==signature(public_after),"original public ABI")
    relation_public=dict(function=public_name,before=public_before,after=public_after,prefix=PREFIX,
      before_pin=pin(public_before.encode()),after_pin=pin(public_after.encode()),
      whole_inverse_equal=True,old_fallback_complete_bytes_equal=True)
    all_new={**custom,**derived};need(len(all_new)==18 and not(set(all_new)&set(original)),"eighteen distinct additions")
    changed=dict(original);changed[public_name]=public_after;changed.update(all_new)
    parsed={n:VM.parse(t) for n,t in {public_name:public_after,**all_new}.items()}
    signatures={}
    for n,t in changed.items():
        h=VM.HEAD.fullmatch(t.splitlines()[0]);need(h is not None,"full signature")
        signatures[n]=([x.split(":")[1] for x in VM.args(h[2])],VM.args(h[3]))
    typed=validate_typed(parsed,signatures)
    candidate=raw.replace(public_before.encode(),public_after.encode(),1)+b"\n"+b"\n".join(t.encode() for t in all_new.values())
    actual=functions(candidate);need(actual==changed and len(actual)==4501,"full runtime candidate")
    suffix=b"\n"+b"\n".join(t.encode() for t in all_new.values())
    need(candidate.endswith(suffix),"exact appended additions")
    recovered=candidate[:-len(suffix)].replace(public_after.encode(),public_before.encode(),1)
    need(recovered==raw,"entire source inverse")
    before_external=set(re.findall(r'"function":"(\w+)"',raw.decode()))-set(original)
    after_external=set(re.findall(r'"function":"(\w+)"',candidate.decode()))-set(changed)
    need(before_external==after_external,"no new external cuts")
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/"runtime.candidate.hepta").write_bytes(candidate)
    (a.output/"NEW_FUNCTIONS.hepta").write_bytes(b"\n".join(t.encode() for t in all_new.values()))
    (a.output/"FULL_RELATIONS.json").write_bytes(enc(dict(clones=relations,public=relation_public,
      custom={n:dict(source=t,pin=pin(t.encode())) for n,t in custom.items()})))
    (a.output/"TYPED_SSA.json").write_bytes(enc(typed))
    for name in set(CLONES)|set(CALLEES)|{public_name,"rankn_i64_default_equal","rankn_make_descriptor",
        "rankn_f32_binary_layout","rankn_f64_binary_layout","rankn_i64_binary_strides",
        "u1555_rankn_typed_view_vjp_nonoverlap","u1524_rankn_fill_address"}:
        if name in original:
            d=a.output/"original-complete-bodies";d.mkdir(exist_ok=True)
            (d/(name+".hepta")).write_text(original[name])
    report=dict(schema="heptatorch.public61130.rankn-v4.source-derivation.v3",
      status="PASS_SOURCE_DERIVATION_AND_NEW_TYPED_SSA_ONLY",before=pin(raw),after=pin(candidate),
      original_functions=4483,unchanged_original_complete_bodies=4482,changed_original_complete_bodies=[public_name],
      new_functions=sorted(all_new),candidate_functions=4501,original_public_ABI=True,
      original_versions_1_2_3_fallback_complete_bytes_equal=True,whole_source_inverse_equal=True,
      original_external_callees=sorted(before_external),new_external_callees=[],
      model_executed=False,native_executed=False,Torch_executed=False,
      Owner_transaction_executed=False,full_SOURCE_admission=False,Core_gate_grant_issued=False,
      new_declaration_qualification=False,global_default_qualifications=0,
      explicit_R53_current110_same_nonadditive_qualifications=2,
      resource_observed=dict(CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),AS=list(resource.getrlimit(resource.RLIMIT_AS))),
      elapsed_seconds=time.monotonic()-started)
    (a.output/"REPORT.json").write_bytes(enc(report))
    signal.alarm(0);print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()

#!/usr/bin/env python3
"""Derive caught-error control flow from complete fixed parent functions."""
import hashlib

def identity(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def need(condition,message):
    if not condition:raise ValueError(message)

def derived(before):
    changed={};added={};records=[]
    def make(source,target,calls=(),patches=(),replacement=False):
        old=before[source];body=old;edits=[]
        def patch(a,b,reason,count=1):
            nonlocal body
            if isinstance(a,str):a=a.encode()
            if isinstance(b,str):b=b.encode()
            need(body.count(a)==count,"exact inherited edit count: "+source+" / "+reason)
            body=body.replace(a,b)
            edits.append((a,b,reason,count))
        if source!=target:patch("fn "+source+"(","fn "+target+"(","complete function rename")
        for source_call,target_call,count in calls:
            patch('{"function":"'+source_call+'"}','{"function":"'+target_call+'"}',
                  "call "+source_call+" -> "+target_call,count)
        for a,b,reason in patches:patch(a,b,reason)
        inverse=body
        for a,b,reason,count in reversed(edits):
            need(inverse.count(b)==count,"unique derived inverse: "+target+" / "+reason)
            inverse=inverse.replace(b,a)
        need(inverse==old,"complete inherited function inverse: "+target)
        (changed if replacement else added)[target]=body
        records.append(dict(source_function=source,target_function=target,parent=identity(old),
            result=identity(body),complete_function_inverse=True,
            edits=[dict(reason=r,count=n,removed=identity(a),added=identity(b)) for a,b,r,n in edits]))
    make("tosgd_occurrence","tosgd_try_occurrence",[
        ("tosgd_wd_previous_occurrence","tosgd_try_max_router",1),
        ("tosgd_wd_occurrence","tosgd_try_wd_occurrence",1)])
    make("tosgd_wd_previous_occurrence","tosgd_try_max_router",[
        ("tosgd_max_previous_occurrence","tosgd_try_plain_occurrence",1),
        ("tosgd_max_occurrence","tosgd_try_max_occurrence",1)])
    make("tosgd_max_previous_occurrence","tosgd_try_plain_occurrence",[
        ("tsgd229_update","tosgd_try_update",3)])
    make("tosgd_max_occurrence","tosgd_try_max_occurrence",[
        ("tsgd229_update","tosgd_try_update",3),
        ("tosgd_max_finish_update","tosgd_try_finish_update",3)])
    weight_header="block ok65(b65:mutbuf,b66:u64,b67:u64,b68:u64,b69:u64,b70:u64)\n"
    weight_guard="""block ok65(cw0:mutbuf,cw1:u64,cw2:u64,cw3:u64,cw4:u64,cw5:u64)
  cw6:u64 = const() {"value":4294967295}
  cw7:bool = compare.eq(cw5,cw6)
  branch cw7 captured_weight_error() captured_gradient_body(cw0,cw1,cw2,cw3,cw4,cw5)
block captured_weight_error()
  cw8:u64 = const() {"value":2}
  ret(cw8)
block captured_gradient_body(b65:mutbuf,b66:u64,b67:u64,b68:u64,b69:u64,b70:u64)
"""
    make("tosgd_wd_occurrence","tosgd_try_wd_occurrence",[
        ("tsgd229_update","tosgd_try_update",3),
        ("tosgd_max_finish_update","tosgd_try_finish_update",3),
        ("tosgd_wd_gradient","tosgd_try_weight_gradient",1)],
        [(weight_header,weight_guard,"catch strict weight-decay alpha before momentum")])
    make("tosgd_step","tosgd_try_step",[("tosgd_step_execute","tosgd_try_step_execute",1)])

    branch="  branch v199 b21(v174) b22(v174,v176,v177,v178,v179,v180,v181,v182,v183)\n"
    caught_branch="  branch v199 b21(v174) captured_outcome(v174,v176,v177,v178,v179,v180,v181,v182,v183,v197)\n"
    outcome="""block captured_outcome(cs0:mutbuf,cs1:u64,cs2:u64,cs3:u64,cs4:u64,cs5:u64,cs6:u64,cs7:u64,cs8:u64,cs9:u64)
  cs10:u64 = const() {"value":1}
  cs11:bool = compare.eq(cs9,cs10)
  branch cs11 b22(cs0,cs1,cs2,cs3,cs4,cs5,cs6,cs7,cs8) captured_group_error(cs0,cs6,cs4,cs5,cs3,cs8,cs9)
block captured_group_error(cs12:mutbuf,cs13:u64,cs14:u64,cs15:u64,cs16:u64,cs17:u64,cs18:u64)
  cs19:u64 = call(cs12,cs13,cs14,cs15,cs16,cs17,cs18) {"function":"tosgd_try_catch_group"}
  ret(cs19)
"""
    make("tosgd_step_execute","tosgd_try_step_execute",
        [("tosgd_occurrence","tosgd_try_occurrence",1)],
        [(branch,caught_branch,"distinguish occurrence success from captured exception"),
         ("end\n",outcome+"end\n","release only failed-group newly-created momentum and plan")])
    drop_old='  v131:u64 = call(v117,v127,v130) {"function":"tosgd_private_tensor_release"}\n'
    drop_new='  v131:u64 = call(v117,v127,v130) {"function":"tosgd_try_release_optional"}\n'
    make("tosgd_drop","tosgd_drop",patches=[
        (drop_old,drop_new,"empty state has no momentum hold; retain original state-key parameter release")],
        replacement=True)
    audit_header="block b33(v411:mutbuf,v413:u64,v416:u64,v417:u64,v418:u64,v419:u64,v420:u64)\n"
    audit_guard="""block b33(ce0:mutbuf,ce1:u64,ce2:u64,ce3:u64,ce4:u64,ce5:u64,ce6:u64)
  ce7:u64 = const() {"value":32}
  ce8:u64 = int.add.wrap(ce6,ce7)
  ce9:u64 = call(ce0,ce8) {"function":"getw"}
  ce10:u64 = const() {"value":40}
  ce11:u64 = int.add.wrap(ce6,ce10)
  ce12:u64 = call(ce0,ce11) {"function":"getw"}
  ce13:u64 = const() {"value":0}
  ce14:bool = compare.eq(ce9,ce13)
  ce15:bool = compare.eq(ce12,ce13)
  ce16:bool = bool.and(ce14,ce15)
  branch ce16 captured_empty_state(ce0,ce1,ce2,ce3,ce5) captured_nonempty_state(ce0,ce1,ce2,ce3,ce4,ce5,ce6)
block captured_empty_state(ce17:mutbuf,ce18:u64,ce19:u64,ce20:u64,ce21:u64)
  ce22:u64 = call(ce17,ce19,ce20) {"function":"tosgd_audit_reference"}
  ce23:u64 = const() {"value":0}
  ce24:bool = compare.eq(ce22,ce23)
  branch ce24 b54(ce17,ce18,ce21) b3(ce17)
block captured_nonempty_state(v411:mutbuf,v413:u64,v416:u64,v417:u64,v418:u64,v419:u64,v420:u64)
"""
    make("tosgd_audit_entry","tosgd_audit_entry",patches=[
        (audit_header,audit_guard,"audit a canonical empty state key with its actual retained parameter")],
        replacement=True)
    return changed,added,records

def main():
    import argparse,importlib.util
    from pathlib import Path
    parser=argparse.ArgumentParser();parser.add_argument("--parent",required=True,type=Path)
    parser.add_argument("--output",required=True,type=Path);args=parser.parse_args()
    parent=args.parent.read_bytes()
    need(identity(parent)["sha256"]=="aedf15d0d485c431c109626d98490045dc1634cc181ba2a7f2c1244c7cb1e5ad",
         "fixed strict-alpha 2278 parent")
    support=Path(__file__).resolve().parent.parent/"typed_owned_sgd_v1"/"compose.py"
    need(identity(support.read_bytes())["sha256"]=="2b50371656b50df83e5010e1368ed1470f38b18f41ec590fe8b3aea84f942fb4",
         "fixed complete-function parser")
    spec=importlib.util.spec_from_file_location("captured_derivation_parser",support)
    check=importlib.util.module_from_spec(spec);spec.loader.exec_module(check)
    changes,kernels,records=derived(check.functions(parent,True))
    need(args.parent.read_bytes()==parent,"parent unchanged during derivation")
    args.output.mkdir(parents=True,exist_ok=True)
    (args.output/"derived-changes.hepta").write_bytes(b"".join(changes.values()))
    (args.output/"derived-kernels.hepta").write_bytes(b"".join(kernels.values()))
    print({"changed":len(changes),"added":len(kernels),"complete_function_inverses":len(records)})
if __name__=="__main__":main()

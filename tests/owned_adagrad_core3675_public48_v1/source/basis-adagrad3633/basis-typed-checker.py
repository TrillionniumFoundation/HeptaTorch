#!/usr/bin/env python3
"""Compose actual owned CPU F32 AMSGrad HIA onto the exact 3410 parent.

This program transforms source text only; no Python optimizer executes here.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARENT = {"bytes": 11156613, "sha256": "b1374c5f5a8f46588e9cbcc7e49e26a5e9f7ac24cb927cf776574b2024758b60"}
FUNCTION = re.compile(r"^(fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]* entry\([A-Za-z_][A-Za-z_0-9]*\)\n.*?^end\n)", re.M | re.S)
def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def functions(text):
    items=FUNCTION.findall(text)
    result={name:body for body,name in items}
    assert len(items)==len(result), "duplicate function"
    return result
def once(text,before,after):
    assert text.count(before)==1,(before,text.count(before))
    return text.replace(before,after,1)
def rename(body,before,after):
    return once(body,"fn "+before+"(","fn "+after+"(")

def compose(parent):
    raw=parent.read_bytes()
    assert pin(raw)==PARENT, "entire fixed current parent"
    text=raw.decode("utf-8")
    original=functions(text)
    assert len(original)==3410
    rows=json.loads((HERE/"patches.json").read_text())
    changed=dict(original)
    for row in rows:
        changed[row["name"]]=once(changed[row["name"]],row["before"],row["after"])
    derived={}
    init=rename(original["owned_adam_initialize"],"owned_adam_initialize","owned_amsgrad_initialize4")
    init=once(init,'  v72:u64 = const() {"value":14}','  v72:u64 = const() {"value":30}')
    init=once(init,"block b10(v63:mutbuf,v64:u64,v66:u64,v67:u64,v68:u64)",
"""block b10(ams_w:mutbuf,ams_key:u64,ams_step:u64,ams_average:u64,ams_square:u64)
  ams_parameter:u64 = call(ams_w,ams_key) {"function":"getw"}
  ams_maximum:u64 = call(ams_w,ams_parameter) {"function":"owned_adam_new_moment"}
  ams_zero:u64 = const() {"value":0}
  ams_missing:bool = compare.eq(ams_maximum,ams_zero)
  branch ams_missing b9(ams_w) ams_write(ams_w,ams_key,ams_step,ams_average,ams_square,ams_maximum)
block ams_write(v63:mutbuf,v64:u64,v66:u64,v67:u64,v68:u64,ams_created:u64)""")
    init=once(init,'  v102:u64 = const() {"value":1}',
"""  ams_c80:u64 = const() {"value":80}
  ams_node_addr:u64 = int.add.wrap(v64,ams_c80)
  ams_node_written:u64 = call(v63,ams_node_addr,ams_created) {"function":"putw"}
  ams_c88:u64 = const() {"value":88}
  ams_inc_addr:u64 = int.add.wrap(v64,ams_c88)
  ams_descriptor:u64 = call(v63,ams_created) {"function":"dptr"}
  ams_descriptor_inc_addr:u64 = int.add.wrap(ams_descriptor,v80)
  ams_inc:u64 = call(v63,ams_descriptor_inc_addr) {"function":"getw"}
  ams_inc_written:u64 = call(v63,ams_inc_addr,ams_inc) {"function":"putw"}
  v102:u64 = const() {"value":1}""")
    derived["owned_amsgrad_initialize4"]=init
    kernel=rename(original["owned_adam_element"],"owned_adam_element","owned_amsgrad_element4")
    kernel=once(kernel,"fn owned_amsgrad_element4(v0:mutbuf,v1:u64,v2:u64,v3:u64,v4:u64,v5:u64)","fn owned_amsgrad_element4(v0:mutbuf,v1:u64,v2:u64,v3:u64,v4:u64,v5:u64,ams_node:u64)")
    kernel=once(kernel,"block b0(v0:mutbuf,v1:u64,v2:u64,v3:u64,v4:u64,v5:u64)","block b0(v0:mutbuf,v1:u64,v2:u64,v3:u64,v4:u64,v5:u64,ams_node:u64)")
    kernel=once(kernel,'  v46:u64 = call(v39) {"function":"sqrtf"}',
"""  ams_addr:u64 = call(v0,ams_node,v4) {"function":"taddr"}
  ams_previous:u64 = call(v0,ams_addr) {"function":"get4"}
  ams_maximum:u64 = call(ams_previous,v39) {"function":"owned_amsgrad_maximum"}
  ams_written:u64 = call(v0,ams_addr,ams_maximum) {"function":"put4"}
  v46:u64 = call(ams_maximum) {"function":"sqrtf"}""")
    derived["owned_amsgrad_element4"]=kernel
    state3=rename(original["owned_adam_audit_state"],"owned_adam_audit_state","owned_amsgrad_audit_state3")
    state4=rename(original["owned_adam_audit_state"],"owned_adam_audit_state","owned_amsgrad_audit_state4")
    state4=once(state4,'  v8:u64 = const() {"value":14}','  v8:u64 = const() {"value":30}')
    state4=once(state4,'  v26:u64 = const() {"value":3}','  v26:u64 = const() {"value":4}')
    derived.update(owned_amsgrad_audit_state3=state3,owned_amsgrad_audit_state4=state4)
    helper_raw=(HERE/"helpers.hepta").read_bytes()
    helpers=functions(helper_raw.decode("utf-8"))
    assert len(helpers)==11
    assert set(helpers)&set(original)=={"owned_adam_audit_state"}
    assert not (set(derived)&set(original)) and not (set(derived)&set(helpers))
    changed.update(derived)
    changed.update(helpers)
    assert len(changed)==3424
    replacements={n for n in original if changed[n]!=original[n]}
    assert len(replacements)==15
    for n in ("owned_adam_element","owned_adam_initialize","adam_element","adam_gradient","adam_parameter","adam_versions","owned_optimizer_command","optimizer_audit_record","owned_adam_fill_group","owned_adam_zero","owned_adam_group_inventory"):
        assert changed[n]==original[n], "preserve current existing behavior "+n
    restored=dict(changed)
    restored["owned_adam_audit_state"]=original["owned_adam_audit_state"]
    for row in reversed(rows):
        restored[row["name"]]=once(restored[row["name"]],row["after"],row["before"])
    assert all(restored[n]==body for n,body in original.items()), "all parent bodies restored"
    actual=FUNCTION.sub(lambda m:changed[m[2]],text)
    actual+="".join(body for name,body in changed.items() if name not in original)
    inverse=FUNCTION.sub(lambda m:original.get(m[2],""),actual)
    assert inverse==text, "entire parent byte inverse"
    verify_hia(changed,{*replacements,*derived,*helpers})
    report={
      "schema":"heptatorch.owned-amsgrad-f32.source.v1",
      "status":"PASS_SOURCE_STRUCTURE_ONLY",
      "parent":PARENT,"source":pin(actual.encode()),"functions":len(changed),
      "replaced_functions":sorted(replacements),
      "added_functions":sorted(set(changed)-set(original)),
      "preserved_functions":len(original)-len(replacements),
      "whole_parent_byte_inverse":True,
      "ordinary_adam_element_bytes_unchanged":True,
      "private_blob_layout":{"header":96,"group":80,"occurrence":96,"tag_offset":24,"tag":96,
          "maximum_node":80,"maximum_incarnation":88,"normal_mask":14,"amsgrad_mask":30},
      "state_inventory":{"absent":64,"normal":64,"amsgrad":80,"maximum_field":4},
      "native_compilation_executed":False,"numerical_tests_executed":False,
      "full_pytorch_rewrite_complete":False,
      "changed_functions":{n:{"before":pin(original[n].encode()) if n in original else None,
                              "after":pin(changed[n].encode())} for n in sorted(replacements|set(derived)|set(helpers))}
    }
    overlay="hia-asm.v1 hepta.hia.program.v8 owned_amsgrad_f32_overlay\n"+"".join(changed[n] for n in changed if n in replacements or n not in original)
    return actual,overlay,report

def verify_hia(all_functions,selected):
    """Check real calls, SSA block-local uses and typed CFG edges before native admission."""
    signatures={}
    for name,body in all_functions.items():
        m=re.match(r"fn \w+\(([^)]*)\) -> \(([^)]*)\)",body)
        signatures[name]=([x.split(":")[1] for x in m[1].split(",") if x],m[2])
    for name in selected:
        body=all_functions[name]
        blocks=re.findall(r"^block (\w+)\(([^)]*)\)\n(.*?)(?=^block |^end\n)",body,re.M|re.S)
        block_types={label:[x.split(":")[1] for x in params.split(",") if x] for label,params,_ in blocks}
        entry=re.search(r" entry\((\w+)\)",body.split("\n",1)[0])[1]
        assert block_types[entry]==signatures[name][0],("entry",name)
        for label,params,code in blocks:
            local=dict(x.split(":") for x in params.split(",") if x)
            lines=code.strip().splitlines()
            assert lines and lines[-1].lstrip().startswith(("ret(","jump ","branch ")),(name,label,"terminal")
            for line in lines:
                line=line.strip()
                m=re.match(r"(?:(\w+):(\w+)|(_)) = ([\w.]+)\(([^)]*)\)(.*)$",line)
                if m:
                    output,kind,unused,op,args,attrs=m.groups()
                    argv=args.split(",") if args else []
                    assert all(arg in local for arg in argv),(name,label,line,"undefined")
                    if op=="call":
                        target=json.loads(attrs)["function"]
                        assert target in signatures,(name,target)
                        types,returns=signatures[target]
                        assert [local[x] for x in argv]==types,(name,label,target,[local[x] for x in argv],types)
                        if output:assert kind==returns,(name,target,kind,returns)
                    if output:
                        assert output not in local,(name,label,"duplicate",output)
                        local[output]=kind
                elif line.startswith("ret("):
                    argv=line[4:-1].split(",")
                    assert [local[x] for x in argv]==[signatures[name][1]],(name,label,"return")
                else:
                    if line.startswith("branch "):
                        condition=line.split()[1]
                        assert local.get(condition)=="bool",(name,label,"branch")
                    assert line.startswith(("jump ","branch ")),(name,label,line)
                    for target,args in re.findall(r"(\w+)\(([^)]*)\)",line):
                        argv=args.split(",") if args else []
                        assert target in block_types,(name,label,target)
                        assert all(x in local for x in argv),(name,label,"edge undefined")
                        assert [local[x] for x in argv]==block_types[target],(name,label,target,"edge arity or type")
    return True

def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--parent",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    actual,overlay,report=compose(args.parent)
    out=args.output
    out.mkdir(parents=True,exist_ok=False)
    (out/"aggregate.hepta").write_text(actual)
    (out/"overlay.hepta").write_text(overlay)
    (out/"source-admission.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print(json.dumps({k:report[k] for k in ("status","source","functions","preserved_functions")}),flush=True)

if __name__=="__main__":
    main()

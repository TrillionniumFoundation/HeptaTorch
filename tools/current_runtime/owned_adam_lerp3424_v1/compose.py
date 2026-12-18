#!/usr/bin/env python3
"""Refine owned Adam/AMSGrad scalar-tail lerp semantics on the exact 3424 HIA."""
import argparse,hashlib,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT={"bytes":11182522,"sha256":"2346dc3e40eb6950d04635d062d047082b1754cf11ff9a6b8619bbf4273486b2"}
CHECKER={"bytes":10383,"sha256":"04d3a17bb0352edfdf0dfdd736e9bc50736a0122a3b74adb218c8b475c240ae3"}
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def checker():
    path=HERE/"basis-checker.py";assert pin(path.read_bytes())==CHECKER
    spec=importlib.util.spec_from_file_location("owned_adam_original_hia_checker",path)
    result=importlib.util.module_from_spec(spec);spec.loader.exec_module(result);return result
def compose(parent):
    raw=parent.read_bytes();assert pin(raw)==PARENT,"entire fixed 3424 parent"
    C=checker();text=raw.decode();original=C.functions(text);assert len(original)==3424
    helper_raw=(HERE/"helpers.hepta").read_bytes();helpers=C.functions(helper_raw.decode())
    assert len(helpers)==3 and not set(helpers)&set(original)
    before='  v34:u64 = call(v31,v16,v33) {"function":"lerpf"}'
    after='  v34:u64 = call(v0,v1,v2,v4,v31,v16,v33) {"function":"owned_adam_lerpf_layout"}'
    replacements=("owned_adam_element","owned_amsgrad_element4")
    changed=dict(original)
    for name in replacements:changed[name]=C.once(original[name],before,after)
    changed.update(helpers);assert len(changed)==3427
    restored=dict(changed)
    for name in replacements:restored[name]=C.once(changed[name],after,before)
    assert all(restored[name]==body for name,body in original.items()),"all complete original function bodies restored"
    actual=C.FUNCTION.sub(lambda m:changed[m[2]],text)+"".join(helpers.values())
    inverse=C.FUNCTION.sub(lambda m:original.get(m[2],""),actual)
    assert inverse==text,"entire original parent byte inverse"
    selected=set(replacements)|set(helpers);C.verify_hia(changed,selected)
    for name in set(original)-set(replacements):assert changed[name]==original[name]
    report={"schema":"heptatorch.owned-adam-lerp3424.source.v1","status":"PASS_SOURCE_STRUCTURE_ONLY",
       "parent":PARENT,"source":pin(actual.encode()),"functions":3427,"preserved_functions":3422,
       "replaced_functions":list(replacements),"added_functions":list(helpers),"whole_parent_byte_inverse":True,
       "only_two_existing_call_sites_changed":True,"generic_lerpf_bytes_unchanged":True,
       "non_unit_weight_uses_unchanged_original_lerpf":True,
       "source_inputs":{"basis-checker.py":CHECKER,"helpers.hepta":pin(helper_raw),"compose.py":pin(Path(__file__).read_bytes())},
       "changed_functions":{n:{"before":pin(original[n].encode()) if n in original else None,"after":pin(changed[n].encode())} for n in sorted(selected)},
       "native_compilation_executed":False,"numerical_tests_executed":False,"full_pytorch_rewrite_complete":False}
    delta="hia-asm.v1 hepta.hia.program.v8 owned_adam_lerp3424_overlay\n"+"".join(changed[n] for n in changed if n in selected)
    return actual,delta,report
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    text,delta,report=compose(a.parent);a.output.mkdir(parents=True,exist_ok=False)
    (a.output/"aggregate.hepta").write_text(text);(a.output/"overlay.hepta").write_text(delta)
    (a.output/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:report[k] for k in ("status","source","functions","preserved_functions")}),flush=True)
if __name__=="__main__":main()

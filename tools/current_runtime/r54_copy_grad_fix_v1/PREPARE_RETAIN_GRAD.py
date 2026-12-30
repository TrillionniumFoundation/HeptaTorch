"""Prepare the isolated rank-N F32/F64 copy retain candidate; no native run."""
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def main():
    original = (ROOT / "source/retained_enable.hepta").read_text()
    old_helper = (ROOT / "source/softmin_output_previous_retained_enable.hepta").read_text()
    old_edge = "  branch strided_ok strided_enable(ss,sn) ordinary(ss,sh)\n"
    new_edge = "  branch strided_ok strided_enable(ss,sn) copy54_select(ss,sh,sn)\n"
    assert original.count(old_edge) == 1
    selected = '''block copy54_select(c54s:mutbuf,c54h:u64,c54n:u64)
  c54p:u64 = call(c54s,c54n) {"function":"dptr"}
  c54rank:u64 = call(c54s,c54p) {"function":"getw"}
  c54four:u64 = const() {"value":4}
  c54sixtyfour:u64 = const() {"value":64}
  c54high:bool = compare.gt(c54rank,c54four)
  c54bounded:bool = compare.le(c54rank,c54sixtyfour)
  c54scope:bool = bool.and(c54high,c54bounded)
  branch c54scope copy54_kind(c54s,c54h,c54n,c54p) ordinary(c54s,c54h)
block copy54_kind(c54ks:mutbuf,c54kh:u64,c54kn:u64,c54kp:u64)
  c54ko:u64 = const() {"value":40}
  c54ka:u64 = int.add.wrap(c54kp,c54ko)
  c54kv:u64 = call(c54ks,c54ka) {"function":"getw"}
  c54tag:u64 = const() {"value":43}
  c54copy:bool = compare.eq(c54kv,c54tag)
  branch c54copy copy54_dtype(c54ks,c54kh,c54kn,c54kp) ordinary(c54ks,c54kh)
block copy54_dtype(c54ds:mutbuf,c54dh:u64,c54dn:u64,c54dp:u64)
  c54do:u64 = const() {"value":576}
  c54da:u64 = int.add.wrap(c54dp,c54do)
  c54dv:u64 = call(c54ds,c54da) {"function":"getw"}
  c54dz:u64 = const() {"value":0}
  c54dfour:u64 = const() {"value":4}
  c54f32:bool = compare.eq(c54dv,c54dz)
  c54f64:bool = compare.eq(c54dv,c54dfour)
  c54real:bool = bool.or(c54f32,c54f64)
  branch c54real copy54_graph(c54ds,c54dh,c54dn) ordinary(c54ds,c54dh)
block copy54_graph(c54gs:mutbuf,c54gh:u64,c54gn:u64)
  c54gz:u64 = const() {"value":0}
  c54before:u64 = call(c54gs,c54gz) {"function":"getw"}
  c54graph:u64 = call(c54gs,c54gn) {"function":"normalization_cast_graph_r46_v1"}
  c54two:u64 = const() {"value":2}
  c54valid:bool = compare.eq(c54graph,c54two)
  c54after:u64 = call(c54gs,c54gz) {"function":"getw"}
  c54clean_before:bool = compare.eq(c54before,c54gz)
  c54clean_after:bool = compare.eq(c54after,c54gz)
  c54clean:bool = bool.and(c54clean_before,c54clean_after)
  c54admitted:bool = bool.and(c54valid,c54clean)
  branch c54admitted copy54_b2(c54gs,c54gn) copy54_restore(c54gs,c54gh,c54before)
block copy54_restore(c54rs:mutbuf,c54rh:u64,c54error:u64)
  c54rz:u64 = const() {"value":0}
  c54restored:u64 = call(c54rs,c54rz,c54error) {"function":"putw"}
  jump ordinary(c54rs,c54rh)
'''
    tail = old_helper[old_helper.index("block b2("):-4]
    renamed = re.sub(r"\b(?:b[0-9]+|v[0-9]+)\b", lambda m: "copy54_" + m[0], tail)
    assert re.sub(r"\bcopy54_((?:b|v)[0-9]+)\b", r"\1", renamed) == tail
    steps=[];current=original
    for before,replacement in [(old_edge,new_edge),("end\n",selected+renamed+"end\n")]:
        assert current.count(before)==1
        changed=current.replace(before,replacement)
        assert changed.count(replacement)==1 and changed.replace(replacement,before)==current
        steps.append({"input":pin(current.encode()),"before":before,"after":replacement,"output":pin(changed.encode())})
        current=changed
    after=current
    out=ROOT/"retain-candidate-v1";out.mkdir(exist_ok=False)
    (out/"retained_enable.hepta").write_text(after)
    record={"schema":"r54.copy112.retain-only-source-candidate.v1",
            "before":{**pin(original.encode()),"whole_utf8":original},
            "after":{**pin(after.encode()),"whole_utf8":after},"steps":steps,
            "original_helper":{**pin(old_helper.encode()),"whole_utf8":old_helper},
            "old_body_alpha_renamed_without_instruction_changes":True,
            "scope":{"dtype":[0,4],"rank":[5,64],"kind":43,"whole_normalization_cast_graph_expected":2},
            "delta":{"assignments":len(re.findall(r"^  .* = ",after,re.M))-len(re.findall(r"^  .* = ",original,re.M)),
                     "blocks":len(re.findall(r"^block ",after,re.M))-len(re.findall(r"^block ",original,re.M))},
            "native_executed":False,"full_copy112_executed":False}
    (out/"COMPLETE_FUNCTION_INVERSE.json").write_text(json.dumps(record,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:v for k,v in record.items() if k in ["schema","scope","delta"]},sort_keys=True))

if __name__=="__main__":main()

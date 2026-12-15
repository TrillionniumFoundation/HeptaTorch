#!/usr/bin/env python3
"""Explicit HIA admission plus exact parent-body adaptations for the actual roll correction."""
import argparse
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
FALLBACK = "rankn_roll_actual228_previous_command"
PREFIX = "rankn_roll_actual228_"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)

ARGUMENTS = '''fn rankn_roll_actual228_argument_bounds(r:readbuf,s:mutbuf,payload:u64,nshifts:u64) -> (u64) effects(read,write,trap) entry(start)
block start(r:readbuf,s:mutbuf,payload:u64,nshifts:u64)
  zero:u64 = const() {"value":0}
  jump loop(r,s,payload,nshifts,zero)
block loop(loop_r:readbuf,loop_s:mutbuf,loop_payload:u64,loop_count:u64,loop_index:u64)
  more:bool = compare.lt(loop_index,loop_count)
  branch more read(loop_r,loop_s,loop_payload,loop_count,loop_index) yes()
block read(read_r:readbuf,read_s:mutbuf,read_payload:u64,read_count:u64,read_index:u64)
  width:u64 = const() {"value":8}
  displacement:u64 = int.mul.wrap(read_index,width)
  at:u64 = int.add.wrap(read_payload,displacement)
  shift:u64 = call(read_r,at) {"function":"getr"}
  sign:u64 = const() {"value":9223372036854775808}
  inline_minimum:u64 = const() {"value":13835058055282163712}
  negative:bool = compare.ge(shift,sign)
  below_inline:bool = compare.lt(shift,inline_minimum)
  forbidden:bool = bool.and(negative,below_inline)
  one:u64 = const() {"value":1}
  next:u64 = int.add.wrap(read_index,one)
  branch forbidden error(read_s) loop(read_r,read_s,read_payload,read_count,next)
block yes()
  accepted:u64 = const() {"value":1}
  ret(accepted)
block error(error_s:mutbuf)
  status:u64 = const() {"value":7}
  failed:u64 = call(error_s,status) {"function":"terror"}
  ret(failed)
end
'''

ADMIT = '''fn rankn_roll_actual228_admit(r:readbuf,s:mutbuf,source:u64,payload:u64,nshifts:u64,ndims:u64) -> (u64) effects(read,write,trap) entry(start)
block start(r:readbuf,s:mutbuf,source:u64,payload:u64,nshifts:u64,ndims:u64)
  parsed:u64 = call(r,s,payload,nshifts) {"function":"rankn_roll_actual228_argument_bounds"}
  one:u64 = const() {"value":1}
  accepted:bool = compare.eq(parsed,one)
  branch accepted inherited(r,s,source,payload,nshifts,ndims) failed()
block inherited(inherited_r:readbuf,inherited_s:mutbuf,inherited_source:u64,inherited_payload:u64,inherited_nshifts:u64,inherited_ndims:u64)
  result:u64 = call(inherited_r,inherited_s,inherited_source,inherited_payload,inherited_nshifts,inherited_ndims) {"function":"rankn_roll228_admit"}
  ret(result)
block failed()
  zero:u64 = const() {"value":0}
  ret(zero)
end
'''


def one(raw, before, after):
    if raw.count(before) != 1:
        raise ValueError("one exact inherited source fragment: " + before[:100])
    return raw.replace(before, after, 1)


def generated(parent):
    def body(name):
        return parent[name].decode()
    def rename(text, old, new):
        return one(text, "fn " + old + "(", "fn " + new + "(")
    result = {PREFIX + "argument_bounds": ARGUMENTS, PREFIX + "admit": ADMIT}
    finish = rename(body("rankn_index_views_finish"), "rankn_index_views_finish", PREFIX + "finish")
    finish = one(finish, "branch v13 retain(s_descriptor,source_descriptor,v11) failed()",
                 "branch v13 validate(s_descriptor,v11) failed()")
    retention = '''block retain(s_retain:mutbuf,source_retain:u64,output_retain:u64)
  v14:u64 = call(s_retain,output_retain,source_retain) {"function":"to_view_root_retain"}
  v15:u64 = const() {"value":1}
  v16:bool = compare.eq(v14,v15)
  branch v16 validate(s_retain,output_retain) failed()
'''
    result[PREFIX + "finish"] = one(finish, retention, "")
    descriptor = rename(body("rankn_shape_views_descriptor"), "rankn_shape_views_descriptor", PREFIX + "descriptor")
    result[PREFIX + "descriptor"] = one(descriptor, '{"function":"rankn_index_views_finish"}',
                                         '{"function":"rankn_roll_actual228_finish"}')
    wrap = rename(body("rankn_roll228_wrap"), "rankn_roll228_wrap", PREFIX + "wrap")
    result[PREFIX + "wrap"] = one(wrap, '{"function":"rankn_shape_views_descriptor"}',
                                   '{"function":"rankn_roll_actual228_descriptor"}')
    tensor = rename(body("rankn_roll228_tensor"), "rankn_roll228_tensor", PREFIX + "tensor")
    tensor = one(tensor, '{"function":"rankn_roll228_admit"}', '{"function":"rankn_roll_actual228_admit"}')
    result[PREFIX + "tensor"] = one(tensor, '{"function":"rankn_roll228_wrap"}',
                                      '{"function":"rankn_roll_actual228_wrap"}')
    command = rename(body("rankn_roll228_command"), "rankn_roll228_command", PREFIX + "command")
    result[PREFIX + "command"] = one(command, '{"function":"rankn_roll228_tensor"}',
                                       '{"function":"rankn_roll_actual228_tensor"}')
    router = one(body("command"), '{"function":"rankn_roll228_command"}',
                 '{"function":"rankn_roll_actual228_command"}')
    router = one(router, '{"function":"rankn_roll228_previous_command"}',
                 '{"function":"' + FALLBACK + '"}')
    return result, router


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    args = parser.parse_args()
    parent = {m[1].decode(): m[0] for m in FUNCTION.finditer(args.parent.read_bytes())}
    result, router = generated(parent)
    for name, text in result.items():
        (HERE / (name + ".hepta")).write_text(text)
    (HERE / "command.hepta").write_text(router)
    print("WROTE_EXPLICIT_HIA_FILES " + str(len(result) + 1))


if __name__ == "__main__":
    main()

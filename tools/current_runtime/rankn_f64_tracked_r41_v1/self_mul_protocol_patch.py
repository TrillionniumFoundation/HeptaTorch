"""Explicit opcode-2 self-multiply dispatch after the v13b argument-gate failure.

This overlay is separate from the exact v13b source restoration. It must be
applied after self_mul_patch.transform and checked and compiled as a new image.
"""
from pathlib import Path
import re


def once(body, old, new):
    if body.count(old) != 1:
        raise ValueError("self-mul protocol unique literal: " + old)
    return body.replace(old, new)


def transform(definitions):
    out = dict(definitions)
    source = (Path(__file__).parent / "self-mul-command.hepta").read_text("ascii")
    matches = list(re.finditer(r"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n", source, re.M))
    if len(matches) != 1 or matches[0][1] != "r41_selfmul_command":
        raise ValueError("one exact protocol helper")
    if matches[0][1] in out:
        raise ValueError("protocol helper already present")
    out[matches[0][1]] = matches[0][0]
    original = "sf_r:readbuf,sf_o:mutbuf,sf_s:mutbuf,sf_rec:u64,sf_at:u64,sf_floor:u64"
    replacement = "sm_r:readbuf,sm_o:mutbuf,sm_s:mutbuf,sm_rec:u64,sm_at:u64,sm_floor:u64"
    body = once(out["command"], "fn command(" + original + ")",
                "fn command(" + replacement + ")")
    body = once(body, "block saved_failure_dispatch(" + original + ")\n",
        """block saved_failure_dispatch(sm_r:readbuf,sm_o:mutbuf,sm_s:mutbuf,sm_rec:u64,sm_at:u64,sm_floor:u64)
  sm_response:u64 = call(sm_r,sm_o,sm_s,sm_rec,sm_at,sm_floor) {"function":"r41_selfmul_command"}
  sm_zero:u64 = const() {"value":0}
  sm_selected:bool = compare.ne(sm_response,sm_zero)
  branch sm_selected r41_selfmul_response(sm_response) r41_selfmul_previous_command(sm_r,sm_o,sm_s,sm_rec,sm_at,sm_floor)
block r41_selfmul_response(sm_result:u64)
  ret(sm_result)
block r41_selfmul_previous_command(sf_r:readbuf,sf_o:mutbuf,sf_s:mutbuf,sf_rec:u64,sf_at:u64,sf_floor:u64)
""")
    out["command"] = body

    # The rank-N public metadata/read/release route validates descriptors
    # independently of ranknmmad3128_any. Admit this exact new graph node only
    # through the same complete readonly validator used at publication.
    descriptor = once(out["rankn_descriptor_valid"],
        "fn rankn_descriptor_valid(cs:mutbuf,cn:u64)",
        "fn rankn_descriptor_valid(sm_ds:mutbuf,sm_dn:u64)")
    descriptor = once(descriptor, "block complex_view_start(cs:mutbuf,cn:u64)\n",
        """block complex_view_start(sm_ds:mutbuf,sm_dn:u64)
  sm_dvalid:u64 = call(sm_ds,sm_dn) {"function":"r41_selfmul_valid"}
  sm_done:u64 = const() {"value":1}
  sm_dokay:bool = compare.eq(sm_dvalid,sm_done)
  branch sm_dokay r41_selfmul_descriptor_done(sm_dvalid) r41_selfmul_previous_descriptor(sm_ds,sm_dn)
block r41_selfmul_descriptor_done(sm_dresult:u64)
  ret(sm_dresult)
block r41_selfmul_previous_descriptor(cs:mutbuf,cn:u64)
""")
    out["rankn_descriptor_valid"] = descriptor
    return out

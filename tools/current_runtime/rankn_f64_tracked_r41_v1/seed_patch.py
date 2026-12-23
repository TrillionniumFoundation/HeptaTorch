"""Cumulative, exact native seed-layout delta after the frozen v12 core."""
import re
from pathlib import Path


def need(value, message):
    if not value:
        raise ValueError(message)


def replace(body, before, after):
    need(body.count(before) == 1, "one exact seed patch literal: " + before)
    return body.replace(before, after)


def transform(definitions):
    out = dict(definitions)
    here = Path(__file__).parent
    for filename in ("external-seed.hepta", "seed-layout.hepta", "real-stride-reduce.hepta"):
        raw = (here / filename).read_text("ascii")
        functions = list(re.finditer(r"^fn ([A-Za-z_]\w*)\([^\n]*\n[\s\S]*?^end\n", raw, re.M))
        need(functions, "helper functions in " + filename)
        need("".join(match[0] for match in functions).strip() == raw.strip(), "complete helper parse")
        for match in functions:
            need(match[1] not in out, "new seed helper " + match[1])
            out[match[1]] = match[0]

    name = "cloneretain2611_previous_stridedretain60025_backward"
    out[name] = replace(
        out[name],
        'call(seed_s,seed_seed,v7) {"function":"strided60015_gradient_valid"}',
        'call(seed_s,seed_seed,v7) {"function":"r41_rankn_external_seed_valid"}',
    )

    name = "strided60015_finite"
    out[name] = (here / "finite-after.hepta").read_text("ascii")
    need(out[name].startswith("fn " + name + "("), "finite function identity")

    name = "stridedlayout60021_reduce"
    out[name] = replace(
        out[name],
        "fn stridedlayout60021_reduce(start_s:mutbuf,start_view:u64,start_seed:u64,start_scratch:u64)",
        "fn stridedlayout60021_reduce(r41_s:mutbuf,r41_view:u64,r41_seed:u64,r41_scratch:u64)",
    )
    out[name] = replace(
        out[name],
        " entry(start)\n",
        """ entry(r41_seed_layout_entry)
block r41_seed_layout_entry(r41_s:mutbuf,r41_view:u64,r41_seed:u64,r41_scratch:u64)
  r41_seed_dtype:u64 = call(r41_s,r41_view) {"function":"tensor_dtype"}
  r41_seed_four:u64 = const() {"value":4}
  r41_double:bool = compare.eq(r41_seed_dtype,r41_seed_four)
  branch r41_double r41_seed_layout_domain(r41_s,r41_view,r41_seed,r41_scratch) start(r41_s,r41_view,r41_seed,r41_scratch)
block r41_seed_layout_domain(r41_ds:mutbuf,r41_dview:u64,r41_dseed:u64,r41_dscratch:u64)
  r41_domain:u64 = call(r41_ds,r41_dseed) {"function":"r41_rankn_f64_seed_domain"}
  r41_one:u64 = const() {"value":1}
  r41_selected:bool = compare.eq(r41_domain,r41_one)
  branch r41_selected r41_seed_layout_reduce(r41_ds,r41_dview,r41_dseed,r41_dscratch) start(r41_ds,r41_dview,r41_dseed,r41_dscratch)
block r41_seed_layout_reduce(r41_rs:mutbuf,r41_rview:u64,r41_rseed:u64,r41_rscratch:u64)
  r41_result:u64 = call(r41_rs,r41_rview,r41_rseed,r41_rscratch) {"function":"r41_rankn_f64_reduce_seed"}
  ret(r41_result)
""",
    )
    return out

"""Resolve the actual state tag through the complete bound header wrappers.

The historical tag extractor and complete owner predicates remain unchanged.
This module only identifies the full checker that the two current wrappers
unconditionally call before they can accept a nonempty owner.
"""
import hashlib

PINS = {
    "state_header": {
        "bytes": 1565,
        "sha256": "423ec50df0ac91731340e9e449b3567ae366828a7270359e2d73ffc791ce45c5"
    },
    "default_scalar_previous_state_header": {
        "bytes": 1019,
        "sha256": "fd45d4e1e9c39bd2d9286420253b7b81adf01cdd41e7287e7fea2a1dbef878c3"
    },
    "init_state": {
        "bytes": 1255,
        "sha256": "4a6e0a3139429ed001322acdff068306e3ced25c5774eff3a67ae332419aaa17"
    },
    "ua2019_state_header": {
        "bytes": 8937,
        "sha256": "2d8c85f0b97bb4011655115a512e6079319913caf6f1e9a7b2a5f92488e65cbb"
    },
    "so_state_header": {
        "bytes": 2753,
        "sha256": "3cae67ee831d0d05264a172b8463f16654c646be92e55789bb7723751f9c4b27"
    },
    "so_state_init": {
        "bytes": 1012,
        "sha256": "87e91dae6ce04c09b7df9d1d253dd467d07227f6f56f2d12c7f0b86daa2d8011"
    }
}

def need(value, message):
    if not value:
        raise AssertionError(message)

def state_checker(bodies):
    for name, pin in PINS.items():
        raw = bodies[name]
        need(isinstance(raw, bytes) and len(raw) == pin["bytes"]
             and hashlib.sha256(raw).hexdigest() == pin["sha256"],
             "complete actual owner tag function changed: " + name)
    outer = bodies["state_header"]
    previous = bodies["default_scalar_previous_state_header"]
    need(outer.startswith(b"fn state_header(s:mutbuf) -> (u64) effects(read,write,trap) entry(start)\n"
                          b"block start(s:mutbuf)\n"
                          b'  inherited:u64 = call(s) {"function":"default_scalar_previous_state_header"}\n'
                          b'  zero:u64 = const() {"value":0}\n'
                          b"  good:bool = compare.eq(inherited,zero)\n"
                          b"  branch good size(s) previous(inherited)\n"
                          b"block previous(error:u64)\n"
                          b"  ret(error)\n"),
         "outer full header first calls and propagates the same inherited result")
    need(previous.startswith(b"fn default_scalar_previous_state_header(v0:mutbuf) -> (u64) effects(read,write,trap) entry(start)\n"
                             b"block start(v0:mutbuf)\n"
                             b'  v1:u64 = call(v0) {"function":"ua2019_state_header"}\n'
                             b'  v2:u64 = const() {"value":0}\n'
                             b"  v3:bool = compare.eq(v1,v2)\n"
                             b"  branch v3 size(v0) previous(v1)\n"
                             b"block previous(v4:u64)\n"
                             b"  ret(v4)\n"),
         "inner full header first calls and propagates the actual tag checker")
    core = bodies["ua2019_state_header"]
    need(b'block b5(v22:mutbuf)\n  v26:u64 = const() {"value":64}\n'
         b'  v27:u64 = call(v22,v26) {"function":"getw"}\n'
         b'  v28:u64 = const() {"value":3616483195992888392}\n'
         b"  v29:bool = compare.ne(v27,v28)\n"
         b"  jump b6(v22,v29)\n"
         b"block b6(v24:mutbuf,v25:bool)\n"
         b"  branch v25 b7(v24) b8(v24)\n"
         b"block b7(v30:mutbuf)\n"
         b'  v32:u64 = const() {"value":7}\n'
         b"  ret(v32)\n" in core,
         "actual checker rejects every unequal nonempty owner tag at original field64")
    return "ua2019_state_header"

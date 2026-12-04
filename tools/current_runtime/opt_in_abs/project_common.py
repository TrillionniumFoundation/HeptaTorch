#!/usr/bin/env python3
"""Compose the frozen PR118 abs kernels into an explicit common unary image.

This recovery adapter has a new identity. It does not claim to reproduce the
unavailable local adapter commit or any of its execution evidence.
"""
import hashlib
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ORIGINAL_PREPARE = "44a8b5d516bcaed8306615566ed974df3aea2c419ce3cb3dab694092f0e51a9e"
ORIGINAL_WRAPPERS = "beabb0a68278382e600020d7971c33baabdb15a3b92c74853861bcd2052003cc"
ROUNDING_BLOBS = {
    32: "74e09e027af99fa1e07e39bbe4b7d5e83d6d0463",
    64: "43e858ac2ae38fb02fc934111b78b3f69868e697",
}
ROUTE = b'''  branch failed failure() abs_common_select(s,operation,input)
block abs_common_select(absc_s:mutbuf,absc_op:u64,absc_x:u64)
  absc_code:u64 = const() {"value":26}
  absc_isabs:bool = compare.eq(absc_op,absc_code)
  branch absc_isabs abs_common_dtype(absc_s,absc_op,absc_x) @FALLBACK@(absc_s,absc_op,absc_x)
block abs_common_dtype(absc_sd:mutbuf,absc_od:u64,absc_xd:u64)
  absc_dtype:u64 = call(absc_sd,absc_xd) {"function":"tensor_dtype"}
  absc_zero:u64 = const() {"value":0}
  absc_is32:bool = compare.eq(absc_dtype,absc_zero)
  branch absc_is32 abs_common_f32(absc_sd,absc_od,absc_xd) abs_common_check64(absc_sd,absc_od,absc_xd,absc_dtype)
block abs_common_f32(absc_s32:mutbuf,absc_o32:u64,absc_x32:u64)
  absc_y32:u64 = call(absc_s32,absc_x32,absc_o32) {"function":"opt_in_round_f32"}
  ret(absc_y32)
block abs_common_check64(absc_sc:mutbuf,absc_oc:u64,absc_xc:u64,absc_dc:u64)
  absc_four:u64 = const() {"value":4}
  absc_is64:bool = compare.eq(absc_dc,absc_four)
  branch absc_is64 abs_common_f64(absc_sc,absc_oc,absc_xc) abs_common_refuse(absc_sc)
block abs_common_f64(absc_s64:mutbuf,absc_o64:u64,absc_x64:u64)
  absc_y64:u64 = call(absc_s64,absc_x64,absc_o64) {"function":"opt_in_round_f64"}
  ret(absc_y64)
block abs_common_refuse(absc_sr:mutbuf)
  absc_status:u64 = const() {"value":7}
  absc_error:u64 = call(absc_sr,absc_status) {"function":"terror"}
  ret(absc_error)
'''


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def function(raw, name):
    found = list(re.finditer(rb"^fn " + re.escape(name.encode()) + rb"\(", raw, re.M))
    require(len(found) == 1, "one complete native function required: " + name)
    start = found[0].start()
    return raw[start:raw.index(b"\nend\n", start) + 5]


def blocks(raw):
    if raw.endswith(b"end\n"):
        raw = raw[:-4]
    sites = list(re.finditer(rb"^block ([A-Za-z_][A-Za-z_0-9]*)\(", raw, re.M))
    names = [x[1].decode() for x in sites]
    require(len(set(names)) == len(names), "duplicate block")
    return {name: raw[site.start():sites[i+1].start() if i+1 < len(sites) else len(raw)]
            for i, (name, site) in enumerate(zip(names, sites, strict=True))}


def kernels():
    source = (HERE / "prepare.py").read_bytes()
    require(sha(source) == ORIGINAL_PREPARE, "frozen PR118 prepare.py changed")
    templates = re.findall(rb"raw \+= f'''(fn opt_in_word_abs_f.*?\nend\n)'''\.encode\(\)", source, re.S)
    require(len(templates) == 1, "one original abs template required")
    result = []
    for width, bits in ((32, 0x7FFFFFFF), (64, 0x7FFFFFFFFFFFFFFF)):
        result.append(templates[0].decode().format(
            width=width, bits=bits, name=f"opt_in_round_or_frac_f{width}_word").encode())
    joined = b"".join(result)
    require(sha(joined) == ORIGINAL_WRAPPERS, "original abs kernel bytes changed")
    return joined


def traversal(width, with_abs=False):
    source = (HERE.parent / f"opt_in_rounding_f{width}/rounding.hepta").read_bytes()
    require(blob(source) == ROUNDING_BLOBS[width], "frozen traversal source changed")
    body = function(source, f"opt_in_round_f{width}")
    before = f'"function":"opt_in_round_f{width}_word"'.encode()
    after = f'"function":"opt_in_round_or_frac_f{width}_word"'.encode()
    require(body.count(before) == 1, "traversal element call")
    body = body.replace(before, after, 1)
    if with_abs:
        body = body.replace(after, f'"function":"opt_in_word_abs_f{width}"'.encode(), 1)
    return body


def route(previous):
    require(re.fullmatch(rb"[A-Za-z_][A-Za-z_0-9]*", previous) is not None, "invalid fallback")
    return ROUTE.replace(b"@FALLBACK@", previous)


def admit_component(raw):
    """Bind all component bodies and prove its route remains reachable."""
    expected = {}
    native = kernels()
    for width in (32, 64):
        expected[f"opt_in_round_f{width}"] = traversal(width, with_abs=True)
        expected[f"opt_in_word_abs_f{width}"] = function(native, f"opt_in_word_abs_f{width}")
    for name, body in expected.items():
        require(function(raw, name) == body, "component function changed: " + name)
    unary = function(raw, "unary")
    actual = blocks(unary)
    select = actual.get("abs_common_select", b"")
    fallback = re.findall(rb"  branch absc_isabs abs_common_dtype\(absc_s,absc_op,absc_x\) ([A-Za-z_][A-Za-z_0-9]*)\(absc_s,absc_op,absc_x\)\n", select)
    require(len(fallback) == 1, "abs fallback route changed")
    wanted = blocks(route(fallback[0]))
    require(fallback[0].decode() in actual and fallback[0].decode() not in wanted, "invalid abs fallback target")
    for name, body in wanted.items():
        require(actual.get(name) == body, "component route changed: " + name)
    entry = re.search(rb" entry\(([A-Za-z_][A-Za-z_0-9]*)\)\n", unary)
    require(entry is not None, "unary entry")
    pending, reached = [entry[1].decode()], set()
    while pending:
        name = pending.pop()
        if name in reached:
            continue
        require(name in actual, "dangling unary branch: " + name)
        reached.add(name)
        body = actual[name]
        for match in re.finditer(rb"^  branch [A-Za-z_][A-Za-z_0-9]* ([A-Za-z_][A-Za-z_0-9]*)\([^)]*\) ([A-Za-z_][A-Za-z_0-9]*)\([^)]*\)\n", body, re.M):
            pending.extend((match[1].decode(), match[2].decode()))
        pending.extend(x.decode() for x in re.findall(rb"^  jump ([A-Za-z_][A-Za-z_0-9]*)\(", body, re.M))
    require(set(wanted) <= reached, "abs component is not reachable from the admitted unary entry")
    return {"functions": {name: sha(body) for name, body in expected.items()},
            "route_blocks": {name: sha(body) for name, body in wanted.items()},
            "route_normalized_sha256": sha(route(b"PREVIOUS")),
            "fallback_block": fallback[0].decode(),
            "all_abs_blocks_reachable": True, "original_wrappers_sha256": ORIGINAL_WRAPPERS,
            "original_prepare_sha256": ORIGINAL_PREPARE}


def project(parent):
    require(not re.search(rb"^fn opt_in_word_abs_f(?:32|64)\(", parent, re.M),
            "abs component already present")
    for width in (32, 64):
        require(function(parent, f"opt_in_round_f{width}") == traversal(width),
                "parent traversal differs from the reviewed shared traversal")
    unary = function(parent, "unary")
    sites = list(re.finditer(rb"  branch failed failure\(\) ([A-Za-z_][A-Za-z_0-9]*)\(s,operation,input\)\n", unary))
    require(len(sites) == 1, "one admitted unary route required")
    site = sites[0]
    projected = unary[:site.start()] + route(site[1]) + unary[site.end():]
    result = parent.replace(unary, projected, 1)
    for width in (32, 64):
        result = result.replace(traversal(width), traversal(width, with_abs=True), 1)
    result += kernels()
    admit_component(result)
    return result

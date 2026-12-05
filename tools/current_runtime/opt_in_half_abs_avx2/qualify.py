#!/usr/bin/env python3
"""Compare exact native half abs, its refusing predecessor, and pinned eager Torch."""
import argparse
import json
import os
from pathlib import Path
import resource
import struct
import sys


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from project import project
REPO = HERE.parents[2]
PKG = HERE.parent / "opt_in_sign_frac_autograd"
import importlib.util
spec = importlib.util.spec_from_file_location("sign_frac_observer", PKG / "qualify.py")
inherited = importlib.util.module_from_spec(spec)
spec.loader.exec_module(inherited)
load, sha = inherited.load, inherited.sha

def pack(values):
    return struct.pack(f"<{len(values)}H", *values)

def check(a):
    import torch
    prod = load(HERE.parent / "opt_in_integral_prod/qualify.py", "oracle_prod")
    old = load(HERE.parent / "opt_in_round_rne/qualify.py", "oracle_round")
    life = load(HERE.parent / "opt_in_count_nonzero/lifecycle.py", "owner_life")
    count = load(HERE.parent / "opt_in_count_nonzero/qualify.py", "owner_count")
    w = prod.load(REPO / "tests/integer_tensor_review/wire/protocol.py", "half_abs_wire", prod.WIRE)
    prod.bind(REPO / "tests/half_logical/native.py", prod.OWNER)
    sys.path.insert(0, str(REPO / "tests"))
    from half_logical.native import Memory
    assert not sys.flags.optimize
    assert os.environ.get("ATEN_CPU_CAPABILITY") == "avx2"
    assert torch.backends.cpu.get_cpu_capability() == "AVX2"
    torch.set_num_threads(1)
    assert torch.get_num_threads() == 1
    a.output.mkdir(parents=True, exist_ok=False)
    oracle = a.output / "oracle"
    oracle.mkdir()
    prod.observe(REPO, oracle, a.install_report, [])
    assert sha(a.parent.read_bytes()) == "7ab7286bb557f281e7cd9bf4c81039e5e6abc3f3f6f6143a4917dc4ec89dba30"
    data = project(a.parent_source.read_bytes())
    assert data == (a.build / "runtime.hepta").read_bytes() == (a.second_build / "runtime.hepta").read_bytes()
    native = (a.build / "heptatorch").read_bytes()
    assert native == (a.second_build / "heptatorch").read_bytes()
    first = {p.name: sha(p.read_bytes()) for p in a.build.glob("*.o")}
    second = {p.name: sha(p.read_bytes()) for p in a.second_build.glob("*.o")}
    assert len(first) == 16 and first == second

    def session(path, name):
        s = w.Session(path, directory=a.output / name)
        count.initialize(prod, w, s, Memory, life)
        return s

    def output(s, token, expected, code, parents):
        m = prod.meta(w, s, token)
        raw, node = prod.physical(s, Memory, token, m)
        assert m["rank"] == expected.ndim and m["numel"] == expected.numel()
        assert tuple(m["shape"][:m["rank"]]) == tuple(expected.shape)
        assert tuple(m["strides"][:m["rank"]]) == expected.stride()
        assert node[72] == code and node[51] == node[5] == 0
        assert m["requires_grad"] == m["storage_offset"] == m["version"] == 0
        assert all(m["storage_id"] != x["storage_id"] and m["version_id"] != x["version_id"] for x in parents)
        assert raw == bytes(expected.untyped_storage()), (code, tuple(expected.shape), next((i for i,(x,y) in enumerate(zip(raw,bytes(expected.untyped_storage()))) if x != y),None))
        for start in range(0, max(1, expected.numel()), 1024):
            n = min(1024, expected.numel() - start)
            r = s.run([(98, token, start, n)])[0]
            assert r["value"] == n and r["payload"] == raw[start*2:(start+n)*2]
        return sha(raw)

    rows = []
    controls = []
    for code, dtype, bits in ((5, torch.float16, 0x7C00), (6, torch.bfloat16, 0x7F80)):
        s = session(a.build / "heptatorch", f"native-{code}")
        p = session(a.parent, f"prior-{code}")

        def run(label, raw, shape):
            torch_input = torch.frombuffer(bytearray(raw), dtype=dtype, count=max(1, len(raw)//2)) if raw else torch.empty(0,dtype=dtype)
            expected = torch_input.reshape(shape).abs()
            old_root = prod.create(w, p, code, shape, raw)
            p.error([(3, 26, old_root)], 7)
            p.run([(41, old_root)])
            root = prod.create(w, s, code, shape, raw)
            ims = [prod.meta(w, s, root)]
            y = s.run([(3, 26, root)])[0]["value"]
            assert ims[0] == prod.meta(w, s, root)
            assert prod.physical(s, Memory, root, ims[0])[0] == raw
            s.run([(41, root)])
            result = output(s, y, expected, code, ims)
            s.run([(41, y)])
            rows.append({"dtype":code,"case":label,"shape":shape,
                         "words":expected.numel(), "input_sha256":sha(raw), "output_sha256":result})

        # All 65,536 words: once in full vector blocks and once in scalar tails.
        for start in range(0, 65536, 1024):
            run("bit-space-vector", pack(range(start, start+1024)), (1024,))
        for start in range(0, 65536, 31):
            stop = min(65536, start+31)
            run("bit-space-scalar", pack(range(start, stop)), (stop-start,))
        payload = (0x8000, 0, 1, 0x8001, bits-1, bits, 0x8000|bits,
                   bits+1, 0x8001|bits, bits+3, 0x8003|bits, bits+49)
        for n in (0,1,2,15,16,17,31,32,33,63,64,65,95,96,97,127,128,129):
            run("vector-tail", pack((payload*11)[:n]), (n,))
        for value in payload:
            run("scalar",pack([value]),())
        for n in (32767,32768):
            run("cap", pack((payload*2731)[:n]), (n,))

        for shape, raw in [((1,1), pack([0])), ((32769,),pack([0]*32769))]:
            t = prod.create(w,s,code,shape,raw)
            s.error([(3, 26, t)], 7)
            s.run([(41,t)])
        raw = pack((payload*2731)[:32768])
        view = prod.create(w, s, code, (32768,), raw)
        ims = [prod.meta(w, s, view)]
        req = w.packet([(3,26,view)])
        rlim = resource.prlimit(s.pid, resource.RLIMIT_AS)
        vm = int(next(line.split()[1] for line in Path(f"/proc/{s.pid}/status").read_text().splitlines() if line.startswith("VmSize:")))*1024
        limit = vm + 1024*1024
        outputs = []
        try:
            resource.prlimit(s.pid, resource.RLIMIT_AS, (limit, rlim[1]))
            for i in range(128):
                before = s.owner()
                status, records = w.parse(s.exchange(req))
                if status:
                    assert status == 3 and records == [] and before == s.owner()
                    break
                assert len(records)==1
                outputs.append(records[0]["value"])
            else:
                raise AssertionError("no physical resource refusal")
        finally:
            if s.poll() is None:
                resource.prlimit(s.pid, resource.RLIMIT_AS, rlim)
        status, records = w.parse(s.exchange(req))
        assert status == 0 and len(records) == 1
        y = records[0]["value"]
        assert ims == [prod.meta(w, s, view)]
        assert prod.physical(s, Memory, view, ims[0])[0] == raw
        s.run([(41,view)])
        expected = torch.frombuffer(bytearray(raw),dtype=dtype).abs()
        digest = output(s,y,expected,code,ims)
        s.run([(41,z) for z in outputs+[y]])
        old.finish(s,life,Memory)
        old.finish(p,life,Memory)
        controls.append({"dtype":code,"refusal_at":i,"limit_bytes":limit,"replay_bytes":65536,"replay_sha256":digest,"native_frames":s.frames,"prior_frames":p.frames})
    return {"status":"SCOPED_PASS","profile":"ATEN_CPU_CAPABILITY=avx2; Torch threads=1",
            "source_sha256":sha(data),"native_sha256":sha(native),"object_sha256":first,
            "case_count":len(rows),"words":sum(x["words"] for x in rows),"cases":rows,
            "resource_controls":controls,"canonical_credit":False,"full_pytorch_rewrite_complete":False}

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("parent","parent-source","build","second-build","install-report","output"):
        p.add_argument("--"+name,type=Path,required=True)
    a = p.parse_args()
    result = check(a)
    (a.output/"result.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k not in ("cases","object_sha256")},sort_keys=True))

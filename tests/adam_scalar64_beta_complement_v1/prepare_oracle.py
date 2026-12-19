"""Freeze complete IEEE beta-complement cases without importing HIA or Torch."""
import argparse, hashlib, json, math, random, struct
from pathlib import Path
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def word64(x):return struct.unpack("<Q",struct.pack("<d",x))[0]
def value64(x):return struct.unpack("<d",struct.pack("<Q",x))[0]
def word32(x):return struct.unpack("<I",struct.pack("<f",x))[0]
def value32(x):return struct.unpack("<f",struct.pack("<f",x))[0]
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=False)
    planned=[]
    def add(bits,group):planned.append({"beta_bits":bits,"group":group})
    edges=[0.0,-0.0,math.ulp(0.0),-math.ulp(0.0),0.125,0.25,0.5,0.75,0.9,0.999,
           1e-8,1e-3,math.nextafter(0.5,0.0),math.nextafter(0.5,1.0),math.nextafter(1.0,0.0),
           1.0,math.nextafter(1.0,2.0),-0.5,-1.0,math.inf,-math.inf,
           float.fromhex("0x1.fffffffffffffp+1023"),float.fromhex("0x1p-1022"),
           float.fromhex("0x0.fffffffffffffp-1022"),2.0**-1073]
    for x in edges:add(word64(x),"fixed-boundary")
    for x in [0x7ff0000000000001,0x7ff8000000000000,0x7fffffffffffffff,
              0xfff0000000000001,0xfff8000000000000,0xffffffffffffffff]:
        add(x,"NaN-payload")
    for k in range(1,54):
        center=1.0-2.0**-k
        add(word64(center),"one-minus-power-"+str(k))
        if k in (1,2,3,23,24,25,26,27,51,52,53):
            add(word64(math.nextafter(center,0.0)),"power-neighbor-below-"+str(k))
            add(word64(math.nextafter(center,math.inf)),"power-neighbor-above-"+str(k))
    rng=random.Random(3700641)
    for i in range(16):add((1022<<52)|rng.getrandbits(52),"seeded-valid-near-one-"+str(i))
    for i in range(32):add(rng.getrandbits(64),"seeded-all-bits-"+str(i))
    groups={}
    for row in planned:groups.setdefault(row["beta_bits"],[]).append(row["group"])
    cases=[];catalog=[];valid_count=0
    for bits,labels in groups.items():
        beta=value64(bits);valid=0.0<=beta<1.0;valid_count+=int(valid)
        c64=word64(1.0-beta) if valid else 2**64-1
        c32=word32(1.0-beta) if valid else 2**64-1
        catalog.append({"beta_hex":format(bits,"016x"),"groups":labels,"accepted":valid,
                        "complement64_hex":format(c64,"016x"),"complement32_hex":format(c32,"016x")})
        for suffix,expected in [("64",c64),("32",c32)]:
            cases.append({"function":"adam_scalar64_beta_complement"+suffix,
                          "arguments":[bits],"expected":{"status":"returned","values":[expected]}})
    work={"schema":"hepta.hia.agent.workload.v1","cases":cases,"warmup_iterations":0,"repetitions":1}
    pretty=(json.dumps(work,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    compact=(json.dumps(work,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
    assert len(cases)==2*len(groups) and len(cases)<=512 and len(compact)<=65536
    (a.output/"workload.json").write_bytes(pretty);(a.output/"workload-compact.json").write_bytes(compact)
    demos=[]
    for beta in [0.9,0.999,math.nextafter(1.0,0.0),1.0-2.0**-26]:
        demos.append({"beta64_hex":format(word64(beta),"016x"),
                      "correct_complement32_hex":format(word32(1.0-beta),"08x"),
                      "premature_complement32_hex":format(word32(1.0-value32(beta)),"08x")})
    meta={"schema":"heptatorch.adam.scalar64-beta-complement.oracle.v1",
          "status":"FROZEN_INDEPENDENT_EXPECTATIONS_NATIVE_PENDING",
          "planned_rows":len(planned),"unique_beta_words":len(groups),"cases":len(cases),
          "accepted_beta_words":valid_count,"rejected_beta_words":len(groups)-valid_count,
          "planned_groups":planned,"catalog":catalog,"regressions":demos,
          "workload":pin(pretty),"compact_workload":pin(compact),
          "oracle":"CPython binary64 subtraction; struct.pack rounds the result to binary32; exact original uint64 inputs",
          "rejected_result_hex":"ffffffffffffffff","source_imported":False,"Torch_executed":False,
          "numeric_domain":"ordered beta in [0,1), both signed zero accepted; NaN and negative nonzero rejected",
          "full_bias_correction_pow_qualified":False,"optimizer_wire_integrated":False,
          "full_PyTorch_rewrite_complete":False}
    raw=(json.dumps(meta,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    (a.output/"oracle.json").write_bytes(raw)
    print(json.dumps({k:meta[k] for k in ["cases","unique_beta_words","accepted_beta_words","rejected_beta_words","compact_workload"]},sort_keys=True))
if __name__=="__main__":main()

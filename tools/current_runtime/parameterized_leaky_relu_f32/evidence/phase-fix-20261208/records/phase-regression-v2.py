#!/usr/bin/env python3
"""Isolate the LeakyReLU broadcast-seed fix with direct leaves, on two real ELFs."""
from pathlib import Path
import fcntl,hashlib,importlib.util,json,struct,sys,traceback
B=Path("/home/qq/heptatorch-cbbf7222-20261208");R=B/"development";H=R/"tools/current_runtime";D=H/"parameterized_leaky_relu_f32"
OUT=B/"leaky-binary64-phase-regression-v2"
def sha(b):return hashlib.sha256(b).hexdigest()
def save(p,v):p.write_text(json.dumps(v,indent=2,sort_keys=True)+"\n")
def load(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def f64(w):return struct.unpack("<d",struct.pack("<Q",w))[0]
def main():
 OUT.mkdir(exist_ok=False);(OUT/"oracle").mkdir()
 project=load(D/"project.py","phase_reg_project");inputs=project.verify_inputs(R)
 witness=load(D/"broadcast_phase/qualify.py","phase_reg_cases")
 layout=load(H/"opt_in_round_strided/qualify.py","phase_reg_layout");mods=layout.dependencies(R)
 common,prod,count,life,old=(mods[n] for n in ("common","prod","count","life","round"))
 _,checks=prod.observe(R,OUT/"oracle",B/"pytorch-install.json",[])
 assert len(checks)==11 and all(checks.values())
 import torch
 assert torch.get_num_threads()==1 and torch.backends.cpu.get_cpu_capability()=="AVX2"
 wire=prod.load(R/"tests/integer_tensor_review/wire/protocol.py","phase_reg_wire",prod.WIRE)
 prod.bind(R/"tests/half_logical/native.py",prod.OWNER);sys.path.insert(0,str(R/"tests"))
 from half_logical.native import Memory
 directories={"old":B/"leaky-binary64-ci-v1/first/native","fixed":B/"leaky-binary64-phase-build-v2/candidate/native"}
 expected={"old":("079bc0a2485552bd1d0577efa11f5987ab3b50ce96ae9dcc98c69fe600b8f702","0ddadc97c0716a53573166c8852ae51f51242ede5d3a415234d3f16d3be3cff8"),"fixed":("49f8dfda01aa293461e2d19765868ad1185ff1fc579ea6a0266638ac783320ce","a481da0ff1b5b398b5f2f07274bf091466513bec59372c36c9572f21d10d7606")}
 builds,sources,sessions={},{},{}
 for label,path in directories.items():
  builds[label],_=common.admit_build(R,path);sources[label]=(path/"runtime.hepta").read_bytes()
  assert (sha(sources[label]),builds[label]["native_sha256"])==expected[label]
  sessions[label]=wire.Session(path/"heptatorch",directory=OUT/label)
  count.initialize(prod,wire,sessions[label],Memory,life)
 project.verify((B/"fixed858/candidate/aggregate.hepta").read_bytes(),sources["fixed"])
 oldb,newb=map(project.bodies,(sources["old"],sources["fixed"]))
 assert {n for n in oldb if oldb[n]!=newb[n]}=={"native_parameterized_leaky_phase"}
 assert sources["fixed"].replace(newb["native_parameterized_leaky_phase"],oldb["native_parameterized_leaky_phase"],1)==sources["old"]
 rows=[]
 try:
  for n in (17,33):
   for slope,alpha in witness.SLOPES:
    for xf,xw in witness.INPUTS:
     for gf,gw in witness.SEEDS:
      name=f"n{n}-{slope}-{xf}-{gf}";save(OUT/"current-case.json",{"case":name})
      raw=struct.pack("<"+"I"*n,*([xw]*n));seed=struct.pack("<I",gw)
      px=torch.frombuffer(bytearray(raw),dtype=torch.float32).requires_grad_()
      pg0=torch.frombuffer(bytearray(seed),dtype=torch.float32);pg=torch.as_strided(pg0,(n,),(0,))
      py=torch.nn.functional.leaky_relu(px,negative_slope=f64(alpha));py.backward(pg)
      wanted_output=bytes(py.untyped_storage());wanted_gradient=bytes(px.grad.untyped_storage())
      row={"name":name,"n":n,"slope_binary64":f"{alpha:016x}","input_word":f"{xw:08x}","seed_word":f"{gw:08x}","expected_output_hex":wanted_output.hex(),"expected_gradient_hex":wanted_gradient.hex(),"observations":{}}
      for label,a in sessions.items():
       x=prod.create(wire,a,0,(n,),raw,1);xm=prod.meta(wire,a,x)
       y=a.run([(3,65541,x,alpha)])[0]["value"];ym=prod.meta(wire,a,y);physical,node=prod.physical(a,Memory,y,ym)
       assert physical==wanted_output and node[5]==62 and node[22]==alpha
       g0=prod.create(wire,a,0,(1,),seed,0);g=a.run([old.view_packet(wire,g0,(n,),(0,),0)])[0]["value"]
       a.run([(41,g0)]);assert a.run([(29,y,g)])[0]["value"]==1
       got=a.run([(11,x)])[0];assert got["value"]==n
       match=got["payload"]==wanted_gradient
       assert label=="old" or match,(name,"fixed-gradient",got["payload"].hex(),wanted_gradient.hex())
       assert prod.meta(wire,a,x)==xm and prod.physical(a,Memory,x,xm)[0]==raw
       assert a.run([(39,g,0,n)])[0]["payload"]==seed*n
       a.run([(41,g),(41,y),(41,x)]);counts=life.counts(a.owner(),Memory)
       assert counts["valid_descriptors"]==0 and all(counts["live_objects"][i]==0 for i in (0,2,3,6))
       row["observations"][label]={"gradient_matches":match,"gradient_hex":got["payload"].hex(),"terminal_counts":counts}
      rows.append(row)
  assert len(rows)==54 and sum(not r["observations"]["old"]["gradient_matches"] for r in rows)==24
  terminals={label:old.finish(a,life,Memory) for label,a in sessions.items()}
  assert all(common.admit_build(R,directories[label])[0]==build for label,build in builds.items())
  assert all(p.read_bytes()==raw for p,raw in inputs.items())
 except BaseException:
  save(OUT/"partial-cases.json",rows);save(OUT/"failure.json",{"status":"FAIL","traceback":traceback.format_exc(),"full_component_qualified":False})
  for a in sessions.values():
   if a.poll() is None:a.finish()
  raise
 save(OUT/"cases.json",rows)
 report={"schema":"heptatorch.leaky-broadcast-seed-phase-regression.v1","status":"PASS_TARGETED_REGRESSION_ONLY","cases":54,"old_expected_numerical_mismatches":24,"fixed_gradient_matches":54,"fixed_backward_calls":54,"builds":{k:{"source_sha256":v["source_sha256"],"native_sha256":v["native_sha256"]} for k,v in builds.items()},"single_function_change_verified":True,"oracle_checks":checks,"terminal_counts":terminals,"script_sha256":sha(Path(__file__).read_bytes()),"case_script_sha256":sha((D/"broadcast_phase/qualify.py").read_bytes()),"cases_sha256":sha((OUT/"cases.json").read_bytes()),"source_inputs":{str(p):sha(raw) for p,raw in inputs.items()},"native_executed":True,"pytorch_executed":True,"full_component_qualified":False,"canonical_credit":False}
 save(OUT/"report.json",report)
 print(json.dumps({k:report[k] for k in ("status","cases","old_expected_numerical_mismatches","fixed_gradient_matches","builds")}),flush=True)
if __name__=="__main__":
 with (B/"oracle.lock").open("a+b") as lock:
  fcntl.flock(lock.fileno(),fcntl.LOCK_EX);main()

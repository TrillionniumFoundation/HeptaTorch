#!/usr/bin/env python3
"""Preserve scalar Softmax backward NaN words using existing private exact arithmetic."""
import hashlib, importlib.util, json, sys, time, traceback
from pathlib import Path
BASE=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
PARENT=BASE/"integrated-math-targeted1295-draft-v1/source-v1"
OUT=BASE/"softmax-scalar-nan1295-draft-v1/source-v1"
TOOLS=BASE/"HeptaTorch/tools/current_runtime"
HELPER=BASE/"continuation-inputs/derive-integrated-math-targeted1295-v1.py"
HELPER_SHA="f2efa47d5b386724977ce381fd3e80f049062ab97de64be024c364660faa2e5f"
PARENT_SHA="aae68ceb86d3c542beef9804411bf251e5eebbbfd4461c7fca096797bc097a78"
PARENT_PROOF="48c9eafca02e1f09d0cc4a4964f5581c35f940163fd68a8f493d798ee9b72bce"
PARENT_REPORT="04383e60894d03d64a7b3da39da662aba67fba65fff67a4ecb9c06aeb39368b5"
PARENT_AUTHORITY="ff4861f5b51b4de990f07f1bf61c9a55841f6cd2e25eb8e87ac6ade984adccff"
OLD_FUNCTION="16d7c60d5f81eb852ddb3e785bc33671d05184da9072b722a96afc4288680d92"
sha=lambda b:hashlib.sha256(b).hexdigest()
def require(ok,message):
 if not ok:raise ValueError(message)
def unwrap(r):
 require(not r.get("isError"),"actual tool result not an error")
 return r.get("structuredContent") or json.loads(next(x["text"]for x in r["content"]if x["type"]=="text"))
def main():
 started=time.monotonic()
 require(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
         and sys.version_info[:2]==(3,12),"original isolated CPython3.12")
 raw=HELPER.read_bytes();require(sha(raw)==HELPER_SHA,"whole original composition utility")
 spec=importlib.util.spec_from_file_location("scalar1295_original_composition_utility",HELPER)
 u=importlib.util.module_from_spec(spec);sys.modules[spec.name]=u
 exec(compile(raw,str(HELPER),"exec",dont_inherit=True,optimize=0),u.__dict__)
 u.OUT=OUT;u.WATCH={}
 OUT.mkdir(parents=True,exist_ok=False)
 u.bind(HELPER,HELPER_SHA);controller=u.bind(Path(__file__).resolve())
 parent=u.bind(PARENT/"aggregate.hepta",PARENT_SHA)
 parent_proof=json.loads(u.bind(PARENT/"whole-parent-inverses.json",PARENT_PROOF))
 parent_report=json.loads(u.bind(PARENT/"report.json",PARENT_REPORT))
 authority=json.loads(u.bind(PARENT/"actual-authority-raw-v1.json",PARENT_AUTHORITY))
 st=unwrap(authority["status_raw_call_tool_result"]);op=unwrap(authority["output_raw_call_tool_result"])
 require(st["job_id"]=="1a266b1a8de-10ced-a831" and st["state"]=="succeeded" and st["exit_code"]==0
         and st["output_complete"] and st["output_durable"] and op["stdout"]["eof"] and op["stderr"]["eof"]
         and op["stdout"]["size"]==333 and op["stdout"]["next_offset"]==333 and op["stderr"]["size"]==0,
         "actual complete parent source authority")
 require(parent_report["source_sha256"]==PARENT_SHA and parent_report["functions"]==1295
         and parent_report["physical_units"]==26 and parent_report["whole_two_parent_and_common_byte_inverses"],
         "exact completed parent source report")
 build=u.module(PARENT/"build.py",u.BUILD,"scalar1295_original_owners_build")
 original=u.module(TOOLS/"build.py",u.ORIGINAL_BUILD,"scalar1295_original_global_build")
 require(build.LIMITS==original.LIMITS and build.COMPILER==original.COMPILER
         and build.LINKER==original.LINKER and build.INSPECTOR==original.INSPECTOR,"original limits/toolchain")
 parsed=build.parse_source(parent);bodies=u.dissect(parent,1295)["bodies"]
 require(parsed["definitions"]==bodies,"independent and original full parser agree")
 old=bodies["back_softmax"];require(sha(old)==OLD_FUNCTION,"same complete scalar function as actual failed1247")
 edits=[
  (b'  v33:u64 = call(v26,v27) {"function":"mulf"}\n',b'  v33:u64 = call(v26,v27) {"function":"native_softmax_exact_mul"}\n'),
  (b'  v34:u64 = call(v26,v33) {"function":"subf"}\n',b'  v34:u64 = call(v26,v33) {"function":"native_softmax_exact_sub"}\n'),
  (b'  v35:u64 = call(v27,v34) {"function":"mulf"}\n',b'  v35:u64 = call(v27,v34) {"function":"native_softmax_exact_mul"}\n')]
 new=old
 for before,after in edits:new=u.once(new,before,after)
 require(old.splitlines()[0]==new.splitlines()[0],"entire ABI and effects unchanged")
 new_parts=new.split(b"block b4(",1);old_parts=old.split(b"block b4(",1)
 require(new_parts[1]==old_parts[1],"whole scalar LogSoftmax and rank-positive dispatch unchanged")
 candidate=u.once(parent,old,new)
 restored=u.once(candidate,new,old);require(restored==parent,"entire1295 parent inverse including header/order")
 child=build.parse_source(candidate);parts=u.dissect(candidate,1295)["bodies"]
 require(child["definitions"]==parts and child["signatures"]==parsed["signatures"],"all complete signatures/effects unchanged")
 require({n for n in bodies if bodies[n]!=parts[n]}=={"back_softmax"},"only one complete function differs")
 require(all(parts[n]==bodies[n]for n in bodies if n!="back_softmax"),"all1294 other complete bodies unchanged")
 helpers={"native_softmax_exact_mul":"82b00bda5f5f8b905ebbcb775551abc3788c241414e4ce7c2a526faaaa7d6d31",
          "native_softmax_exact_sub":"3b17dc953d91425378409b9bd5a969eb3686cdebaf40db3384e0880caf4400b8"}
 for n,pin in helpers.items():require(sha(parts[n])==pin,"existing private exact helper unchanged")
 parent_restorations=[]
 for recipe in parent_proof["parents"]:
  recovered=u.restore(restored,recipe);physical=u.bind(Path(recipe["source_path"]),recipe["sha256"])
  require(recovered==physical,"complete composed-parent inverse "+recipe["name"])
  parent_restorations.append(dict(name=recipe["name"],path=recipe["source_path"],bytes=len(physical),
                                  sha256=sha(physical),whole_bytes_equal=True))
 owners=u.bind(PARENT/"owners.hepta",u.OWNERS);step=u.bind(PARENT/"step_impl.hepta",u.STEP)
 rng=u.bind(TOOLS/"source/units/rng03.hepta",u.RNG)
 u.emit("aggregate.hepta",candidate);u.emit("before/back_softmax.hepta",old);u.emit("after/back_softmax.hepta",new)
 u.emit("restored-parent1295.hepta",restored)
 for name,raw in [("owners.hepta",owners),("step_impl.hepta",step),("build.py",u.bind(PARENT/"build.py",u.BUILD)),
                  ("partition.py",u.bind(TOOLS/"partition.py",u.PARTITION)),("derive_source.py",controller)]:
  u.emit(name,raw)
 alpha=u.module(TOOLS/"integrated_activation1119_ssa/alpha.py",u.ALPHA,"scalar1295_original_alpha")
 provider=u.module(TOOLS/"integrated_activation1119_ssa/project.py",u.PROVIDER,"scalar1295_original_signatures")
 support={};sigs=provider.signatures(parts,support)
 for path,raw in support.items():require(u.bind(path,sha(raw))==raw,"all signature support bytes")
 for raw in (owners,rng):
  for n,(params,results,effects)in build.parse_source(raw,unit=True)["signatures"].items():
   expected=(tuple(x.decode()for x in params),tuple(x.decode()for x in results))
   require(n not in sigs or sigs[n]==expected,"unchanged complete support ABI "+n)
 audits=[]
 for n,body in parts.items():
  alpha.audit(body,sigs,True);fn=alpha.parse(body,sigs)
  maximum=max(len(block["parameters"])for block in fn["blocks"])
  require(maximum<=build.LIMITS["parameters"]==16,"original block parameter ceiling")
  audits.append(dict(name=n,bytes=len(body),sha256=sha(body),blocks=len(fn["blocks"]),maximum_block_parameters=maximum))
 u.save("all-function-ssa.json",audits)
 partition=u.module(TOOLS/"partition.py",u.PARTITION,"scalar1295_original_partition")
 require(partition.build.LIMITS==build.LIMITS,"original partition limits");partition.build=build
 units=partition.partition(candidate,rng,owners,"softmax_scalar1295")
 require(len(units)==26,"unchanged26 physical units")
 manifest=dict(schema="heptatorch.complete-runtime-source.v1",name="softmax-scalar-nan1295-source-v1",
               runtime=dict(path="runtime.hepta",sha256=sha(candidate),
                            **{k:child[k]for k in ("functions","blocks","instructions")}),units=[])
 u.emit("partition/runtime.hepta",candidate)
 for name,raw in units:
  path="units/"+name+".hepta";u.emit("partition/"+path,raw)
  manifest["units"].append(dict(name=name,path=path,sha256=sha(raw)))
 u.save("partition/manifest.json",manifest)
 actual,checked,summary=build.check_sources(manifest,OUT/"partition",u.bind)
 require(actual==candidate and len(checked)==26,"original complete source/partition reader")
 diagnosis=u.bind(BASE/"softmin1247-case3-first-gradient-readonly-v1/case3-complete-comparison.json",
                  "bc5be9a23e9d9c1e5b993e0f0dbde87ccf43ab35319b8f9813d27ce0eb03d643")
 u.emit("original-failure-case3.json",diagnosis)
 proof=dict(schema="heptatorch.scalar-softmax1295.complete-single-function-inverse.v1",
            source_sha256=sha(candidate),parent_source_sha256=PARENT_SHA,functions=1295,
            original_function_sha256=sha(old),derived_function_sha256=sha(new),
            original_function=old.decode(),derived_function=new.decode(),
            edits=[dict(before=a.decode(),after=b.decode(),count=1)for a,b in edits],
            whole_parent_byte_inverse=True,all1294_other_bodies_unchanged=True,
            whole_three_composed_parent_inverses=parent_restorations,
            parent_proof_path=str(PARENT/"whole-parent-inverses.json"),parent_proof_sha256=PARENT_PROOF,
            scalar_logsoftmax_and_non_scalar_dispatch_unchanged=True,global_arithmetic_unchanged=True,
            existing_private_helpers=helpers,no_native_qualification_transfer=True)
 u.save("whole-source-derivation.json",proof)
 for path,raw in list(u.WATCH.items()):require(u.bind(path,sha(raw))==raw,"all original inputs unchanged")
 u.save("input-inventory.json",{str(path):dict(bytes=len(raw),sha256=sha(raw))for path,raw in u.WATCH.items()})
 report=dict(status="PASS_SCALAR_SOFTMAX1295_SOURCE_INVERSE_SSA_PARTITION_ONLY",
             source_sha256=sha(candidate),source_bytes=len(candidate),parent_source_sha256=PARENT_SHA,
             functions=1295,blocks=child["blocks"],instructions=child["instructions"],physical_units=26,
             changed_complete_functions=["back_softmax"],changed_calls=3,unchanged_complete_functions=1294,
             original_function_sha256=sha(old),derived_function_sha256=sha(new),
             whole_parent_byte_inverse=True,whole_three_composed_parent_inverses=True,
             original_limits=build.LIMITS,partition_summary=summary,all_inputs_unchanged=True,
             original_sources_modified=False,reference_executed=False,interpreter_executed=False,
             compiler_executed=False,native_executed=False,whole800_source_seal=False,two_cold_qualification=False,
             parent_native_results_transferred=False,full_pytorch_rewrite_complete=False,
             seconds=time.monotonic()-started)
 u.save("report.json",report)
 print(json.dumps({k:report[k]for k in("status","source_sha256","functions","physical_units","changed_calls","native_executed")},sort_keys=True),flush=True)
if __name__=="__main__":
 try:main()
 except BaseException:
  if OUT.exists()and not(OUT/"failure.json").exists():
   with(OUT/"failure.json").open("xb")as stream:
    stream.write((json.dumps(dict(status="FAIL",traceback=traceback.format_exc(),
                                  original_sources_modified=False,native_executed=False),indent=2)+"\n").encode())
  raise

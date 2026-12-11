#!/usr/bin/env python3
"""Preserve Softmax backward double-NaN priority by one op20 operand-order edit."""
import hashlib, importlib.util, json, sys, time, traceback
from pathlib import Path
BASE=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
PARENT=BASE/"softmax-vector-nan1296-draft-v1/source-v1"
SCALAR=BASE/"softmax-scalar-nan1295-draft-v1/source-v1"
COMPOSED=BASE/"integrated-math-targeted1295-draft-v1/source-v1"
GENERATOR_ORIGIN=BASE/"continuation-inputs/derive-softmax-vector-order1296-v1-derivation.json"
OUT=BASE/"softmax-vector-order1296-draft-v1/source-v1"
TOOLS=BASE/"HeptaTorch/tools/current_runtime"
HELPER=BASE/"continuation-inputs/derive-integrated-math-targeted1295-v1.py"
HELPER_SHA="f2efa47d5b386724977ce381fd3e80f049062ab97de64be024c364660faa2e5f"
PARENT_SHA="2423d17421c15f0cd44e41b7c013705369a1ca4169e510cee40cba8bfdb6fa2d"
PARENT_PROOF="2bcf778dc68ba299321a0ef89ae2c0eefd2ada4e36052b445274b06facdae151"
SCALAR_SHA="1d8829c66f5945a55f1bb0067f8406b42a9b29490da28898f144bc84d30db0a0"
SCALAR_PROOF="533f7ba81747964d39646a51fe6676ed75f6fdb80212e87082b0cd0d555aff9b"
COMPOSED_SHA="aae68ceb86d3c542beef9804411bf251e5eebbbfd4461c7fca096797bc097a78"
COMPOSED_PROOF="48c9eafca02e1f09d0cc4a4964f5581c35f940163fd68a8f493d798ee9b72bce"
PARENT_REPORT="4bac134030ea735ac5e543d12506897661d91985d894d3fd630178c7b4b89ccc"
PARENT_AUTHORITY="21712b36c9cea1fd96851486c1a6443a7bf090291fc04cc95023436cf39ae22e"
OLD_FUNCTION="d9769fa064127b8ed391da8b1203452df3bfe71cf2da4a6392a0320bc0df2c46"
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
 spec=importlib.util.spec_from_file_location("order1296_original_composition_utility",HELPER)
 u=importlib.util.module_from_spec(spec);sys.modules[spec.name]=u
 exec(compile(raw,str(HELPER),"exec",dont_inherit=True,optimize=0),u.__dict__)
 u.OUT=OUT;u.WATCH={}
 OUT.mkdir(parents=True,exist_ok=False)
 u.bind(HELPER,HELPER_SHA);controller=u.bind(Path(__file__).resolve())
 generator_origin=json.loads(u.bind(GENERATOR_ORIGIN))
 require(sha(controller)==generator_origin["derived_sha256"],"whole current source generator")
 restored_generator=controller.decode()
 for edit in reversed(generator_origin["edits"]):
  require(restored_generator.count(edit["after"])==edit["count"],"whole generator inverse occurrence")
  restored_generator=restored_generator.replace(edit["after"],edit["before"])
 require(restored_generator==generator_origin["original_full_source"] and
  restored_generator.encode()==u.bind(Path(generator_origin["original_path"]),generator_origin["original_sha256"]),"entire original generator inverse")
 parent=u.bind(PARENT/"aggregate.hepta",PARENT_SHA)
 parent_proof=json.loads(u.bind(PARENT/"whole-source-derivation.json",PARENT_PROOF))
 parent_report=json.loads(u.bind(PARENT/"report.json",PARENT_REPORT))
 authority=json.loads(u.bind(PARENT/"actual-authority-raw-v1.json",PARENT_AUTHORITY))
 st=unwrap(authority["status_raw_call_tool_result"]);op=unwrap(authority["output_raw_call_tool_result"])
 require(st["job_id"]=="1a266e894aa-10ced-aaf1" and st["state"]=="succeeded" and st["exit_code"]==0
         and st["output_complete"] and st["output_durable"] and op["stdout"]["eof"] and op["stderr"]["eof"]
         and op["stdout"]["size"]==246 and op["stdout"]["next_offset"]==246 and op["stderr"]["size"]==0,
         "actual complete parent source authority")
 require(parent_report["source_sha256"]==PARENT_SHA and parent_report["functions"]==1296
         and parent_report["physical_units"]==26 and parent_report["whole_parent_byte_inverse"] and parent_report["whole_three_composed_parent_inverses"],
         "exact completed parent source report")
 build=u.module(PARENT/"build.py",u.BUILD,"order1296_original_owners_build")
 original=u.module(TOOLS/"build.py",u.ORIGINAL_BUILD,"order1296_original_global_build")
 require(build.LIMITS==original.LIMITS and build.COMPILER==original.COMPILER
         and build.LINKER==original.LINKER and build.INSPECTOR==original.INSPECTOR,"original limits/toolchain")
 parsed=build.parse_source(parent);bodies=u.dissect(parent,1296)["bodies"]
 require(parsed["definitions"]==bodies,"independent and original full parser agree")
 old=bodies["back_softmax_group"];require(sha(old)==OLD_FUNCTION,"same complete function as actual failed1296 case171")
 edits=[
  (b'  v172:u64 = call(v157,v171) {"function":"native_softmax_exact_mul"}\n',
   b'  v172:u64 = call(v171,v157) {"function":"native_softmax_exact_mul"}\n')]
 new=old
 for before,after in edits:new=u.once(new,before,after)
 require(old.splitlines()[0]==new.splitlines()[0],"entire ABI and effects unchanged")
 new_parts=new.split(b"block b11(",1);old_parts=old.split(b"block b11(",1)
 require(new_parts[1]==old_parts[1],"whole LogSoftmax output branch and common gradient accumulation unchanged")
 require(new.split(b"block b10(",1)[0]==old.split(b"block b10(",1)[0],"all original reduction and mapping bytes unchanged")
 inverse=new
 for before,after in reversed(edits):inverse=u.once(inverse,after,before)
 require(inverse==old,"whole complete one-function inverse")
 candidate=u.once(parent,old,new)
 restored=u.once(candidate,new,old);require(restored==parent,"entire1296 vector parent inverse including header/order")
 child=build.parse_source(candidate);parts=u.dissect(candidate,1296)["bodies"]
 require(child["definitions"]==parts and child["signatures"]==parsed["signatures"],"all complete signatures/effects unchanged")
 require({n for n in bodies if bodies[n]!=parts[n]}=={"back_softmax_group"},"only one complete function differs")
 require(all(parts[n]==bodies[n]for n in bodies if n!="back_softmax_group"),"all1295 other complete bodies unchanged")
 helpers={"native_softmax_exact_mul":"82b00bda5f5f8b905ebbcb775551abc3788c241414e4ce7c2a526faaaa7d6d31",
          "native_softmax_exact_sub":"3b17dc953d91425378409b9bd5a969eb3686cdebaf40db3384e0880caf4400b8"}
 for n,pin in helpers.items():require(sha(parts[n])==pin,"existing private exact helper unchanged")
 require(parent_proof["source_sha256"]==PARENT_SHA and parent_proof["functions"]==1296,"complete vector proof identity")
 helper=parent_proof["added_helper"]["body"].encode()
 require(sha(helper)==parent_proof["added_helper"]["sha256"],"complete vector helper")
 scalar=u.once(restored,helper,b"")
 for name,row in reversed(list(parent_proof["complete_changes"].items())):
  before,after=row["before"].encode(),row["after"].encode()
  require(sha(before)==row["before_sha256"] and sha(after)==row["after_sha256"],"whole vector ancestor body "+name)
  derived=before
  for a,b in row["edits"]:derived=u.once(derived,a.encode(),b.encode())
  require(derived==after,"full vector ancestor literal edits "+name)
  scalar=u.once(scalar,after,before)
 require(scalar==u.bind(SCALAR/"aggregate.hepta",SCALAR_SHA),"whole vector2423 to scalar1d88 inverse")
 scalar_proof=json.loads(u.bind(SCALAR/"whole-source-derivation.json",SCALAR_PROOF))
 a,b=scalar_proof["original_function"].encode(),scalar_proof["derived_function"].encode()
 require(sha(a)==scalar_proof["original_function_sha256"] and sha(b)==scalar_proof["derived_function_sha256"],"complete scalar ancestor function")
 scalar_body=a
 for row in scalar_proof["edits"]:
  require(row["count"]==1,"original scalar edit count")
  scalar_body=u.once(scalar_body,row["before"].encode(),row["after"].encode())
 require(scalar_body==b,"whole scalar ancestor literal edits")
 composed=u.once(scalar,b,a)
 require(composed==u.bind(COMPOSED/"aggregate.hepta",COMPOSED_SHA),"whole scalar1d88 to composedaae68 inverse")
 composed_proof=json.loads(u.bind(COMPOSED/"whole-parent-inverses.json",COMPOSED_PROOF))
 parent_restorations=[]
 for recipe in composed_proof["parents"]:
  recovered=u.restore(composed,recipe);physical=u.bind(Path(recipe["source_path"]),recipe["sha256"])
  require(recovered==physical,"complete composed-parent inverse "+recipe["name"])
  parent_restorations.append(dict(name=recipe["name"],path=recipe["source_path"],bytes=len(physical),
                                  sha256=sha(physical),whole_bytes_equal=True))
 owners=u.bind(PARENT/"owners.hepta",u.OWNERS);step=u.bind(PARENT/"step_impl.hepta",u.STEP)
 rng=u.bind(TOOLS/"source/units/rng03.hepta",u.RNG)
 u.emit("aggregate.hepta",candidate);u.emit("before/back_softmax_group.hepta",old);u.emit("after/back_softmax_group.hepta",new)
 u.emit("restored-parent1296.hepta",restored)
 u.emit("restored-scalar1295.hepta",scalar);u.emit("restored-composed1295.hepta",composed)
 for name,raw in [("owners.hepta",owners),("step_impl.hepta",step),("build.py",u.bind(PARENT/"build.py",u.BUILD)),
                  ("partition.py",u.bind(TOOLS/"partition.py",u.PARTITION)),("derive_source.py",controller)]:
  u.emit(name,raw)
 alpha=u.module(TOOLS/"integrated_activation1119_ssa/alpha.py",u.ALPHA,"order1296_original_alpha")
 provider=u.module(TOOLS/"integrated_activation1119_ssa/project.py",u.PROVIDER,"order1296_original_signatures")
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
 partition=u.module(TOOLS/"partition.py",u.PARTITION,"order1296_original_partition")
 require(partition.build.LIMITS==build.LIMITS,"original partition limits");partition.build=build
 units=partition.partition(candidate,rng,owners,"softmax_order1296")
 require(len(units)==26,"unchanged26 physical units")
 manifest=dict(schema="heptatorch.complete-runtime-source.v1",name="softmax-vector-order1296-source-v1",
               runtime=dict(path="runtime.hepta",sha256=sha(candidate),
                            **{k:child[k]for k in ("functions","blocks","instructions")}),units=[])
 u.emit("partition/runtime.hepta",candidate)
 for name,raw in units:
  path="units/"+name+".hepta";u.emit("partition/"+path,raw)
  manifest["units"].append(dict(name=name,path=path,sha256=sha(raw)))
 u.save("partition/manifest.json",manifest)
 actual,checked,summary=build.check_sources(manifest,OUT/"partition",u.bind)
 require(actual==candidate and len(checked)==26,"original complete source/partition reader")
 diagnosis=u.bind(BASE/"softmin1296-case171-first-gradient-readonly-v1/case171-complete-comparison.json",
                  "5977cae7aff9c872f3605a837dc0e7888cba9fb45fcb5dfaff1b01d03ac3f349")
 u.emit("original-failure-case171.json",diagnosis)
 proof=dict(schema="heptatorch.vector-order-softmax1296.complete-single-function-inverse.v1",
            source_sha256=sha(candidate),parent_source_sha256=PARENT_SHA,functions=1296,
            original_function_sha256=sha(old),derived_function_sha256=sha(new),
            original_function=old.decode(),derived_function=new.decode(),
            edits=[dict(before=a.decode(),after=b.decode(),count=1)for a,b in edits],
            whole_parent_byte_inverse=True,all1295_other_bodies_unchanged=True,
            whole_three_composed_parent_inverses=parent_restorations,
            parent_proof_path=str(PARENT/"whole-source-derivation.json"),parent_proof_sha256=PARENT_PROOF,
            whole_scalar_parent_inverse=True,scalar_source_sha256=SCALAR_SHA,
            scalar_proof_path=str(SCALAR/"whole-source-derivation.json"),scalar_proof_sha256=SCALAR_PROOF,
            whole_composed_parent_inverse=True,composed_source_sha256=COMPOSED_SHA,
            composed_proof_path=str(COMPOSED/"whole-parent-inverses.json"),composed_proof_sha256=COMPOSED_PROOF,
            scalar_softmax_unchanged=True,logsoftmax_original_mapping_and_arithmetic_preserved=True,
            original_reduction_and_addition_unchanged=True,global_arithmetic_unchanged=True,
            existing_private_helpers=helpers,no_native_qualification_transfer=True)
 u.save("whole-source-derivation.json",proof)
 for path,raw in list(u.WATCH.items()):require(u.bind(path,sha(raw))==raw,"all original inputs unchanged")
 u.save("input-inventory.json",{str(path):dict(bytes=len(raw),sha256=sha(raw))for path,raw in u.WATCH.items()})
 report=dict(status="PASS_VECTOR_ORDER_SOFTMAX1296_SOURCE_INVERSE_SSA_PARTITION_ONLY",
             source_sha256=sha(candidate),source_bytes=len(candidate),parent_source_sha256=PARENT_SHA,
             functions=1296,blocks=child["blocks"],instructions=child["instructions"],physical_units=26,
             changed_complete_functions=["back_softmax_group"],changed_calls=1,unchanged_complete_functions=1295,
             new_private_helpers=[],scalar_softmax_unchanged=True,
             logsoftmax_original_mapping_and_arithmetic_preserved=True,original_reduction_and_addition_unchanged=True,
             original_function_sha256=sha(old),derived_function_sha256=sha(new),
             whole_parent_byte_inverse=True,whole_scalar_parent_inverse=True,whole_composed_parent_inverse=True,
             whole_three_composed_parent_inverses=True,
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

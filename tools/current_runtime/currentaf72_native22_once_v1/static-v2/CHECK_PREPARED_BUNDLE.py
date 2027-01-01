#!/usr/bin/env python3
"""Whole source inverses, actual Bash syntax and complete fixture carrier readback; no HIA execution."""
import argparse,ast,base64,hashlib,json,os,resource,signal,subprocess,sys,time,zlib
from pathlib import Path
INDEX=[{"name":"AF72_CI_COMMON.py","git_blob_sha":"921d54a18213a3ed127ce3697fd06f8fdc4c02fa","bytes":11433,"sha256":"52d8453eb5a95aacf880661c06083802c32fe4c758ea7bc6f2ccdaf00ef9a099"},{"name":"DERIVE_FORMAL_CONTROLS.py","git_blob_sha":"114ed5e7b4927b95f5f73c2d6c231b14e49c8239","bytes":8730,"sha256":"6f422aea635f22e285108c9e5f09de0fbf2fcd0c938c88f38c2464ba39bb7a80"},{"name":"PREPARE_NATIVE22_CI.py","git_blob_sha":"09423cb466724e3afbaabfb26e2a36ae2c1eaa09","bytes":10847,"sha256":"b2964be7de256321b0cdf5b20a250c2455664daff688b8cc6de26fd57f961c23"},{"name":"AUDIT_NATIVE22_OUTPUT.py","git_blob_sha":"0f48c930cf9510f7d829015b9e0d033102af6ea6","bytes":10948,"sha256":"b9651314976d7fac63b375352ffcdb01252b5a7c1636efdbde76fb2ac1611e8f"},{"name":"RUN_NATIVE22_STAGE.py","git_blob_sha":"e0521ff99d6c20b4a546762089c4aa8bcf0159fc","bytes":12449,"sha256":"8e5612273b9c45e6274bedda6063ceba7d1d3515f8cf7abb0b7dca8319310615"},{"name":"RUN_NATIVE22.template.py","git_blob_sha":"53cc8bcd010d8c5796f48ceba69707d03ef35332","bytes":28726,"sha256":"cc7863996ef088abb7a693efe08f5f3a89c045335e8c40cf0f99fd5c9fac566b"},{"name":"PREPARE_CHAIN.py","bytes":12208,"sha256":"fcbd6653d5108d702e8b1c42dfc3000ca5af58ee3bd6563b6655260dc727a583","git_blob_sha":"4fe3c4d816c4764737b347f7835274dcbcfd0fed"},{"name":"LAUNCH_FORMAL_STAGE.py","git_blob_sha":"768e8e8a58925b07a480d07a0f4dc0bdc09be54c","bytes":2920,"sha256":"89b330ba14872fbaece643097797fd934119b43897168b5db63dfb4ac89b8808"},{"name":"FETCH_ORIGINAL_ARTIFACT.py","git_blob_sha":"266bd0c45f40718a2039bc170c780de3b4bdad2f","bytes":4271,"sha256":"ecc0b99cdad6d6b2c8e247fa2d611afc78d1a40f0b11d0d76757ac8900500279"},{"name":"READBACK_EXTRA.py","git_blob_sha":"fb64dc7ae73c9162b0c509d390c618a4c8497658","bytes":6302,"sha256":"073d192f7ede78bb419b57d06d71aa616969f0405cae155660590f09b3c21c46"},{"name":"VERIFY_CHECKOUT.py","git_blob_sha":"65fae5ea56c8022d8d567a83b8a1ae9dff964ce6","bytes":3582,"sha256":"8120f00771978f284ccc1458d12b7b4bab9116b3491320cd859e7314c141c036"},{"name":"PROTOCOL_PREFLIGHT.py","git_blob_sha":"ca50eb0f41977ada70af094e2fc5619d9503e488","bytes":14610,"sha256":"9b86b0220f15b41acd4c3554aa3d5c0709f8e55c3110d80ee0ea8c27fb0b80ff"},{"name":"SUPERVISED65.py","git_blob_sha":"798e0cefccf9b71adc166ff9f174f6f139191a6c","bytes":21943,"sha256":"8d41793fcc77ab5a46cf456c02705509b62242b9975219ed4ee96b44d10aa752"},{"name":"MACHINE64.py","git_blob_sha":"ee0ffd0411448803332db347ed1a6d6d21b09d9d","bytes":42183,"sha256":"f34dedd93d664c597364539ec9c86e801167c58e60170641b352c7aae1970afa"},{"name":"CI.py","git_blob_sha":"5515ff5c904c827a29d3e42ea7fcf9ae0e14abf9","bytes":66255,"sha256":"1e5b104cb64f9fb77bb61ce5d0857bef3eac4dfe355d6fefc864aba8e07013ea"},{"name":"CHAIN_INPUTS.json","bytes":10959,"sha256":"cbb171b3572a23e45e9faf1f09a2f5f2bb7614c465a5b533c12cc097179e4620","git_blob_sha":"7bd4dee99f8c94adfa863a5d9dae32fa1f08c2c0"},{"name":"BUNDLE_INPUTS.json","bytes":20062,"sha256":"86afc8239602640808898e64300096dedf41c2bf18e3494b31aa5362396adec4","git_blob_sha":"d3cf27f19d7bb6f8a204aeaeba03d935e4323c86"},{"name":"workflow.yml","bytes":12030,"sha256":"1c7914aa6c238c25c59a67696295c5bc855f43be574f76d3acf1c80bd40f2eb4","git_blob_sha":"b53ef91ad31fd1d5147ff2f3de2f04530d371a96"},{"name":"NATIVE22_FULL_SOURCE_RELATION.json","git_blob_sha":"43c2e84e72059111fb01ef59ff1296805195d613","bytes":3141,"sha256":"fbdab2b64e28716587ef4395e0bc45898f4e75ef2bd68e3963695f76e20dea45"},{"name":"ORIGINAL_ENTRY.py","git_blob_sha":"9af0e9ea576014497d0b8b50088bac89b786312c","bytes":11421,"sha256":"20935db543c8eafe3a6e5825d6dc8bb23e00a9a919a8a8a2225f5d6af7c56320"},{"name":"ENTRY.py","git_blob_sha":"3cd64ec1d0c0d717782a5277ac2d4207b9b5616b","bytes":11421,"sha256":"a18fd45520cd432482180d9236bff82214a6dd0e1058d89ceeed8338ad681a20"},{"name":"ORIGINAL_SUPERVISED65.py","git_blob_sha":"ce47470da498b565d44cd0177114805f4a83595c","bytes":21943,"sha256":"127968b9fe07b1fd3f9eca56881e6bb6018a789caa6df8d11bd1774fda656ee8"},{"name":"ORIGINAL_MACHINE64.py","git_blob_sha":"52cc9bf143963d6b66af687c1118c2fe55b97ee3","bytes":42183,"sha256":"d04bdb4f6f39e32752c8cbe6df2caf35a6e3ef8fa914cbc99e5d2bed636fcdd8"},{"name":"ORIGINAL_CI.py","git_blob_sha":"f3e1bd6ffee64f2cf682b60b36281062c9642149","bytes":66415,"sha256":"1ceeae9dcf65735fe4395c095e8d0ff06bbac682feff8f5fe4c4c279065c55f7"},{"name":"ORIGINAL_NATIVE22_RUNNER.py","git_blob_sha":"01cfbf1ae64b4ee7e9df43cdb7611c76b320d4dd","bytes":28726,"sha256":"6e043821c55d3d98cf0feb5594f6b20991a7433a2a0ed056072853ba023fd8de"},{"name":"ORIGINAL_BOUNDED_READBACK.py","git_blob_sha":"f08c442f6f9fc21aef5cd48c6c53ff46572bfef4","bytes":5866,"sha256":"06dec58fe3c5c01138660893f4b55e7b91355158a652423fb1d4f6a80a77a8f4"},{"name":"COMPLETE_READBACK_RELATION.json","git_blob_sha":"8edb7aa0d7602fdb0435aa972e62cdccf69f7adb","bytes":4433,"sha256":"bea05221f72b8e3f35982b20a0facf2fd328d5988dae97cba3cc695c4abafcad"},{"name":"COMPLETE_FOUR_STAGE_RELATION.json","git_blob_sha":"a68e329405a785365314c720c1d3d64fd7dbd19c","bytes":5845,"sha256":"25cd4f59d6cc8662a208f152c68e2fc64e2e0724732d73e8101de42ac4c9d33d"},{"name":"source-dependencies/tools/current_runtime/current4483_exact_c9a_optimized_v1/PORTABLE_9D_TO_C9A_FROZEN85_BATCH_CACHE_V5.py","git_blob_sha":"4ff70fb78555b8762efd115328d5828e92a8059b","bytes":18248,"sha256":"d4a7f6ade580029bc1d1f47f866d622ccb6fe6e416ab10b3831e6a7ffd20bded"},{"name":"source-dependencies/tools/current_runtime/current4483_exact_c9a_optimized_v1/frozen/AGGREGATE_PARSE_CACHE.py","git_blob_sha":"9c76014845573b9c3f17b357c371f2abe6902407","bytes":4020,"sha256":"b7a9dd3e1e8e3aadbead36adb7f4ada3a34c73236c7af1d6214a23423c65f0e8"},{"name":"source-dependencies/tools/current_runtime/current4483_exact_c9a_optimized_v1/frozen/CONSTRUCT_CACHE_TEMPLATE.py","git_blob_sha":"9e1abe562af1cd233478834e56864a4edf5942d3","bytes":42478,"sha256":"48ed4e387726277f598cb06e1f90788bca20932ae82191776d1e0b46fba7671c"},{"name":"source-dependencies/tools/current_runtime/current4483_exact_c9a_optimized_v1/frozen/ORIGINAL263_FROZEN85_SCOPE.json","git_blob_sha":"c1d51a1f98379d05bd55d789d2e799f94ffaecad","bytes":76598,"sha256":"3e5416c8cf8e42d88cf15e2e786c463ca55d20fe24c06287a1029d09e4f4b424"},{"name":"source-dependencies/tools/current_runtime/current4483_exact_c9a_optimized_v1/frozen/ORIGINAL_SOURCE_VM.py","git_blob_sha":"be8f6ebdd2f7eed5d037abc773f4ba2374912f0e","bytes":7092,"sha256":"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"},{"name":"source-dependencies/tools/current_runtime/current4483_exact_c9a_optimized_v1/frozen/PRIOR_ACTUAL_BUILD.json","git_blob_sha":"492e4381a9af45b2aad09691814adfb1feaea112","bytes":106463,"sha256":"6aba3360b3dbb7d8c61f5afb4484b7aad99aa65366494f8a82970cf5a0186fe9"},{"name":"source-dependencies/tools/current_runtime/current4483_exact_c9a_optimized_v1/frozen/REFERENCE_C9A_PROFILE.json","git_blob_sha":"5ddfca015d413b8b65a32ac9792cca4b22fc33d7","bytes":41657,"sha256":"e935c9ffcc9f0680a0e271c490641638d90f16eca61ed6bf880210cde6bc4e8b"},{"name":"source-dependencies/tools/current_runtime/current4483_exact_c9a_optimized_v1/frozen/TRANSFORM_FROZEN85_BATCH_TEMPLATE.py","git_blob_sha":"e66bc9c95ba05f06b6d889ad2aab4627b7e224d9","bytes":14736,"sha256":"16a3e74659045b7ba6fe5e04ab09c558bba5bc5ca25472c7f83ea0d889b0b875"},{"name":"source-dependencies/tools/current_runtime/currentaf72_native22_once_v1/dependencies/af72-v5/BUILD_ON_C9A_PORTABLE.v5.py","git_blob_sha":"ad02381eb601a9b796d50e85da51c4cc143f9ff0","bytes":17593,"sha256":"9f4528a292bf28ae8bc16c3e0b5ba2829f154108c47e4ddbcb7388a4dd854288"},{"name":"source-dependencies/tools/current_runtime/currentaf72_native22_once_v1/dependencies/af72-v5/frozen/EXACT_RETAINED_ABI_JSON.v1.py","git_blob_sha":"8f1db82268f199b3d9b22cc277fb4bd3edc05e33","bytes":2122,"sha256":"c283f5a874e44f3b897400905c7f28b1cdf821562c40472e9d7b39660564a297"},{"name":"source-dependencies/tools/current_runtime/currentaf72_native22_once_v1/dependencies/af72-v5/frozen/PREPARE_COMPLETE_PROFILE_EXACT_ABI.v3.py","git_blob_sha":"373c27abe953a5d5b41e9075f2b577748d4e0a49","bytes":22211,"sha256":"90c988315603a723569fe906ae36b7deeff6b014b20339892fd7921f65c82840"},{"name":"source-dependencies/tools/current_runtime/currentaf72_native22_once_v1/dependencies/af72-v5/frozen/AGGREGATE_PARSE_CACHE.py","git_blob_sha":"9c76014845573b9c3f17b357c371f2abe6902407","bytes":4020,"sha256":"b7a9dd3e1e8e3aadbead36adb7f4ada3a34c73236c7af1d6214a23423c65f0e8"},{"name":"source-dependencies/tools/current_runtime/currentaf72_native22_once_v1/dependencies/af72-v5/frozen/PREPARE_COMPLETE_PROFILE.py","git_blob_sha":"e2c4eb2bfae1fb94a982714218658e1ab15d0257","bytes":18499,"sha256":"e9ddb12556671e562b1a51514dfa22155e52d4171c9fc6974cc2e21231afbcd2"},{"name":"source-dependencies/tools/current_runtime/currentaf72_native22_once_v1/dependencies/af72-v5/frozen/REFERENCE_REQUEST.json","git_blob_sha":"8d2bb1dda84e955a07c95e9de60dd7c6e8729938","bytes":243326,"sha256":"b00a02bb157806ea4f1dfdb5e70fdbaf61c017a30f307ce9239d4ccee695476d"},{"name":"source-dependencies/tools/current_runtime/currentaf72_native22_once_v1/dependencies/af72-v5/frozen/REFERENCE_C9A_PROFILE.json","git_blob_sha":"5ddfca015d413b8b65a32ac9792cca4b22fc33d7","bytes":41657,"sha256":"e935c9ffcc9f0680a0e271c490641638d90f16eca61ed6bf880210cde6bc4e8b"},{"name":"PREPARE_CHAIN.review-v1.py","bytes":12193,"sha256":"3e9d7eb053d7944c93d61964e1a9c658b889edee16f73be5f02b94f21b49def9","git_blob_sha":"24956c4597610cd4effea0234c9b36585e32386f"},{"name":"SOURCE_CHAIN_SUCCESSOR_RELATION.json","bytes":1131,"sha256":"9329488b5d5140f16ff1e9cf70860ef48d807e8436113aa1ee12ba1c1a8beab7","git_blob_sha":"f6fe0d2aa2a7fb9b65fd10e1ffb556702134f535"}]
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--inputs",type=Path,required=True);p.add_argument("--output",type=Path,required=True);p.add_argument("--failure-carrier",type=Path,required=True);p.add_argument("--pass-carrier",type=Path,required=True);a=p.parse_args()
 a.output.mkdir(parents=True,exist_ok=False);resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
 signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError("complete static15-second bound")));signal.alarm(15)
 start=time.monotonic();cpu=time.process_time();report={"status":"FAIL","HIA_native_executed":False,"source_VM_executed":False,"resource_qualification":False}
 try:
  files={};bygit={};syntax=[]
  for row in INDEX:
   raw=(a.inputs/row["name"]).read_bytes();need(pin(raw)=={k:row[k]for k in("bytes","sha256")}and git(raw)==row["git_blob_sha"],"whole original/current source input")
   files[row["name"]]=raw;bygit[git(raw)]=raw
   if row["name"].endswith(".py"):ast.parse(raw,filename=row["name"]);syntax.append(row["name"])
  def inverse(name,before,after,edits):
   f=before.decode()
   for x in edits:need(f.count(x["before"])==x["count"],name+" whole forward count");f=f.replace(x["before"],x["after"])
   need(f.encode()==after,name+" entire forward equality")
   for x in reversed(edits):need(f.count(x["after"])==x["count"],name+" whole inverse count");f=f.replace(x["after"],x["before"])
   need(f.encode()==before,name+" entire original inverse equality")
  inverses=[]
  relation=json.loads(files["COMPLETE_FOUR_STAGE_RELATION.json"])
  for name in("supervisor","machine","ci"):
   x=relation[name];before=bygit[x["before"]["git_blob_sha"]];after=bygit[x["after"]["git_blob_sha"]];inverse(name,before,after,x["edits"]);inverses.append({"name":name,"before":pin(before),"after":pin(after),"edits":len(x["edits"])})
  for name in("NATIVE22_FULL_SOURCE_RELATION.json","COMPLETE_READBACK_RELATION.json"):
   x=json.loads(files[name]);before=bygit[x["before"]["git_blob_sha"]];after=bygit[x["after"]["git_blob_sha"]];inverse(name,before,after,x["edits"]);inverses.append({"name":name,"before":pin(before),"after":pin(after),"edits":len(x["edits"])})
  old='EXPECTED_PROFILE = {"bytes":26534,"sha256":"bc98e5e293a014633570d8125b4715729844e8bc8557b57f582ca5d2b9f7ca2a"}'
  new='EXPECTED_PROFILE = {"bytes":49864,"sha256":"3871b4cd0a56a82adc0a3cb28b6b18b34f9f1b5a6ad27976c026cd1efa09d46d"}'
  inverse("entry",files["ORIGINAL_ENTRY.py"],files["ENTRY.py"],[{"before":old,"after":new,"count":1}])
  def literal(name,var):
   tree=ast.parse(files[name]);xs=[n for n in tree.body if isinstance(n,ast.Assign)and any(isinstance(x,ast.Name)and x.id==var for x in n.targets)]
   need(len(xs)==1,"one exact policy assignment "+name+":"+var);return ast.literal_eval(xs[0].value)
  caps=literal("AF72_CI_COMMON.py","CAPS")
  need(len(caps)==14 and caps["image_bytes"]==16777216 and caps["objects"]==64,"all original14 caps")
  need(literal("RUN_NATIVE22.template.py","CAPS")==caps and literal("RUN_NATIVE22.template.py","INNER_SECONDS")==1500 and literal("RUN_NATIVE22.template.py","OUTER_SECONDS")==1800 and literal("RUN_NATIVE22.template.py","MEMORY_MAX")==4294967296,"original worker resource constants")
  for n,w in(("RAW_BUDGET",67108864),("LOG_BUDGET",25165824),("PART_BYTES",12288)):need(literal("READBACK_EXTRA.py",n)==literal("ORIGINAL_BOUNDED_READBACK.py",n)==w,"all original complete transport budgets")
  workflow=json.loads(files["workflow.yml"]);bundle=json.loads(files["BUNDLE_INPUTS.json"]);chain=json.loads(files["CHAIN_INPUTS.json"])
  need(workflow["concurrency"]=={"group":"heptatorch-af72-original65-native22-once-v1","cancel-in-progress":False},"one independent noncancelling workflow")
  need(workflow["on"]=={"push":{"branches":["main"],"paths":["tools/current_runtime/currentaf72_native22_once_v1/TRIGGER.json"]}},"one fixed push path")
  steps=workflow["jobs"]["cold-build"]["steps"];shell=[]
  for i,step in enumerate(steps):
   if "run"not in step:continue
   b=step["run"].encode();pr=subprocess.run(["/bin/bash","-n"],input=b,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=2)
   need(pr.returncode==0 and not pr.stdout and not pr.stderr,"whole actual Bash syntax")
   shell.append({"index":i,"name":step["name"],"source":pin(b),"exit_code":pr.returncode,"stdout_EOF":True,"stderr_EOF":True})
  for name in("source","toolchain","native","machine","native22"):
   step=next(x for x in steps if x.get("id")==name);s=step["run"];wall=1800 if name=="native22"else 600
   need("--property=MemoryMax=4294967296"in s and "--property=RuntimeMaxSec="+str(wall)+"s"in s and "--property=LimitCPU=infinity"in s and "--property=KillMode=control-group"in s and "--property=TimeoutStopSec=5s"in s,"original runtime service budgets and process-tree kill")
   need("--property=Nice="+str(0 if name in("source","native")else 19)in s,"original native nice")
  for name in("source-preparation","native22-preparation"):
   s=next(x for x in steps if x.get("id")==name)["run"]
   need(all(x in s for x in("--property=MemoryMax=2147483648","--property=RuntimeMaxSec=180s","--property=LimitCPU=120","--property=Nice=19","--property=KillMode=control-group")),"original preparation resource gates")
  checkout=next(x for x in steps if x.get("id")=="checkout-preflight")["run"]
  preparation=next(x for x in steps if x.get("id")=="source-preparation")["run"]
  need(str(len(files["BUNDLE_INPUTS.json"]))in checkout and pin(files["BUNDLE_INPUTS.json"])["sha256"]in checkout,"entire fixed manifest CLI binding")
  need(str(len(files["CHAIN_INPUTS.json"]))in preparation and pin(files["CHAIN_INPUTS.json"])["sha256"]in preparation,"entire fixed source-chain CLI binding")
  need(len(bundle["files"])==len({x["path"]for x in bundle["files"]})==68 and len(chain["inputs"])==30,"whole required input inventories")
  for x in chain["inputs"]:
   need(any(all(y.get(k)==x.get(k)for k in("path","bytes","sha256","git_blob_sha"))for y in bundle["files"]),"every explicit phase dependency in fixed bundle")
  x=json.loads(files["SOURCE_CHAIN_SUCCESSOR_RELATION.json"])
  inverse("exact-c9a-successor-status",bygit[x["before"]["git_blob_sha"]],bygit[x["after"]["git_blob_sha"]],x["edits"])
  source_stage=next(p for p in chain["phases"]if p["name"]=="construct_c9a")
  af72_stage=next(p for p in chain["phases"]if p["name"]=="construct_af72")
  for phase,var in((source_stage,"FIXED"),(af72_stage,"FROZEN")):
   expected=literal("source-dependencies/"+phase["entry"],var)
   for name,want in expected.items():
    row=next(r for r in chain["inputs"]if r["path"]==phase["frozen"]+"/"+name)
    actual=files["source-dependencies/"+row["path"]]
    need(pin(actual)=={"bytes":row["bytes"],"sha256":row["sha256"]},"whole new phase dependency")
    target=want if type(want)is dict else {"bytes":want[0],"sha256":want[1]}
    need(pin(actual)==target,"whole exact original new entry declared input")
  need(literal("PREPARE_CHAIN.py","STATUSES")["construct_c9a"]=="PASS_PORTABLE_EXACT9D_TO_C9A_COMPLETE113_FROZEN85_CACHE","exact complete new c9a success required")
  report["source_successor_inputs"]=chain["source_successor_evidence"]
  report["new_complete_stage_dependency_bodies"]=15
  report["new_successor_status_whole_inverse"]=True
  decoded=[];total=0
  for path,expected in((a.failure_carrier,(594924,"fba3848cbb6324b03b2af05d45b82e2769c30d616b6c0df65b3e2ec86aaeda7d")),(a.pass_carrier,(607243,"8441b941421565f474924d24160d80d9eebff1fa7ab8e8fa6aaade74d162d916"))):
   raw=path.read_bytes();need((len(raw),hashlib.sha256(raw).hexdigest())==expected,"whole frozen complete fixture carrier")
   carrier=json.loads(raw);seen=set()
   for row in carrier["files"]:
    name=row.get("name",row.get("relative_path"));need(name not in seen,"unique original fixture member");seen.add(name)
    packed=base64.b64decode(row["gzip_base64"],validate=True);d=zlib.decompressobj(31);b=d.decompress(packed,row["bytes"]+1)
    need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(b)=={k:row[k]for k in("bytes","sha256")}and git(b)==row["git_blob_sha"],"whole original fixture gzip CRC size SHA Git EOF")
    decoded.append({"carrier":pin(raw),"name":name,**pin(b),"git_blob_sha":git(b)});total+=len(b)
  need(len(decoded)==34,"all9 failure plus25 success originals")
  report.update(status="PASS_ALL_PREPARED_AST_BASH_COMPLETE_ORIGINAL_INVERSES_AND34_FIXTURE_BODIES",input_pins=INDEX,AST_files=syntax,complete_inverses=inverses,original_entry_single_profile_inverse=True,original14_caps=caps,actual_bash_syntax_checks=shell,complete_fixture_bodies=decoded,complete_fixture_bytes=total,all_current_source_gate_failures_preserved=True,new_CI_or_native_execution=False)
 except BaseException as e:
  import traceback
  report["error"]=traceback.format_exc()
 finally:
  signal.alarm(0);report["elapsed_seconds"]=time.monotonic()-start;report["CPU_seconds"]=time.process_time()-cpu
  report["observed_RLIMIT_CPU"]=list(resource.getrlimit(resource.RLIMIT_CPU));report["observed_RLIMIT_AS"]=list(resource.getrlimit(resource.RLIMIT_AS))
  if report["elapsed_seconds"]>15 or report["CPU_seconds"]>10:report["status"]="FAIL_OBSERVED_STATIC_RESOURCE_BOUND"
  raw=enc(report);(a.output/"REPORT.json").write_bytes(raw);print(json.dumps({"status":report["status"],"report":pin(raw),"error":report.get("error")},sort_keys=True),flush=True)
 return int(not report["status"].startswith("PASS_"))
if __name__=="__main__":raise SystemExit(main())

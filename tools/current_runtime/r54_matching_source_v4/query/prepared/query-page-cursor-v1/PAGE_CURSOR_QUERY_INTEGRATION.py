"""Run all four original Query populations and exact current c8fd target SSA.
The original four-group callable, VM/case/frontier/mutant callables and populations
are byte exact. The whole-SSA main has three explicit source-identity substitutions.
Both layers execute in one SOURCE Query process within its original 180s/2GiB gate.
"""
import ast,contextlib,copy,hashlib,io,json,os,resource,sys,time,types,zlib
from pathlib import Path,PurePosixPath
K=json.loads(r'''{"target":"native_f32_graph_external_owner_r46_v1","runtime":"tools/current_runtime/source/runtime.hepta","owner":"tools/current_runtime/source/units/scan3920v1_27.hepta","manifest":"tools/current_runtime/source/manifest.json","source_index":{"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-matching-inspection-source110-v1/SOURCE_INDEX.prepared.json","bytes":42152,"sha256":"8a60cb3b905d62d7540d62e9cfbc815c3b170f40a741fc2236b8a7c1aa65d4dc"},"original_index":{"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-matching-inspection-source110-v1/ORIGIN_SOURCE_INDEX.prepared.json","bytes":42147,"sha256":"d64fe938807288533dd238c32d2e4e7b81a08f23bd942fa1f1b0a2c210766fc3"},"parent_index":{"bytes":41555,"sha256":"2a124c73802a32ce90922926358795ef58468190df19a9a2119375935408453b"},"runtime_before":{"bytes":15711826,"sha256":"b4bd28a4e73bee3523c9476d3a81ca5d53ed13a866c38260c7618df2ebb32836"},"runtime_after":{"bytes":15712633,"sha256":"8dda68d14ba883b73ff82eb8d046def26385d5cf98b7e0b8fd6cbbbceb949395"},"model_controller":{"bytes":51758,"sha256":"1e278547df4829b4adf0e7bb17538eb7eac6e7e95062e22f327ce8ebaad7ca53"},"original_query_integration":{"bytes":19167,"sha256":"d86b56eb40830407a451f31c85da2c6b6f936ea24907b29f0ec68efc718f5072"},"original_query_callable":{"bytes":3935,"sha256":"766531c0e87582fc74ce6567681050365891b5cf544f83a86c7615820e3252f8"},"builder":{"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"},"before":{"bytes":12943,"sha256":"3bcb36e53e4a05f995ad328828f64e7b12bc34e8341e0d66dc1c76e6b05f0aa7"},"after":{"bytes":13750,"sha256":"ece5b2455037730992eb4599031d0ffb0fce0cb0d83ab2a205e0778cbe6022f6"},"derivation":{"bytes":10803,"sha256":"72855db109c4fff62f16fdc7500f5af6e306d03036ed7e195ad662ef6d37dcbf"},"read_chain":{"bytes":19017,"sha256":"da843650d18f0b3878333e848b8a9888b3a018e6325ca7e1139291f23c9ef5ed"},"byte_summary_source_pins":{"getw":{"bytes":795,"sha256":"2f6a7b7f74b8c36a49e439d4760e03c9bdae8cd0e150471bb8a2bea945a4c317"},"r43_local_getw_scan3920v1_27":{"bytes":2445,"sha256":"b8c60775624677e6f90c61b26ec0e25f3d3ca4659712c409adf3252669160ca7"},"f64selection_state_word_v1":{"bytes":817,"sha256":"19160a0efb60366a241575782a487810e997fdf0fede028278b6fa4277f06041"},"f64selection_low_state_word_r43_v1":{"bytes":825,"sha256":"447f887393de2ac0bbac2c14c634f1a79a2fcc1067bc1b3e63b07f4c8546b77b"},"selfmul_getw_capacity_pub4_v1":{"bytes":820,"sha256":"0dc86a2518c2a6129f02995b8dbd86d16311efa1a80a0382be251877b3bc0a4b"},"so_uget":{"bytes":813,"sha256":"a8edf70b7ac20e2aff3d29f13c7a39859df14a2a640863ee302afc8feda1e1c4"}},"fixtures":[{"role":"short","bytes":748,"sha256":"784effad571e3a6cd39a87a50c20a88b1da545074d0648efc04e42c5d93f9648","decoded":{"bytes":436880,"sha256":"e41e5e0096c32b0c5235631d4b942e5e9324016836dd9b5e0001813407a229a6"},"census":{"bytes":9220,"sha256":"25055624d22cf7a97bf4124c89268d4a6b0ab87d8b4342ef33419b09af6c6d4f"},"case_id":1002,"frame":138},{"role":"multiple_pages","bytes":19324,"sha256":"19d33b076a2d921ece87122deb4876d3b5727383899b2a95f8e4302bfb829136","decoded":{"bytes":1223312,"sha256":"d05ea444f23ca66d415e3bd0b63a273d933edb577c39291a6188ec974d4e021d"},"census":{"bytes":10792,"sha256":"cc95d94e88552dbd3e3a5cb3a95251eade529fbf9e5e608fca98e2d9e52a65d0"},"case_id":1151,"frame":44721}],"limits":{"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096},"unit":"heptatorch-r47-c188-r54-matching-inspection-source-v4-followupv2.service","population":{"seven_controls":1302,"seven_mutations":8,"unroll_controls":202,"unroll_mutations":5,"loop_concrete_controls":2304,"loop_mutations":6,"directory_controls":338,"directory_successful":192,"directory_trapping":146,"directory_mutations":6},"current_parent_index":{"bytes":41463,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-canonical16-source-v2/CANONICAL_SOURCE_INDEX.json","sha256":"e04b67b7dacf2ccb79d0c651e6be942b0d3a00c0db2690d82da5201fb602a672"},"current_composition":{"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-matching-inspection-source110-v1/COMPLETE110_DERIVATION.json","bytes":90642,"sha256":"82d83fc199dc49b36de20185233640c8ccd916838d948e0d42b8de288d93ad96"},"member_path_map":{"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-matching-inspection-source110-v1/MEMBER_PATH_MAP.prepared.json","bytes":90130,"sha256":"26361323c57c4b6111d17174ddae686e19b542d5e9f0a034436e72faa9ab8e4d"},"original_model":{"bytes":51758,"sha256":"e4741d685ec559af3b0444942a28c562a7f210c716c1c214ec09b78ebcf051c1"},"factory":{"bytes":7914,"sha256":"2d49d8971eb5c7297a011786958b23b98d791944918c4c3c468c63008f8a5786"},"component_relation":{"bytes":4162,"sha256":"e4e76fde51e6f39c8cde84bfd99a338aa3d8607a82fde25910c2c50563ea0935"},"original_spec":{"bytes":24811,"sha256":"7dced99f1d116d864fc6f418e8844c14e3932c847f1f18ef291ced6ba084b8d3"},"closure_rows":{"bytes":175515,"sha256":"f3b32338bba7ed1a8aa2e492287b1a71cab2d23ffd45b786a308678fea357866"},"current_counts":{"functions":4470,"blocks":44361,"instructions":211340,"external_calls":26478,"unit_count":64},"baseline_counts":{"functions":4470,"blocks":44358,"instructions":211340},"model_callable_prefix":{"bytes":38652,"sha256":"f496be158c18d81a2a1260c31d2746f4988153828f4c601b082d651c98e2ef60"},"factory_proof":{"bytes":485072,"sha256":"c6b8792bc80a622aaa32d51e3d975aad43ddda295c3ab0f0bc7d5bbf32a63bdc"},"owner_contract":{"reference_parent":{"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/ai-current-source-inputs-v1/logical/home/qian-qi/HeptaTorch-work/r47-getw32-fp8-exact-composition-cast-v1/full-semantic-source-proposal-v4/candidate/source82/tools/current_runtime/source/units/scan3920v1_27.hepta","bytes":694816,"sha256":"ead721fd16c4440c6f034177d836b8e04033098870bf97d41c5303110aa65304"},"reference_owner":{"bytes":697806,"sha256":"41b4c51593545b5885cd8c488061a88992b5c8d136f696d1e173a539721ca66e"},"current_owner":{"bytes":702919,"sha256":"064773d97a2415f0600df6c39980b082f0fa59bae531db2c1a415dd0a7ce1781"},"original_declaration_count":256,"current_declaration_count":254,"definition_count":116,"original_import_count":140,"current_import_count":138,"removed_imports":[{"name":"constant_tensor","before_callers":[],"current_callers":[],"signature":[["mutbuf","u64"],["u64"],["read","trap","write"]],"whole_header":"fn constant_tensor(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) external()\n"},{"name":"f64_previous_binary","before_callers":[],"current_callers":[],"signature":[["mutbuf","u64","u64","u64"],["u64"],["read","trap","write"]],"whole_header":"fn f64_previous_binary(v0:mutbuf,v1:u64,v2:u64,v3:u64) -> (u64) effects(read,write,trap) external()\n"}],"retained_import_header_changes":[{"name":"complex_same_dtype_view_state_v1","before":"fn complex_same_dtype_view_state_v1(s:mutbuf,node:u64) -> (u64) effects(read,write,trap) external()\n","after":"fn complex_same_dtype_view_state_v1(cxs:mutbuf,cxn:u64) -> (u64) effects(read,write,trap) external()\n","signature":[["mutbuf","u64"],["u64"],["read","trap","write"]]},{"name":"f64permview_valid_v1","before":"fn f64permview_valid_v1(s:mutbuf,node:u64) -> (u64) effects(read,write,trap) external()\n","after":"fn f64permview_valid_v1(rt_s:mutbuf,rt_node:u64) -> (u64) effects(read,write,trap) external()\n","signature":[["mutbuf","u64"],["u64"],["read","trap","write"]]}],"changed_whole_functions":[{"name":"capacity_graph_classification_shared_r46_v1","before":{"bytes":17755,"sha256":"4b4ab6032dd1783f7dbe215b559cf7ace7d62f1bde3983b6452d5b933c611cda"},"after":{"bytes":18197,"sha256":"f8408778dc964a5a130188900e9ff1e18e2a2cfe902182e0b922fe8114592264"}},{"name":"f32_multiaxis_reduce_nograd_r46_v1","before":{"bytes":25128,"sha256":"678416b7587000c4aa18caccf67dd30c9d130ab0777a389371639658cc04db13"},"after":{"bytes":29305,"sha256":"bf321c6f9d2e358144fec60df2b375125c248a437a4c5e1fb8edf133172a542f"}},{"name":"native_f32_graph_external_owner_r46_v1","before":{"bytes":12943,"sha256":"3bcb36e53e4a05f995ad328828f64e7b12bc34e8341e0d66dc1c76e6b05f0aa7"},"after":{"bytes":13750,"sha256":"ece5b2455037730992eb4599031d0ffb0fce0cb0d83ab2a205e0778cbe6022f6"}},{"name":"native_f32_owned_graph_query_r46_v1","before":{"bytes":111361,"sha256":"15abbd8efa8a6cd7a07fd97beec5c7ace3f5b43c7c2f0e27248e3b492eba9f85"},"after":{"bytes":111223,"sha256":"d75b62c3d7167da1d687b1b03cb96450e429ff40981b41877435cdd643b0ca9f"}}],"unchanged_whole_functions":112,"specs":{"unroll":{"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/ai-current-source-inputs-v1/logical/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/controls-v5a-prep2/query_core/unroll/SPEC.json","bytes":8275,"sha256":"a2caf5b920875b30ff04c19d4ad9872a48d550899459a743f8f61ea2b469127e"},"loop":{"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/ai-current-source-inputs-v1/logical/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/controls-v5a-prep2/query_core/loop/SPEC.json","bytes":28058,"sha256":"278a516a49995b478951746e832d8018c4356ec0c594da9f7eedc303a0c003a8"},"directory":{"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/ai-current-source-inputs-v1/logical/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/controls-v5a-prep2/query_core/directory/SPEC.json","bytes":55674,"sha256":"82ce7fbdf2463ff0813157791356d38987ac83cf6d10fb5cfb422bb50bb50bc9"}}},"matching_patch_inverse":{"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-matching-inspection-source110-v1/CLIENT_PATCH_WHOLE_INVERSE.json","bytes":418678,"sha256":"fa62ed8acaa9730dc5a88d5a12a10e19f0522cf109c41a0039bf49656e50460f"},"matching_patch_manifest":{"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-matching-inspection-source110-v1/MATCHING_CLIENT_CANDIDATE.json","bytes":6115,"sha256":"a596abdf71816b504a67a1442c7769fe844cbd3fd130b77103df7cd9ec80353b"},"matching_client_before":{"bytes":196346,"sha256":"48347eabb21713742b59a20d36c93fce0cb24964ad8465580c29e6765f3f3fa8"},"matching_client_after":{"bytes":199341,"sha256":"71dff499c6218fca7ae4c9e7afa3d1e4481c8249e270894fef8ab9791d30686d"},"native_reference":{"bytes":16773120,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-supervised65-actual-v2/cold/heptatorch","sha256":"a49e2c93863ab5064ffb00fb79996594ba371b588fdf745559507254f618c0ef"}}''')
PRIOR_ENDPOINT_K=json.loads(r'''{"source_index":{"bytes":41463,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-canonical16-source-v2/CANONICAL_SOURCE_INDEX.json","sha256":"e04b67b7dacf2ccb79d0c651e6be942b0d3a00c0db2690d82da5201fb602a672"},"original_index":{"bytes":41460,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-canonical16-source-v2/ORIGIN_SOURCE_INDEX.json","sha256":"0dd9e43aae796df57d0469b4817ad83385351ab8da82d34f75885e708214273e"},"member_path_map":{"bytes":96385,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-canonical16-source-v2/MEMBER_PATH_MAP.json","sha256":"60ccb3bdcd74ff4d55f79be3ac76faa6f442eaebb7916162557a890020f6a22d"},"current_parent_index":{"bytes":22939,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-module80-candidate-source-v5b/SOURCE_INDEX.json","sha256":"c8fd9ba14e923944698af07fe164892645bd7074c628b1cf19a483e5ead4e98a"},"current_composition":{"bytes":442499,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-canonical16-source-v2/COMPLETE_INPUT_READBACK.json","sha256":"90531e27507aff5e0ffc249585c2e7349276f1e8fb215c7fde064cdd92cf0df9"},"current_counts":{"functions":4470,"blocks":44361,"instructions":211340,"external_calls":26478,"unit_count":64},"limits":{"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096}}''')
MATCHING_SOURCE_LINEAGE=json.loads(r'''{"schema":"r54.matching-inspection.query-complete110-lineage.v1","current_source_index":{"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-matching-inspection-source110-v1/SOURCE_INDEX.prepared.json","bytes":42152,"sha256":"8a60cb3b905d62d7540d62e9cfbc815c3b170f40a741fc2236b8a7c1aa65d4dc"},"current_origin_index":{"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-matching-inspection-source110-v1/ORIGIN_SOURCE_INDEX.prepared.json","bytes":42147,"sha256":"d64fe938807288533dd238c32d2e4e7b81a08f23bd942fa1f1b0a2c210766fc3"},"member_path_map":{"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-matching-inspection-source110-v1/MEMBER_PATH_MAP.prepared.json","bytes":90130,"sha256":"26361323c57c4b6111d17174ddae686e19b542d5e9f0a034436e72faa9ab8e4d"},"prior_source_index":{"bytes":41463,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-canonical16-source-v2/CANONICAL_SOURCE_INDEX.json","sha256":"e04b67b7dacf2ccb79d0c651e6be942b0d3a00c0db2690d82da5201fb602a672"},"complete_derivation":{"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-matching-inspection-source110-v1/COMPLETE110_DERIVATION.json","bytes":90642,"sha256":"82d83fc199dc49b36de20185233640c8ccd916838d948e0d42b8de288d93ad96"},"complete_client_inverse":{"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-matching-inspection-source110-v1/CLIENT_PATCH_WHOLE_INVERSE.json","bytes":418678,"sha256":"fa62ed8acaa9730dc5a88d5a12a10e19f0522cf109c41a0039bf49656e50460f"},"complete_client_manifest":{"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-matching-inspection-source110-v1/MATCHING_CLIENT_CANDIDATE.json","bytes":6115,"sha256":"a596abdf71816b504a67a1442c7769fe844cbd3fd130b77103df7cd9ec80353b"},"unchanged_members":109,"changed_members":["client14/heptatorch/_tensor.py"],"source82_all82_byte_identical":true,"canonical_client_all14_byte_identical":true,"matching_other13_byte_identical":true,"original_endpoint_predicates_and_all110_reads_reexecuted":true,"full_client_source_forward_reverse":true,"all28_clients_unchanged_scope":"current_target_only_model_inverse","qualification_transferred":false}''')
RP,OP,MP,TARGET=K["runtime"],K["owner"],K["manifest"],K["target"]
GROUPS=(("source82",82),("client14",14),("canonical_client14",14))
STATUS="PASS_FOUR_ORIGINAL_QUERY_GROUPS_AND_CURRENT_WHOLE_SSA"
SCHEMA="r54.c8fd.complete-query-layers.v1"
def need(value,message):
 if not value:raise AssertionError(message)
def pin(raw):
 need(type(raw)is bytes,"complete bytes")
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def ident(row):return {k:row[k]for k in("bytes","sha256")}
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(rows):
 out={}
 for name,value in rows:
  need(name not in out,"duplicate JSON key");out[name]=value
 return out
def parse(raw):return json.loads(raw,object_pairs_hook=unique)
def once(raw,before,after,label):
 need(before and before!=after and raw.count(before)==1,"one complete occurrence: "+label)
 result=raw.replace(before,after,1)
 need(result.count(after)==1 and result.replace(after,before,1)==raw,"complete inverse: "+label)
 return result
def module(name,raw,path):
 ast.parse(raw);value=types.ModuleType(name);value.__file__=str(path)
 exec(compile(raw,str(path),"exec"),value.__dict__);return value
def profile():
 raw=Path("/proc/self/cgroup").read_text();paths=[v[3:]for v in raw.splitlines()if v.startswith("0::")]
 need(len(paths)==1 and K["unit"]in paths[0],"one actual original SOURCE unit")
 p=Path("/sys/fs/cgroup")/paths[0].lstrip("/")
 result=dict(raw=raw,path=paths[0],memory_max=(p/"memory.max").read_text(),
  cpu_max=(p/"cpu.max").read_text(),cpu_limits=list(resource.getrlimit(resource.RLIMIT_CPU)),
  address_space_limits=list(resource.getrlimit(resource.RLIMIT_AS)),pid=os.getpid(),ppid=os.getppid())
 need(result["memory_max"].strip()=="2147483648","original total 2-GiB SOURCE cgroup")
 return result
def memory(profile_record):
 p=Path("/sys/fs/cgroup")/profile_record["path"].lstrip("/")
 raw={n:(p/n).read_text()for n in("memory.current","memory.peak","memory.events")}
 events={k:int(v)for k,v in(line.split()for line in raw["memory.events"].splitlines())}
 current,peak=int(raw["memory.current"]),int(raw["memory.peak"])
 need(0<=current<=peak<=2147483648 and events.get("oom_kill")==0,"original whole SOURCE memory gate")
 return dict(current_bytes=current,peak_bytes=peak,events=events,raw=raw)
def original_endpoint(current_endpoint,actual_groups,read):
 K=PRIOR_ENDPOINT_K
 need(type(current_endpoint)is dict and set(current_endpoint)=={"source_index","original_index","member_path_map"},"canonical current endpoint fields")
 need(current_endpoint=={k:K[k]for k in("source_index","original_index","member_path_map")},
  "exact current canonical/origin/whole110 map rows")
 mp=current_endpoint["member_path_map"];mapping=parse(read(mp["path"],mp))
 need(mapping["schema"]=="r54.canonical110.complete-path-identity-map.v1"
  and mapping["original_source_index"]==K["source_index"]and mapping["original_origin_index"]==K["original_index"],
  "current map canonical endpoint rows")
 diag_row,origin_row=mapping["original_index_bytes"],mapping["original_origin_index_bytes"]
 need(diag_row==K["source_index"]and origin_row==K["original_index"],"exact complete current index files")
 diag_raw,origin_raw=read(diag_row["path"],diag_row),read(origin_row["path"],origin_row)
 diag,origin=parse(diag_raw),parse(origin_raw)
 index_keys={"actual_native","blocks","canonical_client14","client14","composition","external_calls","full_SOURCE_admission",
  "functions","instructions","limits","original_index","parent_index","qualification","schema","source82","unit_count"}
 need(set(diag)==set(origin)==index_keys
  and diag["schema"]=="r54.canonical110.physical-source-input-index.v1"
  and origin["schema"]=="r54.normalized110.original-source-input-index.v1","complete canonical16 and original16 schemas")
 need(diag["original_index"]==K["original_index"]and origin["original_index"]==K["current_parent_index"]
  and diag["parent_index"]==origin["parent_index"]==K["current_parent_index"],"complete current normalization lineage")
 for value in(diag,origin):
  need(value["limits"]==K["limits"]and all(value[k]==v for k,v in K["current_counts"].items()),
   "current complete4470 counts and original14 limits")
  need(value["qualification"]is None and value["full_SOURCE_admission"]is None and value["actual_native"]is None,
   "unqualified physical source inputs")
  need(value["composition"]==K["current_composition"],"whole current input composition")
 need(mapping["complete_input_readback"]==K["current_composition"]
  and mapping["normalization_preserves_all110_member_bytes"]is True
  and mapping["full_SOURCE_admission"]is None and mapping["actual_native"]is None,
  "actual whole110 normalization without qualification transfer")
 for row in(K["current_parent_index"],K["current_composition"]):
  need(pin(read(row["path"],row))==ident(row),"complete current parent/composition input")
 need(mapping["member_counts"]==dict(GROUPS)and len(mapping["members"])==110,"whole110 local map")
 members={(r["group"],r["name"]):r for r in mapping["members"]}
 need(len(members)==110 and set(actual_groups)=={g for g,_ in GROUPS},"complete unique110 map and roles")
 for g,count in GROUPS:
  need(diag[g]==origin[g]and len(actual_groups[g])==len(diag[g])==count and set(actual_groups[g])==set(diag[g]),
   "whole physical group: "+g)
  for name,original in diag[g].items():
   row=members[(g,name)];local=row["desktop"];raw=actual_groups[g][name]
   need(row["original"]==original and ident(local)==ident(original)and pin(raw)==ident(original),
    "complete original/local/current identity: "+g+"/"+name)
   need(row["original_put_fsync_and_full_readback"]is True and row["whole_utf8_roundtrip"]is True,
    "actual complete materialization receipt")
   need(read(local["path"],local)==raw and raw.decode().encode()==raw,"whole current physical bytes")
 need(set(members)=={(g,n)for g,_ in GROUPS for n in diag[g]},"no unmapped or extra member")
 return diag,origin,mapping,members
def matching_client_inverse(raw,current_tensor):
 value=parse(raw)
 need(value["schema"]=="r54.inspection.complete-client-source-inverse.v1"
  and value["full_reverse_replayed_equal"]is True,"complete matching client inverse schema")
 before,after=value["original_utf8"].encode(),value["candidate_utf8"].encode()
 need(pin(before)==value["original"]==K["matching_client_before"]
  and pin(after)==value["candidate"]==K["matching_client_after"]and after==current_tensor,
  "entire matching client source endpoints")
 steps=value["ordered_whole_source_steps"]
 need(len(steps)==4 and [s["ordinal"]for s in steps]==list(range(1,5)),"all four complete matching client edits")
 current=before
 for step in steps:
  need(pin(current)==step["input"],"whole matching client edit input")
  current=once(current,step["before"].encode(),step["after"].encode(),"matching client forward "+str(step["ordinal"]))
  need(pin(current)==step["output"],"whole matching client edit output")
 need(current==after,"entire matching client forward source")
 for step in reversed(steps):
  need(pin(current)==step["output"],"whole matching client reverse input")
  current=once(current,step["after"].encode(),step["before"].encode(),"matching client reverse "+str(step["ordinal"]))
  need(pin(current)==step["input"],"whole matching client reverse output")
 need(current==before,"entire matching client reverse source")
 return before
def endpoint(current_endpoint,actual_groups,read):
 need(type(current_endpoint)is dict and set(current_endpoint)=={"source_index","original_index","member_path_map"},
  "canonical current endpoint fields")
 need(current_endpoint=={k:K[k]for k in("source_index","original_index","member_path_map")},
  "exact matching canonical/origin/whole110 map rows")
 def fixed(row):
  raw=read(row["path"],row);need(pin(raw)==ident(row),"complete fixed matching endpoint input")
  return raw
 mapping=parse(fixed(K["member_path_map"]))
 diag,origin=(parse(fixed(K[n]))for n in("source_index","original_index"))
 composition=parse(fixed(K["current_composition"]))
 patch_raw=fixed(K["matching_patch_inverse"]);candidate=parse(fixed(K["matching_patch_manifest"]))
 need(set(actual_groups)=={g for g,_ in GROUPS},"complete matching physical roles")
 prior_groups={g:dict(rows)for g,rows in actual_groups.items()}
 prior_groups["client14"]["heptatorch/_tensor.py"]=matching_client_inverse(patch_raw,actual_groups["client14"]["heptatorch/_tensor.py"])
 prior_endpoint={k:PRIOR_ENDPOINT_K[k]for k in("source_index","original_index","member_path_map")}
 prior,prior_origin,prior_map,prior_members=original_endpoint(prior_endpoint,prior_groups,read)
 index_keys={"actual_native","blocks","canonical_client14","client14","composition","external_calls","full_SOURCE_admission",
  "functions","instructions","limits","original_index","parent_index","qualification","schema","source82","unit_count"}
 need(set(diag)==set(origin)==index_keys
  and diag["schema"]=="r54.matching-inspection.complete110-input-index.v1"
  and origin["schema"]=="r54.matching-inspection.complete110-origin-input-index.v1",
  "complete matching canonical16 and origin16 schemas")
 need(diag["original_index"]==K["original_index"]and origin["original_index"]==PRIOR_ENDPOINT_K["source_index"]
  and diag["parent_index"]==origin["parent_index"]==K["current_parent_index"]==PRIOR_ENDPOINT_K["source_index"],
  "complete matching current-to-prior canonical lineage")
 for value in(diag,origin):
  need(value["limits"]==K["limits"]and all(value[k]==v for k,v in K["current_counts"].items()),
   "matching complete4470 counts and original14 limits")
  need(value["qualification"]is None and value["full_SOURCE_admission"]is None and value["actual_native"]is None,
   "unqualified matching physical source inputs")
  need(value["composition"]==K["current_composition"],"whole matching input composition")
 need(mapping["schema"]=="r54.matching-inspection.complete110-path-and-byte-relation.v1"
  and mapping["source_index"]==K["source_index"]and mapping["origin_index"]==K["original_index"]
  and mapping["original_source_index"]==PRIOR_ENDPOINT_K["source_index"]
  and mapping["original_origin_index"]==PRIOR_ENDPOINT_K["original_index"]
  and mapping["original_member_map"]==PRIOR_ENDPOINT_K["member_path_map"]
  and mapping["whole_derivation"]==K["current_composition"],"complete matching map endpoint and prior identity")
 need(mapping["normalization_preserves_all110_member_bytes"]is False
  and mapping["unchanged_members"]==109 and mapping["changed_members"]==1
  and mapping["full_SOURCE_admission"]is None and mapping["actual_native"]is None,
  "explicit one-client change without prior qualification transfer")
 need(composition["schema"]=="r54.matching-inspection.complete110-derivation.v1"
  and composition["status"]=="COMPLETE110_INPUT_DERIVATION_ONLY"
  and composition["original_endpoint"]==dict(source_index=PRIOR_ENDPOINT_K["source_index"],
   origin_index=PRIOR_ENDPOINT_K["original_index"],member_map=PRIOR_ENDPOINT_K["member_path_map"])
  and composition["patch_inverse"]==K["matching_patch_inverse"]and composition["patch_manifest"]==K["matching_patch_manifest"],
  "whole matching derivation and complete client patch inputs")
 need(composition["original_hia_counts"]==K["current_counts"]and composition["original_limits"]==K["limits"]
  and all(composition[n]is True for n in("all110_original_bytes_checked","source82_byte_equal",
   "canonical_client14_byte_equal","matching_other13_byte_equal","unchanged109"))
  and composition["native_target"]==K["native_reference"]and composition["native_target_whole_read"]is False
  and composition["native_executed"]is False and composition["full_SOURCE_admission"]is None
  and composition["full3043_qualification"]is None,"matching derivation exact scope without native or SOURCE transfer")
 need(mapping["member_counts"]==dict(GROUPS)and len(mapping["members"])==110
  and composition["members"]==mapping["members"],"whole110 exact matching derivation/map membership")
 members={(r["group"],r["name"]):r for r in mapping["members"]}
 need(len(members)==110,"unique whole110 matching map")
 changed=[];equal=0
 for g,count in GROUPS:
  need(diag[g]==origin[g]and len(actual_groups[g])==len(diag[g])==count
   and set(actual_groups[g])==set(diag[g])==set(prior[g]),"whole matching physical group: "+g)
  directory="canonical-client14"if g=="canonical_client14"else g
  for name,row in diag[g].items():
   mapped=members[(g,name)];raw=actual_groups[g][name];before=prior_groups[g][name]
   need(set(mapped)=={"group","name","before","after","byte_equal"}
    and mapped["before"]==prior[g][name]and mapped["after"]==row
    and row["path"]==str(PurePosixPath(mapping["candidate"])/directory/name),"whole matching member path/row relation")
   need(pin(raw)==ident(row)and fixed(row)==raw and raw.decode().encode()==raw,
    "whole current matching physical bytes")
   need(pin(before)==ident(mapped["before"])and mapped["byte_equal"]is(raw==before),
    "whole matching before/after byte equality")
   if raw==before:equal+=1
   else:
    changed.append(g+"/"+name)
    need(g=="client14"and name=="heptatorch/_tensor.py"and pin(before)==K["matching_client_before"]
     and pin(raw)==K["matching_client_after"],"only the fixed matching client tensor changed")
 need(equal==109 and changed==["client14/heptatorch/_tensor.py"]
  and set(members)=={(g,n)for g,_ in GROUPS for n in diag[g]},"all109 equal members and exact one complete client change")
 need(candidate["schema"]=="r54.inspection.client-candidate.v1"and candidate["status"]=="PREPARED_ONLY_UNQUALIFIED"
  and candidate["whole_inverse_replayed"]is True and candidate["H_execution"]is False
  and candidate["native_execution"]is False and all(candidate[n]is None for n in
   ("full_SOURCE_qualification","original3043_qualification","original32_qualification")),
  "matching client manifest remains input-only")
 for name,expected in(("original_files",prior["client14"]),("candidate_files",diag["client14"])):
  rows=candidate[name];need(len(rows)==14 and len({r["path"]for r in rows})==14
   and {r["path"]:ident(r)for r in rows}=={n:ident(r)for n,r in expected.items()},
   "all fourteen matching client manifest files: "+name)
 need(sorted(candidate["unchanged_files"])==sorted(set(diag["client14"])-{"heptatorch/_tensor.py"})
  and candidate["original_3043_cases_per_client"]==3043 and candidate["original_batches_per_client"]==24
  and candidate["original_native_children_per_client"]==48 and candidate["original_native_limit_seconds"]==1200
  and candidate["original_native_memory_bytes"]==4294967296,"original client population and native budget metadata retained")
 return diag,origin,mapping,members

def assets(page_inputs,read):
 expected={"integration","model_controller","original_query_integration","before","after","derivation","read_chain","parent_index","fixtures",
  "original_model","factory","component_relation","original_spec","closure_rows"}
 need(set(page_inputs)==expected,"all explicit immutable page-cursor inputs")
 raw={}
 for name in sorted(expected-{"integration","fixtures"}):
  row=page_inputs[name];need(ident(row)==K[name],"fixed unchanged complete asset: "+name)
  raw[name]=read(row["path"],row)
 own=page_inputs["integration"];raw["integration"]=read(own["path"],own)
 need(Path(__file__).resolve()==Path(own["path"]).resolve()and Path(__file__).read_bytes()==raw["integration"],
  "exact executed current query integration")
 need(len(page_inputs["fixtures"])==2,"both original complete Owner fixtures")
 for actual,expected_fixture in zip(page_inputs["fixtures"],K["fixtures"]):
  row=copy.deepcopy(actual);del row["path"];del row["census"]["path"]
  need(row==expected_fixture,"whole original fixture metadata retained")
  raw["fixture:"+actual["role"]]=read(actual["path"],actual)
  raw["census:"+actual["role"]]=read(actual["census"]["path"],actual["census"])
 return raw
def factory_binding_negatives(factory,args):
 graph=args[6];parsed=args[2];controls=[]
 def rejected(name,changed):
  try:factory.derive(*changed)
  except AssertionError as error:controls.append(dict(name=name,rejected=True,error=str(error)))
  else:raise AssertionError("admitted negative "+name)
 z=list(args);z[0]=z[0]+b"\n";rejected("changed_original_model",z)
 z=list(args);z[1]=z[1][:-1]+bytes([z[1][-1]^1]);rejected("changed_current_full_runtime",z)
 for pos,label in((3,"before"),(4,"after"),(5,"derivation")):
  z=list(args);z[pos]=z[pos]+b"\n";rejected("changed_complete_"+label,z)
 z=list(args);z[6]=dict(graph);z[6].pop(sorted(graph)[0]);rejected("missing_current_closure_member",z)
 z=list(args);z[6]=copy.deepcopy(graph);z[6][sorted(graph)[0]]["body"]["sha256"]="0"*64;rejected("changed_current_closure_body",z)
 z=list(args);z[6]=copy.deepcopy(graph);z[6][sorted(graph)[0]]["header_utf8"]+=" ";rejected("changed_current_closure_ABI",z)
 z=list(args);z[2]=dict(parsed,blocks=parsed["blocks"]+1);rejected("wrong_current_full_shape",z)
 z=list(args);defs=dict(parsed["definitions"]);defs[factory.TARGET]=args[3];z[2]=dict(parsed,definitions=defs);rejected("wrong_actual_current_target",z)
 z=list(args);calls=dict(parsed["calls"]);calls[factory.TARGET]=set(calls[factory.TARGET])|{"missing_callee"};z[2]=dict(parsed,calls=calls);rejected("changed_complete_call_graph",z)
 z=list(args);z[6]=dict(graph,unexpected=dict(graph[factory.TARGET]));rejected("extra_current_closure_member",z)
 need(len(controls)==12,"all12 binding controls")
 return controls
def full_inverse(actual_groups,origin,source,raw,page_inputs,current_parsed):
 reference=parse(raw["parent_index"])
 need(pin(raw["parent_index"])==K["parent_index"],"complete historical2a reference index, not the current model baseline")
 before,after=raw["before"],raw["after"];derivation=parse(raw["derivation"])
 factory=module("_c8fd_query_ssa_factory",raw["factory"],page_inputs["factory"]["path"])
 graph=parse(raw["closure_rows"])
 args=[raw["original_model"],actual_groups["source82"][RP],current_parsed,before,after,raw["derivation"],graph]
 prepared=factory.derive(*args)
 need(pin(enc(prepared["proof"]))==K["factory_proof"],"whole newly recomputed deterministic current source/controller derivation")
 need(prepared["model_bytes"]==raw["model_controller"]and pin(prepared["baseline_bytes"])==K["runtime_before"],
  "complete three-edit current controller and target-only current baseline")
 controls=factory_binding_negatives(factory,args)
 restored={g:dict(values)for g,values in actual_groups.items()}
 restored["source82"][RP]=prepared["baseline_bytes"]
 restored["source82"][OP]=once(actual_groups["source82"][OP],after,before,"whole current owner target inverse")
 need(once(restored["source82"][RP],before,after,"whole current runtime forward")==actual_groups["source82"][RP],
  "whole current runtime full forward inverse")
 need(once(restored["source82"][OP],before,after,"whole current owner forward")==actual_groups["source82"][OP],
  "whole current owner full forward inverse")
 manifest=actual_groups["source82"][MP]
 need(pin(manifest)==ident(source["source82"][MP]),"complete current manifest identity")
 pairs=[(source["source82"][RP]["sha256"].encode(),pin(restored["source82"][RP])["sha256"].encode()),
  (source["source82"][OP]["sha256"].encode(),pin(restored["source82"][OP])["sha256"].encode()),
  (b'"blocks": 44361',b'"blocks": 44358')]
 for old,new in pairs:manifest=once(manifest,old,new,"whole current-model manifest inverse")
 restored["source82"][MP]=manifest
 forward=manifest
 for old,new in reversed(pairs):forward=once(forward,new,old,"whole current manifest forward")
 need(forward==actual_groups["source82"][MP],"entire current manifest regenerated")
 census=[];changed=[]
 for g,count in GROUPS:
  need(len(reference[g])==count and set(reference[g])==set(actual_groups[g]),"all110 original/current file membership")
  for name,actual in actual_groups[g].items():
   model_before=restored[g][name]
   need(pin(actual)==ident(source[g][name]),"whole current physical member")
   is_changed=model_before!=actual
   if is_changed:changed.append(g+"/"+name)
   census.append(dict(group=g,name=name,before=pin(model_before),after=pin(actual),changed=is_changed))
 need(sorted(changed)==sorted("source82/"+n for n in(RP,OP,MP))and len(changed)==3,"only exact3 current-model target files")
 need(pin(restored["source82"][RP])==K["runtime_before"]and pin(actual_groups["source82"][RP])==K["runtime_after"],
  "complete current whole-runtime endpoints")
 need(reference["limits"]==origin["limits"]==K["limits"],"all14 original limits")
 inverse=dict(schema="r54.c8fd.query-current-model-full110-inverse.v1",
  historical_reference_index=pin(raw["parent_index"]),current_source_index=K["source_index"],
  current_origin_index=K["original_index"],all110=census,changed=changed,unchanged_files=107,
  all28_clients_unchanged=True,complete_function_derivation=derivation,
  full_runtime_and_owner_inverse=True,full_manifest_inverse=True,all110_complete_bytes_recomputed=True,
  baseline_is_current_target_only_inverse=True,historical_reference_is_not_current_model_baseline=True,
  baseline_member_pins_are_virtual_not_original_physical_paths=True,
  physical_gate_must_use_current_source=True,qualification_transferred=False)
 return reference,restored,inverse,prepared["proof"],controls

def reconstruct_reference_owner(parent_owner,unroll_raw,loop_raw,directory_raw):
 contract=K["owner_contract"]
 need(pin(parent_owner)==ident(contract["reference_parent"]),"complete original694816 parent owner")
 supplied={"unroll":unroll_raw,"loop":loop_raw,"directory":directory_raw}
 for name,raw in supplied.items():
  need(pin(raw)==ident(contract["specs"][name]),"whole original owner derivation SPEC: "+name)
 U,L,D=(parse(supplied[n])for n in("unroll","loop","directory"))
 reader="r43_local_getw_scan3920v1_27"
 need(U["function"]==reader and L["function"]==D["function"]==TARGET,"three original owner derivation roots")
 need(L["after"]==D["direct_loop_before"],"whole original loop/directory meeting point")
 pairs=[(U["functions"][reader]["before"],U["functions"][reader]["after"]),
  (L["before"],L["after"]),(D["direct_loop_before"],D["direct_loop_after"])]
 result=parent_owner;steps=[]
 for ordinal,(left,right)in enumerate(pairs):
  a,b=left["whole_utf8"].encode(),right["whole_utf8"].encode()
  need(pin(a)==ident(left)and pin(b)==ident(right),"complete original derivation bodies")
  initial=pin(result);result=once(result,a,b,"original owner complete derivation "+str(ordinal))
  steps.append(dict(ordinal=ordinal,before=initial,after=pin(result),body_before=pin(a),body_after=pin(b)))
 need(pin(result)==contract["reference_owner"],"exact original697806 J owner")
 restored=result
 for left,right in reversed(pairs):
  restored=once(restored,right["whole_utf8"].encode(),left["whole_utf8"].encode(),"original owner complete reverse")
 need(restored==parent_owner,"entire original owner reconstruction inverse")
 return result,dict(schema="r54.c8fd.query-original-owner-reconstruction.v1",
  reference_parent=pin(parent_owner),reference_owner=pin(result),steps=steps,whole_forward_inverse=True,
  model_executed=False,qualification_transferred=False)
def owner_relation(M,owner,reference_owner,before,after):
 contract=K["owner_contract"]
 need(pin(reference_owner)==contract["reference_owner"]and pin(owner)==contract["current_owner"],
  "complete fixed original/current owner identities")
 need(pin(before)==K["before"]and pin(after)==K["after"],"whole modeled owner target endpoints")
 left,right=M.parse_source(reference_owner,unit=True),M.parse_source(owner,unit=True)
 need(len(left["signatures"])==256 and len(left["definitions"])==116 and len(left["imports"])==140,
  "complete original256 owner ABI and116 definitions and140 imports")
 need(len(right["signatures"])==254 and len(right["definitions"])==116 and len(right["imports"])==138,
  "complete current254 owner ABI and116 definitions and138 imports")
 need(set(left["definitions"])==set(right["definitions"])and set(left["exports"])==set(right["exports"])
  and set(right["exports"])==set(right["definitions"]),"all116 exact original/current owner definitions and exports")
 removed={r["name"]for r in contract["removed_imports"]}
 need(removed=={"constant_tensor","f64_previous_binary"}
  and set(left["imports"])-set(right["imports"])==removed and not(set(right["imports"])-set(left["imports"]))
  and set(left["signatures"])-set(right["signatures"])==removed and not(set(right["signatures"])-set(left["signatures"])),
  "exact two unused original import removals and no added declarations")
 need(all(sig==left["signatures"][name]for name,sig in right["signatures"].items()),
  "all254 retained definition/import parameter result effect ABIs unchanged")
 need(left["calls"]==right["calls"],"all116 complete owner direct-call sets unchanged")
 need(left["definitions"][TARGET]==before and right["definitions"][TARGET]==after,"whole current/reference owner Query")
 changed=sorted(n for n,b in right["definitions"].items()if left["definitions"][n]!=b)
 need(changed==[r["name"]for r in contract["changed_whole_functions"]],"exact four complete changed owner bodies")
 for row in contract["changed_whole_functions"]:
  need(pin(left["definitions"][row["name"]])==row["before"]and pin(right["definitions"][row["name"]])==row["after"],
   "whole old/current changed owner body: "+row["name"])
 need(sum(left["definitions"][n]==b for n,b in right["definitions"].items())==112,"all112 other whole owner bodies identical")
 def abi(signature):return [[x.decode("ascii")for x in part]for part in signature]
 def pieces(raw,parsed):
  first=raw.find(b"\n")+1;end=raw.find(b")\n",first)+2
  need(first>0 and end>first and raw[first:end].startswith(b"exports("),"complete owner source prefix")
  prefix=raw[:end];at=end;order=[];imports={};parts={}
  while at<len(raw):
   match=M.HEADER.match(raw,at);need(match is not None,"complete owner declaration partition")
   name=match[1].decode("ascii");need(name not in parts,"unique complete owner partition")
   body=match.group(0)if match[5]==b"external()"else parsed["definitions"][name]
   need(raw[at:at+len(body)]==body,"entire owner declaration bytes")
   parts[name]=body;order.append(name)
   if match[5]==b"external()":imports[name]=body
   at+=len(body)
  need(set(parts)==set(parsed["signatures"])and set(imports)==set(parsed["imports"]),
   "complete owner all declarations partition")
  need(prefix+b"".join(parts[n]for n in order)==raw,"entire owner partition inverse")
  return prefix,order,imports,parts
 lp,lo,li,lf=pieces(reference_owner,left);rp,ro,ri,rf=pieces(owner,right)
 removed_rows=[]
 for expected in contract["removed_imports"]:
  name=expected["name"];prior_callers=sorted(n for n,c in left["calls"].items()if name in c)
  current_callers=sorted(n for n,c in right["calls"].items()if name in c)
  actual=dict(name=name,before_callers=prior_callers,current_callers=current_callers,
   signature=abi(left["imports"][name]),whole_header=li[name].decode())
  need(actual==expected and not prior_callers and not current_callers,"complete unused original/current removed-import relation")
  removed_rows.append(actual)
 header_changes=[dict(name=n,before=li[n].decode(),after=ri[n].decode(),signature=abi(right["imports"][n]))
  for n in sorted(ri)if li[n]!=ri[n]]
 need(header_changes==contract["retained_import_header_changes"],"exact two formal-only imported-header changes")
 forward=dict(lf);backward=dict(rf)
 for name in changed:forward[name]=right["definitions"][name];backward[name]=left["definitions"][name]
 for name in removed:del forward[name];backward[name]=li[name]
 for name in ri:forward[name]=ri[name];backward[name]=li[name]
 need(rp+b"".join(forward[n]for n in ro)==owner and lp+b"".join(backward[n]for n in lo)==reference_owner,
  "entire owner body/header/order forward and reverse")
 owners={n:dict(reference=pin(left["definitions"][n]),current=pin(body),
  byte_identical=left["definitions"][n]==body,reference_whole_utf8=left["definitions"][n].decode(),
  current_whole_utf8=body.decode())for n,body in right["definitions"].items()}
 declarations=dict(schema="r54.c8fd.query-owner256-to254-complete-relation.v1",
  original256_ABI={n:abi(s)for n,s in left["signatures"].items()},
  current254_ABI={n:abi(s)for n,s in right["signatures"].items()},
  original140_import_headers={n:b.decode()for n,b in li.items()},
  current138_import_headers={n:b.decode()for n,b in ri.items()},
  original_prefix_utf8=lp.decode(),current_prefix_utf8=rp.decode(),
  original_declaration_order=lo,current_declaration_order=ro,removed_imports=removed_rows,
  retained_import_header_changes=header_changes,all116_direct_call_sets={n:sorted(c)for n,c in right["calls"].items()},
  exact_changed_body_names=changed,other112_complete_bodies_byte_identical=True,
  all254_retained_ABI_byte_values_equal=True,all116_definition_names_ABI_and_callsets_equal=True,
  both_unused_removed_imports_have_zero_callers=True,entire_owner_forward_inverse_equal=True,
  original_function_limit=K["limits"]["functions"],same_original14_limits=M.LIMITS==K["limits"])
 need(declarations["same_original14_limits"]is True and declarations["original_function_limit"]==256,
  "unchanged original14 limits and256 signature ceiling")
 return dict(all116_owner_bodies=owners,reference_owner=pin(reference_owner),current_owner=pin(owner),
  owner_abi_all256_identical=False,owner_declaration_relation=declarations,current_owner_instructions=right["instructions"],
  current_owner_blocks=right["blocks"],other_owner_changes=[n for n in changed if n!=TARGET],
  legacy_owner_qualification_transferred=False,whole_current64_physical_gate_required=True)

def program_relation(M,current,reference,parent,before,after,legacy,owner,reference_owner,raw,page_inputs):
 need(set(current["definitions"])==set(parent["definitions"])and len(current["definitions"])==4470,
  "all4470 current and baseline names")
 need(current["signatures"]==parent["signatures"],"all4470 full ABI retained")
 need(current["definitions"][TARGET]==after and parent["definitions"][TARGET]==before,"actual new full target")
 changed={n for n,b in current["definitions"].items()if b!=parent["definitions"][n]}
 need(changed=={TARGET},"exact one changed whole current body")
 need((current["functions"],current["blocks"],current["instructions"])==(4470,44361,211340),
  "full current source counts")
 need((parent["functions"],parent["blocks"],parent["instructions"])==(4470,44358,211340),
  "full original model source counts")
 bindings={}
 for name,row in legacy["all_actual_model_bodies_and_ABI_exact"].items():
  original=row["whole_utf8"].encode()
  need(pin(original)==row["physical"]==row["reference"],"whole original query reference body")
  need(current["signatures"][name]==reference["signatures"][name],"current/reference complete query ABI")
  if name==TARGET:need(original==before and current["definitions"][name]==after,"exact12-step Query boundary")
  else:need(current["definitions"][name]==original,"every other actual original query-model body")
  bindings[name]=dict(reference=pin(original),current=pin(current["definitions"][name]),
   relation="complete12-step-current-query-and-same-budget-whole-SSA"if name==TARGET else"whole-byte-identical",
   original_whole_utf8=original.decode(),current_whole_utf8=current["definitions"][name].decode())
 need(TARGET in bindings,"current query root included")
 component=module("_c8fd_current_query_component_relation",raw["component_relation"],page_inputs["component_relation"]["path"])
 component_binding=component.verify(raw["original_spec"],legacy,current,before,after)
 need(component_binding["full13_reader_namespace_closed_and_byte_identical"]is True
  and component_binding["complete_original_four_group_result_retained"]is True,"complete original14 component relation")
 owner_binding=owner_relation(M,owner,reference_owner,before,after)
 return dict(query_model_bodies=bindings,original_component_relation=component_binding,
  all13_original_reader_bodies_ABI_and_calls_unchanged=True,current_function_count=4470,**owner_binding)

def binding_negatives(M,current,reference,parent,before,after,legacy,owner,reference_owner,raw,page_inputs):
 rows=[]
 for name in("old_query_body","changed_getw_body","changed_dptr_body","extra_namespace_body","changed_query_ABI","old_owner_query"):
  bad=dict(current);bad["definitions"]=dict(current["definitions"]);bad["signatures"]=dict(current["signatures"]);bad_owner=owner
  if name=="old_query_body":bad["definitions"][TARGET]=before
  elif name=="changed_getw_body":bad["definitions"]["getw"]+=b"\n"
  elif name=="changed_dptr_body":bad["definitions"]["dptr"]+=b"\n"
  elif name=="extra_namespace_body":bad["definitions"]["page_cursor_unbound_namespace"]=before
  elif name=="changed_query_ABI":bad["signatures"][TARGET]="unsupported changed ABI"
  else:bad_owner=once(owner,after,before,"negative owner")
  try:program_relation(M,bad,reference,parent,before,after,legacy,bad_owner,reference_owner,raw,page_inputs)
  except AssertionError as error:rows.append(dict(name=name,rejected=True,error=str(error)))
  else:raise AssertionError("unsupported current/reference binding accepted: "+name)
 need(len(rows)==6,"all six explicit current-binding negatives")
 return rows
def run_whole_model(page_inputs,raw,restored,current,output,read,put,controller_derivation):
 output=Path(output);before_profile=profile();before_memory=memory(before_profile)
 runtime_row=put(output/"model-inputs"/"runtime.before.hepta",restored["source82"][RP])
 builder_row=put(output/"model-inputs"/"build.py",restored["source82"]["tools/current_runtime/build.py"])
 need(ident(runtime_row)==K["runtime_before"]and ident(builder_row)==K["builder"],"whole current model source inputs")
 need(ident(page_inputs["model_controller"])==pin(raw["model_controller"])==K["model_controller"]
  and pin(raw["original_model"])==K["original_model"],"complete original and derived current model controllers")
 prefix=raw["original_model"][:K["model_callable_prefix"]["bytes"]]
 need(pin(prefix)==K["model_callable_prefix"]and raw["model_controller"][:len(prefix)]==prefix,
  "whole original VM/case/frontier/mutant callable prefix")
 need(controller_derivation["decoded"]==K["factory_proof"],"same complete newly recomputed controller derivation")
 request=dict(schema="heptatorch.r47.page-cursor.whole-ssa.request.v1",
  controller=page_inputs["model_controller"],builder=builder_row,runtime=runtime_row,
  before=page_inputs["before"],after=page_inputs["after"],derivation=page_inputs["derivation"],
  read_chain=page_inputs["read_chain"],byte_summary_source_pins=K["byte_summary_source_pins"],
  fixtures=page_inputs["fixtures"],original_14_limits=K["limits"],allow_native_execution=False,
  allow_compilation=False,output=str(output/"whole-ssa"),full_SOURCE_admission=None,full3043_qualification=None)
 request_raw=enc(request);request_row=put(output/"model-inputs"/"REQUEST.json",request_raw)
 M=module("_page_cursor_same_source_complete_ssa",raw["model_controller"],page_inputs["model_controller"]["path"])
 original_argv=sys.argv;stdout,stderr=io.StringIO(),io.StringIO();failure=None;code=None
 started=time.monotonic()
 try:
  sys.argv=[page_inputs["model_controller"]["path"],"--request",request_row["path"],"--request-sha256",request_row["sha256"]]
  with contextlib.redirect_stdout(stdout),contextlib.redirect_stderr(stderr):code=M.main()
 except BaseException as error:failure=error
 finally:
  sys.argv=original_argv
  stdout_raw,stderr_raw=stdout.getvalue().encode(),stderr.getvalue().encode()
  stdout_row=put(output/"WHOLE_SSA.stdout.log",stdout_raw);stderr_row=put(output/"WHOLE_SSA.stderr.log",stderr_raw)
 if failure is not None:raise failure
 need(code==0,"original complete SSA main returned exit0")
 report_path=output/"whole-ssa"/"REPORT.json";report_raw=read(report_path);report=parse(report_raw)
 need(report["status"]=="PASS_MODEL_ONLY"and report["compiled"]is False and report["native_executed"]is False,
  "actual whole SSA model-only terminal")
 need(report["source_qualification"]is None and report["full3043_qualification"]is None
  and report["full_pytorch_rewrite_complete"]is False,"no external/source/native qualification transfer")
 for key,value in dict(full_function_cases=67,complete_upper_bound_scan_descriptors=65535,page_tail_continuations=256,
  byte_reader_comparisons=822,original_inline_dptr_comparisons=117,negative_mutants_detected=6).items():
  need(report[key]==value,"complete actual original SSA population: "+key)
 need(report["all_inputs_unchanged"]is True and len(report["full_original_blocks_exercised"])==15
  and len(report["full_candidate_blocks_exercised"])==18,"all original/current target blocks")
 need(stderr_raw==b""and len(stdout_raw.splitlines())==1,"complete original model terminal streams")
 printed=parse(stdout_raw)
 need(printed["status"]==report["status"]and printed["full_function_cases"]==67
  and printed["complete_upper_bound_scan_descriptors"]==65535 and printed["page_tail_continuations"]==256
  and printed["native_executed"]is False,"exact actual model terminal population")
 detail_row=report["complete_details"];data=read(detail_row["path"],detail_row);z=zlib.decompressobj()
 decoded=z.decompress(data,detail_row["decoded"]["bytes"]+1)
 need(not z.unconsumed_tail and len(decoded)<=detail_row["decoded"]["bytes"],"bounded complete new model detail")
 decoded+=z.flush()
 need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(decoded)==detail_row["decoded"],
  "single whole new model record")
 detail=parse(decoded);custody=detail["source_custody"]
 need(custody==report["source_custody"]and custody["complete_runtime"]==K["runtime_before"]
  and custody["full_target_before"]==K["before"]and custody["full_target_after"]==K["after"]
  and custody["twelve_step_forward_and_reverse"]is True,"same-budget actual full target endpoints")
 closure=custody["complete_static_call_closure"]
 need(len(closure)==395 and TARGET in closure and set(closure)==set(parse(raw["closure_rows"])),
  "whole395 current target closure")
 for name,body_pin in closure.items():
  need(pin(current["definitions"][name])==(K["after"]if name==TARGET else body_pin),
   "every actual current whole SSA callee bound: "+name)
 need(len(detail["whole_function_cases"])==67 and len({r["name"]for r in detail["whole_function_cases"]})==67,
  "all67 complete actual entry cases")
 need(all(r["all_owner_bytes_equal"]is True and r["identical_first_trap_or_return"]is True
  for r in detail["whole_function_cases"]),"all complete current/original Owner states and results")
 need(len(detail["all_256_page_tail_continuations"])==256 and len(detail["negative_mutants"])==6
  and all(r["detections"]for r in detail["negative_mutants"]),"all256 tails and all6 actual semantic negatives")
 maximum=next(r for r in detail["whole_function_cases"]if r["name"]=="complete-scan-65536")
 need([r[0]for r in maximum["complete_descriptor_read_sequence"]]==list(range(1,65536)),
  "every original descriptor in full upper-bound scan")
 after_profile=profile();after_memory=memory(after_profile)
 need(after_profile==before_profile and time.monotonic()-started<=180,"same process and total SOURCE resource profile")
 need(read(page_inputs["model_controller"]["path"],page_inputs["model_controller"])==raw["model_controller"],
  "whole derived51758B model controller unchanged during execution")
 return dict(schema="r54.c8fd.whole-ssa-same-source-execution.v1",status="PASS_CURRENT_WHOLE_SSA_IN_SAME_SOURCE_PROCESS",
  request=request_row,controller=page_inputs["model_controller"],report=dict(path=str(report_path),**pin(report_raw)),
  complete_details=detail_row,stdout=stdout_row,stderr=stderr_row,source_custody=custody,
  full_function_cases=67,all_descriptors=65535,page_tails=256,semantic_negative_controls=6,
  byte_reader_comparisons=822,inline_dptr_comparisons=117,actual_exit_code=code,
  actual_elapsed_seconds=report["elapsed_seconds"],before_profile=before_profile,after_profile=after_profile,
  before_memory=before_memory,after_memory=after_memory,own_subprocess_started=False,
  new_resource_allowance=False,outer_source_budget=dict(timeout_seconds=180,memory_max_bytes=2147483648),
  compiled=False,native_executed=False,external_model_result_reused=False,
  original_51758_byte_model_and_every_case_unchanged=False,all_verifier_callables_original=False,
  original_model_controller=page_inputs["original_model"],original_callable_prefix=K["model_callable_prefix"],
  original_38652_byte_VM_case_frontier_mutant_prefix_unchanged=True,only_three_source_identity_assertions_changed=True,
  complete_controller_derivation=controller_derivation,original_model_identity_edits=3,
  source_qualification=None,full3043_qualification=None)
def replay(C,context,J,fixed,here,out,read,put,packed,mark,
 current_endpoint,actual_groups,actual_parsed,page_inputs):
 started=time.monotonic();initial_profile=profile();initial_memory=memory(initial_profile)
 raw=assets(page_inputs,read)
 source,origin,path_map,members=endpoint(current_endpoint,actual_groups,read)
 need(pin(actual_groups["source82"]["tools/current_runtime/build.py"])==K["builder"],"unchanged original full source parser")
 M=module("_page_cursor_current_source_parser",actual_groups["source82"]["tools/current_runtime/build.py"],
  members[("source82","tools/current_runtime/build.py")]["after"]["path"])
 need(M.LIMITS==K["limits"],"original14 limits")
 current=M.parse_source(actual_groups["source82"][RP])
 need(current==actual_parsed,"entire actual current parsed runtime object")
 current=actual_parsed
 parent,restored,inverse,model_derivation,factory_negatives=full_inverse(actual_groups,origin,source,raw,page_inputs,current)
 before_parsed=M.parse_source(restored["source82"][RP])
 original_module=module("_page_cursor_original_query_groups",raw["original_query_integration"],
  page_inputs["original_query_integration"]["path"])
 function_raw=raw["original_query_integration"][raw["original_query_integration"].index(b"def replay_query_groups("):]
 need(pin(function_raw)==K["original_query_callable"],"whole original3935B four-group callable")
 out=Path(out);need(out.is_absolute()and not out.exists(),"independent create-only query-layer output")
 out.mkdir(parents=True,exist_ok=False)
 legacy=original_module.replay_query_groups(C,context,J,fixed,here,out/"original",read,put,packed,mark)
 need(legacy["status"]=="PASS_ALL_ORIGINAL_QUERY_AND_SEVEN_POPULATIONS","all four original groups actually completed")
 for name,value in K["population"].items():need(legacy[name]==value,"entire original query population: "+name)
 for name in("original_complete_callables_and_VM_unchanged","whole_proofs_equal_original","all163_inputs_unchanged"):
  need(legacy[name]is True,"original complete predicate retained: "+name)
 legacy_row=put(out/"ORIGINAL_QUERY_RESULT.json",legacy)
 need(pin(J["after"]["source82"][OP])==legacy["physical_owner"],"whole original reference owner")
 relation=program_relation(M,current,J["parsed"],before_parsed,raw["before"],raw["after"],legacy,
  actual_groups["source82"][OP],J["after"]["source82"][OP],raw,page_inputs)
 negatives=binding_negatives(M,current,J["parsed"],before_parsed,raw["before"],raw["after"],legacy,
  actual_groups["source82"][OP],J["after"]["source82"][OP],raw,page_inputs)
 controller_derivation=packed(out/"COMPLETE_CURRENT_QUERY_CONTROLLER_DERIVATION.json.zlib",model_derivation)
 need(controller_derivation["decoded"]==K["factory_proof"],"complete deterministic factory proof written and read back")
 relation_row=packed(out/"COMPLETE_CURRENT_REFERENCE_RELATIONS.json.zlib",dict(
  schema="r54.c8fd.current-and-original-query-relations.v1",current_endpoint=current_endpoint,
  complete_controller_derivation=controller_derivation,factory_binding_negatives=factory_negatives,
  all4470_current_model_baseline_parsed_and_compared=True,
  original_result=legacy_row,full110_inverse=inverse,all_body_relations=relation,binding_negatives=negatives,
  legacy_model_scopes=dict(seven="original complete1302 and8",unroll="original complete202 and5",
   loop="original complete2304 loop cut and6",directory="original complete338 dptr/reader component and6; whole Owner lifecycle not executed by this original component"),
  new_model_scope="complete current/original target entry SSA plus all256 page-tail continuations; separate finite whole-function layer",
  no_external_model_or_native_qualification_inherited=True))
 del before_parsed,parent,inverse,relation,members,function_raw,M,original_module,model_derivation
 whole=run_whole_model(page_inputs,raw,restored,current,out,read,put,controller_derivation)
 need(whole["before_profile"]==initial_profile and whole["after_profile"]==initial_profile,
  "same original SOURCE Query process for both complete layers")
 need(assets(page_inputs,read)==raw,"all complete page-cursor controls and original fixtures unchanged")
 source_after,origin_after,map_after,_=endpoint(current_endpoint,actual_groups,read)
 need(source_after==source and origin_after==origin and map_after==path_map,"all110 current source inputs unchanged")
 final_profile=profile();final_memory=memory(final_profile)
 need(final_profile==initial_profile and time.monotonic()-started<=180,"same unchanged total SOURCE budget")
 current_result=dict(schema="r54.c8fd.current-query-whole-ssa-binding.v1",
  status="PASS_CURRENT_QUERY_BINDING_AND_WHOLE_SSA",current_endpoint=current_endpoint,
  actual_physical_runtime=pin(actual_groups["source82"][RP]),actual_physical_owner=pin(actual_groups["source82"][OP]),
  original_baseline_runtime=pin(restored["source82"][RP]),reference_runtime=legacy["physical_runtime"],
  reference_owner=legacy["physical_owner"],original_result=legacy_row,complete_reference_relations=relation_row,
  model=whole,page_inputs=page_inputs,source_lineage=copy.deepcopy(MATCHING_SOURCE_LINEAGE),
  all110_current_files_bound=True,full12_function_inverse=True,
  full3_member_and107_unchanged_inverse=True,all28_clients_unchanged=True,
  all_original_model_dependencies_bound=True,other_model_bodies_and_ABI_byte_identical=True,
  other_model_bodies_scope="thirteen_original_closed_reader_functions",original13_reader_namespace_closed=True,
  complete_current_target_closure_count=395,current_full_namespace_count=4470,
  current_target_only_model_baseline=True,historical2a_reference_not_model_baseline=True,
  factory_binding_negative_controls=factory_negatives,current_controller_derivation=controller_derivation,
  all_verifier_callables_original=False,original_model_identity_edits=3,
  query_full_current_body_modeled=True,full_original_four_groups_reexecuted=True,
  current_binding_negative_controls=negatives,full_function_cases=67,all_descriptors=65535,page_tails=256,
  semantic_negative_controls=6,initial_profile=initial_profile,final_profile=final_profile,
  initial_memory=initial_memory,final_memory=final_memory,elapsed_seconds=time.monotonic()-started,
  outer_source_budget=dict(timeout_seconds=180,memory_max_bytes=2147483648),new_resource_allowance=False,
  external_result_reused=False,legacy_cut_or_component_scope_promoted=False,
  physical_current64_gate_required=True,full_SOURCE_admission=None,native_qualification=None,
  full3043_qualification=None)
 current_row=put(out/"CURRENT_PAGE_CURSOR_BINDING.json",current_result)
 result=dict(schema=SCHEMA,status=STATUS,original_query=legacy,
  current_page_cursor=dict(record=current_row,**current_result))
 mark("query_child_current_page_cursor_full67_and6_passed")
 return result

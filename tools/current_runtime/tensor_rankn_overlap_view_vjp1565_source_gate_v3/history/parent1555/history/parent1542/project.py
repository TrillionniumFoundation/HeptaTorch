#!/usr/bin/env python3
"""Independent1542 composition and exact successful1524 source admission."""
from pathlib import Path
import hashlib,json,re,stat,types
HERE=Path(__file__).resolve().parent
PATTERN=re.compile(rb"^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\n.*?^end\n",re.M|re.S)
CONFIG={'schema': 'heptatorch.rankn-adview1542.project-config.v1', 'planned_namespace': '/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_rankn_adview1542_source_v1', 'planned_output': '/home/qq/heptatorch-work/20261210-96be4b2d/tensor-rankn-adview1542-draft-v1/source-v1', 'parent': {'bytes': 4991576, 'sha256': '9c0a59b100f20802542da564dc0f70af326bcc6b1e62a634d276fd0f5ba71807', 'git_blob_sha1': 'ccf031b134cc5b66195447b4f620e55ffbb65070'}, 'candidate': {'bytes': 5062247, 'git_blob_sha1': '1db891a39d3af72982a1ee9b195e45561b480ee1', 'sha256': '329fe04842794bd90747d20506154481533aacf67e4947f9c5953b7591a6a6e1'}, 'changed': ['rankn_fill_lookup', 'rankn_fill_admit', 'so_audit', 'rankn_geometry_hold_valid', 'retained_row_release_original', 'half_dtype_audit', 'scalar_previous_dtype_audit', 'to_view_base_node', 'to_view_base_release', 'command'], 'added': ['rankn_adview_geometry_valid', 'rankn_adview_header_valid', 'rankn_adview_base_valid', 'rankn_adview_view_valid', 'rankn_adview_descriptor_valid', 'rankn_adview_public_state_valid', 'rankn_adview_admit', 'rankn_adview_or_original_descriptor_valid', 'rankn_adview_private_base', 'rankn_adview_refresh', 'rankn_adview_lookup', 'rankn_adview_alias_from_wire', 'rankn_adview_create', 'rankn_adview_dispatch_create', 'rankn_adview_drop_tensor', 'rankn_adview_emit_response', 'rankn_adview_command', 'rankn_adview_previous_command'], 'frozen': {'compose_draft.py': {'bytes': 22011, 'sha256': 'f7880b97e41ad7e55559f0ae4fc052f9b26804dca3fe7ab96aa527eaf4c99700', 'git_blob_sha1': '3c40e428819fc29864c73dc54c2e96dcdd323562'}, 'compose_draft_v1.py': {'bytes': 22018, 'sha256': '65be1d94e859b6ba1f60ca533f7daa7d341cc278d661d6b547f1489c9114fdf2', 'git_blob_sha1': '9bb2820db653e0edc29f05399a0d070a5464f8b8'}, 'local-parser-draft-v2-result.json': {'bytes': 16502, 'sha256': '726f96029d0c2696995a175588ee846d63fa223f51003a051aff954da00dcb99', 'git_blob_sha1': '26d497a6eb33e17a5329446a73607b47b42830b7'}, 'local-typed-ssa-draft-v2-result.json': {'bytes': 14725, 'sha256': '011fa66c8a6dc7f9a8010ebfcbe3c46157bc02176afa4f1f9190f9054e43818a', 'git_blob_sha1': 'f0d9a1cdd96852b62d1f38c9d3d86c346d9e5cd8'}, 'source-draft-v2/command.after.hepta': {'bytes': 1041, 'sha256': '36cb6ee65c3f1203eef552e0348ea8a8206e89edfc7886a55221a2cf9622e201', 'git_blob_sha1': '60cce0e5de030d89bac28cca7fc93981723ed51f'}, 'source-draft-v2/command.before.hepta': {'bytes': 1037, 'sha256': 'a59f5a033a571c3b6cc230d298e3ffc89babe2cb395ed6f9d1fe9decd56d4352', 'git_blob_sha1': '6b91e4a1773ab8376e22b8937538c45657ae7863'}, 'source-draft-v2/half_dtype_audit.after.hepta': {'bytes': 10847, 'sha256': '3ac8719ea2e85b9afd872dec6492b691ebe9710030e582ae73d9ecec6e8ab041', 'git_blob_sha1': '46880f477cc572a705decf61e65ee0c1f0ad2e2b'}, 'source-draft-v2/half_dtype_audit.before.hepta': {'bytes': 10854, 'sha256': 'ce2f2243c0a9c9cb7771561389272960b9b4cf37d06da61bdaf4d95ac90f1a6a', 'git_blob_sha1': '30499dc73835c62aa4254ed241467ca33d73cbaa'}, 'source-draft-v2/rankn_adview_admit.hepta': {'bytes': 484, 'sha256': 'c55634e775a57084d854536094050ab524cda2e91860dd8291c2ee804d5bc2da', 'git_blob_sha1': 'ccb1319e57042b153f2e45236ceb0d0fc76008db'}, 'source-draft-v2/rankn_adview_alias_from_wire.hepta': {'bytes': 11168, 'sha256': 'd7a2bafa748a482807435aa39def3c919dc877b8033eb8b736a4a14d60c367d7', 'git_blob_sha1': 'cb43d0b12a089f11e70a7dfb9cc72e2f3264fc40'}, 'source-draft-v2/rankn_adview_base_valid.hepta': {'bytes': 10764, 'sha256': '0987bc0179a5ebf89783630752e942c89da984670b9465e742767097387fc977', 'git_blob_sha1': '26315289b5887cbf2bc673cc05fa82682794aa17'}, 'source-draft-v2/rankn_adview_command.hepta': {'bytes': 6916, 'sha256': '1b159d9f4375bbd98c070f8b32d0fe5e2836c6b31ca64d0ca00078034ce939c4', 'git_blob_sha1': '80de30912b610255e0fa643c859877cf33f41dab'}, 'source-draft-v2/rankn_adview_create.hepta': {'bytes': 1819, 'sha256': 'f7f77430bbd57b8ccca8b80ea7cecbac8ff8454ed7d284ed6ea0dd12c4b56128', 'git_blob_sha1': '8549ce1610be0235792eef92745ce21a7a72bb0f'}, 'source-draft-v2/rankn_adview_descriptor_valid.hepta': {'bytes': 884, 'sha256': 'fe882d8fb4672354c3763487d1320af4f0954c8fc4b8bf626e90aedd126a349c', 'git_blob_sha1': '066e479f880c8d4cc19f2321a456fb0136f1178b'}, 'source-draft-v2/rankn_adview_dispatch_create.hepta': {'bytes': 703, 'sha256': 'ea6fd1aa296cef27f18e1700a424d14404949e73d68bd4c138193ba19cce52b2', 'git_blob_sha1': '438377f473d50fcbf40e9831eb5f1976a16a4bff'}, 'source-draft-v2/rankn_adview_drop_tensor.hepta': {'bytes': 1335, 'sha256': '2de860084183629a4fd73887507d37eec848dd37c614fddfa4ccbbddc31f3527', 'git_blob_sha1': 'c5678a6a16ca264ea017ba3e538395fcc73b328d'}, 'source-draft-v2/rankn_adview_emit_response.hepta': {'bytes': 881, 'sha256': '0dd52ece07959b892678426aa932f753d9ee50436ca9c9f152cd857ef920afe7', 'git_blob_sha1': 'a74f58bb81b0118614f11ae6ae1a800790100ea6'}, 'source-draft-v2/rankn_adview_geometry_valid.hepta': {'bytes': 14747, 'sha256': '987952cd60d95a939537143229a9ccaad4b80e37bcad3083021ed0a2db8579fd', 'git_blob_sha1': '332e67b54f267fe72a437cba76af511dfc5ba63a'}, 'source-draft-v2/rankn_adview_header_valid.hepta': {'bytes': 1939, 'sha256': 'ed7fa8516a311b7aa883048dc0411f80d6b87af2287ce5e5569be66e575f01e2', 'git_blob_sha1': 'c89c38059996758dd79cc17d060bc0b4856318a9'}, 'source-draft-v2/rankn_adview_lookup.hepta': {'bytes': 725, 'sha256': 'dd4216f558725e549cb8d8b302f13d713a14cade2035ac49fb104f94944ec9b5', 'git_blob_sha1': 'aa7ea19e216512880edfe3c13d3a2b340d9721d2'}, 'source-draft-v2/rankn_adview_or_original_descriptor_valid.hepta': {'bytes': 517, 'sha256': 'b235fe0d917a0de7cb24e7cb8ccfd96f4045d4c5f0aab8ca2fe759174a60b100', 'git_blob_sha1': '7491a555dd2e4b011e2906e14a04ffcdcc3c5c64'}, 'source-draft-v2/rankn_adview_previous_command.hepta': {'bytes': 1059, 'sha256': '51a4bea72f4a8cd66496448d070607fbf18436fa4649d28ec968a1f7042c1702', 'git_blob_sha1': '1d99af0fe5fc385f0d32dc8fa951f1048d750b55'}, 'source-draft-v2/rankn_adview_private_base.hepta': {'bytes': 972, 'sha256': 'af9c5230f95086ddf6d0de5b3e737bdaee3e4877c84966b966e32128efa307ce', 'git_blob_sha1': '5c613c359c4a05def8f0c5e7f15450d197eba6c6'}, 'source-draft-v2/rankn_adview_public_state_valid.hepta': {'bytes': 2102, 'sha256': '55baad1ebeb160374aa9ee121e34edee32b85ec29d635b1a10d526832da38e58', 'git_blob_sha1': '29e7829f7ae0f599ce0b0d9d1f60b6d8c1b870b3'}, 'source-draft-v2/rankn_adview_refresh.hepta': {'bytes': 1042, 'sha256': '2bfee7d03ac5376b9db51fb8c9c068bef3b133eb6c08b1a5db4272744216cfc7', 'git_blob_sha1': 'dcfa7ddc516e189aaedf9d18e6a3a3aa3d29292a'}, 'source-draft-v2/rankn_adview_view_valid.hepta': {'bytes': 12603, 'sha256': '4c2bb20b82f31aa5cf7c186e8d475ab773a21a07ece555eea4ba6c50fc17feff', 'git_blob_sha1': '0c803906f3dbb2e861e464fbf424573efad5a4b6'}, 'source-draft-v2/rankn_fill_admit.after.hepta': {'bytes': 1648, 'sha256': '0bbf3218d21353b604a36428bddab7c7f18d5f9d1129c52b972346daaeb2d759', 'git_blob_sha1': '8742154de95db0f67ddfff6dba20f4dc554fc09f'}, 'source-draft-v2/rankn_fill_admit.before.hepta': {'bytes': 1655, 'sha256': 'fe95b5bbc24684905d39ae99c62673928793c82d970063613b5409710b3854fb', 'git_blob_sha1': '695b470ffee8e346eb9553120cf5544dfdeeb9b6'}, 'source-draft-v2/rankn_fill_lookup.after.hepta': {'bytes': 744, 'sha256': '772d08531335134ab47baaaa372e5c91a222f3dbd729ac2bea364d0d549d4e6b', 'git_blob_sha1': 'dd6562126cd040a1277f367e768732767754f86e'}, 'source-draft-v2/rankn_fill_lookup.before.hepta': {'bytes': 742, 'sha256': '669897611baf2a8d44a0304fc924f587fd34298d0b3edb522f2746b46a6844a6', 'git_blob_sha1': '4f509b08d0347a81bdf9472591929eb8210800c0'}, 'source-draft-v2/rankn_geometry_hold_valid.after.hepta': {'bytes': 1989, 'sha256': '8b1aec1809e68ea1c7274ada41b4a0d36a4eb82ec43ca7091477cf6946196f97', 'git_blob_sha1': '2e3bf563eb8c938ac0f34aaf2833e5ae97477ae7'}, 'source-draft-v2/rankn_geometry_hold_valid.before.hepta': {'bytes': 1987, 'sha256': 'c04f2bc52d8caf56cd9f31848ecc535dc33bbfd8d3fd474e06d5874cf8ba1918', 'git_blob_sha1': '16936cfafb0fc1f59548c8496dbaed441b1ddd1e'}, 'source-draft-v2/retained_row_release_original.after.hepta': {'bytes': 2750, 'sha256': '6f87b597d2f85c12d1fd19d2e62b22de67fb2dc969cfd165aa22f3764b0aa63c', 'git_blob_sha1': '897238c30c0e763256b86903678e7ad129133335'}, 'source-draft-v2/retained_row_release_original.before.hepta': {'bytes': 2748, 'sha256': '2e3a15aee82a21bb0592afc0594ba40787d23e24f15e7ab16f1ee386876b0bfa', 'git_blob_sha1': '08e12bd09c52073992e34d0c438608855d7a5c32'}, 'source-draft-v2/scalar_previous_dtype_audit.after.hepta': {'bytes': 9761, 'sha256': 'cedf486c3dca7391691de75250b321af22469fe33ef473967a19f1b99196f77d', 'git_blob_sha1': '1069bbe3b1b18115fffb548459b76bf05f417304'}, 'source-draft-v2/scalar_previous_dtype_audit.before.hepta': {'bytes': 9770, 'sha256': 'fecf4eeb1504f890975cc5f4c0e75ae90a2ae32843603254469c789318b35017', 'git_blob_sha1': '498dcedd7d219682a66f4a2a8c5c68edb63eea43'}, 'source-draft-v2/scope.json': {'bytes': 1530, 'sha256': '6352224fb07cb1b4c0c44952f7b1fa25ee1bc96ec89bc3fc2d6251eb71c09540', 'git_blob_sha1': '868b4387d483a3ee0cf1560fed383f3ec59cdc89'}, 'source-draft-v2/so_audit.after.hepta': {'bytes': 2234, 'sha256': '28bee7e1c133da29b91734019328a1a0626703b9f4772e07281a01f006753d8f', 'git_blob_sha1': 'ffdbdf0f940c2a4529be5b010c061f720526c7cf'}, 'source-draft-v2/so_audit.before.hepta': {'bytes': 2232, 'sha256': 'e8b656f016c86755729fea8d5e80e74aafcdd4a4ae1d4a950d19244752f60a3d', 'git_blob_sha1': 'a72edb78fbb80a2bb00352891390585a98f8439d'}, 'source-draft-v2/to_view_base_node.after.hepta': {'bytes': 4358, 'sha256': '8ec1973c25442cc7b8dd4e41c94830fece1ed26c978a001faa630d99d62525f8', 'git_blob_sha1': '039df75468d251a64dd646b39fc8c9772911603d'}, 'source-draft-v2/to_view_base_node.before.hepta': {'bytes': 4347, 'sha256': 'de0e124dccab1305edede504b161bd19b22b26eb8d63724a565c4123989e3cf3', 'git_blob_sha1': 'fbba9bda1de052b24d7a809b3c97fb83be834741'}, 'source-draft-v2/to_view_base_release.after.hepta': {'bytes': 3545, 'sha256': 'c4dc9f5eca128d9150fed27f04aff9d51b0e7d5117eac30e42e25bbc03e234ff', 'git_blob_sha1': '7e9e6f3f4b388ad4577170f47de170d077707ab3'}, 'source-draft-v2/to_view_base_release.before.hepta': {'bytes': 3534, 'sha256': 'fbd23140651a83926d70872b57a6da558f94d7e79698fd7a4306679441e3f205', 'git_blob_sha1': '13fd248267a2f4fd58ecbcab6a3528530a8850c7'}, 'source-draft-v2/whole-derivation.json': {'bytes': 200138, 'sha256': '2c34e75e0f337ac6f8019558bb8bad1c92c11cd365ab16997fb68acf8ada6618', 'git_blob_sha1': 'c38693599cf142edf2fb6f45b3817af4f33571fd'}, 'verify_changed_ssa.py': {'bytes': 6598, 'sha256': '3f9f14aad0f70f5596a95f766cfa97b9270cbcb08e02ee95268935c7dd33d1b3', 'git_blob_sha1': '7a6386370416a3f4cfebc38da4550ec892ec87fc'}, 'verify_parser_draft.py': {'bytes': 3843, 'sha256': '92fe880d005fa428d558dce9703b2a4cd02093020c67974aaa9075b22a34e0d6', 'git_blob_sha1': '7f269633450e3b122a5cc3203985269795159e57'}}, 'parent_job': '1a27206770b-10ced-1584f', 'parent_request_key': 'runtime-validation-unified-leaf-where1524-complete-source-v2', 'parent_namespace': '/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_unified_leaf_where1524_source_v2', 'parent_project_sha256': 'bb321e674d7cf189a12a51acadea80b48ff45c2d2c0668ef996cb737da29854c', 'parent_contract_sha256': 'b69e1563464457ce0a11315ddeb8d177b2a06d2b9cc7272e8ae2c86ac90e39db', 'parent_root_closure': {'bytes': 3853, 'sha256': 'e8d9253d7c55fd0a48da200208f225e39dd8497da951329f484bd06cc45dffe8', 'git_blob_sha1': '2d1bebf4c8a14b49e5cd59879fd5aba3f96967e4'}}
def need(value,message):
 if not value:raise ValueError(message)

def sha(raw):return hashlib.sha256(raw).hexdigest()

def read(path,pin=None):
 path=Path(path)
 for item in(path,*path.parents):need(not item.is_symlink(),"no source symlink")
 a=path.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular complete source")
 raw=path.read_bytes();b=path.lstat()
 fields=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(fields(a)==fields(b)and len(raw)==a.st_size,"stable complete source")
 need(pin is None or sha(raw)==pin,"whole source SHA "+str(path));return raw

def functions(raw):
 need(type(raw)is bytes,"whole source is bytes")
 rows=list(PATTERN.finditer(raw));result={m[1].decode():m[0]for m in rows}
 need(len(result)==len(rows)==len(re.findall(rb"^fn ",raw,re.M)),"complete unique whole functions");return result

def module(raw,path,name):
 result=types.ModuleType(name);result.__file__=str(path)
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),result.__dict__);return result

def git(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()

def compose_static(parent,atoms,derivation):
 need(type(parent)is bytes and len(parent)==CONFIG["parent"]["bytes"]and sha(parent)==CONFIG["parent"]["sha256"]and git(parent)==CONFIG["parent"]["git_blob_sha1"],"whole successful1524 parent")
 expected={"source-draft-v2/"+n+".before.hepta"for n in CONFIG["changed"]}|{"source-draft-v2/"+n+".after.hepta"for n in CONFIG["changed"]}|{"source-draft-v2/"+n+".hepta"for n in CONFIG["added"]}
 need(set(atoms)==expected and len(atoms)==38,"all38 complete HIA atoms")
 for name,raw in atoms.items():
  row=CONFIG["frozen"][name]
  need(len(raw)==row["bytes"]and sha(raw)==row["sha256"]and git(raw)==row["git_blob_sha1"],"whole HIA atom "+name)
 old=functions(parent);need(len(old)==1524,"whole parent1524 denominator")
 candidate=parent
 for name in CONFIG["changed"]:
  before=atoms["source-draft-v2/"+name+".before.hepta"];after=atoms["source-draft-v2/"+name+".after.hepta"]
  need(old[name]==before and candidate.count(before)==1,"one exact changed whole body "+name)
  candidate=candidate.replace(before,after,1)
 tail=b"".join(atoms["source-draft-v2/"+name+".hepta"]for name in CONFIG["added"]);candidate+=tail
 need(len(candidate)==CONFIG["candidate"]["bytes"]and sha(candidate)==CONFIG["candidate"]["sha256"]and git(candidate)==CONFIG["candidate"]["git_blob_sha1"],"whole exact1542 candidate")
 new=functions(candidate)
 need(len(new)==1542 and list(new)==list(old)+CONFIG["added"],"exact1542 order and count")
 need([n for n in old if old[n]!=new[n]]==[n for n in old if n in CONFIG["changed"]]and sum(old[n]==new[n]for n in old)==1514,"only declared ten complete parent bodies changed")
 restored=candidate[:-len(tail)]
 for name in reversed(CONFIG["changed"]):
  before=atoms["source-draft-v2/"+name+".before.hepta"];after=atoms["source-draft-v2/"+name+".after.hepta"]
  need(restored.count(after)==1,"one entire inverse body "+name);restored=restored.replace(after,before,1)
 need(candidate.endswith(tail)and restored==parent,"complete1524 byte inverse")
 need(derivation["parent"]["sha256"]==sha(parent)and derivation["candidate"]["sha256"]==sha(candidate)and derivation["changed_originals"]==CONFIG["changed"]and derivation["added_functions"]==CONFIG["added"],"published whole derivation binding")
 need(len(derivation["derivations"])==17,"all seventeen published whole function derivations")
 for row in derivation["derivations"]:
  before=row["before"]["text"].encode();after=row["after"]["text"].encode()
  need(before==old[row["source"]]and after==new[row["name"]],"entire original and final derivation endpoints")
  current=before
  for edit in row["edits"]:
   a=edit["before"].encode();b=edit["after"].encode();need(current.count(a)==1,"unique original transition");current=current.replace(a,b,1)
  need(current==after,"complete function forward")
  for edit in reversed(row["edits"]):
   a=edit["before"].encode();b=edit["after"].encode();need(current.count(b)==1,"unique inverse transition");current=current.replace(b,a,1)
  need(current==before,"complete function inverse")
 need(new["rankn_adview_previous_command"].replace(b"fn rankn_adview_previous_command(",b"fn command(",1)==old["command"],"entire prior wire164 dispatcher retained")
 protected=[n for n in old if n.startswith("rankn_leaf_")]+["entry","data_alias","rankn_fill_tensor","rankn_fill_address","rankn_fill_command","rankn_fill_emit_response","dtype_backward_admit","gradient_audit","graph_audit","typed_fill","record","graph_release_edge"]
 need(all(new[n]==old[n]for n in protected),"whole original leaf, numeric, Version and backward gates")
 def external(bodies):return sorted((name,called.decode())for name,raw in bodies.items()for called in re.findall(rb'\{"function"\s*:\s*"([^"]+)"\}',raw)if called.decode()not in bodies)
 need(len(external(new))==len(external(old))==57 and external(new)==external(old),"all original57 external call sites unchanged")
 return candidate,dict(schema="heptatorch.rankn-adview1542.whole-source-proof.v1",qualification="SOURCE_TEXT_ONLY",source_sha256=sha(candidate),source_bytes=len(candidate),functions=1542,parent_source_sha256=sha(parent),parent_source_bytes=len(parent),parent_functions=1524,unchanged_parent_functions=1514,changed_parent_functions=CONFIG["changed"],added_functions=CONFIG["added"],complete_parent_inverse=True,complete_function_order_retained=True,whole_function_derivations=17,protected_whole_functions=protected,external_call_sites_unchanged=len(external(new)),wire=165,compiler_executed=False,native_executed=False,reference_executed=False,HIA_interpreted=False,native_qualification_transferred=False,full_upstream_contract_qualified=False)

def verify_parent_actual(inputs):
 directory=HERE/"history/actual1584f"
 authority=json.loads(inputs[directory/"authority.json"]);request=authority["request"]
 launch=json.loads(authority["launch_raw"]);terminal=json.loads(authority["terminal_raw"])
 need(set(authority)=={"schema","request","job_id","launch_raw","terminal_raw","output_pages_raw"}and authority["job_id"]==CONFIG["parent_job"],"whole original1584f authority")
 need(request["idempotency_key"]==CONFIG["parent_request_key"]and request["timeout_seconds"]==600 and request["cpu_quota_percent"]==100 and request["memory_max_bytes"]==4294967296 and request["env"]=={},"original exact parent source request")
 need(request["args"][:4]==["-I","-S","-B","-c"]and len(request["args"])==6 and request["args"][4].encode()==inputs[HERE/"history/parent-tools/source-controller.py"]and sha(request["stdin"].encode())==request["args"][5]and request["stdin"].encode()==inputs[directory/"source-config.json"],"complete actual parent controller and config")
 need(launch["job"]["id"]==authority["job_id"]and launch["job"]["args"]==request["args"]and launch["job"]["executable"]==request["executable"]and launch["job"]["idempotency_key"]==request["idempotency_key"]and launch["job"]["launch_state"]=="launched","original1584f launched exact")
 need(terminal["job_id"]==authority["job_id"]and terminal["state"]=="succeeded"and terminal["exit_code"]==0 and terminal["output_complete"]and terminal["output_durable"]and terminal["terminal_publication_confirmed"]and not terminal["timed_out"]and not terminal["cancelled"],"actual parent SOURCE terminal")
 streams={"stdout":bytearray(),"stderr":bytearray()}
 for raw in authority["output_pages_raw"]:
  page=json.loads(raw);need(page["job_id"]==authority["job_id"],"same original parent output job")
  for name,data in streams.items():
   row=page[name];chunk=bytes.fromhex(row["bytes_hex"])
   need(row["offset"]==len(data)and row["next_offset"]==len(data)+len(chunk)and row["size"]==len(chunk)and chunk==row["text"].encode(),"whole contiguous original parent stream")
   data.extend(chunk)
 for name,data in streams.items():
  need(page[name]["eof"]and terminal["log_bytes"][name]["seen"]==terminal["log_bytes"][name]["stored"]==len(data)and not terminal["log_truncated"][name]and terminal["log_errors"][name]is None,"full original EOF and counters")
 need(len(streams["stdout"])==13553 and not streams["stderr"],"actual13553/0")
 report=json.loads(inputs[directory/"report.json"])
 need(json.loads(streams["stdout"])==report and report["source_sha256"]==CONFIG["parent"]["sha256"]and report["source_bytes"]==CONFIG["parent"]["bytes"]and report["functions"]==1524 and report["source_variants"]==97 and report["source_identity_refusals"]==194 and report["complete_typed_parser_diagnostic_roundtrips"]==71 and report["partition_units"]==29 and report["all_inputs_unchanged"],"entire actual parent report and original denominators")
 need(report["source_contract_sha256"]==CONFIG["parent_contract_sha256"]and sha(inputs[directory/"source-build-contract.json"])==report["source_build_contract_sha256"],"actual original source and build contract")
 need(inputs[directory/"source-contract.json"]==inputs[HERE/"history/parent1524/source-contract.json"],"actual contract equals complete copied parent")
 expected=json.loads(inputs[directory/"package-source-manifest.json"])
 need(len(expected)==96 and len({r["path"]for r in expected})==96,"actual96 parent entries")
 for row in expected:
  raw=inputs[HERE/"history/parent1524"/row["path"]]
  need(row["source_path"]==CONFIG["parent_namespace"]+"/"+row["path"]and len(raw)==row["bytes"]and sha(raw)==row["sha256"]and git(raw)==row["git_blob_sha1"]and row["mode"]==420,"all96 actual physical parent identities")
 for relative in ["source-build-contract.json","source-proof.json","retained-source-controls.json","package-source-manifest.json","partition/manifest.json","partition/partition.json","source-config.json","function-identities.json","input-inventory.json"]:
  raw=inputs[directory/relative];row=report["outputs"][relative]
  need(len(raw)==row["bytes"]and sha(raw)==row["sha256"],"complete physical parent output "+relative)
 for field in ["compiler_executed","native_executed","Torch_executed","reference_executed","HIA_interpreted","old_qualification_transferred","full_HIA_SSA_and_semantics_claimed"]:
  need(report[field]is False,"parent source-only boundary "+field)
 root_raw=inputs[directory/"root-closure.json"];root=json.loads(root_raw);root_pin=CONFIG["parent_root_closure"]
 need(len(root_raw)==root_pin["bytes"]and sha(root_raw)==root_pin["sha256"]and git(root_raw)==root_pin["git_blob_sha1"],"whole independent root parent closure")
 need(root["status"]=="PASS_COMPLETE_ORIGINAL_SOURCE_ONLY"and root["job_id"]==authority["job_id"]and root["source_sha256"]==CONFIG["parent"]["sha256"]and root["functions"]==1524,"same root-closed original parent")
 need(root["original_six_field_authority"]["sha256"]==sha(inputs[directory/"authority.json"])and root["root_final_proof"]["whole11_original_bodies"]and root["root_final_proof"]["all14_independent_original_infos"],"whole root authority and full small source evidence")
 need(root["boundaries"]["source_controls_1028526856_bytes_independent_whole_info_only"]and root["boundaries"]["source_controls_not_transferred_to_root"]and root["root_final_proof"]["large_controls_body_H_transferred"]is False,"preserve metadata-only parent large controls boundary")
 return dict(job_id=authority["job_id"],authority_sha256=sha(inputs[directory/"authority.json"]),report_sha256=sha(inputs[directory/"report.json"]),root_closure_sha256=sha(root_raw),functions=1524,source_variants=97,identity_refusals=194,typed_parser_roundtrips=71,partition_units=29,full_source_reconstructed_and_checked=True,parent_large_controls_body_retransferred=False,qualification_transferred=False)

def _collect(bind=None):
 captured={}
 def capture(path,pin=None):
  path=Path(path);raw=read(path,pin)
  if bind is not None:need(bind(path,pin)==raw,"complete caller binding")
  need(path not in captured or captured[path]==raw,"unchanged complete input");captured[path]=raw;return raw
 contract=json.loads(capture(HERE/"source-contract.json"))
 need(contract["schema"]=="heptatorch.rankn-adview1542.source-contract.v1"and contract["planned_namespace"]==CONFIG["planned_namespace"]and contract["planned_output"]==CONFIG["planned_output"],"isolated1542 source scope")
 need(contract["source_sha256"]==CONFIG["candidate"]["sha256"]and contract["source_bytes"]==CONFIG["candidate"]["bytes"]and contract["functions"]==1542 and contract["parent_functions"]==1524 and contract["unchanged_parent_functions"]==1514,"whole exact parent/candidate contract")
 need(contract["changed_parent_functions"]==CONFIG["changed"]and contract["added_functions"]==CONFIG["added"],"exact changed and added names")
 for flag in ("compiler_executed","native_executed","reference_executed","HIA_interpreted","native_qualification_transferred","full_upstream_contract_qualified"):need(contract[flag]is False,"no execution credit "+flag)
 need(set(contract["local_inputs"])==set(contract["local_modes"]),"complete source hash/mode denominator")
 for name,pin in contract["local_inputs"].items():
  rel=Path(name);need(not rel.is_absolute()and".."not in rel.parts and rel.as_posix()==name,"strict local source path")
  raw=capture(HERE/name,pin);need(stat.S_IMODE((HERE/name).lstat().st_mode)==contract["local_modes"][name],"exact source mode")
 need({p.relative_to(HERE).as_posix()for p in HERE.rglob("*")if p.is_file()}==set(contract["local_inputs"])|{"source-contract.json"},"entire independent source census")
 need(captured[Path(__file__)]==read(Path(__file__),contract["local_inputs"]["project.py"]),"whole project self")
 for name,row in CONFIG["frozen"].items():
  raw=captured[HERE/"frozen1542"/name];need(len(raw)==row["bytes"]and sha(raw)==row["sha256"]and git(raw)==row["git_blob_sha1"],"whole46 frozen development member")
 parent=captured[HERE/"origin/parent1524.hepta"]
 directory=HERE/"history/parent1524";raw=captured[directory/"project.py"]
 need(sha(raw)==CONFIG["parent_project_sha256"]and sha(captured[directory/"source-contract.json"])==CONFIG["parent_contract_sha256"],"unchanged complete parent project and contract")
 previous=module(raw,directory/"project.py","adview1542_original_successful1524_project")
 prior_inputs=previous.verify_inputs(capture)
 for path,data in prior_inputs.items():need(capture(path,sha(data))==data,"complete inherited input")
 parent_proof=previous.verify_source(parent,capture)
 need(parent_proof["source_sha256"]==CONFIG["parent"]["sha256"]and parent_proof["functions"]==1524 and parent_proof["complete_parent_inverse"]and parent_proof["complete_leaf1505_inverse"]and parent_proof["complete_where1512_inverse"],"all original parent branch/ancestor gates")
 need(previous.recover_parent(parent,capture)==captured[directory/"origin/common0433.hepta"],"complete original0433 inverse")
 actual=verify_parent_actual(captured)
 for path in list(captured):need(read(path,sha(captured[path]))==captured[path],"all current whole inputs unchanged")
 return captured,parent_proof,actual
def verify_inputs(bind=None):return _collect(bind)[0]
def _construct(inputs):
 parent=inputs[HERE/"origin/parent1524.hepta"]
 atoms={n:inputs[HERE/"frozen1542"/n]for n in CONFIG["frozen"]if n.startswith("source-draft-v2/")and n.endswith(".hepta")}
 derivation=json.loads(inputs[HERE/"frozen1542/source-draft-v2/whole-derivation.json"])
 return compose_static(parent,atoms,derivation)
def recover_captured(candidate,inputs):
 constructed,_=_construct(inputs)
 need(type(candidate)is bytes and candidate==constructed,"entire supplied1542 source before inverse")
 tail=b"".join(inputs[HERE/"frozen1542/source-draft-v2"/(n+".hepta")]for n in CONFIG["added"])
 need(candidate.endswith(tail),"entire eighteen-function tail");raw=candidate[:-len(tail)]
 for n in reversed(CONFIG["changed"]):
  before=inputs[HERE/"frozen1542/source-draft-v2"/(n+".before.hepta")];after=inputs[HERE/"frozen1542/source-draft-v2"/(n+".after.hepta")]
  need(raw.count(after)==1,"unique inverse whole body");raw=raw.replace(after,before,1)
 need(raw==inputs[HERE/"origin/parent1524.hepta"],"entire1524 inverse");return raw
def recover_parent(candidate,bind=None):
 inputs,proof,actual=_collect(bind)
 return recover_captured(candidate,inputs)
def verify_captured(candidate,inputs):
 constructed,proof=_construct(inputs)
 need(type(candidate)is bytes and candidate==constructed,"complete supplied1542 exact source")
 return proof
def verify_source(candidate,bind=None):
 inputs,parent_proof,actual=_collect(bind);proof=verify_captured(candidate,inputs)
 proof["parent_proof"]=parent_proof;proof["parent_actual_SOURCE"]=actual
 proof["inputs"]={str(path):dict(bytes=len(raw),sha256=sha(raw))for path,raw in inputs.items()}
 return proof
def compose():
 inputs,parent_proof,actual=_collect();candidate,proof=_construct(inputs)
 proof["parent_proof"]=parent_proof;proof["parent_actual_SOURCE"]=actual
 proof["inputs"]={str(path):dict(bytes=len(raw),sha256=sha(raw))for path,raw in inputs.items()}
 return candidate,proof

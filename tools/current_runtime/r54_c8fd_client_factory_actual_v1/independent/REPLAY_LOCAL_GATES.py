"""Independent local replay of exact frozen CLIENT preparation gates; no H access."""
import ast,hashlib,json,pathlib
ROOT=pathlib.Path("/tmp/heptatorch_sgd_agent_client_factory_v1")
EXPECTED=json.loads("[{\"path\":\"VERIFY_PREPARATION.v2.py\",\"bytes\":8520,\"sha256\":\"8b547afbb4b26e22de2ad3d804e47c63cdf8149b3466c6c2a0787e4fe79f1b99\"},{\"path\":\"candidate_v2/INSTALL_CLIENT_FACTORY.py\",\"bytes\":17249,\"sha256\":\"5a3bc03a61e50643a3ba1aacfbc1182402df9ceb2034b5261d6b0940a75be9ef\"},{\"path\":\"candidate_v2/RUN_CLIENT_FACTORY.py\",\"bytes\":30353,\"sha256\":\"98cb057bc4850a9ac3ab042da28ae37fe607aae92134eff728b43d189a74837f\"},{\"path\":\"candidate_v2/BIND_READY_REQUESTS.py\",\"bytes\":8560,\"sha256\":\"c31546131865f7890cd0a6049519d241d105c035f78dc8eed1261c6d4d898f21\"},{\"path\":\"assembled/PREPARED_CONTROLS_BUNDLE.json\",\"bytes\":315862,\"sha256\":\"fefb2d7218cacb22459e5b715956f53c00e965bea90fe0ebb25cbf0ceefd1e0a\"},{\"path\":\"assembled/RUN_CLIENT_FACTORY_WHOLE_INVERSE.json\",\"bytes\":96608,\"sha256\":\"0453033cea798d40794563d40f0570ed9b4643f6fc2fdb89363e1929608c5329\"},{\"path\":\"baseline/RUN_GENUINE_COLLECTOR.py\",\"bytes\":18446,\"sha256\":\"d0157aaf4889e4c9904cc4e6d9f0f92724d54e66d9fc82e7875464c4f87437d6\"},{\"path\":\"baseline/ORIGINAL_INSTALL.py\",\"bytes\":4630,\"sha256\":\"8061f22f8104f56d8018fa37b4e606f7f1823f76885932f6835f0b58a934c9bd\"},{\"path\":\"baseline/CLIENT_BINDING_FACTORY.py\",\"bytes\":23142,\"sha256\":\"6ead2f15760651517840937ab5c16b272e2e6f643b0e293303ba094423f94eaa\"},{\"path\":\"baseline/FACTORY_REQUEST.unbound.json\",\"bytes\":3198,\"sha256\":\"64a4261eac515444e0a12e63ab08d300861cd2e4ba4b00b92c9201990d2e2cb7\"},{\"path\":\"baseline/CLIENT_BINDING_INTERFACE.json\",\"bytes\":8093,\"sha256\":\"c87463970d25e69f41b7f4d37dd81568a28b64c8888848cb5881342ceb68e893\"},{\"path\":\"baseline/CLIENT_BINDING_FACTORY.initial.py\",\"bytes\":22953,\"sha256\":\"bfb66b51267d9522a4247f3840aa3f34e27f36c1a924e6922c39fcdb5be689dc\"},{\"path\":\"baseline/PREPARE_ORIGINAL3043_C8FD.v1.py\",\"bytes\":30725,\"sha256\":\"30d6cdfd22469fe0f546c92c1e064b4e0029d017c93cc2c1c9748a66684bb885\"},{\"path\":\"baseline/EXACT_TARGET.json\",\"bytes\":4560,\"sha256\":\"44ccf7c74ebed8abc255e0379a3c1e86bb4aa9a05dc08affc2ab8844f5c11faa\"},{\"path\":\"v2/CLIENT_BINDING_FACTORY.py\",\"bytes\":23142,\"sha256\":\"f636ed5c95d4d20e6bfcc17d8919c395ede1e149ee87f7804d58e75201a3dea1\"},{\"path\":\"v2/FACTORY_REQUEST.unbound.json\",\"bytes\":3198,\"sha256\":\"af6b9d8887e06d349e7e757543082bc808444e02f4fde104f749d7bf14d07e40\"},{\"path\":\"v2/CLIENT_BINDING_INTERFACE.json\",\"bytes\":8093,\"sha256\":\"02d7e4f5ed2cb4b5f2d8960c5c62e98efa88ccefca3a73fd0753e6921a5bf97b\"},{\"path\":\"v2/FACTORY_ORIGINAL32_V2_WHOLE_INVERSE.json\",\"bytes\":52374,\"sha256\":\"b06aa633f7e4549a123eb55f6e912e131493bd6403b16f401883371005718d76\"},{\"path\":\"v2/REQUEST_ORIGINAL32_V2_WHOLE_INVERSE.json\",\"bytes\":10319,\"sha256\":\"e4749df4eea8256f9405fe3e7e5b065681af9d02078f581bb036e1495f5c1bc0\"},{\"path\":\"v2/INTERFACE_ORIGINAL32_V2_WHOLE_INVERSE.json\",\"bytes\":22815,\"sha256\":\"b00bc7069d86fe08dee3002417b8891920af599836822c13af57b52996a65fae\"},{\"path\":\"v2/FACTORY_CUMULATIVE_EIGHT_WHOLE_INVERSE.json\",\"bytes\":54699,\"sha256\":\"c1066f1c539d5b1e30390810d8d85c58c08db3cc5fd6f34f605e2f538fda1482\"}]")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
for row in EXPECTED:
 raw=(ROOT/row["path"]).read_bytes()
 assert pin(raw)=={k:row[k]for k in("bytes","sha256")},row["path"]
raw=(ROOT/"VERIFY_PREPARATION.v2.py").read_bytes()
marker=b"raw=enc(report);out=ROOT"
assert raw.count(marker)==1
prefix=raw[:raw.index(marker)]
namespace={"__name__":"_independent_client_install_review","__file__":"EXACT_VERIFICATION_PREFIX.py"}
exec(compile(prefix,"EXACT_VERIFICATION_PREFIX.py","exec"),namespace)
report=namespace["report"]
assert len(report["unbound_gates"])==4
assert len(report["whole_inverses"])==7
bundle=json.loads((ROOT/"assembled/PREPARED_CONTROLS_BUNDLE.json").read_bytes())
python=[]
for member in bundle["files"]:
 b=member["whole_utf8"].encode()
 assert pin(b)=={k:member[k]for k in("bytes","sha256")}
 if member["path"].endswith(".py"):
  ast.parse(b);compile(b,member["path"],"exec")
  python.append(dict(path=member["path"],**pin(b)))
assert len(python)==7
for row in EXPECTED:
 assert pin((ROOT/row["path"]).read_bytes())=={k:row[k]for k in("bytes","sha256")}
out=dict(schema="r54.c8fd.client-installer-independent-local-gates.v1",
 status="PASS_EXACT_FROZEN_PREFIX_AND_FOUR_UNBOUND_GATES_ONLY",
 verification_original=pin(raw),verification_prefix=pin(prefix),
 omitted_tail="Only the original report write/print tail was excluded; every original verification instruction before it was executed.",
 expected_local_inputs=EXPECTED,all_inputs_reread=True,all_seven_python_AST_and_compile=python,
 exact_original_verification_result=report,H_files_read=False,H_processes_started=False,
 delivered_sources_edited=False,installation_executed=False,factory_complete_data_executed=False,
 main_modified=False)
output=pathlib.Path("/workspace/scratch/d5c0a953b5f8/client-installer-review/LOCAL_GATES_RESULT.json")
data=(json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
with output.open("xb")as f:f.write(data)
print(json.dumps(dict(status=out["status"],report=pin(data),gates=len(report["unbound_gates"]),runtime_inverses=len(report["whole_inverses"]),python=len(python))))

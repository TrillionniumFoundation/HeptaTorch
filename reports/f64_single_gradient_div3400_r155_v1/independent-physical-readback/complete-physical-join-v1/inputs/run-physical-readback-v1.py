from pathlib import Path
import hashlib,json,runpy,sys

root=Path("/dev/shm/heptatorch-owner-native80-readback-r155-v1")
source_inputs=json.loads("{\"basis/join_reports.py\":{\"bytes\":10728,\"sha256\":\"bccdb1b0f8768cbf6b41761b2b8e2d8d6190df248616a1ecd45a641114554626\"},\"basis/physical_owner.py\":{\"bytes\":13632,\"sha256\":\"bd2565f72570979f02882d957a48854555e5eb4cf2c19b1686ade1c5613fa43b\"},\"basis/verify_physical.py\":{\"bytes\":31218,\"sha256\":\"78840746641117338c852e7fd2f7f789cd3dcbd1d31b2a959342d9207bf489b1\"},\"basis/restore_reports.py\":{\"bytes\":5302,\"sha256\":\"95daa9be3052b8b19f2c92d97c87d00aa6951b9a02c0f3d3b37f539c25bd44c1\"},\"basis/control_frames.py\":{\"bytes\":8039,\"sha256\":\"c5fffbf7f64a048dcb890ff21ed81ddcfcbaca95369bb0bc704388ae9109287e\"},\"basis/whole-reader-inverses.json\":{\"bytes\":71809,\"sha256\":\"b02a42da6c007dbca9aa7ffe55803bd30d5d9e88fb932714e82bd68112f2fdcd\"},\"basis/transport-whole-inverse.json\":{\"bytes\":9275,\"sha256\":\"345ea80c266def66c53b4aad7f3e0b09364358bb9096f0191127b4aee899eab6\"},\"basis/admit_reader.py\":{\"bytes\":4216,\"sha256\":\"8374b1bf7efe08a8db4e3013452b47c26f58b64514c859a59152d683deaf47d5\"},\"reader/join_reports.py\":{\"bytes\":13369,\"sha256\":\"59f6053f4ddfba9820cb1c14a609db268d7ebe06a9c1382295ab2a58dc7c4f19\"},\"reader/physical_owner.py\":{\"bytes\":18436,\"sha256\":\"f3948c616d43f5d8f3782c23f968a7f8bbc91254b30f903f38208b031e332950\"},\"reader/verify_physical.py\":{\"bytes\":31907,\"sha256\":\"481f18b9107a4b5dcacb6a4fb420d140fbbc59a1bc6b8343bfdbdf8445126a57\"},\"reader/restore_reports.py\":{\"bytes\":5640,\"sha256\":\"3345c7cfad3bdb7167bbd1e0ac0b26241a640a2cd123a404065c5e9de425bd4f\"},\"reader/control_frames.py\":{\"bytes\":8039,\"sha256\":\"c5fffbf7f64a048dcb890ff21ed81ddcfcbaca95369bb0bc704388ae9109287e\"},\"reader/exact_json.py\":{\"bytes\":6723,\"sha256\":\"42a0d16a11cc353ddd74af66f2ae301557bb70c97ae56e4e841fb910459ac7d9\"},\"reader/whole-reader-inverses.json\":{\"bytes\":81792,\"sha256\":\"917a0dcebe09c7253c6aa909e7b98b3a2c7ab1cabac74f9d1b19e6eb527bc47d\"},\"reader/transport-whole-inverse.json\":{\"bytes\":10801,\"sha256\":\"100e39877d6e9ee4189136319428ed116f70ace98d87789a8c68da5e8dabfd32\"},\"reader/admit_reader.py\":{\"bytes\":5605,\"sha256\":\"71d25251c9fe9cf24aa5d25982d6698cbae9f6317fd2519ba7f750bab0eb16df\"},\"reader/source-admission.json\":{\"bytes\":9545,\"sha256\":\"18f401a8402a81c824e171f018e7653545b79607ead9628a63acaad5d65d170a\"}}")
config_path=root/'physical-config-v1.json'
config_pin=json.loads("{\"bytes\":4263,\"sha256\":\"61364483b5afc7bbbe769ae9a86040f0e5f7c9ff2ed3c71f1991b9780536b2a2\"}")
def pin(raw):
 return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def check_sources():
 for name,want in source_inputs.items():
  assert pin((root/name).read_bytes())==want,name
 assert pin(config_path.read_bytes())==config_pin,'entire frozen execution config'
check_sources()
attempts=[]
def audit(event,args):
 if event.startswith(('socket.','subprocess.')) or event in ('os.system','os.fork','os.forkpty','os.posix_spawn','os.posix_spawnp','os.exec','pty.spawn') or (event=='import' and str(args[0]).split('.')[0]=='torch'):
  attempts.append(event)
  raise RuntimeError('pure physical join forbids original execution, Torch, network and child processes')
sys.addaudithook(audit)
sys.path.insert(0,str(root/'reader'))
sys.argv=[str(root/'reader/verify_physical.py'),'--config',str(config_path),'--config-sha256',config_pin['sha256']]
runpy.run_path(sys.argv[0],run_name='__main__')
check_sources()
assert not attempts
output=root/'physical-v1'
report_raw=(output/'report.json').read_bytes()
record=dict(schema='heptatorch.singlediv80.physical-bootstrap-integrity.r155.v1',
 status='PASS_COMPLETE_SOURCE_AND_DATA_READER_RETURNED',
 source_inputs=source_inputs,execution_config=config_pin,
 complete_physical_report=pin(report_raw),
 all_source_and_config_inputs_reread_unchanged=True,
 network_child_and_Torch_attempts=attempts,
 original_native_Torch_replay_or_observer_executed=False,
 python_executable=sys.executable,python_version=sys.version)
raw=(json.dumps(record,indent=2,sort_keys=True)+'\n').encode()
target=output/'bootstrap-integrity.json'
assert not target.exists()
target.write_bytes(raw)
assert target.read_bytes()==raw
print(json.dumps({'bootstrap_status':record['status'],'complete_physical_report':record['complete_physical_report']},sort_keys=True))

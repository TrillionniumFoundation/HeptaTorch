from pathlib import Path
import hashlib,json,runpy,sys
root=Path("/dev/shm/heptatorch-owner-native80-readback-r155-v1")
code=json.loads("{\"join_reports.py\":{\"bytes\":13369,\"sha256\":\"59f6053f4ddfba9820cb1c14a609db268d7ebe06a9c1382295ab2a58dc7c4f19\"},\"restore_reports.py\":{\"bytes\":5640,\"sha256\":\"3345c7cfad3bdb7167bbd1e0ac0b26241a640a2cd123a404065c5e9de425bd4f\"},\"exact_json.py\":{\"bytes\":6723,\"sha256\":\"42a0d16a11cc353ddd74af66f2ae301557bb70c97ae56e4e841fb910459ac7d9\"},\"source-admission.json\":{\"bytes\":9545,\"sha256\":\"18f401a8402a81c824e171f018e7653545b79607ead9628a63acaad5d65d170a\"}}")
for name,want in code.items():
 raw=(root/'reader'/name).read_bytes()
 assert {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}==want,name
attempts=[]
def audit(event,args):
 if event.startswith(('socket.','subprocess.')) or event in ('os.system','os.fork','os.forkpty','os.posix_spawn','os.posix_spawnp','os.exec','pty.spawn') or (event=='import' and str(args[0]).split('.')[0]=='torch'):
  attempts.append(event);raise RuntimeError('pure JSON join forbids runtime, Torch, process, and network execution')
sys.addaudithook(audit)
sys.path.insert(0,str(root/'reader'))
sys.argv=json.loads("[\"/dev/shm/heptatorch-owner-native80-readback-r155-v1/reader/join_reports.py\",\"--directory\",\"/dev/shm/heptatorch-owner-native80-readback-r155-v1\",\"--reference\",\"/dev/shm/heptatorch-owner-reference80-lossless-r155-v1/actual-v3/artifacts/actual/actual-provenance/native-reference.json\",\"--cases\",\"/dev/shm/heptatorch-owner-reference80-lossless-r155-v1/actual-v3/artifacts/source/cases.json\",\"--outer\",\"/dev/shm/heptatorch-owner-native80-readback-r155-v1/outer.json\"]")
runpy.run_path(sys.argv[0],run_name='__main__')
assert not attempts
for name,want in code.items():
 raw=(root/'reader'/name).read_bytes();assert {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}==want,name

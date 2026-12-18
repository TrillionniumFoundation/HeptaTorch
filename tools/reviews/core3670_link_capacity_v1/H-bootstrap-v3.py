import hashlib,json,os,pathlib,runpy,sys
script=pathlib.Path("/tmp/HeptaTorch-combined-core3670-readonly-object-census-v1.py")
assert hashlib.sha256(script.read_bytes()).hexdigest()=="8430d8ca300873a09b9bb5f6e652b42cc638a1fdb62077b34eb9d0521e0cd956"
old=[pathlib.Path("/tmp/HeptaTorch-combined-core3670-readonly-object-census-v1"),pathlib.Path("/tmp/HeptaTorch-combined-core3670-readonly-object-census-v2")]
assert all(not p.exists() and not p.is_symlink() for p in old),"old outputs must remain absent"
matched=[]
for proc in pathlib.Path("/proc").iterdir():
 if not proc.name.isdigit() or int(proc.name)==os.getpid(): continue
 try: cmd=(proc/"cmdline").read_bytes().split(b"\0")
 except (FileNotFoundError,PermissionError,ProcessLookupError): continue
 if any(bytes(p) in cmd for p in old): matched.append(proc.name)
assert not matched,"old reader process still active"
print(json.dumps({"previous_identities":["1a28ae432c4-774e-6520","1a28ae61cd7-774e-6529"],"historical_outcomes":["UNKNOWN","UNKNOWN"],"both_future_fences_confirmed":True,"old_outputs_absent":True,"matching_old_reader_processes":matched}),flush=True)
sys.argv=[str(script),"--native","/tmp/HeptaTorch-combined-core3670-native-H-v1/native-sampled-v1/build/native-first","--output","/tmp/HeptaTorch-combined-core3670-readonly-object-census-v3"]
runpy.run_path(str(script),run_name="__main__")

from pathlib import Path
import hashlib,importlib.util,json,os,sys,traceback
R=Path("/tmp/HeptaTorch-float-cumprod90-native3844-H-v1")
B=Path("/tmp/HeptaTorch-float-cumprod3844-paired-native-H-v1/report.json")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,x):
 b=x if isinstance(x,bytes)else(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 p.chmod(0o644);need(p.read_bytes()==b,"whole readback")
raw=sys.stdin.buffer.read(1048577);need(pin(raw)==dict(bytes=119542,sha256="bfd5d50abf519f5902f20115aa93fb5487b00178a44eca419e04e0bd582d416d"),"whole frozen source payload")
config=json.loads(raw);need(len(config["files"])==6,"six whole immutable sources")
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original isolated checked controller")
os.umask(0o022);R.mkdir(exist_ok=False);save(R/"source-payload.json",raw);repo=R/"repository";repo.mkdir()
for row in config["files"]:
 p=Path(row["path"]);need(not p.is_absolute()and".."not in p.parts,"ordinary source")
 b=row["content"].encode();need(pin(b)=={k:row[k]for k in("bytes","sha256")}and hashlib.sha1(b"blob "+str(len(b)).encode()+bytes([0])+b).hexdigest()==row["git_blob"],"full Git source identity");save(repo/p,b)
sup=repo/"tools/current_runtime/combined_scalar67_ad3836_v1/source-package/basis-process.py";need(pin(sup.read_bytes())==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"entire original supervisor")
spec=importlib.util.spec_from_file_location("cumprod_original_supervisor",sup);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
original=B.read_bytes();need(pin(original)==dict(bytes=19573,sha256="97d449aa13451573aa93ce1c73057b08ff8e805aacfda30cde9df9c5b22c01af"),"complete actual3844 build")
build=json.loads(original);native=build["native"];need(build["status"]=="PASS_COMPLETE_3844_REPAIRED_SOURCE_AND_PAIRED_NATIVE_BUILD_ONLY"and build["all_parent_inputs_unchanged"]and native==dict(bytes=13398016,sha256="918b1bdf51d933aac6b056b02892d7a57eaccfccdce7841f012ef6cf6e9cdf8f"),"complete source and paired native admission")
binary=Path(build["binary"]);base=B.parent
paired=base/"actual/native/paired.json";paired_raw=paired.read_bytes()
gate=base/"actual/native/complete-source.json";gate_raw=gate.read_bytes()
need(pin(paired_raw)==build["paired"]and pin(gate_raw)==build["complete_source_gate"]and pin(binary.read_bytes())==native,"all whole new build identities")
pair=json.loads(paired_raw);need(pair["products_count"]==66 and pair["all_products_whole_bytes_and_modes_identical"]and pair["all_inputs_unchanged"],"entire original paired gate")
refroot=Path("/tmp/HeptaTorch-float-cumprod90-fixed-reference-H-v2/actual")
refouter=refroot/"report.json";refouter_raw=refouter.read_bytes();need(pin(refouter_raw)==dict(bytes=17878,sha256="3c16b7dc4ecb3c05c055cba111fd7fe249b5dfdac13517b795640466c26b8b6c"),"complete fixed reference custody admission")
refcheck=json.loads(refouter_raw);need(refcheck["status"]=="PASS_FIXED_TORCH_FLOAT_CUMPROD_PUBLIC90_AND_FULL_CUSTODY"and refcheck["entire_before_after_custody_equal"]and refcheck["all_inputs_unchanged"],"all original fixed reference predicates")
reference=refroot/"actual-provenance/cumprod-report.json";reference_raw=reference.read_bytes();need(pin(reference_raw)==dict(bytes=484894,sha256="ba0ce70ba4875d7fee72f73331d76a0d7521d828733c886507e443762d138a6b"),"all450 frozen reference snapshots")
control=R/"native-control";control.mkdir();command=[sys.executable,"-I","-S","-B",str(repo/"tests/float_cumprod_public90_v1/run_native.py"),"--bindings",str(repo/"bindings/python"),"--binary",str(binary),"--binary-sha256",native["sha256"],"--output",str(R/"actual"),"--reference",str(reference)]
save(control/"request-intent.json",dict(argv=command,cwd=str(R),timeout_seconds=1200))
terminal=P.execute(command,control,1200,cwd=R,mirror_stderr=False);save(control/"terminal.json",terminal)
need(terminal["stdout_EOF"]and terminal["stderr_EOF"]and not terminal["forced_cleanup"]and not terminal["cleanup_errors"]and not terminal["running_descendants_after_cleanup"],"complete direct process terminal")
actual_raw=(R/"actual/report.json").read_bytes();actual=json.loads(actual_raw)
need(B.read_bytes()==original and paired.read_bytes()==paired_raw and gate.read_bytes()==gate_raw and pin(binary.read_bytes())==native and refouter.read_bytes()==refouter_raw and reference.read_bytes()==reference_raw,"all complete native and reference inputs unchanged")
passed=terminal["exit_code"]==0 and actual["status"]=="PASS"and actual["total"]==90 and actual["snapshots"]==450 and not actual["differences"]and not actual["failed_cases"]
save(R/"report.json",dict(status="PASS"if passed else"FAIL",process=terminal,actual=pin(actual_raw),native=native,native_build=pin(original),paired=pin(paired_raw),source_gate=pin(gate_raw),fixed_reference=pin(reference_raw),fixed_reference_admission=pin(refouter_raw),cases=90,snapshots=actual["snapshots"],fields_per_snapshot=14,all_inputs_unchanged=True,new_Torch_executed=False,floating_cumprod90_qualified=passed,full_autograd_qualified=False,whole_PyTorch_rewrite_complete=False))
need(passed,"all frozen90 native results and all6300 fields")
print(json.dumps(dict(status="PASS",cases=90,snapshots=450,compared_fields=6300,frames=actual["frames"],native=native),sort_keys=True),flush=True)

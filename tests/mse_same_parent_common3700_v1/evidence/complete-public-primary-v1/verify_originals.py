from pathlib import Path
import argparse,hashlib,json,stat,zipfile
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
ap=argparse.ArgumentParser();ap.add_argument("--archive",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);args=ap.parse_args()
zp={"bytes":572983,"sha256":"0ea87a3452822f6acafd6ea88082da909a89bc7d54df3e8ee1eafbe3c05a0885"}
mp={"bytes":172677,"sha256":"22d557092ed5d7903c798659a5baee0c0a094441d900f3d5e70aef3ecd787982"}
expected={
 "native/sampled/native/report.json":{"bytes":730620,"sha256":"7693fbd2a7d35d5f74c26427b9cfe3cf906ae1c93fd812ba7ed69fe3c0afec0f"},
 "pure/observed/report.json":{"bytes":142535,"sha256":"b8efb417194bd11048390319523532d33755b1b1c382825d0d09039230ca9b2b"},
 "reference/original-mse-loss-report.json":{"bytes":538325,"sha256":"f849bda5f0cfbdf575239dbaf52095b4dfaf03febf006a1c0a8570864b1f1be9"}}
need(pin(args.archive.read_bytes())==zp,"whole ZIP pin");args.output.mkdir(parents=True,exist_ok=False)
reports={};total=0
with zipfile.ZipFile(args.archive) as z:
 infos=z.infolist();names=[i.filename for i in infos]
 need(len(names)==len(set(names))==561,"all561 unique members")
 raw=z.read("archive-manifest.json");need(pin(raw)==mp,"whole exact manifest");manifest=json.loads(raw)
 rows={r["path"]:r for r in manifest["files"]};need(len(rows)==560 and set(names)==set(rows)|{"archive-manifest.json"},"entire member population")
 for info in infos:
  name=info.filename;rel=Path(name)
  need(not rel.is_absolute() and name==rel.as_posix() and all(v not in ("","..",".") for v in rel.parts) and not info.is_dir() and stat.S_ISREG(info.external_attr>>16),"safe regular member")
  b=z.read(info);total+=len(b)
  if name=="archive-manifest.json":need(b==raw,"whole manifest");mode=0o644
  else:
   r=rows[name];mode=r["mode"];need(pin(b)=={"bytes":r["bytes"],"sha256":r["sha256"]} and stat.S_IMODE(info.external_attr>>16)==mode,"whole member CRC/SHA/mode")
  p=args.output/"recovered"/rel;p.parent.mkdir(parents=True,exist_ok=True)
  with p.open("xb") as f:f.write(b)
  p.chmod(mode);need(p.read_bytes()==b and stat.S_IMODE(p.stat().st_mode)==mode,"whole local materialization")
  if name in expected:need(pin(b)==expected[name],"whole actual report");reports[name]=json.loads(b)
native=reports["native/sampled/native/report.json"];reference=reports["reference/original-mse-loss-report.json"];pure=reports["pure/observed/report.json"]
need(pure["status"]=="PASS_MSE_SAME_PARENT63_COMPLETE_REPLAY_AND_NUMERICS" and pure["difference_count"]==0 and pure["differences"]==[],"original strict PASS")
need(pure["complete_original_traffic_and_native_rows_replayed"] and pure["all_inputs_unchanged"],"whole original traffic replay")
need(native["cases"]==reference["cases"]==pure["cases"]==63 and len(native["rows"])==len(reference["rows"])==63,"all63 actual rows")
need(native["source"]==pure["source"]==manifest["source"] and native["native"]==pure["native"]==manifest["native"],"one actual source/image")
need(native["only_public_protocol_used"] and not native["process_memory_accessed"] and not native["original_fourteen_field_Owner_qualification_granted"],"scope remains public only")
fields={"dtype","element_size","is_leaf","logical_hex","numel","requires_grad","retains_grad","shape","storage_bytes","storage_offset","strides","version"}
def snapshots(row):
 for key in ("inputs","inputs_after","held_gradients"):
  for role in ("input","target"):yield key+"."+role,row[key][role]
 for key in ("loss","seed"):yield key,row[key]
 for i,c in enumerate(row["cycles"]):
  for role in ("input","target"):yield "cycle"+str(i)+"."+role,c["gradients"][role]["snapshot"]
nf=nw=ns=frames=0;cases=[]
for n,r in zip(native["rows"],reference["rows"]):
 need(n["name"]==r["name"] and n["spec"]==r["spec"] and n["same_parent"] and r["same_parent"],"same complete case")
 need(n["input_handles"]["input"]==n["input_handles"]["target"] and n["held_same_gradient"] and r["held_same_gradient"],"actual shared handle")
 need(n["error"] is None and r["error"] is None and n["normal_public_releases_complete"],"original success/releases")
 need(len(n["cycles"])==len(r["cycles"])==2 and n["gradients_before"]==r["gradients_before"],"all original cycles")
 for i,(nc,rc) in enumerate(zip(n["cycles"],r["cycles"])):
  need(nc["index"]==rc["index"]==i and nc["same_gradient"] and rc["same_gradient"],"same gradient")
  for role in ("input","target"):
   need(nc["gradients"][role]["snapshot"]["version"]==rc["gradients"][role]["snapshot"]["version"]==i+1,"original gradient versions1/2")
   need(nc["gradients"][role]["same_as_previous"]==rc["gradients"][role]["same_as_previous"],"same live gradient")
 a=list(snapshots(n));b=list(snapshots(r));need(len(a)==len(b)==12,"all12 snapshots");words=0
 for (nk,nv),(rk,rv) in zip(a,b):
  need(nk==rk and set(nv)==set(rv)==fields,"all12 fields")
  need(nv==rv,"exact whole snapshot "+n["name"]+" "+nk)
  need(nv["dtype"]==0 and nv["element_size"]==4 and len(nv["logical_hex"])==nv["numel"]*8,"complete F32 words")
  nf+=12;ns+=1;words+=nv["numel"]
 t=n["transport"]
 need(t["exit_code"]==0 and t["stdout_EOF"] and t["stderr_EOF"] and t["stderr"]["bytes"]==0 and t["stdout_after_final_response"]["bytes"]==0 and t["stdin_closed_normally"] and t["only_public_protocol_used"] and not t["process_memory_accessed"],"whole public transport")
 need(n["frames"]==t["frames"]==n["spec"]["expected_native_frames"],"all actual frames")
 for key in ("requests","responses"):
  v=t[key];need(any(x["bytes"]==v["bytes"] and x["sha256"]==v["sha256"] for x in rows.values()),"whole traffic archived")
 nw+=words;frames+=n["frames"];cases.append({"name":n["name"],"snapshots":12,"fields":144,"exact_f32_words":words,"frames":n["frames"],"gradient_versions":[1,2],"actual_same_handle":True})
need((nf,nw,ns,frames)==(9072,3668,756,2646),"complete independent count")
need(pure["counts"]=={"snapshots":756,"fields":9072,"f32_words":3668,"exact_f32_words":3668,"tolerated_f32_words":0},"whole original strict count")
result={
 "schema":"heptatorch.same-parent63-common3700.complete-public-primary-readback.v1",
 "status":"PASS_ALL561_MEMBERS_AND_EXACT_ALL63_PUBLIC_SNAPSHOTS",
 "archive":zp,"manifest":mp,"original_reports":expected,"members":561,"original_files":560,
 "uncompressed_member_bytes":total,"cases":63,"cycles":126,"snapshots":756,"fields":9072,
 "frames":2646,"f32_words":3668,"exact_f32_words":3668,"tolerated_f32_words":0,"differences":0,
 "case_rows":cases,"source":manifest["source"],"native":manifest["native"],
 "all_member_CRC_length_SHA_mode_checked":True,"all_members_materialized":True,
 "original_reference_unchanged":True,"original_numeric_policy_unchanged":True,
 "old_four_failures_preserved":True,"new_native_executed":False,"Torch_executed":False,
 "original35_and_fourteen_field_Owner_status":"OPEN_NOT_RUN"
}
out=(json.dumps(result,sort_keys=True,indent=2)+"\n").encode()
with (args.output/"report.json").open("xb") as f:f.write(out)
print(json.dumps({**{k:v for k,v in result.items() if k!="case_rows"},"independent_report":pin(out)},sort_keys=True))

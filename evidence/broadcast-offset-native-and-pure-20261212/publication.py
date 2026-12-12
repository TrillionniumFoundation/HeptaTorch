#!/usr/bin/env python3
from pathlib import Path
import base64,hashlib,io,json,tarfile,sys,zlib
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
MODEL=B/"broadcast-offset-native-v1"
O=B/"publication-broadcast-offset-native-and-pure-v1"
E="evidence/broadcast-offset-native-and-pure-20261212"
P="tools/current_runtime/tensor_rankn_broadcast_offset_native_v2"
R=B/"continuation-inputs/package-memory-formats1313-source-cold-portable-v1.py"
raw=R.read_bytes();assert hashlib.sha256(raw).hexdigest()=="bd11906fdab05cb2ca596b9540db83d5fd60c300f9d086dd2736af48601fc2ea"
ns={"__name__":"rankn_strict_reader","__file__":str(R)};exec(compile(raw,str(R),"exec"),ns)
read,need,sha,git,js=(ns[k]for k in("read","need","sha","git","js"))
RESTORE="#!/usr/bin/env python3\n\"\"\"Restore complete selected source, build, native and pure records with their original relative paths and modes.\"\"\"\nfrom pathlib import Path\nimport hashlib,io,json,os,tarfile\ndef restore(directory,destination):\n directory=Path(directory);destination=Path(destination)\n index=json.loads((directory/\"archive-index.json\").read_bytes())\n parts=[]\n for row in index[\"parts\"]:\n  rel=Path(row[\"file\"]);assert not rel.is_absolute()and \"..\"not in rel.parts\n  part=(directory/rel).read_bytes()\n  assert len(part)==row[\"bytes\"]and hashlib.sha256(part).hexdigest()==row[\"sha256\"]\n  parts.append(part)\n raw=b\"\".join(parts)\n assert len(raw)==index[\"bytes\"]and hashlib.sha256(raw).hexdigest()==index[\"sha256\"]\n assert not destination.exists();destination.mkdir()\n with tarfile.open(fileobj=io.BytesIO(raw),mode=\"r:xz\")as tf:\n  members=tf.getmembers();names=[m.name for m in members]\n  assert len(names)==len(set(names))and all(m.isfile()for m in members)\n  catalog_raw=tf.extractfile(\"catalog.json\").read()\n  assert hashlib.sha256(catalog_raw).hexdigest()==index[\"catalog_sha256\"]\n  catalog=json.loads(catalog_raw);wanted={\"files/\"+r[\"sha256\"]for r in catalog}\n  assert set(names)==wanted|{\"catalog.json\"}\n  total=0;seen=set()\n  for row in catalog:\n   rel=Path(row[\"relative_path\"]);assert not rel.is_absolute()and \"..\"not in rel.parts and str(rel)not in seen\n   seen.add(str(rel));body=tf.extractfile(\"files/\"+row[\"sha256\"]).read()\n   assert len(body)==row[\"bytes\"]and hashlib.sha256(body).hexdigest()==row[\"sha256\"]\n   p=destination/rel;p.parent.mkdir(parents=True,exist_ok=True)\n   with p.open(\"xb\")as f:f.write(body)\n   os.chmod(p,row[\"mode\"])\n   assert p.read_bytes()==body and(p.stat().st_mode&0o777)==row[\"mode\"]\n   total+=len(body)\n return dict(status=\"PASS_ALL_SELECTED_ORIGINAL_BYTES_AND_MODES_RESTORED\",files=len(catalog),bytes=total,cas_members=len(wanted),archive_sha256=index[\"sha256\"])\nif __name__==\"__main__\":\n import sys\n print(json.dumps(restore(Path(__file__).resolve().parent,Path(sys.argv[1])),sort_keys=True))\n"
README="# Exact HIA broadcast-offset native qualification\n\nThe complete `rankn_checked_broadcast_offset` helper is unchanged from SHA256 `04047061b832daac0ba0f048d0204bc2e14b5da23ed850de8acef011926b2aaa`. The standalone harness compiles that helper and six exact memory primitives from the frozen 1,317-function parent. The actual 24,576-byte native executable has SHA256 `5c8fe69023fb745e6ee63701a4058d654257253146dad6293770e2f8e78e4d19`.\n\nActual native job `1a2687159c8-10ced-c102` passed all 109,076 original ordered arithmetic cases and 49 protocol controls in 214 batches. The original cases produced 16,839 successful offsets and 92,237 mathematical refusals. Every successful protocol response echoes the complete original request bytes. The controls include short and malformed headers, invalid array ranges, read-only array aliases, and safe early mathematical refusals.\n\nIndependent pure replay `1a268863a81-10ced-c2ae` checked all 109,125 retained request/response/result triples, exactly bound each request to its original case position, and reconstructed every complete canonical result line. It read 57,739,448 raw request/response bytes; all 12 retained-record integrity mutations were rejected. The independent arbitrary-precision arithmetic body was unchanged. No native process or Torch ran during pure replay.\n\nThe first harness failed actual compilation because two SSA names were declared twice within the same function. That failure, its exact compiler input and output, and three function-isolation compilations are retained. Version 2 only renames the duplicated invocation variables and adds function-wide duplicate-name admission. The 109,076 original cases, helper body, compiler/linker child limits, object/image limits and stack limits remain unchanged.\n\nThe old replay.py is preserved as an original controller. Its pass is not claimed. replay_fixed_v3.py binds the original case order and every individual result row; complete derivations reverse to the full original controller bytes.\n\nThis packet qualifies the standalone offset primitive and bounded protocol. It does not qualify Tensor handle ownership, aliasing, allocation, Version, autograd, dtype promotion, a broadcast Tensor operator, or a complete PyTorch rewrite. Canonical 800 remains unchanged. The upstream target remains PyTorch 2.15.0 @31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457, with 2,590 schemas, 688 derivatives and 17 system contracts; closure counters remain 0/0/0.\n\nThe content-addressed archive contains complete selected original files, all raw native batches and result lines, both source versions, all derivations, all actual authoritative process receipts, failed diagnostics, compiler/linker inputs and tools, and strict pure output records. restore.py checks every byte and original mode. Paths below the session root are retained relative to it; external compiler/linker files use an explicit _external/ relative prefix while preserving original absolute paths in the catalog.\n"
STAGES=[{"stage":"source-v1","dir":"source-preparation-v1","report":"report.json","sha256":"188fe6d5d46040c2382d9c3eec6ec5ea911fe57302ec1344dfab058a8c8217d3","authority_sha256":"09b1136c4880a645cdb16d40123fd87dd6ae4ad40abfe49327988fdf9a544621","job":"1a268676ea2-10ced-bfc4","code":0},{"stage":"failed-build-v1","dir":"native-build-v1","report":"build.json","sha256":"f7c98a8e5a53e750101ba60da2dadbdc5783dfd54ef9ed95cea7c98c17bd1770","authority_sha256":"61604afbebcea4a6a876d0bba54bdc8b3a550b31544c863c07565be7284ca89f","job":"1a26867ef2e-10ced-bfd5","code":1},{"stage":"function-diagnosis-v1","dir":"compiler-function-diagnosis-v1","report":"report.json","sha256":"686e84938e1ebebb58897515e597b00db05eead4174aef1a9f62fbaa1d82aa87","authority_sha256":"d55145f9378d6169ca91a9e011a36edd32342efe93171909e0999ab6de40d5f7","job":"1a26869eb2b-10ced-c01c","code":0},{"stage":"source-v2","dir":"source-preparation-v2","report":"report.json","sha256":"e1241c71054a504745f2380bf97a493eb8d7058850bc78de9263f8825f6afea2","authority_sha256":"16ece72bb138cb6cff7285c00241a528560b7b46226c11f03d29021c9b3f0122","job":"1a2686c89cf-10ced-c06e","code":0},{"stage":"build-v2","dir":"native-build-v2","report":"build.json","sha256":"a0890fbddb7eb0b22b9a6b8156b9a9d9909b0b49f5e35351a2ae1ac4c0103a78","authority_sha256":"22723d2c8cb80f75a01b86d834f14848bde28201517db38ffdd9d70ca445c053","job":"1a2686decb2-10ced-c0a1","code":0},{"stage":"native-v2","dir":"native-qualification-v2","report":"report.json","sha256":"23c7ecaaebbba286264007bfbaeb201abd6631074f6ec4ef316fb85b12dfdd13","authority_sha256":"cc51a9a37131a92859010f83ceec4e31d78884fcb9c0df1130a3f64c4d037cda","job":"1a2687159c8-10ced-c102","code":0},{"stage":"pure-v3","dir":"pure-qualification-v3","report":"report.json","sha256":"9881d7c1d1239aba581a54e3fce4e4d6a391099fa1b68ed874899230f08a6520","authority_sha256":"641404a0f3831e5bed204c31b3f3fce711223df1d75b84051f85d4d8cf23ae2d","job":"1a268863a81-10ced-c2ae","code":0}]
EXTRAS=[["broadcast-offset-native-complete-source-bundle-v1.json","8447858b10a7a13a42ff5e4e8293721d685b032f7ab277a7eb4a4fb2ebb1747b"],["broadcast-offset-native-complete-source-bundle-v2.json","d9ded94e4cdb79ed95292cbe2bc338b7580a184903f8eaec615dd6a8c3d00a4f"],["broadcast-offset-native-source-preflight-v1.py","98833410c75d025359da19f7f2f808098a594fd6f09764da0d235b7b70c57cb5"],["broadcast-offset-native-source-preflight-v2.py","0f05de653b5b874eae1eb6a0638bdb4cc7c00344fe7c4e00c4054c11812bc2bb"],["broadcast-offset-native-compiler-function-diagnosis-v1.py","31d2a7472ebb5df5558382bfdb4fa799a84d1bfdead290be1c0101f8600c8ca7"],["replay-broadcast-offset-complete-fixed-cases-v3.py","f23f534cc00532f2e01fcbe2f19c56f8b1d0a082acd076d4144219e0c5c7e94c"],["replay-broadcast-offset-complete-fixed-cases-v3-derivation.json","653bc2b70e395375827864b1978601057522aac1bfcf06273189b3b78e82b5f3"],["scope-broadcast-offset-native-independent-review-v1.json","d56b3053d73571fd50a03d7e35a18446f2c0e155beaa500390b4b32da83aa211"],["scope-broadcast-offset-pure-v3-independent-review-v1.json","024efeaa096231ea0662902a00fc2936e2ca5dde670d9bfebe2256bad173f735"],["package-rankn-checked-broadcast-shape-model-v1.py","c91599bfff4496353f853c84a357e8438eb3dc80637cc831e2867337ce69e160"],["package-memory-formats1313-source-cold-portable-v1.py","bd11906fdab05cb2ca596b9540db83d5fd60c300f9d086dd2736af48601fc2ea"]]
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated checks")
 need(not O.exists(),"fresh package")
 originals={};censuses={}
 def capture(path,digest=None,count=None,mode=None):
  path=Path(path);data,actual_mode=read(path)
  need(digest is None or sha(data)==digest,"complete pinned bytes "+str(path))
  need(count is None or len(data)==count,"complete pinned size "+str(path))
  need(mode is None or actual_mode==mode,"complete pinned mode "+str(path))
  if str(path)in originals:need(originals[str(path)]==(data,actual_mode),"one immutable original")
  originals[str(path)]=(data,actual_mode);return data
 def census(folder):
  folder=Path(folder);need(folder.is_dir()and not folder.is_symlink(),"real selected directory")
  paths=sorted(str(p)for p in folder.rglob("*")if p.is_file()and not p.name.startswith(".hepta-lock-"))
  need(paths and len(paths)==len(set(paths)),"complete selected directory census")
  censuses[str(folder)]=paths
  for path in paths:capture(path)
 def unwrap(value):
  need(not value.get("isError",False),"actual tool success")
  return value.get("structuredContent")or json.loads(next(x["text"]for x in value["content"]if x["type"]=="text"))
 reports={}
 for spec in STAGES:
  directory=MODEL/spec["dir"]
  raw=capture(directory/spec["report"],spec["sha256"])
  report=json.loads(raw);reports[spec["stage"]]=report
  authority=json.loads(capture(directory/"actual-authority-raw-v1.json",spec["authority_sha256"]))
  status=unwrap(authority["terminal"]);output=unwrap(authority["output"]);launch=unwrap(authority["launch"])
  need(status["job_id"]==output["job_id"]==launch["job"]["id"]==spec["job"],"unique original actual job")
  need(status["state"]==("succeeded"if spec["code"]==0 else"failed")and status["exit_code"]==spec["code"]and status["output_complete"]and status["output_durable"]and not status["timed_out"]and not status["cancelled"],"complete actual terminal")
  for stream in("stdout","stderr"):
   item=output[stream];body=item["text"].encode()
   need(item["eof"]and item["offset"]==0 and item["size"]==item["next_offset"]==len(body)and item["bytes_hex"]==body.hex(),"entire authoritative original stream")
   need(status["log_bytes"][stream]["seen"]==status["log_bytes"][stream]["stored"]==len(body)and status["log_synced"][stream]and not status["log_truncated"][stream]and status["log_errors"][stream]is None,"durable nontruncated actual stream")
  lines=output["stdout"]["text"].strip().splitlines()
  if lines:
   try:observation=json.loads(output["stdout"]["text"])
   except json.JSONDecodeError:observation=json.loads(lines[-1])
   for key,value in observation.items():
    if key in report:need(report[key]==value,"actual stdout/report binding "+spec["stage"]+" "+key)
  census(directory)
 failed=reports["failed-build-v1"];build=reports["build-v2"];native=reports["native-v2"];pure=reports["pure-v3"]
 need(failed["status"]=="FAIL"and not failed["native_executed"]and len(failed["processes"])==1 and failed["processes"][0]["exit_code"]==2,"original compile failure retained")
 need([x["exit_code"]for x in reports["function-diagnosis-v1"]["rows"]]==[0,2,0],"all three original compiler isolations")
 need(reports["source-v1"]["source_admission_negative_controls"]==8 and reports["source-v2"]["source_admission_negative_controls"]==9,"original and added SSA admission controls")
 need(build["status"]=="PASS_NATIVE_BUILD_ONLY"and [x["exit_code"]for x in build["processes"]]==[0,0]and build["all_inputs_unchanged"],"complete native build")
 need(build["source_sha256"]=="4a145f5765ff99cb444829511072bffd11f3fedcf1142d6cf7aa361cf3365dab"and build["native_sha256"]=="5c8fe69023fb745e6ee63701a4058d654257253146dad6293770e2f8e78e4d19"and build["native_bytes"]==24576,"exact source and image")
 need(build["stack"]["maximum_path_bytes"]==9872 and build["stack"]["required_stack_bytes"]==13968,"original measured stack bound")
 need(native["status"]=="PASS_EXACT_HIA_RANKN_CHECKED_BROADCAST_ITERATOR_NATIVE"and native["native_executed"]and native["original_cases_unchanged"]and native["all_source_and_image_inputs_unchanged"],"actual native qualification")
 need(native["cases"]==native["cases_passed"]==109076 and native["controls"]==native["controls_passed"]==49 and native["successful_offsets"]==16839 and native["iterator_refusals"]==92237,"every original native case and protocol control")
 need(len(native["batches"])==214 and [x["id"]for x in native["batches"]]==list(range(214))and [x["cases"]for x in native["batches"]]==[512]*213+[69],"all original ordered native batches")
 need(pure["status"]=="PASS_BROADCAST_OFFSET_COMPLETE_FIXED_CASE_REPLAY_V3"and pure["frames"]==109125 and pure["original_batches"]==214 and pure["raw_stream_bytes_read"]==57739448 and pure["accepted_packets"]==109084 and pure["rejected_packets"]==41 and pure["replay_integrity_negative_controls"]==12,"complete strict independent pure replay")
 need(pure["every_fixed_request_byte_bound"]and pure["every_result_line_byte_bound"]and pure["original_order_and_complete_denominator_bound"]and pure["all_input_bytes_and_modes_unchanged"]and not pure["native_executed"]and not pure["Torch_executed"],"strict reader complete fixed denominator and bytes")
 need(pure["original_cases"]==109076 and pure["original_protocol_controls"]==49 and pure["successful_offsets"]==16839 and pure["iterator_refusals"]==92237,"unchanged arithmetic denominator")
 need(pure["native_report_sha256"]==STAGES[-2]["sha256"]and pure["native_source_sha256"]==build["source_sha256"]and pure["native_image_sha256"]==build["native_sha256"]and native["build_report_sha256"]==STAGES[-3]["sha256"],"exact report/source/image chain")
 for path,row in build["inputs"].items():capture(path,row["sha256"],row["bytes"])
 inventory_raw=capture(MODEL/"pure-qualification-v3/input-inventory.json","ae9e312de1be359f4e263e0bb968d8d169531742e165b9f250edd58425c9e1ee",160465)
 inventory=json.loads(inventory_raw);need(len(inventory)==654,"all654 complete pure inputs")
 for path,row in inventory.items():capture(path,row["sha256"],row["bytes"],row["mode"])
 capture(MODEL/"native-qualification-v2/results.jsonl",native["results_sha256"],native["results_bytes"])
 need(native["results_sha256"]==pure["results_sha256"]=="6071e0387034a51f1775f8b28656f7bcb0e4bd8f13e4cdc8cc8a46767e9528cb","all original result rows")
 for version in("v1","v2"):
  folder=B/"HeptaTorch/tools/current_runtime"/("tensor_rankn_broadcast_offset_native_"+version);census(folder)
  need(len(censuses[str(folder)])==11,"complete original source folder")
 for filename,digest in EXTRAS:capture(B/"continuation-inputs"/filename,digest)
 own=Path(__file__).resolve();capture(own)
 derivation_path=B/"continuation-inputs/package-broadcast-offset-native-and-pure-v1-derivation.json"
 own_derivation=json.loads(capture(derivation_path))
 def inverse(current,document,original,current_key="current_sha256",original_key="original_sha256"):
  need(document["whole_original_inverse"]and sha(current)==document[current_key]and sha(original)==document[original_key],"whole complete derivation identities")
  text=current.decode()
  for op in reversed(document["operations"]):
   need(op["count"]==len(op["next_positions"]),"complete inverse operation positions")
   for pos in reversed(op["next_positions"]):
    need(text[pos:pos+len(op["after"])]==op["after"],"exact whole inverse position")
    text=text[:pos]+op["before"]+text[pos+len(op["after"]):]
  need(text.encode()==original,"complete original source recovered")
 inverses=[]
 for version in("v1","v2"):
  folder=B/"HeptaTorch/tools/current_runtime"/("tensor_rankn_broadcast_offset_native_"+version)
  document=json.loads(originals[str(folder/"derivation.json")][0])
  need(len(document["files"])==4 and document["original_109076_cases_unchanged"]and document["source_helper_unchanged"],"complete unchanged source cases")
  for row in document["files"]:
   current=originals[str(folder/row["name"])][0];original=originals[str(folder/row["original_name"])][0]
   inverse(current,row,original);inverses.append(dict(version=version,name=row["name"],original_sha256=sha(original),current_sha256=sha(current)))
 pure_derivation=json.loads(originals[str(B/"continuation-inputs/replay-broadcast-offset-complete-fixed-cases-v3-derivation.json")][0])
 inverse(originals[str(B/"continuation-inputs/replay-broadcast-offset-complete-fixed-cases-v3.py")][0],pure_derivation,originals[str(B/"HeptaTorch/tools/current_runtime/tensor_rankn_broadcast_offset_native_v2/replay.py")][0])
 inverse(originals[str(own)][0],own_derivation,originals[str(B/"continuation-inputs/package-rankn-checked-broadcast-shape-model-v1.py")][0],"new_controller_sha256","original_controller_sha256")
 need(not native["Tensor_ABI_integrated"]and not native["full_descriptor_ownership_qualified"]and not native["Torch_executed"]and not native["full_pytorch_rewrite_complete"]and not pure["Tensor_ABI_qualification"]and not pure["full_pytorch_rewrite_complete"],"standalone scope remains explicit")
 catalog=[];cas={}
 for path,(data,mode)in sorted(originals.items()):
  source=Path(path)
  relative=str(source.relative_to(B))if source.is_relative_to(B)else"_external/"+str(source).lstrip("/")
  catalog.append(dict(original_path=path,relative_path=relative,bytes=len(data),sha256=sha(data),mode=mode));cas[sha(data)]=data
 need(len({x["relative_path"]for x in catalog})==len(catalog),"unique mapped original paths")
 catalog_raw=js(catalog);tar_data=io.BytesIO()
 with tarfile.open(fileobj=tar_data,mode="w:xz",preset=6)as tf:
  for name,data in [("catalog.json",catalog_raw)]+[("files/"+digest,data)for digest,data in sorted(cas.items())]:
   info=tarfile.TarInfo(name);info.size=len(data);info.mode=0o400;info.mtime=0;info.uid=info.gid=0;info.uname=info.gname="";tf.addfile(info,io.BytesIO(data))
 archive=tar_data.getvalue();O.mkdir()
 payload={}
 def add(path,data):
  need(path not in payload,"unique payload");p=O/"payload"/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data);need(read(p)[0]==data,"complete payload");payload[path]=data
 native_source=B/"HeptaTorch/tools/current_runtime/tensor_rankn_broadcast_offset_native_v2"
 for path in censuses[str(native_source)]:add(P+"/"+str(Path(path).relative_to(native_source)),originals[path][0])
 add(P+"/replay_fixed_v3.py",originals[str(B/"continuation-inputs/replay-broadcast-offset-complete-fixed-cases-v3.py")][0])
 add(P+"/README.md",README.encode())
 for spec in STAGES:
  directory=MODEL/spec["dir"]
  add(E+"/"+spec["stage"]+"-report.json",originals[str(directory/spec["report"])][0])
  add(E+"/"+spec["stage"]+"-actual-authority.json",originals[str(directory/"actual-authority-raw-v1.json")][0])
 for filename in("scope-broadcast-offset-native-independent-review-v1.json","scope-broadcast-offset-pure-v3-independent-review-v1.json","replay-broadcast-offset-complete-fixed-cases-v3-derivation.json","package-broadcast-offset-native-and-pure-v1-derivation.json"):
  add(E+"/"+filename,originals[str(B/"continuation-inputs"/filename)][0])
 add(E+"/selected-originals.json",catalog_raw)
 parts=[]
 for number,offset in enumerate(range(0,len(archive),4500000)):
  data=archive[offset:offset+4500000];name="archive/complete.cas.tar.xz.part-"+str(number).zfill(4)
  add(E+"/"+name,data);parts.append(dict(file=name,bytes=len(data),sha256=sha(data),git_blob_sha1=git(data)))
 index=dict(bytes=len(archive),sha256=sha(archive),catalog_sha256=sha(catalog_raw),parts=parts)
 add(E+"/archive-index.json",js(index));add(E+"/restore.py",RESTORE.encode());add(E+"/publication.py",originals[str(own)][0])
 scope={"__name__":"broadcast_offset_whole_archive_restore","__file__":str(O/"payload"/E/"restore.py")};exec(compile(RESTORE,scope["__file__"],"exec"),scope)
 restored=scope["restore"](O/"payload"/E,O/"verified-restoration")
 need(restored["files"]==len(originals)and restored["bytes"]==sum(len(v[0])for v in originals.values())and restored["cas_members"]==len(cas),"all selected original restoration")
 add(E+"/roundtrip-report.json",js(restored))
 manifest=[];tree=[];binary_files=[]
 for path,data in sorted(payload.items()):
  body,mode=read(O/"payload"/path);need(body==data,"all payload final");binary="/archive/complete.cas.tar.xz.part-"in path
  row=dict(path=path,mode="100644",physical_mode=mode,bytes=len(data),sha256=sha(data),git_blob_sha1=git(data),inline_utf8=not binary)
  manifest.append(row)
  tree.append(dict(path=path,mode="100644",type="blob",**({"sha":git(data)}if binary else{"content":data.decode()})))
  if binary:binary_files.append(dict(**row,physical_path=str(O/"payload"/path)))
 for path,value in originals.items():need(read(path)==value,"all original bytes/modes unchanged")
 for folder,paths in censuses.items():need(sorted(str(p)for p in Path(folder).rglob("*")if p.is_file()and not p.name.startswith(".hepta-lock-"))==paths,"all live selected directory censuses unchanged")
 manifest_raw=js(dict(schema="heptatorch.broadcast-offset-native-and-pure-package.v1",files=manifest,selected_originals=len(originals),selected_bytes=sum(len(x[0])for x in originals.values()),all_actual_native_records_archived=True,native_or_Torch_executed_by_packager=False))
 tree_raw=js(tree);(O/"manifest.json").write_bytes(manifest_raw);(O/"tree-entries.json").write_bytes(tree_raw);(O/"binary-files.json").write_bytes(js(binary_files))
 def transport(name,data,original=None):
  folder=O/"transport"/name;folder.mkdir(parents=True);rows=[]
  for i,off in enumerate(range(0,len(data),45000)):
   part=data[off:off+45000];encoded=base64.b64encode(part);file=f"chunk-{i:04d}.txt";(folder/file).write_bytes(encoded)
   need(base64.b64decode((folder/file).read_bytes(),validate=True)==part,"exact chunk")
   rows.append(dict(name=file,bytes=len(part),sha256=sha(part),base64_bytes=len(encoded),base64_sha256=sha(encoded)))
  value=dict(bytes=len(data),sha256=sha(data),chunk_directory=str(folder),chunks=rows)
  if original is not None:value.update(original_bytes=len(original),original_sha256=sha(original),codec="zlib-deflate")
  raw=js(value);(folder/"index.json").write_bytes(raw);return dict(path=str(folder/"index.json"),bytes=len(raw),sha256=sha(raw))
 transports={}
 for name,raw in(("tree",tree_raw),("manifest",manifest_raw),("binary-files",js(binary_files))):
  z=zlib.compress(raw,9);need(zlib.decompress(z)==raw,"whole text transport");transports[name]=transport(name,z,raw)
 for i,row in enumerate(binary_files):transports["binary-"+str(i)]=transport("binary-"+str(i),payload[row["path"]])
 result=dict(status="PASS_COMPLETE_BROADCAST_OFFSET_NATIVE_AND_STRICT_PURE_PACKET",payload_files=len(payload),production_files=sum(p.startswith(P+"/")for p in payload),selected_originals=len(originals),selected_bytes=sum(len(x[0])for x in originals.values()),cas_members=len(cas),archive=index,restored=restored,manifest_sha256=sha(manifest_raw),tree_sha256=sha(tree_raw),binary_files_sha256=sha(js(binary_files)),transports=transports,complete_source_inverses=inverses,live_censuses=len(censuses),all_original_bytes_and_modes_unchanged=True,all_selected_directory_censuses_unchanged=True,prior_actual_compile_failure_preserved=True,original_native_cases=109076,original_protocol_controls=49,strict_pure_frames=109125,Tensor_ABI_qualified=False,native_or_Torch_executed_by_packager=False,Git_mutated=False,full_pytorch_rewrite_complete=False)
 (O/"report.json").write_bytes(js(result));print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()

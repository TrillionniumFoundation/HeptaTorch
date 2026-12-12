#!/usr/bin/env python3
from pathlib import Path
import base64,hashlib,io,json,tarfile,sys,zlib
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
MODEL=B/"rankn-checked-broadcast-shape-model-v1"
O=B/"publication-rankn-checked-broadcast-shape-model-v1"
E="evidence/rankn-checked-broadcast-shape-model-20261212"
P="tools/current_runtime/tensor_rankn_broadcast_shape_v1"
R=B/"continuation-inputs/package-memory-formats1313-source-cold-portable-v1.py"
raw=R.read_bytes();assert hashlib.sha256(raw).hexdigest()=="bd11906fdab05cb2ca596b9540db83d5fd60c300f9d086dd2736af48601fc2ea"
ns={"__name__":"rankn_strict_reader","__file__":str(R)};exec(compile(raw,str(R),"exec"),ns)
read,need,sha,git,js=(ns[k]for k in("read","need","sha","git","js"))
RESTORE="#!/usr/bin/env python3\n\"\"\"Restore complete selected source/model records with their original relative paths and modes.\"\"\"\nfrom pathlib import Path\nimport hashlib,io,json,os,tarfile\ndef restore(directory,destination):\n directory=Path(directory);destination=Path(destination)\n index=json.loads((directory/\"archive-index.json\").read_bytes())\n raw=(directory/index[\"file\"]).read_bytes()\n assert len(raw)==index[\"bytes\"]and hashlib.sha256(raw).hexdigest()==index[\"sha256\"]\n assert not destination.exists();destination.mkdir()\n with tarfile.open(fileobj=io.BytesIO(raw),mode=\"r:xz\")as tf:\n  members=tf.getmembers();names=[m.name for m in members]\n  assert len(names)==len(set(names))and all(m.isfile()for m in members)\n  catalog_raw=tf.extractfile(\"catalog.json\").read()\n  assert hashlib.sha256(catalog_raw).hexdigest()==index[\"catalog_sha256\"]\n  catalog=json.loads(catalog_raw);wanted={\"files/\"+r[\"sha256\"]for r in catalog}\n  assert set(names)==wanted|{\"catalog.json\"}\n  total=0;seen=set()\n  for row in catalog:\n   rel=Path(row[\"relative_path\"]);assert not rel.is_absolute()and \"..\"not in rel.parts and str(rel)not in seen\n   seen.add(str(rel));body=tf.extractfile(\"files/\"+row[\"sha256\"]).read()\n   assert len(body)==row[\"bytes\"]and hashlib.sha256(body).hexdigest()==row[\"sha256\"]\n   p=destination/rel;p.parent.mkdir(parents=True,exist_ok=True)\n   with p.open(\"xb\")as f:f.write(body)\n   os.chmod(p,row[\"mode\"])\n   assert p.read_bytes()==body and(p.stat().st_mode&0o777)==row[\"mode\"]\n   total+=len(body)\n return dict(status=\"PASS_ALL_SELECTED_ORIGINAL_BYTES_AND_MODES_RESTORED\",files=len(catalog),bytes=total,cas_members=len(wanted),archive_sha256=index[\"sha256\"])\nif __name__==\"__main__\":\n import sys\n print(json.dumps(restore(Path(__file__).resolve().parent,Path(sys.argv[1])),sort_keys=True))\n"
README="# Checked rank-N HIA broadcast shape planning\n\n`rankn_checked_broadcast_shape(ctx, left_rank, left_shape_base, right_rank, right_shape_base, output_shape_base)` returns the output rank plus one, or zero for refusal. It aligns dimensions from the right. Equal dimensions are retained; one expands to the other dimension, including zero. Missing leading dimensions behave as one. Two scalars return one and write no output words.\n\nA complete compatibility pass precedes the output pass. Ranks above 64 or incompatible shapes return zero without memory writes. Successful calls write each output word exactly once and preserve both input arrays.\n\nThe caller validates complete live input arrays and a disjoint writable output buffer holding max(left_rank,right_rank) words. Inputs remain stable across both passes. Every pointer addition stays within those ranges. The helper accepts unsigned dimension words for arithmetic planning; the caller separately enforces public signed dimensions, logical element limits, allocation size and real Storage capacity. This does not validate Tensor handles, ownership, dtype promotion, Version, autograd or rollback.\n\nActual model job 1a26843b0a0-10ced-bac6 passed 119,182 cases: 27,757 successes and 91,425 refusals. All 20 actual HIA semantic mutations were detected. The unchanged original integer interpreter executed 992,642 getw and 179,805 putw calls. A memory-event observer checked that every input dimension had been read before the first output write, refusals made zero writes, and successes changed only the expected output words while retaining every input and guard word.\n\nThe independent arithmetic reference uses set compatibility for each dimension pair. Cases include all rank 0..4 shape pairs over 0, 1, 2, 3; ranks through 64; scalars and empty dimensions; unsigned extremes and invalid ranks. Unsigned arithmetic success does not imply acceptance by PyTorch or the native protocol.\n\nThe archive preserves all individual results and mutants, the original interpreter, complete frozen parent aggregate, prior linear and broadcast model controllers, prior packet controllers and all derivations. Each complete derivation is reversed to recover original controller bytes. The restore tool verifies original relative paths, bytes and modes. Native integration and fixed upstream reference qualification remain separate gates. Canonical 800 and full upstream closure counts remain unchanged.\n"
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated checks")
 need(not O.exists(),"fresh package")
 report_raw,_=read(MODEL/"report.json");need(sha(report_raw)=="9dbec5210dfd4bb2b489a40e1dd3fd1be969bc1f0a78720d4f26d644f623b20d","whole model report")
 report=json.loads(report_raw);need(report["cases"]==119182 and report["successful_shapes"]==27757 and report["refusals"]==91425 and report["semantic_controls"]==20 and report["zero_writes_on_refusal"]and report["all_dimensions_validated_before_output"]and report["bounded_shape_reads_and_output_writes"]and report["all_input_and_guard_words_unchanged"]and not report["native_executed"]and not report["Torch_executed"],"fixed actual model scope")
 authority_raw,_=read(MODEL/"actual-authority-raw-v1.json");need(sha(authority_raw)=="7eae0ad4b58cc64e17502bef2fb1f116a869dcc370d7d122663d3cadd0f501cc","actual authority")
 authority=json.loads(authority_raw)
 def unwrap(x):return x.get("structuredContent")or json.loads(next(v["text"]for v in x["content"]if v["type"]=="text"))
 status=unwrap(authority["terminal"]);out=unwrap(authority["output"])
 need(status["job_id"]=="1a26843b0a0-10ced-bac6"and status["state"]=="succeeded"and status["exit_code"]==0 and status["output_complete"]and status["output_durable"]and not status["timed_out"],"actual terminal")
 for k in("stdout","stderr"):
  s=out[k];b=s["text"].encode()
  need(s["eof"]and s["offset"]==0 and s["size"]==len(b)==s["next_offset"]and s["bytes_hex"]==b.hex()and status["log_bytes"][k]["seen"]==status["log_bytes"][k]["stored"]==len(b),"entire original streams")
 need(json.loads(out["stdout"]["text"].splitlines()[-1])==report,"complete actual report")
 inputs_raw,_=read(MODEL/"input-inventory.json");inputs=json.loads(inputs_raw);originals={}
 for path,row in inputs.items():
  data,mode=read(path);need(sha(data)==row["sha256"]and len(data)==row["bytes"]and mode==row["mode"],"all complete model inputs");originals[str(path)]=(data,mode)
 for path in sorted(MODEL.rglob("*")):
  if path.is_file()and not path.name.startswith(".hepta-lock-"):originals[str(path)]=read(path)
 need(len([p for p in originals if p.startswith(str(MODEL)+"/")])==31,"all31 actual output records")
 own=Path(__file__).resolve();originals[str(own)]=read(own)
 extra=[
  ("model-rankn-checked-linear-offset-v1.py","21b832d59ba2ec90e13851c74263fcbb021370bada3243608b0e57892752d949"),
  ("model-rankn-checked-broadcast-offset-v1.py","b082aa924c08deb8da03ce00b835f30eb627850f16a95198400c4e49e9fc0934"),
  ("model-rankn-checked-broadcast-offset-v1-derivation.json","def1760d240994726877b27e6866e7fd5e80f7201600dc5d311c4ba2252afcea"),
  ("model-rankn-checked-broadcast-shape-v1-derivation.json","1240483eacf011cd8fbe01c8da40e6d960846f31d2678d978df56ff5d62c808b"),
  ("package-rankn-checked-iterator-model-v1.py","7ea83736ae6078537981554d6239680589088b8aa1e5b088b4f15e9e89c40c24"),
  ("package-rankn-checked-broadcast-iterator-model-v1.py","aae38283fba83aa878599ee36ecb7e55999e8376ab31917e604846f9fe8cf636"),
  ("package-rankn-checked-broadcast-iterator-model-v1-derivation.json","c8c0ee208cea58b6b01fc449a257f13f75ea696edd873692df1c13f1f90d0a09"),
  ("package-memory-formats1313-source-cold-portable-v1.py","bd11906fdab05cb2ca596b9540db83d5fd60c300f9d086dd2736af48601fc2ea"),
  ("package-rankn-checked-broadcast-shape-model-v1-derivation.json",None)]
 for filename,digest in extra:
  path=B/"continuation-inputs"/filename;value=read(path)
  need(digest is None or sha(value[0])==digest,"complete derivation original")
  originals[str(path)]=value
 def inverse(current,document,original):
  need(document["whole_original_inverse"]and sha(current)==document["new_controller_sha256"]and sha(original)==document["original_controller_sha256"],"derivation complete identities")
  text=current.decode()
  for op in reversed(document["operations"]):
   need(op["count"]==len(op["next_positions"]),"complete operation positions")
   for pos in reversed(op["next_positions"]):
    need(text[pos:pos+len(op["after"])]==op["after"],"whole inverse position")
    text=text[:pos]+op["before"]+text[pos+len(op["after"]):]
  need(text.encode()==original,"whole prior source recovered")
 def content(filename):return originals[str(B/"continuation-inputs"/filename)][0]
 inverse(content("model-rankn-checked-broadcast-offset-v1.py"),json.loads(content("model-rankn-checked-broadcast-offset-v1-derivation.json")),content("model-rankn-checked-linear-offset-v1.py"))
 inverse(content("model-rankn-checked-broadcast-shape-v1.py"),json.loads(content("model-rankn-checked-broadcast-shape-v1-derivation.json")),content("model-rankn-checked-broadcast-offset-v1.py"))
 inverse(content("package-rankn-checked-broadcast-iterator-model-v1.py"),json.loads(content("package-rankn-checked-broadcast-iterator-model-v1-derivation.json")),content("package-rankn-checked-iterator-model-v1.py"))
 inverse(originals[str(own)][0],json.loads(content("package-rankn-checked-broadcast-shape-model-v1-derivation.json")),content("package-rankn-checked-broadcast-iterator-model-v1.py"))
 results,_=originals[str(MODEL/"results.jsonl")]
 need(len(results)==report["results_bytes"]and sha(results)==report["results_sha256"],"every original individual result")
 catalog=[];cas={}
 for path,(data,mode)in sorted(originals.items()):
  relative=str(Path(path).relative_to(B));catalog.append(dict(original_path=path,relative_path=relative,bytes=len(data),sha256=sha(data),mode=mode));cas[sha(data)]=data
 catalog_raw=js(catalog);tar_data=io.BytesIO()
 with tarfile.open(fileobj=tar_data,mode="w:xz",preset=6)as tf:
  for name,data in [("catalog.json",catalog_raw)]+[("files/"+digest,data)for digest,data in sorted(cas.items())]:
   info=tarfile.TarInfo(name);info.size=len(data);info.mode=0o400;info.mtime=0;info.uid=info.gid=0;info.uname=info.gname="";tf.addfile(info,io.BytesIO(data))
 archive=tar_data.getvalue();O.mkdir()
 payload={}
 def add(path,data):
  need(path not in payload,"unique payload");p=O/"payload"/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data);need(read(p)[0]==data,"complete payload");payload[path]=data
 add(P+"/shape.hepta",originals[str(B/"continuation-inputs/rankn-checked-broadcast-shape-v1.hepta")][0])
 add(P+"/model.py",originals[str(B/"continuation-inputs/model-rankn-checked-broadcast-shape-v1.py")][0])
 add(P+"/README.md",README.encode())
 for filename in("report.json","semantic-controls.json","input-inventory.json","actual-authority-raw-v1.json"):
  add(E+"/"+filename,originals[str(MODEL/filename)][0])
 add(E+"/selected-originals.json",catalog_raw);add(E+"/selected-evidence.tar.xz",archive)
 index=dict(file="selected-evidence.tar.xz",bytes=len(archive),sha256=sha(archive),git_blob_sha1=git(archive),catalog_sha256=sha(catalog_raw))
 add(E+"/archive-index.json",js(index));add(E+"/restore.py",RESTORE.encode());add(E+"/publication.py",originals[str(own)][0])
 scope={"__name__":"rankn_whole_archive_restore","__file__":str(O/"payload"/E/"restore.py")};exec(compile(RESTORE,scope["__file__"],"exec"),scope)
 restored=scope["restore"](O/"payload"/E,O/"verified-restoration")
 need(restored["files"]==len(originals)and restored["bytes"]==sum(len(v[0])for v in originals.values())and restored["cas_members"]==len(cas),"all selected original restoration")
 add(E+"/roundtrip-report.json",js(restored))
 manifest=[];tree=[]
 for path,data in sorted(payload.items()):
  body,mode=read(O/"payload"/path);need(body==data,"all payload final");binary=path.endswith(".tar.xz")
  manifest.append(dict(path=path,mode="100644",physical_mode=mode,bytes=len(data),sha256=sha(data),git_blob_sha1=git(data),inline_utf8=not binary))
  tree.append(dict(path=path,mode="100644",type="blob",**({"sha":git(data)}if binary else{"content":data.decode()})))
 for path,value in originals.items():need(read(path)==value,"all original bytes/modes unchanged")
 manifest_raw=js(dict(schema="heptatorch.rankn-broadcast-shape-model-package.v1",files=manifest,selected_originals=len(originals),selected_bytes=sum(len(x[0])for x in originals.values()),native_executed=False,all_model_results_archived=True))
 tree_raw=js(tree);(O/"manifest.json").write_bytes(manifest_raw);(O/"tree-entries.json").write_bytes(tree_raw)
 def transport(name,data,original=None):
  folder=O/"transport"/name;folder.mkdir(parents=True);rows=[]
  for i,off in enumerate(range(0,len(data),45000)):
   part=data[off:off+45000];encoded=base64.b64encode(part);file=f"chunk-{i:04d}.txt";(folder/file).write_bytes(encoded)
   need(base64.b64decode((folder/file).read_bytes(),validate=True)==part,"exact chunk")
   rows.append(dict(name=file,bytes=len(part),sha256=sha(part),base64_bytes=len(encoded),base64_sha256=sha(encoded)))
  value=dict(bytes=len(data),sha256=sha(data),chunk_directory=str(folder),chunks=rows)
  if original is not None:value.update(original_bytes=len(original),original_sha256=sha(original),codec="zlib-deflate")
  (folder/"index.json").write_bytes(js(value));return dict(path=str(folder/"index.json"),bytes=len(js(value)),sha256=sha(js(value)))
 z=zlib.compress(tree_raw,9);need(zlib.decompress(z)==tree_raw,"whole tree transport")
 ti=transport("tree",z,tree_raw);ai=transport("archive",archive)
 result=dict(status="PASS_COMPLETE_RANKN_BROADCAST_SHAPE_MODEL_PACKET_AND_RESTORATION",payload_files=len(payload),production_files=3,selected_originals=len(originals),selected_bytes=sum(len(x[0])for x in originals.values()),archive=index,restored=restored,manifest_sha256=sha(manifest_raw),tree_sha256=sha(tree_raw),tree_index=ti,archive_index=ai,all_original_bytes_and_modes_unchanged=True,native_or_Torch_executed=False,Git_mutated=False)
 (O/"report.json").write_bytes(js(result));print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()

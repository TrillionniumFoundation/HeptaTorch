import pathlib,sys
P=pathlib.Path(__file__).absolute().parent
exec(compile((P/'common.py').read_bytes(),str(P/'common.py'),'exec'),globals())

ap=parser(("output",));ap.add_argument("--evidence-inputs-sha256");a=ap.parse_args();C=own(a)
if not a.inputs_sha256:
 assert a.evidence_inputs_sha256;manifest(P,"EVIDENCE_INPUTS.json",a.evidence_inputs_sha256)
O=fresh(a.output);E=json.loads(read(P/"EVIDENCE.json"));put(O/"INVOCATION.json",enc(dict(argv=sys.argv)));summaries={};fence={}
try:
 for label,ar in E["archives"].items():
  assert re.fullmatch(r"[a-z0-9-]+",label);tmp=O/"archives"/(label+".tar.xz");tmp.parent.mkdir(parents=True,exist_ok=True);h=hashlib.sha256();offset=0
  with tmp.open("xb")as f:
   for part in ar["parts"]:
    text=read(P/part["path"],part);b=base64.b64decode(b"".join(text.splitlines()),validate=True);assert pin(b)==part["decoded"]and part["offset"]==offset;f.write(b);h.update(b);offset+=len(b)
   f.flush();os.fsync(f.fileno())
  assert dict(bytes=offset,sha256=h.hexdigest())==ar["archive"]
  seen=set();index=None;blobs={}
  with tarfile.open(tmp,"r:xz")as tf:
   for member in tf:
    assert member.isfile()and member.name not in seen;seen.add(member.name);b=tf.extractfile(member).read();assert len(b)==member.size
    if member.name=="INDEX.json":assert index is None and pin(b)==ar["index"];index=json.loads(b);put(O/"indices"/(label+".json"),b)
    else:
     assert index is not None and re.fullmatch(r"blobs/[0-9a-f]{64}",member.name);digest=member.name[6:];assert pin(b)["sha256"]==digest
     blobs[digest]=put(O/"blobs"/label/digest,b)
  assert index is not None and index["label"]==label and index["original_file_count"]==ar["files"]==len(index["files"])and index["original_bytes"]==ar["original_bytes"]==sum(e["bytes"]for e in index["files"].values())
  needed={e["sha256"]for e in index["files"].values()};assert set(blobs)==needed and seen=={"INDEX.json"}|{"blobs/"+d for d in needed}and len(blobs)==ar["unique_blobs"]
  for name,e in index["files"].items():
   rel=pathlib.PurePosixPath(name);assert not rel.is_absolute()and".."not in rel.parts and rel.parts
   assert int(e["physical"]["st_size"])==e["bytes"]and stat.S_ISREG(int(e["physical"]["st_mode"]))and stat.S_IMODE(int(e["physical"]["st_mode"]))==e["mode"]
   b=read(blobs[e["sha256"]]["path"],e);target=O/"restored"/label/name;put(target,b,e["mode"])
   read(target,e);assert stat.S_IMODE(target.lstat().st_mode)==e["mode"];fence[str(target)]=watch[str(target)]
  expected=sorted(index["files"]);assert members(O/"restored"/label)==expected
  for name,e in index["files"].items():
   p=O/"restored"/label/name;read(p,e);assert watch[str(p)]==fence[str(p)]and stat.S_IMODE(p.lstat().st_mode)==e["mode"]
  summaries[label]=dict(files=len(expected),bytes=ar["original_bytes"],unique_blobs=len(blobs),all_bytes_and_modes_restored=True,all_restored_nine_fields_stable=True,original_physical_fields_preserved_as_provenance=True)
  print(json.dumps(dict(stage="RESTORED",label=label,files=len(expected),bytes=ar["original_bytes"])),flush=True)
 stable();fp=put(O/"RESTORED_FILES.json",enc(fence));result=dict(schema="heptatorch.cast.complete-evidence-materialization.r46.v1",status="PASS_COMPLETE_EVIDENCE_MATERIALIZATION",archives=summaries,files=sum(x["files"]for x in summaries.values()),bytes=sum(x["bytes"]for x in summaries.values()),all_archive_members_and_content_pins_verified=True,no_original_file_overwritten=True,new_physical_identity_not_claimed_as_original=True,all_saved_failures_preserved=True,full_pytorch_rewrite_complete=False,restored_fence=fp)
except BaseException as e:result=dict(status="FAIL_EVIDENCE_MATERIALIZATION_PRESERVED",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()),archives=summaries)
rp=put(O/"REPORT.json",enc(result));print(json.dumps(dict(status=result["status"],report=rp,error=result.get("error")),sort_keys=True),flush=True);sys.exit(0 if result["status"].startswith("PASS_")else 1)

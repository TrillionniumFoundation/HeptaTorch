from pathlib import Path
import argparse,base64,gzip,hashlib,json,stat,zlib
root=Path(__file__).resolve().parent
parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument("--output",type=Path,required=True);args=parser.parse_args()
pin=lambda b:{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
manifest_raw=(root/"complete-file-manifest.json").read_bytes()
assert pin(manifest_raw)=={"bytes":16575,"sha256":"5d1e573688e01348b929384032209b81dfb624c1c37cfa22e8d0a5c20248bc0d"}
manifest=json.loads(manifest_raw);parts=json.loads((root/"archive-parts.json").read_bytes());chunks=[]
for item in parts["parts"]:
    assert Path(item["path"]).name==item["path"]
    text=(root/item["path"]).read_bytes();assert pin(text)==item["encoded"]
    chunk=base64.b64decode(text.strip(),validate=True);assert pin(chunk)==item["decoded"];chunks.append(chunk)
packed=b"".join(chunks)
assert pin(packed)==manifest["gzip"]=={"bytes":2080877,"sha256":"7e7bb657b581f7d7f9a924486d4b331dc0c25b60fd44c93d623eed37f67fa76e"}
z=zlib.decompressobj(16+zlib.MAX_WBITS);raw=z.decompress(packed)+z.flush()
assert z.eof and not z.unused_data and not z.unconsumed_tail
assert pin(raw)==manifest["bundle"]=={"bytes":14886614,"sha256":"8b971d943b7bdbf94f43ad7b7cf57c3c5185732eace416e20b7e8c3d71b48a99"}
data=json.loads(raw);assert data["files"]==manifest["files"] and len(data["files"])==52 and len(data["blobs"])==manifest["unique_blobs"]==49
blobs={}
for key,value in data["blobs"].items():
    assert value["encoding"] in ("utf-8","base64")
    b=value["data"].encode("utf-8") if value["encoding"]=="utf-8" else base64.b64decode(value["data"],validate=True)
    assert hashlib.sha256(b).hexdigest()==key
    blobs[key]=b
dest=args.output.absolute();dest.mkdir(parents=True,exist_ok=False)
for name,meta in data["files"].items():
    p=Path(name);assert not p.is_absolute() and ".." not in p.parts
    b=blobs[meta["sha256"]];assert pin(b)=={"bytes":meta["bytes"],"sha256":meta["sha256"]}
    target=dest/p;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b);target.chmod(meta["mode"])
    assert target.read_bytes()==b
def locate(suffix):
    matches=[name for name in data["files"] if name.endswith(suffix)]
    assert len(matches)==1,(suffix,matches)
    return dest/matches[0]
ref_raw=locate("ce-optimizer-report.json").read_bytes()
assert pin(ref_raw)=={"bytes":753398,"sha256":"b14dd1d04c10c5aa5c031495421e31b9a2be342e9ec43234d33aaf1d6886c86b"}
ref=json.loads(ref_raw)
assert len(ref["rows"])==ref["cases"]==12 and ref["cycles"]==96 and ref["snapshots"]==1044
before=locate("complete-private-before.json").read_bytes();after=locate("complete-private-after.json").read_bytes()
assert before==after and pin(before)=={"bytes":12636109,"sha256":"0e033c5195f77e27931f40ab642aaebdc53f109dc1f5d6e2964b83dd1808ba92"}
custody=json.loads(before)
proof={"schema":"heptatorch.ce-optimizer12.independent-complete-archive-review.v1","status":"PASS_COMPLETE_REFERENCE_ARCHIVE_RESTORED_AND_FIXED_CUSTODY_IDENTICAL","files":52,"unique_blobs":49,"gzip":pin(packed),"bundle":pin(raw),"gzip_CRC_and_EOF_verified":True,"all_files_restored_and_reread":True,"all_64_bit_integer_fields_parsed_losslessly":True,"cases":12,"cycles":96,"snapshots":1044,"fixed_reference":pin(ref_raw),"complete_before_after_custody":pin(before),"native_qualified":False,"Torch_executed_here":False,"native_executed_here":False,"full_pytorch_rewrite_complete":False}
(dest/"restore-proof.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
print(json.dumps(proof,sort_keys=True));print(json.dumps({"reference_keys":list(ref),"first_row_keys":list(ref["rows"][0]),"custody_type":type(custody).__name__}))

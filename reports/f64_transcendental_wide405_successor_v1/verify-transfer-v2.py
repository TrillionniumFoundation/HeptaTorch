import sys,json,hashlib,zlib,lzma,zipfile
from pathlib import Path
out=Path("/tmp/heptatorch-audit-wide2448-final-v1")
manifest=json.loads((out/"transfer-manifest.json").read_bytes())
def ident(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
chunks=[json.loads(line) for line in (out/"transfer-chunks.jsonl").read_text().splitlines()]
versions={};positions={};complete={n:(out/n).read_bytes() for n in manifest}
for row in chunks:
 name=row["name"];pin=manifest[name]
 assert row["path"]==pin["path"] and row["size"]==pin["bytes"] and row["offset"]==positions.get(name,0)
 raw=complete[name][row["offset"]:row["next_offset"]]
 assert len(raw)==row["next_offset"]-row["offset"] and hashlib.sha256(raw).hexdigest()==row["chunk_sha256"]
 assert row["eof"]==(row["next_offset"]==pin["bytes"])
 if name not in versions:versions[name]=row["version"]
 assert row["version"]==versions[name]
 positions[name]=row["next_offset"]
assert set(positions)==set(manifest) and all(positions[n]==p["bytes"] for n,p in manifest.items())
assert set(versions)==set(manifest)
for name,pin in manifest.items():assert ident((out/name).read_bytes())=={k:pin[k] for k in ("bytes","sha256")}
decoded={}
for name,packed in (("qualification-complete.json","qualification-complete.json.gz"),("native-complete.json","native-complete.json.gz"),("pure-complete.json","pure-complete.json.xz"),("source-stage.json","source-stage.json.gz")):
 compressed=(out/packed).read_bytes()
 if packed.endswith(".xz"):
  decoder=lzma.LZMADecompressor();raw=decoder.decompress(compressed);assert decoder.eof and not decoder.unused_data
 else:
  decoder=zlib.decompressobj(31);raw=decoder.decompress(compressed)+decoder.flush();assert decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
 json.loads(raw);assert (out/name).read_bytes()==raw;decoded[name]=ident(raw)
report=json.loads((out/"qualification-complete.json").read_bytes());pure=json.loads((out/"pure-complete.json").read_bytes())
assert report["status"]=="PASS_EXACT2448_WIDE405_UNARY5_SUCCESSOR_AND_COMPLETE_PHYSICAL_REPLAY"
assert decoded["qualification-complete.json"]==dict(bytes=2044283,sha256="605f37178e98a542e84312281cef72b9067c5fc59498fe3bb0bf619c038741ff")
assert report["native_report"]==decoded["native-complete.json"] and report["pure_report"]==decoded["pure-complete.json"]
assert decoded["source-stage.json"]==dict(bytes=270621,sha256="707724cd59b77c51fcf58b1d876fda59cb6eabd6e7feec851a5561eb1b7d1443")
assert report["original_qualifier_result"]==pure["original_qualifier_result"] and pure["complete_files_read"]==7458 and pure["complete_captured_Owner_archives"]==1655
ledger=json.loads((out/"actual-unary5-complete-readback.json").read_bytes())
with zipfile.ZipFile(out/"actual-unary5-complete.zip") as reader:
 assert reader.namelist()==sorted(n for n in ledger["files"] if n.startswith("unary-reference/"))+sorted(n for n in ledger["files"] if n.startswith("processes/reference-unary5/"))
 assert set(reader.namelist())==set(ledger["files"])
 for item in reader.infolist():
  row=ledger["files"][item.filename];raw=reader.read(item)
  assert ident(raw)=={k:row[k] for k in ("bytes","sha256")} and ((item.external_attr>>16)&0o7777)==row["mode"]
proof=dict(schema="heptatorch.exact2448.wide405-unary5.whole-transfer-readback.v2",status="PASS_ALL_EXPORTED_BYTES_AND_COMPLETE_JSON_REFERENCE_ARCHIVE",
 files=manifest,immutable_versions=versions,chunks=len(chunks),decoded=decoded,
 all_compressed_streams_complete_EOF=True,all_new_reference_zip_members_CRC_SHA_and_modes_equal=True,
 reference_files=len(ledger["files"]),original2350_failures_reclassified=False,counts=report["counts"],
 full_raw_Owner_Library_archive_complete=False)
proof.update(prior_transfer_reader_failed_on_sorted_JSON_map_order=True,original_failure_record_retained=True,exported_and_original_numerical_files_modified=False,expected_member_order_from_original_exporter_directory_sequence=True)
(out/"transfer-complete-readback-v2.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
print(json.dumps(dict(status=proof["status"],decoded=decoded,reference_files=proof["reference_files"],counts=report["counts"])),flush=True)

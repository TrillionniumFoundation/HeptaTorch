#!/usr/bin/env python3
"""Code/results increment from a completely restored frozen selected archive."""
import base64,hashlib,io,json,os,runpy,stat,tarfile,zlib
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");C=B/"continuation-inputs"
PREV=B/"publication-original35-selected1247-three-groups-v4"
OUT=B/"publication-original35-selected1247-three-groups-code-results-v5"
LIB=C/"selected-code-result-packet-library-v1.py"
assert hashlib.sha256(LIB.read_bytes()).hexdigest()=="3f8cdda3971dff71adabbcff7814a3afc7b799188ab2578955792e879c6b8ba6"
M=runpy.run_path(str(LIB));sha=M["sha"];git=M["git"];js=M["js"];raw=M["raw"];need=M["need"];write=M["write"]
E="evidence/original35-selected1247-three-groups-v1";P="tools/current_runtime/original35_selected1247_continuation_v1"
ev=PREV/"payload"/E
cat_raw,_=raw(ev/"complete-selected-originals.json");cat=json.loads(cat_raw)
packed,_=raw(PREV/"selected-originals.tar.gz");need(len(packed)==cat["archive"]["bytes"]and sha(packed)==cat["archive"]["sha256"],"whole existing selected archive")
decoder=zlib.decompressobj(31);unpacked=decoder.decompress(packed)+decoder.flush()
need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,"one original gzip member")
expected={m["sha256"]:m["bytes"]for m in cat["members"]};objects={}
with tarfile.open(fileobj=io.BytesIO(unpacked),mode="r:")as t:
 for item in t:
  need(item.isfile()and item.name.startswith("objects/")and item.name.count("/")==1,"regular CAS member")
  h=item.name.split("/")[1];need(h in expected and h not in objects and item.size==expected[h],"exact CAS population")
  data=t.extractfile(item).read();need(len(data)==expected[h]and sha(data)==h,"whole original CAS identity");objects[h]=data
need(set(objects)==set(expected),"all CAS objects present")
restored_set=set()
for m in cat["members"]:
 p=PREV/"restored-selected"/m["archive_path"];r,rm=raw(p);b,bm=raw(m["source_path"])
 need(r==b==objects[m["sha256"]]and rm==bm==m["mode"],"full prior restoration/current byte+mode identity")
 restored_set.add(m["archive_path"])
need({p.relative_to(PREV/"restored-selected").as_posix()for p in(PREV/"restored-selected").rglob("*")if p.is_file()}==restored_set,"entire original restoration census")
restore_report=json.loads(raw(PREV/"restore.stdout")[0]);need(restore_report["status"]=="PASS_COMPLETE_SELECTED_RESTORE"and not raw(PREV/"restore.stderr")[0],"actual original restore outcome")
direct={};omitted=[]
for p in sorted((PREV/"payload").rglob("*")):
 if not p.is_file():continue
 rel=p.relative_to(PREV/"payload").as_posix();data,mode=raw(p)
 if rel.startswith(E+"/selected-cas/"):
  omitted.append(dict(path=rel,bytes=len(data),sha256=sha(data),git_blob_sha1=git(data),mode=mode,physical_path=str(p)));continue
 data.decode("utf-8");direct[rel]=data
need(len(omitted)==len(cat["archive"]["parts"]),"all only CAS transport leaves external")
master=B/"original35-exact1247-three-source-domain-repair-v1/selected-continuation-execution-v1/report.json"
b,_=raw(master);need(len(b)==843516 and sha(b)=="1cf99b0fbb25e564a2eddcb64d94471144190daf78739a32f6a10140009e3ef2","full actual selected master")
direct[E+"/actual-complete-master-report.json"]=b
for name,pin in(
 ("original35-selected-packet-dc7f-actual-failure-v1.json","21584ee111881f74b51f29e8b40bbd341ccf68488d1bd17eaf52fd8044daf6cd"),
 ("original35-selected-packet-dd1f-actual-failure-v1.json","25beb8bfff50885003a551c7d04c7ff3fbc1d1a8c872cb9d0539ad759f84c3ec")):
 data,_=raw(C/name);need(sha(data)==pin,"whole packaging failure retained");direct[E+"/packaging-history/"+name]=data
for p in(Path(__file__),C/"package-original35-selected-three-code-results-v4.py",C/"package-original35-selected-three-code-results-v4-derivation.json"):
 direct[E+"/packager/"+p.name]=raw(p)[0]
old_restorer=M["RESTORE"]
begin=old_restorer.index(" chunks=[]")
end=old_restorer.index(' decoder=zlib.decompressobj(31)',begin)
before=old_restorer[begin:end]
after=' packed=a.archive.read_bytes();need(len(packed)==d["bytes"]and sha(packed)==d["sha256"],"whole external selected archive")\n'
new_restorer=old_restorer.replace(before,after,1)
old_cli='p.add_argument("--root",type=Path,required=True);p.add_argument("--output",type=Path,required=True);main(p.parse_args())'
new_cli='p.add_argument("--root",type=Path,required=True);p.add_argument("--archive",type=Path,required=True);p.add_argument("--output",type=Path,required=True);main(p.parse_args())'
need(new_restorer.count(old_cli)==1,"whole restorer CLI");new_restorer=new_restorer.replace(old_cli,new_cli,1)
need(new_restorer.replace(new_cli,old_cli,1).replace(after,before,1)==old_restorer,"entire original restoration source inverse")
direct[E+"/restore_selected_from_archive.py"]=new_restorer.encode()
direct[E+"/external-archive-restorer-derivation.json"]=js(dict(schema="heptatorch.selected-archive.direct-input-restorer-inverse.v1",original_sha256=sha(old_restorer.encode()),derived_sha256=sha(new_restorer.encode()),edits=[dict(before=before,after=after,count=1),dict(before=old_cli,after=new_cli,count=1)]))
external=dict(schema="heptatorch.original35.selected-external-archive.v1",archive=dict(path=str(PREV/"selected-originals.tar.gz"),bytes=len(packed),sha256=sha(packed),git_blob_sha1=git(packed)),omitted_transport_leaves=omitted,actual_restoration=restore_report,all_archive_objects_and_restored_live_originals_verified_again=True,archive_not_uploaded_to_Git=True,raw_runtime_frames_and_Owners_external=True,large_reference_inputs=cat["external"])
direct[E+"/selected-archive-external.json"]=js(external)
readme=(ev/"README.md").read_text()+"\n## Code/results publication v5\n\nThe selected metadata archive and its base64 transport leaves are intentionally external to this increment; no Git upload of that archive is claimed. Its complete SHA256, Git object hash, member catalog, all external transport leaf identities and the actual restoration result are retained. The whole existing archive has been parsed again, all CAS objects checked, and every restored original compared with its frozen live byte contents and POSIX mode. All21 continuation production files, complete small reports, the whole843516-byte actual master report, source/controller inverses and actual H records are included as UTF8 leaves. Use restore_selected_from_archive.py with the explicitly supplied matching archive for complete selected-original restoration. The existing full raw native/Owner evidence remains separately indexed.\n"
direct[E+"/README.md"]=readme.encode()
need(sum(k.startswith(P+"/")for k in direct)==21,"all original21 production leaves")
need(not OUT.exists(),"create-only code/results increment");OUT.mkdir(parents=True)
files=[];entries=[]
for rel,data in sorted(direct.items()):
 path=OUT/"payload"/rel;write(path,data)
 mode="100644";files.append(dict(path=rel,bytes=len(data),sha256=sha(data),git_blob_sha1=git(data),mode=mode,physical_path=str(path)))
 entries.append(dict(path=rel,mode=mode,type="blob",content=data.decode()))
mb=js(dict(schema="heptatorch.code-result-publication.v1",files=files,production_files=21,complete_all_runtime_evidence_offline=False,external_selected_archive=external["archive"],previous_packet=str(PREV),omitted_cas_transport_leaves=len(omitted)))
tb=js(entries);need(len(tb)<=16*1024*1024,"bounded code/results tree")
write(OUT/"manifest.json",mb);write(OUT/"tree-entries.json",tb)
report=dict(status="PASS_COMPLETE_SELECTED_CODE_RESULTS_WITH_EXPLICIT_EXTERNAL_ARCHIVE",production_files=21,payload_files=len(files),payload_bytes=sum(x["bytes"]for x in files),selected_originals=len(cat["members"]),selected_original_bytes=sum(x["bytes"]for x in cat["members"]),cas_objects=len(objects),original_restore=restore_report,all_selected_live_bytes_modes_equal=True,complete_all_runtime_evidence_offline=False,archive_not_uploaded_to_Git=True,external_archive=external["archive"],no_source_native_or_Torch_reexecution=True,manifest=dict(path=str(OUT/"manifest.json"),bytes=len(mb),sha256=sha(mb)),tree=dict(path=str(OUT/"tree-entries.json"),bytes=len(tb),sha256=sha(tb)))
rb=js(report);write(OUT/"report.json",rb);indexes=[]
for label,data in(("manifest",mb),("tree",tb),("report",rb)):
 comp=zlib.compress(data,9);rows=[];d=OUT/"transport"/label
 for k,start in enumerate(range(0,len(comp),45000)):
  part=comp[start:start+45000];enc=base64.b64encode(part);p=d/("part-%04d.b64"%k);write(p,enc)
  rows.append(dict(index=k,path=str(p),raw_bytes=len(part),raw_sha256=sha(part),text_bytes=len(enc),text_sha256=sha(enc)))
 ib=js(dict(schema="heptatorch.complete-zlib-base64-transport.v1",source_path=str(OUT/(("tree-entries"if label=="tree"else label)+".json")),source_bytes=len(data),source_sha256=sha(data),compressed_bytes=len(comp),compressed_sha256=sha(comp),parts=rows));write(d/"index.json",ib)
 indexes.append(dict(path=str(d/"index.json"),bytes=len(ib),sha256=sha(ib),parts=len(rows)))
write(OUT/"transport-indexes.json",js(indexes));print(json.dumps(report,sort_keys=True),flush=True)

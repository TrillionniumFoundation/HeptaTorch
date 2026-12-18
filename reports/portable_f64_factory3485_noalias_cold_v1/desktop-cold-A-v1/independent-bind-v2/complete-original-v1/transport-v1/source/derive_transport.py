import ast,hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent
parent=(R/'original/assembly_report_preserve.py').read_bytes()
assert len(parent)==6335 and hashlib.sha256(parent).hexdigest()=='30560355f7e728eea9c06d9732857ffc61916a92c0739c67dc51857c8f207338'
s=parent.decode();edits=[]
def edit(before,after,reason):
 global s
 assert s.count(before)==1,(reason,s.count(before))
 at=s.index(before);edits.append(dict(offset=at,before=before,after=after,reason=reason))
 s=s[:at]+after+s[at+len(before):]
edit('Preserve one completed input-deployment report through immutable Git blobs.','Transport the existing completed A-binding gzip through bounded immutable Git blobs.','distinct file-only purpose')
edit('SOURCE=Path("/tmp/heptatorch-noalias-original35-integration-c10d-v1/report.json.gz")','SOURCE=Path("/tmp/heptatorch-noalias-cold-A-binding-archive-c10d-v1/complete-original-binding.json.gz")','fixed existing gzip')
edit('OUTPUT=Path("/tmp/heptatorch-noalias-acceptance-assembly-report-export-c10d-v1")','OUTPUT=Path("/tmp/heptatorch-noalias-cold-A-binding-existing-gzip-git-transport-c10d-v1")','independent fresh transport namespace')
edit('PIN=(511862,"7e3ab233f54409b45b6b72891f4680cb2e534bcdb68d766244754f21cabd62ec")','PIN=(11967718,"694ac6e7478e648f4c4ccf037c17edbb6f17fb7980928c93321adb5f173db284")','unchanged completed gzip whole pin')
edit('RAW_PIN=(3991427,"e615eb5625b50fbc4ec83a6219a7ee1485616c9454e127c8c2560de4ea8a92d2")','RAW_PIN=(288169229,"f36f28051197c3d6db23def5f7c5228325af23fdda760d58c734abd75b819fda")\nPART_BYTES=512*1024','full original binding report identity and bounded part size')
edit('complete assembly report preservation: ','existing A-binding file transport: ','distinct errors')
helper='''def verify_gzip(raw,expected):
 d=zlib.decompressobj(31);h=hashlib.sha256();count=0
 for at in range(0,len(raw),65536):
  pending=raw[at:at+65536]
  while pending:
   output=d.decompress(pending,1<<20);h.update(output);count+=len(output)
   need(count<=expected[0],"decompressed byte upper bound")
   pending=d.unconsumed_tail
   need(not d.unused_data,"no concatenated gzip member or trailing bytes")
 tail=d.flush();need(len(tail)<=1<<20,"bounded final decoder tail");h.update(tail);count+=len(tail)
 need(d.eof and not d.unused_data and not d.unconsumed_tail and (count,h.hexdigest())==expected,
      "complete original raw bytes, gzip CRC and unique EOF")
 return dict(bytes=count,sha256=h.hexdigest(),complete_crc_eof=True,plain_copy_written=False)
def input_members():
 result={};payload={}
 for path in sorted(SOURCE.parent.rglob('*')):
  st=path.lstat()
  need(not path.is_symlink(),"no source-directory symlink")
  if stat.S_ISDIR(st.st_mode):continue
  need(stat.S_ISREG(st.st_mode) and st.st_nlink==1,"ordinary source-directory member")
  if path==SOURCE:continue
  need(st.st_size<=1<<20,"bounded existing archive metadata member")
  data,ident=stable(path);name=path.relative_to(SOURCE.parent).as_posix()
  result[name]=dict(bytes=len(data),sha256=sha(data),physical_identity=ident)
  payload[name]=data
 need(sum(map(len,payload.values()))<=16*(1<<20),"bounded original archive metadata population")
 return result,payload
'''
edit('def main():\n',helper+'def main():\n','stream full original gzip and preserve all existing archive metadata')
edit('(2050,44214147,511862,1797618412846006802,1797618412846006802)','(2050,44207350,11967718,1797617010516355818,1797617010516355818)','exact unchanged observed source version')
start=s.index(' d=zlib.decompressobj(31);complete=');end=s.index(' need(not OUTPUT.exists()',start)
edit(s[start:end],' gzip_check=verify_gzip(raw,RAW_PIN)\n metadata_before,metadata_payload=input_members()\n','replace unrelated assembly predicates with exact original binding raw-pin verification')
edit('schema="heptatorch.noalias-acceptance.complete-report-preservation.v1",status="FAIL_REPORT_PRESERVATION",','schema="heptatorch.noalias-cold-A.existing-gzip-git-transport.v1",status="FAIL_EXISTING_FILE_TRANSPORT",','new explicit transport report')
edit('git_remote_refs_written=False,credential_values_read_or_printed=False,processes=[])','git_remote_refs_written=False,credential_values_read_or_printed=False,processes=[],\n  original_archive_job="1a28a529ab9-774e-6075",original_binding_job_suffix="5fb3",\n  complete_raw_gzip_verification=gzip_check,source_archive_metadata=metadata_before,parts=[],metadata_blobs=[],\n  compiler_executed=False,HIA_executed=False,Torch_executed=False,binding_reader_executed=False)','existing-input provenance and exact no-computation scope')
edit('  started=time.monotonic();stdout=stderr=b"";terminal=', '  if data is not None:put(directory/"stdin",data)\n  started=time.monotonic();stdout=stderr=b"";terminal=', 'retain all transport child input bytes')
start=s.index('  expected=hashlib.sha1(b"blob "+');end=s.index('  need(stable(SOURCE)',start)
replacement='''  payloads=[("gzip-part-%03d"%i,raw[at:at+PART_BYTES],dict(offset=at))
            for i,at in enumerate(range(0,len(raw),PART_BYTES))]
  payloads += [("metadata-%03d"%i,data,dict(original_relative_path=name))
               for i,(name,data) in enumerate(sorted(metadata_payload.items()))]
  rate=call("natural-remaining",["api","rate_limit"])
  core=rate["resources"]["core"];result["natural_rate_before"]=core
  need(type(core["remaining"])is int and core["remaining"]>=2*len(payloads)+4,
       "existing credential natural quota must cover bounded object transaction")
  for name,data,extra in payloads:
   expected=hashlib.sha1(b"blob "+str(len(data)).encode()+b"\\0"+data).hexdigest()
   body=json.dumps(dict(encoding="base64",content=base64.b64encode(data).decode()),separators=(",",":")).encode()
   created=call(name+"-create",["api","--method","POST","repos/TrillionniumFoundation/HeptaTorch/git/blobs","--input","-"],body)
   need(created["sha"]==expected,"exact Git identity of bounded original bytes")
   checked=call(name+"-whole-postread",["api","repos/TrillionniumFoundation/HeptaTorch/git/blobs/"+expected])
   need(checked["sha"]==expected and checked["size"]==len(data)and checked["encoding"]=="base64"
    and base64.b64decode("".join(checked["content"].split()),validate=True)==data,"every remote original byte")
   record=dict(name=name,bytes=len(data),sha256=sha(data),git_blob_sha1=expected,whole_remote_byte_postread=True,**extra)
   result["parts" if name.startswith("gzip-part-")else "metadata_blobs"].append(record)
   dump(OUTPUT/(name+"-checkpoint.json"),record)
  need(input_members()==(metadata_before,metadata_payload),"all original archive metadata unchanged")
'''
edit(s[start:end],replacement,'bounded exact original gzip and metadata objects with natural-quota admission')
edit('result.update(status="PASS_COMPLETE_ORIGINAL_REPORT_BLOB_PRESERVED",git_blob_sha1=expected,whole_remote_byte_postread=True)','result.update(status="PASS_COMPLETE_EXISTING_GZIP_PARTS_AND_METADATA_PRESERVED",whole_remote_byte_postread=True)','complete bounded-object terminal')
edit('result["status"]=="PASS_COMPLETE_ORIGINAL_REPORT_BLOB_PRESERVED"','result["status"]=="PASS_COMPLETE_EXISTING_GZIP_PARTS_AND_METADATA_PRESERVED"','terminal status scope')
ast.parse(s);compile(s,'transport.py','exec');back=s
for e in reversed(edits):
 at=e['offset'];assert back[at:at+len(e['after'])]==e['after'];back=back[:at]+e['before']+back[at+len(e['after']):]
assert back.encode()==parent
out=R/'transport-source-v1';out.mkdir(exist_ok=False);(out/'transport.py').write_text(s)
proof=dict(schema='heptatorch.existing-A-binding-transport.whole-source-inverse.v1',basis=dict(ref='8f06fd698540e235000c5d2752cf19475dab3dd7',path='tools/current_runtime/f64_factory3485_noalias_acceptance_deployment_v1/assembly_report_preserve.py',bytes=len(parent),sha256=hashlib.sha256(parent).hexdigest()),derived=dict(bytes=len(s.encode()),sha256=hashlib.sha256(s.encode()).hexdigest()),edits=edits,complete_inverse_exact=True,AST_compile_pass=True,remote_transport_executed=False)
(out/'source-inverse.json').write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n')
print(json.dumps({'status':'PASS_EXACT_SOURCE_INVERSE_AND_AST_ONLY','derived':proof['derived'],'edits':len(edits)}))

function reviewOriginal94CompleteTARMetadata(input, U, parseLossless) {
"use strict";
let checks=0;
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function need(ok,label){checks++;if(!ok)throw Error(label);}
function ordered(value){if(!value||typeof value!=="object")return value;if(Array.isArray(value))return value.map(ordered);return Object.fromEntries(Object.keys(value).sort().map(k=>[k,ordered(value[k])]));}
function equal(a,b,label){need(eq(ordered(a),ordered(b)),label);}
function identity(raw,wanted,label){const actual=U.identity(raw);equal(actual,wanted,"whole identity "+label);return actual;}
const stats=[];
function parse(raw,label){need(typeof raw==="string","complete UTF8 text "+label);const p=parseLossless(raw);need(p.stats.complete_parse&&p.stats.duplicate_keys_rejected&&p.stats.all_unsafe_numeric_lexemes_preserved,"complete strict lossless JSON "+label);stats.push({path:label,...p.stats});return p.value;}
const receipt=parse(input.receipt,"complete117 original receipt");
identity(input.receipt,{bytes:446195,sha256:"a3a450e239a0df81a1dd6e6eff72fd8aee6cbaf66cebeec92c000a9e5d181a6d"},"complete117 receipt");
const receiptMap=new Map(receipt.files.map(x=>[x.original_path,x]));need(receiptMap.size===117,"complete117 unique original paths");
function received(name,raw){need(receiptMap.has(name),"original receipt member "+name);identity(raw,receiptMap.get(name).complete_original_identity,name);return parse(raw,name);}
const archive=received("complete-original-archive.json",input.archive);
const proof=received("complete-TAR-readback.json",input.proof);
const selected=received("complete-selected-file-readback.json",input.selected);
const zip=received("complete-ZIP-readback.json",input.zip);
const binding=received("complete-original-source-bindings.json",input.binding);
const sourceAdmission=received("source-admission/report.json",input.source_admission);
const sourcePins={
"archive_reader.py":{bytes:15761,sha256:"37bcf7e089eeceb4d165a2d6b191716f9920dac3fc3dff4ad6ce5c98b3127938"},
"receive.py":{bytes:46224,sha256:"079088a3ed0fefb4edb8e9437e8d34d257fdc2e45113d00316cca05efe8ad86f"},
"original-archive.py":{bytes:7736,sha256:"3928953490b883600ba72bf507a445a2b76fc4651207cc3bfe54eb1d3946272a"},
"cpython-tarfile.py":{bytes:106883,sha256:"5dd00cc68e88d9581551b1a457398c5b63d87ae1152fa03ef298743485d12cc8"}
};
for(const [name,wanted] of Object.entries(sourcePins)){identity(input.sources[name],wanted,name);if(name!=="cpython-tarfile.py")equal(sourceAdmission.complete_fixed_inputs["tools/original94_combined3439_report_receive_v1/"+name].identity,wanted,"original actual receiver source pin "+name);}
const reader=input.sources["archive_reader.py"],writer=input.sources["original-archive.py"],tarfile=input.sources["cpython-tarfile.py"];
for(const token of ["MAXIMUM_TAR_BYTES = 8589934592","member = tarfile.TarInfo(\"evidence/\" + row[\"path\"])","member.size = expected[\"bytes\"]","member.mode = mode","member.uid = member.gid = member.mtime = 0","member.uname = member.gname = \"\"","member.tobuf(tarfile.PAX_FORMAT, \"utf-8\", \"surrogateescape\")","actual_header == expected_header","observed == row[\"identity\"]","read_exact(stream, padding) == bytes(padding)","stream.read(1) == b\"\"","dict(bytes=length, sha256=digest.hexdigest()) == inflated"])need(reader.includes(token),"whole fixed receiver assertion "+token);
for(const token of ["member = tarfile.TarInfo(\"evidence/\" + name)","member.size = len(raw)","member.mode = fact[\"mode\"]","member.uid = member.gid = member.mtime = 0","member.uname = member.gname = \"\"","raw == original and identity(raw) == row[\"identity\"]","fact[\"stat\"] == row[\"physical\"]"])need(writer.includes(token),"whole original archiver source "+token);
for(const token of ['info["magic"] = POSIX_MAGIC','pax_headers[hname] = info[name]','self._create_header(info, USTAR_FORMAT, "ascii", "replace")','info["name"] = "././@PaxHeader"','records += bytes(str(p), "ascii") + b" " + keyword + b"=" + value + b"\\n"','has_device_fields = info.get("type") in (CHRTYPE, BLKTYPE)','devmajor = stn("", 8, encoding, errors)','devminor = stn("", 8, encoding, errors)','bytes("%06o\\0" % chksum, "ascii")'])need(tarfile.includes(token),"official complete CPython PAX writer contract "+token);
need(archive.complete_files.length===7817&&proof.original_file_count===7817&&proof.complete_original_files.length===7817&&proof.whole_payloads_read===7817,"all7817 complete regular member rows");
need(proof.schema==="heptatorch.original94-combined3439.complete-tar-readback.v1"&&proof.status==="PASS_COMPLETE_ORIGINAL_TAR_BYTES","exact original proof schema and status");
for(const key of ["all_headers_and_PAX_bytes_equal","all_payload_SHA256_equal","complete_TAR_EOF","complete_selected_independent_readbacks","uncompressed_identity_bound_by_fixed_complete_gzip"])need(proof[key]===true,"original receiver successful predicate "+key);
for(const key of ["compiler_executed","native_executed","original_failure_changed","original_qualification_recomputed","uncompressed_identity_previously_known"])need(proof[key]===false,"original receiver explicit boundary "+key);
need(proof.qualification==="HOLD"&&archive.qualification==="HOLD","original finite custody does not set global qualification");
const gzipPin={bytes:179420792,sha256:"d5ba64b8e4e32427959c7f369024ad79be898cc0bb29ae262cc4f29f67a219ca"};
equal(archive.archive,gzipPin,"original whole gzip from manifest");equal(proof.original_archive_identity,gzipPin,"TAR original archive identity");equal(proof.complete_gzip_identity,gzipPin,"complete gzip original identity");
const tarPin={bytes:885954560,sha256:"c3677bb31d634e3767acb64da1bce7bb22b481504cd22e0ea546fa179cc25ed5"};
equal(proof.complete_materialized_TAR_identity,tarPin,"recorded complete independently reread materialized TAR");
equal(zip.complete_members["complete-evidence.tar.gz"].identity,gzipPin,"original whole ZIP gzip member");
equal(zip.complete_members["complete-archive.json"].identity,receiptMap.get("complete-original-archive.json").complete_original_identity,"original whole ZIP manifest member");
function physical(p,size,label){equal(Object.keys(p).sort(),["st_ctime_ns","st_dev","st_ino","st_mode","st_mtime_ns","st_nlink","st_size"].sort(),"whole seven physical fields "+label);for(const [k,v] of Object.entries(p)){need((Number.isSafeInteger(v)&&v>=0)||(v&&typeof v==="object"&&Object.keys(v).length===1&&/^[0-9]+$/.test(v.exact_integer)),"exact integer physical "+label+"/"+k);}need((p.st_mode&61440)===32768&&p.st_nlink===1&&p.st_size===size,"ordinary exact complete materialized physical "+label);}
physical(proof.complete_materialized_TAR_physical,tarPin.bytes,"materialized TAR");
function canonical(s){return typeof s==="string"&&s.length>0&&!s.includes("\\")&&!s.includes("\0")&&!s.startsWith("/")&&!s.split("/").some(x=>!x||x==="."||x==="..");}
function asciiBytes(s){need(typeof s==="string"&&/^[\x00-\x7f]*$/.test(s),"fixed original ASCII metadata");return Uint8Array.from(s,c=>c.charCodeAt(0));}
function numberField(n,width){need(Number.isSafeInteger(n)&&n>=0&&n<8**(width-1),"exact original octal range");return asciiBytes(n.toString(8).padStart(width-1,"0")+"\0");}
function header(name,size,mode,type){
 need(name.length<=4096&&Number.isInteger(mode)&&mode>=0&&mode<=4095&&["0","x"].includes(type),"fixed regular/PAX header inputs");
 const b=new Uint8Array(512);b.set(asciiBytes(name).subarray(0,100),0);b.set(numberField(mode,8),100);b.set(numberField(0,8),108);b.set(numberField(0,8),116);b.set(numberField(size,12),124);b.set(numberField(0,12),136);b.fill(32,148,156);b[156]=type.charCodeAt(0);b.set(asciiBytes("ustar\0"+"00"),257);
 const sum=b.reduce((a,v)=>a+v,0);const checksum=asciiBytes(sum.toString(8).padStart(6,"0")+"\0 ");need(checksum.length===8,"canonical full checksum field");b.set(checksum,148);return b;
}
function concat(parts){const b=new Uint8Array(parts.reduce((n,p)=>n+p.length,0));let o=0;for(const p of parts){b.set(p,o);o+=p.length;}return b;}
function expectedHeader(path,size,mode){
 const name="evidence/"+path;need(/^[\x00-\x7f]+$/.test(name),"all actual original paths are ASCII");
 const regular=header(name,size,mode,"0");if(name.length<=100)return {bytes:regular,pax:false,pax_payload_bytes:0};
 const body="path="+name+"\n";let p=0;for(;;){const n=1+body.length+String(p).length;if(n===p)break;p=n;}
 const payload=asciiBytes(String(p)+" "+body);need(payload.length===p,"exact self-inclusive PAX path record size");
 const padded=new Uint8Array(Math.ceil(payload.length/512)*512);padded.set(payload);
 return {bytes:concat([header("././@PaxHeader",payload.length,0,"x"),padded,regular]),pax:true,pax_payload_bytes:payload.length};
}
function hex(bytes){let s="";for(const b of bytes)s+=b.toString(16).padStart(2,"0");return s;}
const summaries=[], names=[],allSelected=Object.keys(selected).sort(),proofSelected=Object.keys(proof.selected_complete_originals).sort();equal(allSelected,proofSelected,"entire selected100 path array");need(allSelected.length===100,"exact selected100 original members");
const selectedSet=new Set(allSelected);let cursor=0,headerBytes=0,payloadBytes=0,alignmentBytes=0,pax=0;let previous="";
for(let i=0;i<7817;i++){
 const row=archive.complete_files[i],actual=proof.complete_original_files[i];
 equal(Object.keys(row).sort(),["identity","mode","path","physical"].sort(),"complete original manifest row fields "+i);
 equal(Object.keys(actual).sort(),["alignment_bytes","archive_header_offset","complete_header_hex","next_offset","original_identity","original_mode","original_physical","path","payload_bytes","payload_offset"].sort(),"complete original TAR row fields "+i);
 need(canonical(row.path)&&row.path>previous,"all exact sorted original names "+i);previous=row.path;names.push(row.path);
 need(actual.path===row.path,"same original member order "+i);equal(actual.original_identity,row.identity,"whole original payload identity "+i);need(actual.original_mode===row.mode,"original mode "+i);equal(actual.original_physical,row.physical,"whole exact original physical "+i);physical(row.physical,row.identity.bytes,"original "+i);need((row.physical.st_mode&4095)===row.mode,"original file permission bits "+i);
 need(Number.isSafeInteger(row.identity.bytes)&&row.identity.bytes>=0&&row.identity.bytes<=8589934592&&/^[0-9a-f]{64}$/.test(row.identity.sha256),"whole original canonical payload identity "+i);
 const expected=expectedHeader(row.path,row.identity.bytes,row.mode);
 need(typeof actual.complete_header_hex==="string"&&actual.complete_header_hex===hex(expected.bytes),"every byte of actual ordinary/PAX header "+i);
 const padding=(512-row.identity.bytes%512)%512,next=cursor+expected.bytes.length+row.identity.bytes+padding;
 need(actual.archive_header_offset===cursor&&actual.payload_offset===cursor+expected.bytes.length&&actual.payload_bytes===row.identity.bytes&&actual.alignment_bytes===padding&&actual.next_offset===next,"complete exact header/payload/alignment intervals "+i);
 need(next<=8589934592-1024,"unchanged original8GiB complete TAR bound "+i);
 if(selectedSet.has(row.path)){equal(proof.selected_complete_originals[row.path],row.identity,"selected original whole SHA "+i);equal(selected[row.path].identity,row.identity,"full selected persisted readback identity "+i);need(selected[row.path].entire_original_TAR_member_bytes_equal===true,"selected original full-byte receipt "+i);const receivedRow=receiptMap.get("selected/"+row.path);need(!!receivedRow,"selected original full117 receipt member "+i);equal(receivedRow.complete_original_identity,row.identity,"same full selected original receipt identity "+i);}
 summaries.push([i,row.path,cursor,expected.bytes.length,U.digest(expected.bytes),actual.payload_offset,row.identity.bytes,row.identity.sha256,row.mode,padding,next,expected.pax?expected.pax_payload_bytes:0]);
 cursor=next;headerBytes+=expected.bytes.length;payloadBytes+=row.identity.bytes;alignmentBytes+=padding;if(expected.pax)pax++;
}
const total=Math.ceil((cursor+1024)/10240)*10240,end=total-cursor;
need(total===tarPin.bytes&&proof.exact_uncompressed_tar_bytes===total&&end>=1024&&proof.complete_zero_end_and_record_padding_bytes===end&&total<=8589934592,"complete exact final two zero records and10KiB physical EOF extent");
need(cursor===headerBytes+payloadBytes+alignmentBytes,"independent full record extent sum");
need(pax===4267&&7817-pax===3550,"complete actual PAX/regular population");
equal(proofSelected,names.filter(x=>selectedSet.has(x)),"selected original traversal order");
const sourceClauses=[
 {source:"archive_reader.py",clause:"all original payload bytes independently SHA256 read; same whole materialized TAR reopened and rehashed",raw_archive_bytes_replayed_here:false},
 {source:"original-archive.py",clause:"original full payloads and physical identities reread after archive creation; all members in sorted order",raw_archive_bytes_replayed_here:false},
 {source:"cpython-tarfile.py",clause:"complete official PAX and USTAR writer forms used to independently reconstruct every actual header byte",actual_runner_micro_version_inferred:false}
];
return {schema:"heptatorch.original94.complete-TAR-metadata-peer.v1",status:"PASS_ALL7817_FULL_HEADER_AND_CUSTODY_RECORDS",checks,complete_original_proof:U.identity(input.proof),complete_original_manifest:U.identity(input.archive),complete_sources:sourcePins,source_clauses:sourceClauses,complete_original_receipt:U.identity(input.receipt),complete_json_parser_stats:stats,member_count:7817,regular_only_members:3550,PAX_members:pax,selected_original_members:allSelected,selected_original_members_count:100,header_bytes:headerBytes,payload_bytes:payloadBytes,alignment_bytes:alignmentBytes,payload_end:cursor,complete_zero_end_and_record_padding_bytes:end,exact_uncompressed_tar_bytes:total,complete_recorded_materialized_TAR_identity:tarPin,complete_recorded_gzip_identity:gzipPin,complete_member_columns:["ordinal","path","archive_header_offset","complete_header_bytes","complete_header_sha256","payload_offset","payload_bytes","payload_sha256","original_mode","alignment_bytes","next_offset","PAX_path_record_bytes"],complete_member_rows:summaries,original_physicals_all_fields_and_unsafe_lexemes_equal:true,original_source_process_peer:{blob_sha:"6b3f2a3953216e39c448d943a85260e59092ccc3",bytes:2476457,sha256:"1ca75aaf0d468ebf6e73d1fd67022922bf2a769432690726ce0101d07724d1b5"},boundary:{actual_original_header_bytes_reconstructed_and_compared:true,raw_original_payload_bytes_read_here:false,raw_ZIP_gzip_TAR_downloaded_here:false,new_Python_execution:false,new_native_execution:false,new_Torch_execution:false,new_Owner_execution:false,original_TAR_reader_execution_repeated:false,actual_payload_SHA256_proof_is_bound_original_record:true,new3777_qualification:false,qualification:"HOLD"}};
}
function decodeGenerator64SourceReports(plan,U,codec,parse,onEvent){
const checks=[],need=(v,s)=>{if(!v)throw Error("Generator64 complete source reception: "+s);checks.push(s);};
need(plan.status==="PASS_COMPLETE_ORIGINAL_EXPORT_METADATA_ONLY"&&plan.manifest.files.length===11&&plan.streams.length===25&&plan.chunks===94,"fixed complete source export plan");
need(plan.raw_bytes===14349252&&plan.encoded_with_manifest===1329751&&plan.encoded_with_manifest<=4194304,"original full source byte budgets");
const streams=new Map(plan.streams.map(s=>[s.path+"#"+s.part,s])),reports=[];let decoded=0,total=0;
for(const f of plan.manifest.files){let whole="",offset=0;const parts=[];
for(const p of f.parts){const key=f.path+"#"+p.index,s=streams.get(key);need(s&&s.metadata.index===p.index&&s.metadata.start===offset,"exact next source part "+key);
onEvent({stage:"PART_ENTERED",path:f.path,index:p.index,expected_raw:p.identity,expected_compressed:p.compressed_identity});
const encoded=s.chunks.join("");need(encoded.length===p.encoded_characters,"complete original encoded extent "+key);
const compressed=codec.decodeBase64(encoded),ci=U.identity(compressed);need(ci.bytes===p.compressed_identity.bytes&&ci.sha256===p.compressed_identity.sha256,"entire compressed SHA and bytes "+key);
const bytes=codec.inflateZlib(compressed,p.identity.bytes);decoded++;const id=U.identity(bytes);need(id.bytes===p.identity.bytes&&id.sha256===p.identity.sha256,"whole inflated SHA and exact zlib EOF "+key);
const raw=codec.ascii(bytes);need(U.identity(raw).bytes===id.bytes&&U.identity(raw).sha256===id.sha256,"entire original ASCII JSON part "+key);
onEvent({stage:"PART_COMPLETE",path:f.path,index:p.index,complete_raw:raw,identity:id,compressed_identity:ci,base64_padding_and_bits_verified:true,zlib_extent_and_Adler32_verified:true});
whole+=raw;offset=p.end;parts.push({index:p.index,start:p.start,end:p.end,identity:id,compressed_identity:ci,chunks:s.chunks.length,encoded_characters:encoded.length});
}
const id=U.identity(whole);need(offset===f.identity.bytes&&id.bytes===f.identity.bytes&&id.sha256===f.identity.sha256,"entire original report SHA and EOF "+f.path);
const parsed=parse(whole);need(parsed.stats.complete_parse&&parsed.stats.duplicate_keys_rejected&&parsed.stats.all_unsafe_numeric_lexemes_preserved,"complete source report JSON "+f.path);
const row={path:f.path,identity:id,complete_original_physical:f.physical,parts,complete_JSON_parse:parsed.stats};
onEvent({stage:"FILE_COMPLETE",path:f.path,complete_raw:whole,receipt:row});reports.push(row);total+=id.bytes;
}
need(decoded===25&&reports.length===11&&total===14349252,"all25 original streams and11 complete reports");
return {schema:"heptatorch.main3908.generator64.complete-actual-source-report-receipt.v1",status:"PASS_ALL_ORIGINAL_SOURCE_REPORT_BYTES",original_run:50569940649,original_job:156039285540,complete_checks:checks,check_count:checks.length,original_streams_decoded:decoded,original_chunks:94,complete_report_files:reports,complete_raw_bytes:total,complete_encoded_characters:plan.encoded_characters,complete_encoded_including_manifest:plan.encoded_with_manifest,native_or_Torch_executed_here:false,actual_HIA_compiler_or_linker_executed_here:false,Generator131_numerically_qualified:false};
}

FIXED = __FIXED_LITERAL__
STAT_FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
VERSION_FIELDS=("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")
def snapshot(path):
 p=ordinary(path);s=p.lstat()
 need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"ordinary single-link input snapshot")
 return {k:getattr(s,k)for k in STAT_FIELDS}
def version(state):return ":".join(str(state[k])for k in VERSION_FIELDS)
def read_fixed(row):
 before=snapshot(row["path"])
 need(version(before)==row["version"],"exact fixed original input version")
 raw=read(row);after=snapshot(row["path"])
 need(before==after,"all nine complete input identity fields remain equal")
 return raw,before
def complete_decode(packed,expected):
 need(type(packed)is bytes and type(expected)is bytes,"complete byte streams only")
 decoder=zlib.decompressobj();decoded=decoder.decompress(packed,len(expected)+1)
 need(len(decoded)==len(expected)and decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,"complete one-member bounded zlib extent and EOF")
 need(decoder.flush()==b""and decoded==expected,"all original decoded bytes equal without transformation")
 need(int.from_bytes(packed[-4:],"big")==zlib.adler32(expected)&0xffffffff,"complete zlib Adler32 trailer")
 return pin(decoded)
def compress_checked(raw):
 raw.decode("utf-8","strict")
 packed=zlib.compress(raw,9)
 need(len(packed)<=len(raw)+65536,"bounded compressed output")
 need(complete_decode(packed,raw)==pin(raw),"full compression roundtrip")
 return packed
def validate_actual_report(raw,predicates_row):
 report=parse(raw)
 need(report["status"]=="PASS_TWO_COMPLETE_NATIVE_CONTRACTS_ON_EXACT_CURRENT_R54_C8FD"and report["full_domain"]==4608,"same completed original contract result")
 need(report["complete_predicates"]==ident(predicates_row),"entire 17MB predicates named by actual report")
 need([r["name"]for r in report["contracts"]]==["can_cast(ScalarType from_, ScalarType to) -> bool","promote_types(ScalarType type1, ScalarType type2) -> ScalarType"],"both original complete declarations")
 need([r["case"]for r in report["negative_gates"]]==["wrong_kind","another_declaration","another_native_image","missing_reference","execution_byte_change","truncated_build_archive","truncated_reference_archive","truncated_raw_Owner_archive"],"all original eight refusal records unchanged")
 need(report["native"]==dict(bytes=16773120,sha256="a49e2c93863ab5064ffb00fb79996594ba371b588fdf745559507254f618c0ef"),"same completed current native endpoint")
 need(report["source"]==dict(bytes=15712633,sha256="8dda68d14ba883b73ff82eb8d046def26385d5cf98b7e0b8fd6cbbbceb949395"),"same completed current source endpoint")
 need(all(report[k]is False for k in("Torch_executed","native_executed","production_registry_changed","canonical_runtime_promoted","global_counts_changed")),"original full gate scope remains unchanged")
 return report["status"]
def run():
 resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
 qraw=sys.stdin.buffer.read(16385);need(len(qraw)<=16384,"bounded complete request")
 q=parse(qraw);need(enc(q)==qraw,"entire canonical request without trailing data")
 need(type(q)is dict and set(q)=={"schema","controller","inputs","output","resource"},"closed exact archive request")
 code=sys.orig_argv[-1].encode();need(pin(code)==q["controller"],"entire frozen inline byte-only controller")
 need(q["schema"]==FIXED["schema"]and q["inputs"]==FIXED["inputs"]and q["output"]==FIXED["output"]and q["resource"]==FIXED["resource"],"fixed two original data inputs and independent output")
 need(len(q["inputs"])==2 and len({r["path"]for r in q["inputs"]})==2 and sum(r["bytes"]for r in q["inputs"])==17240932,"exact original full two-file population")
 start=time.monotonic();raws=[];before=[];packed=[]
 for row in q["inputs"]:
  data,state=read_fixed(row);raws.append(data);before.append(state)
 original_status=validate_actual_report(raws[1],q["inputs"][0])
 for data in raws:packed.append(compress_checked(data))
 prepublication=[]
 for row,data,state in zip(q["inputs"],raws,before):
  again,observed=read_fixed(row);need(again==data and observed==state,"every whole source byte and nine fields before publication");prepublication.append(observed)
 out=ordinary(q["output"]);need(out.parent.is_dir()and not out.exists(),"fresh independent output with existing parent");out.mkdir(mode=0o700)
 outputs=[];relations=[]
 for row,data,zdata in zip(q["inputs"],raws,packed):
  target=put(out/row["name"],zdata);written=read(target)
  need(written==zdata and complete_decode(written,data)==ident(row),"complete actual compressed artifact readback and full decoded equality")
  outputs.append(target);relations.append(dict(input=row,compressed=target,decoded=pin(data),all_original_bytes_equal=True,strict_UTF8=True,zlib_single_member=True,zlib_EOF=True,zlib_Adler32=True,no_trailing_or_unconsumed_bytes=True))
 final=[]
 for row,data,state in zip(q["inputs"],raws,before):
  again,observed=read_fixed(row);need(again==data and observed==state,"both complete original files unchanged after output publication");final.append(observed)
 relation=put(out/"COMPLETE_BYTE_RELATION.json",dict(schema="r54.c8fd.puretype-complete-contract-byte-relation.v1",inputs=q["inputs"],relations=relations,initial_identity=before,prepublication_identity=prepublication,final_identity=final,all_nine_fields_equal=True,whole_pre_and_post_reads=True,predicates_JSON_reparsed=False,original_qualification_recomputed=False))
 controller=put(out/"CONTROLLER.py",code);request=put(out/"REQUEST.json",qraw)
 for row in outputs+[relation,controller,request]:read(row)
 report=put(out/"REPORT.json",dict(schema="r54.c8fd.puretype-complete-contract-compression-result.v1",status="PASS_COMPLETE_CURRENT_CONTRACT_BYTES_COMPRESSED_ONLY",original_contract_status=original_status,inputs=q["inputs"],original_total_bytes=17240932,compressed_files=outputs,complete_byte_relation=relation,controller=controller,request=request,complete_initial_final_readback=True,all_compressed_streams_fully_decoded_equal=True,resource=q["resource"],observed=dict(elapsed_seconds=time.monotonic()-start,cpu_seconds=resource.getrusage(resource.RUSAGE_SELF).ru_utime+resource.getrusage(resource.RUSAGE_SELF).ru_stime,max_rss_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,nice=os.getpriority(os.PRIO_PROCESS,0),zlib_compile_version=zlib.ZLIB_VERSION,zlib_runtime_version=zlib.ZLIB_RUNTIME_VERSION),SOURCE_executed=False,model_executed=False,native_executed=False,Torch_executed=False,evidence_code_executed=False,qualification_changed=False,registry_changed=False))
 expected={"complete-contract-predicates.json.zlib","report.json.zlib","COMPLETE_BYTE_RELATION.json","CONTROLLER.py","REQUEST.json","REPORT.json"}
 need({p.name for p in out.iterdir()}==expected and all(p.is_file()and not p.is_symlink()for p in out.iterdir()),"exact six independent output files")
 for row in outputs+[relation,controller,request,report]:read(row)
 print(json.dumps(dict(status="PASS_COMPLETE_CURRENT_CONTRACT_BYTES_COMPRESSED_ONLY",report=report,compressed_files=outputs,input_count=2,whole_initial_final_identity_equal=True),sort_keys=True),flush=True)
if __name__=="__main__":run()

"""Strict logical-path adapter for the complete original parser-memo diagnostic.
All parsing, value comparisons, populations and negative controls execute in the
frozen diagnostic module. Only explicit file reads and new output writes adapt.
"""
import argparse,hashlib,json,os,resource,stat,sys,types
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):
 need(type(b)is bytes,"complete bytes");return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def bootstrap_read(p,expected=None):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute ordinary file")
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link input")
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  z=os.fstat(fd);c=p.lstat()
  need(all(getattr(a,k)==getattr(z,k)==getattr(c,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input")
 finally:os.close(fd)
 if expected is not None:need(pin(b)==ident(expected),"complete byte identity "+str(p))
 return b
def valid_row(row):
 need(type(row)is dict and {"path","bytes","sha256"}<=set(row)
      and type(row["path"])is str and Path(row["path"]).is_absolute()
      and ".."not in Path(row["path"]).parts and type(row["bytes"])is int and row["bytes"]>=0
      and type(row["sha256"])is str and len(row["sha256"])==64
      and all(c in"0123456789abcdef"for c in row["sha256"]),"complete strict file row")
 return dict(path=row["path"],**ident(row))
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,
      "same original strict isolated interpreter flags")
 resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
 ap=argparse.ArgumentParser();ap.add_argument("--request",required=True);ap.add_argument("--request-bytes",type=int,required=True);ap.add_argument("--request-sha256",required=True)
 args=ap.parse_args();request_row=valid_row(dict(path=args.request,bytes=args.request_bytes,sha256=args.request_sha256))
 request_raw=bootstrap_read(request_row["path"],request_row);q=json.loads(request_raw)
 need(q["schema"]=="r47.current47.parser-memo-diagnostic-request.v2"and q["ready"]is True
      and q["resource"]==dict(cpu_seconds=15,timeout_seconds=30,memory_max_bytes=536870912,nice=19)
      and q["run_physical_gate"]is False and q["run_models"]is False and q["run_native"]is False
      and q["run_HIA_compiler"]is False and q["full_SOURCE_admission"]is None,"unchanged complete parser-only scope and original budget")
 own_path=str(Path(__file__).absolute());adapter_row=valid_row(q["read_adapter"])
 need(adapter_row["path"]==own_path,"exact current read adapter")
 own_raw=bootstrap_read(own_path,adapter_row)
 alias_row=valid_row(q["read_aliases"]);alias_raw=bootstrap_read(alias_row["path"],alias_row);A=json.loads(alias_raw)
 need(A["schema"]=="r47.ai-current-static-complete-read-aliases.v1"
      and A["source_indices_unmodified"]is True and A["logical_paths_unmodified"]is True
      and A["full_SOURCE_admission"]is None and type(A["aliases"])is list,"entire frozen read-only logical alias graph")
 aliases={}
 for row in A["aliases"]:
  logical=valid_row(row["logical"]);actual=valid_row(row["actual"])
  need(row["complete_bytes_equal"]is True and ident(logical)==ident(actual)
       and logical["path"]not in aliases,"one complete byte-identical alias per logical path")
  aliases[logical["path"]]=dict(logical=logical,actual=actual)
 need(len(aliases)==566,"all original complete566 logical input aliases")
 root=Path("/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1")
 direct={}
 def add_direct(row):
  row=valid_row(row);p=Path(row["path"])
  need(p.parent==root and row["path"]not in aliases and row["path"]not in direct,"one explicit newly frozen control locator")
  direct[row["path"]]=row
 for row in(request_row,adapter_row,q["controller"]):add_direct(row)
 for name in("memo","memo_v1","whole_inverse","driver_whole_inverse"):add_direct(q["files"][name])
 need(ident(q["controller"])==dict(bytes=29331,sha256="d83602655c8d987d2fb1bfa60360ac266b447c381ab4122f40aaf82d6639da03"),"complete original diagnostic with only two inverse-binding edits")
 need(ident(q["files"]["memo"])==dict(bytes=16429,sha256="02a8bf87b91576eeb627c010cd4f93587a999612a49f499ef2fa5eeddc5c8609"),"one explicit14-byte complete-iterator compatibility adaptation")
 driver_raw=bootstrap_read(q["controller"]["path"],q["controller"])
 D=types.ModuleType("_entire_original_parser_memo_diagnostic");D.__file__=q["controller"]["path"]
 exec(compile(driver_raw,D.__file__,"exec",dont_inherit=True,optimize=0),D.__dict__)
 original_read,original_put=D.read,D.put
 output_root=Path(q["output"])
 need(output_root.is_absolute()and output_root.parent==root and not output_root.exists(),"new independent actual diagnostic directory")
 actual_inputs={r["actual"]["path"]for r in aliases.values()}|set(direct)|{alias_row["path"]}
 reads=[];pending=set();published={}
 def aliased_read(path,row=None):
  path=str(path)
  if path in pending:
   need(row is None,"only original put internal whole read accepts pending output")
   return original_read(path)
  if path in published:
   expected=published[path]
   need(row is None or ident(row)==ident(expected),"exact already-published output")
   return original_read(path,expected)
  need(row is not None and type(row)is dict and("path"not in row or row["path"]==path),"every input read retains its complete supplied identity")
  if path in direct:
   expected=direct[path];need(ident(row)==ident(expected),"exact new control identity")
   raw=original_read(path,expected);reads.append(dict(kind="new_control",logical=expected,actual=expected));return raw
  need(path in aliases,"unknown logical input refused")
  binding=aliases[path]
  need(ident(row)==ident(binding["logical"])==ident(binding["actual"]),"entire original logical and actual file pins equal")
  raw=original_read(binding["actual"]["path"],binding["actual"])
  reads.append(dict(kind="original_input",**binding));return raw
 def aliased_put(path,value):
  p=Path(path);name=str(p)
  need(p.is_absolute()and ".."not in p.parts and output_root in p.parents
       and name not in aliases and name not in actual_inputs and name not in pending and name not in published,
       "only new independent output files")
  pending.add(name)
  try:
   result=original_put(path,value);need(result["path"]==name,"exact original durable put locator")
   published[name]=dict(result);return result
  finally:pending.remove(name)
 saved_argv=sys.argv
 try:
  D.read,D.put=aliased_read,aliased_put
  sys.argv=[D.__file__,"--request",request_row["path"],"--request-bytes",str(request_row["bytes"]),"--request-sha256",request_row["sha256"]]
  D.main()
  need(original_read(alias_row["path"],alias_row)==alias_raw
       and original_read(own_path,adapter_row)==own_raw
       and original_read(request_row["path"],request_row)==request_raw,"whole adapter, request and alias graph unchanged")
  report_path=str(output_root/"REPORT.json");need(report_path in published,"original complete diagnostic emitted its actual report")
  result=json.loads(aliased_read(report_path,published[report_path]))
  need(result["status"]=="PASS_ORIGINAL_PARSER_MEMO_CONTROLS_ONLY"
       and result["actual_sources"]==result["original_reference_parses"]==result["original_scoped_misses"]==65
       and result["exact_full_value_hits"]==130 and result["full_SOURCE_admission"]is None,"only actual complete original parser diagnostic qualification")
  audit=aliased_put(output_root/"COMPLETE_READ_ALIAS_AUDIT.json",
    dict(schema="r47.ai-original-parser-memo-complete-read-alias-audit.v1",alias_graph=alias_row,
         complete_aliases=len(aliases),ordered_actual_reads=reads,new_control_inputs=direct,
         all_original_inputs_use_original_strict_read=True,unknown_inputs_rejected=True,
         logical_index_and_map_bytes_unmodified=True,original_diagnostic_controller=q["controller"],
         original_complete65_and_all28_controls_executed=True,original_report=published[report_path],
         interpreter=dict(version=sys.version,implementation=sys.implementation.name,cache_tag=sys.implementation.cache_tag),
         standalone_diagnostic_not_shared_replay_proof=True,full_SOURCE_admission=None))
  print(json.dumps(dict(alias_audit=audit),sort_keys=True),flush=True)
 finally:
  D.read=original_read;D.put=original_put;sys.argv=saved_argv
if __name__=="__main__":main()

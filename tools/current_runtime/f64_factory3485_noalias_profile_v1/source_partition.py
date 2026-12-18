"""Reconstruct the exact final3485 dense source partition without executing native code."""
import argparse
from contextlib import contextmanager
import hashlib,importlib.machinery,importlib.util,json,re,stat,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE="e48c4e1a0b19e42a98ac541ee863c3770221a0101f3f802d7306eddc5113a24d"
PINS={
 "basis/build_portable.py":"46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71",
 "basis/partition_portable.py":"b82846dd36ffb9d6891e6da69fd97288efcbe11706a5f69f86f8f381ca5b5da9",
 "basis/rng03.hepta":"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865",
 "basis/owners.hepta":"7270186475f7cabcf7ebd35d70b7a17f47e1d7335cc50fb9e5d72da04ece3806"}
def need(value,message):
 if not value:raise ValueError("final3485 dense source partition: "+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def identity(raw):return dict(bytes=len(raw),sha256=sha(raw))
def source_paths():return [Path(__file__).resolve(),*[HERE/n for n in PINS]]
def read(path,expected=None,bind=None):
 path=Path(path);a=path.lstat();fields=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
 need(path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"canonical single regular source")
 raw=path.read_bytes();z=path.lstat()
 need(all(getattr(a,k)==getattr(z,k) for k in fields),"stable entire source read")
 need(expected is None or sha(raw)==expected,"entire expected source bytes")
 if bind is not None:need(bind(path,expected)==raw,"caller and physical whole source agree")
 return raw,dict(path=str(path),**identity(raw),physical={k:getattr(z,k) for k in fields})
@contextmanager
def bound_imports(bind):
 original=importlib.util.spec_from_file_location
 class Loader(importlib.machinery.SourceFileLoader):
  def get_code(self,fullname):
   path=Path(self.path);name=path.relative_to(HERE).as_posix()
   need(name=="basis/build_portable.py","only the original partitioner's single explicit module import")
   raw,_=read(path,PINS[name],bind)
   return compile(raw,str(path),"exec",dont_inherit=True,optimize=0)
 def source_spec(name,location=None,*args,**kwargs):
  need(location is not None and "loader" not in kwargs,"explicit fixed source import")
  path=Path(location);need(path==HERE/"basis/build_portable.py","whole original builder path")
  return original(name,location,*args,loader=Loader(name,str(path)),**kwargs)
 importlib.util.spec_from_file_location=source_spec
 try:yield
 finally:importlib.util.spec_from_file_location=original
def reconstruct(source,prefix,bind=None):
 need(__debug__ and not sys.flags.optimize,"all original source assertions enabled")
 need(type(source) is bytes and len(source)==11598882 and sha(source)==SOURCE,"entire final3485 source subject")
 need(type(prefix) is str and re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*",prefix),"whole module prefix")
 before={str(p):read(p,PINS.get(p.relative_to(HERE).as_posix()),bind)[1] for p in source_paths()}
 partition_raw,_=read(HERE/"basis/partition_portable.py",PINS["basis/partition_portable.py"],bind)
 partition=types.ModuleType("final3485_unchanged_dense_partition");partition.__file__=str(HERE/"basis/partition_portable.py")
 sys.modules[partition.__name__]=partition
 with bound_imports(bind):exec(compile(partition_raw,partition.__file__,"exec",dont_inherit=True,optimize=0),partition.__dict__)
 builder=partition.build
 rng,_=read(HERE/"basis/rng03.hepta",builder.SUPPORT["rng03"],bind)
 owners,_=read(HERE/"basis/owners.hepta",builder.SUPPORT["owners"],bind)
 units=partition.partition(source,rng,owners,prefix)
 parsed=builder.parse_source(source);need(parsed["functions"]==3485,"complete final function population")
 need(len(units)==30 and len(set(name for name,_ in units))==30,"complete deterministic thirty-unit partition")
 need(units[0]==("rng03",rng) and units[-1]==("owners",owners),"both whole original support modules")
 combined={};rows=[]
 for name,raw in units:
  part=builder.parse_source(raw,unit=True)
  if name not in builder.SUPPORT:
   need(not (set(combined)&set(part["definitions"])),"no duplicated complete core bodies")
   combined.update(part["definitions"])
  rows.append(dict(name=name,**identity(raw),functions=part["functions"],blocks=part["blocks"],
   instructions=part["instructions"],signatures=len(part["signatures"])))
 need(combined==parsed["definitions"],"every original aggregate body reconstructed byte-exact once")
 after={str(p):read(p,PINS.get(p.relative_to(HERE).as_posix()),bind)[1] for p in source_paths()}
 need(before==after,"all original helper and support bytes and physical identities unchanged")
 report=dict(schema="heptatorch.final3485.dense-source-partition.v1",
  status="PASS_COMPLETE_FINAL3485_DENSE_SOURCE_PARTITION_ONLY",source=identity(source),
  functions=3485,units=30,prefix=prefix,source_units=rows,
  partitioner_sha256=PINS["basis/partition_portable.py"],parser_sha256=PINS["basis/build_portable.py"],
  complete_core_bodies_matched=3485,all_unit_sources_reconstructed_byte_exact=True,
  unit_limits={k:builder.LIMITS[k] for k in ("source_bytes","functions","instructions","blocks","blocks_per_function","parameters","results")},
  whole_inputs_before=before,whole_inputs_after=after,all_inputs_unchanged=True,
  compiler_executed=False,native_execution_performed=False,actual_cold_build_admitted=False,
  original35_numerically_qualified=False,full_pytorch_rewrite_complete=False)
 return units,report
def main():
 p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 p.add_argument("--source",type=Path,required=True);p.add_argument("--prefix",required=True);p.add_argument("--output",type=Path,required=True)
 args=p.parse_args();need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated source-only process")
 source,before=read(args.source,SOURCE)
 units,report=reconstruct(source,args.prefix)
 _,after=read(args.source,SOURCE);need(before==after,"entire aggregate physically unchanged")
 need(args.output.is_absolute() and not args.output.exists(),"new absolute partition output")
 args.output.mkdir(parents=True);(args.output/"units").mkdir()
 for name,raw in units:
  p=args.output/"units"/(name+".hepta");p.write_bytes(raw);p.chmod(0o644);need(p.read_bytes()==raw,"complete produced unit readback")
 report["aggregate_input_before"]=before;report["aggregate_input_after"]=after
 path=args.output/"report.json";raw=encoded(report);path.write_bytes(raw);path.chmod(0o644);need(path.read_bytes()==raw,"entire report readback")
 print(json.dumps(dict(status=report["status"],functions=3485,units=30,report=identity(raw)),sort_keys=True))
if __name__=="__main__":main()

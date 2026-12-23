#!/usr/bin/env python3
"""Apply or reverse only the fixed complex rank-N construction and public Tensor version connections."""
import argparse,ast,hashlib,json,os,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
CLOSURE_PIN={'bytes': 2320, 'sha256': 'c421e214f937e210c5a298193371f4c817532150c747dca56d24b5beb618afb6'}
BEFORE_PIN={'bytes': 1786, 'sha256': '0335573c6b8198f0ad2ae5c5d336ecdb7f57c5f984c6cc611b2fc2e165a005da'}
AFTER_PIN={'bytes': 1786, 'sha256': '97405fd028e4181a38315144e08fde7e649e43198bdb8f3e4a8569d1daf4287c'}
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def need(value,message):
 if not value:raise AssertionError(message)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def encode(value):return(json.dumps(value,indent=2,sort_keys=True)+"\n").encode()
def read(path,watched,expected=None):
 first=path.lstat();need(stat.S_ISREG(first.st_mode)and first.st_nlink==1,"one regular input inode")
 with path.open("rb")as stream:
  opened=os.fstat(stream.fileno());need(all(getattr(first,k)==getattr(opened,k)for k in FIELDS),"opened inode identity")
  raw=stream.read();last=os.fstat(stream.fileno())
 physical={k:str(getattr(last,k))for k in FIELDS}
 need(physical=={k:str(getattr(first,k))for k in FIELDS}=={k:str(getattr(path.lstat(),k))for k in FIELDS},"stable full input read")
 record={**pin(raw),"physical":physical};need(str(path)not in watched or watched[str(path)]==record,"input byte and physical identity")
 if expected is not None:need(pin(raw)==expected,"exact fixed input: "+str(path))
 watched[str(path)]=record;return raw
def put(path,raw,mode=0o600):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as stream:stream.write(raw);stream.flush();os.fsync(stream.fileno())
 path.chmod(mode);need(path.read_bytes()==raw,"complete output readback")
def transform(raw,changes,reverse):
 text=raw.decode();sequence=list(reversed(changes))if reverse else changes
 for change in sequence:
  before,after=(change["after"],change["before"])if reverse else(change["before"],change["after"])
  need(text.count(before)==change["count"],"complete exact patch context");text=text.replace(before,after)
 result=text.encode();ast.parse(result);return result
def main():
 parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 parser.add_argument("--basis",type=Path,required=True,help="Complete fixed 14-module heptatorch directory")
 parser.add_argument("--output",type=Path,required=True,help="Fresh parent directory for heptatorch/")
 parser.add_argument("--reverse",action="store_true");args=parser.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"unoptimized python -I -S -B")
 need(args.basis.is_absolute()and args.output.is_absolute(),"absolute paths")
 basis,output=args.basis.resolve(strict=True),args.output.absolute();need(not output.exists(),"fresh output")
 watched={};read(Path(__file__).resolve(),watched)
 closure=json.loads(read(HERE/"SOURCE-CLOSURE.json",watched,CLOSURE_PIN))
 before=json.loads(read(HERE/"before-index.json",watched,BEFORE_PIN));after=json.loads(read(HERE/"after-index.json",watched,AFTER_PIN))
 expected,target=(after,before)if args.reverse else(before,after)
 need(len(expected)==14 and set(p.name for p in basis.iterdir())==set(expected),"complete fixed 14-module set")
 sources={name:read(basis/name,watched,item)for name,item in expected.items()};results=dict(sources)
 for name,changes in closure["module_changes"].items():
  results[name]=transform(sources[name],changes,args.reverse)
  need(transform(results[name],changes,not args.reverse)==sources[name],"complete original changed-module byte inverse")
 need({name:pin(raw)for name,raw in results.items()}==target,"all 14 output module pins")
 need(all(results[name]==sources[name]for name in sources if name not in closure["module_changes"]),"other 12 modules byte-identical")
 output.mkdir(mode=0o700);put(output/"inputs-before.json",encode(watched))
 for name,raw in results.items():put(output/"heptatorch"/name,raw,stat.S_IMODE((basis/name).stat().st_mode))
 for path in list(watched):read(Path(path),watched)
 put(output/"inputs-after.json",encode(watched))
 report={"schema":"heptatorch.public-complex-version-joint-source-only.r43.v1","status":"PASS_SOURCE_ONLY","reverse":args.reverse,"basis":str(basis),"client":target,
 "changed_modules":sorted(closure["module_changes"]),"other_12_module_bytes_unchanged":True,"full_changed_module_byte_inverse":True,"all_input_bytes_and_nine_fields_unchanged":True,
 "existing_public_backward_ack_mode_partition_and_inspection_preserved":True,"native_runtime_qualification_performed":False,"inputs":pin((output/"inputs-after.json").read_bytes()),"source_closure":CLOSURE_PIN}
 put(output/"report.json",encode(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()

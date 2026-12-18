#!/usr/bin/env python3
"""Read the complete fixed double3395 source; execute no tensor producer."""
import argparse,gzip,hashlib,importlib.util,json,re,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE=dict(bytes=11117974,sha256="efe1f0747ae8223b0b98a2b7accd47dbc3d7654c1535300d4c64bbbca0087890")
NATIVE=dict(bytes=12525568,sha256="692ed27aea184b9ca3666d503ae72d0df2c34fd1166411837fb725ff993e10c3")
PARSER={"bytes":12760,"sha256":"2467cc360b9178e007b9929939b05657cc16ac5bb6a3c15efa0c56d9c812aa51"}
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 p=Path(path);before=p.lstat();need(stat.S_ISREG(before.st_mode) and not p.is_symlink(),"ordinary whole input")
 raw=p.read_bytes();after=p.lstat()
 fields=("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")
 need(len(raw)==before.st_size and all(getattr(before,k)==getattr(after,k) for k in fields),"complete stable input")
 return raw,dict(path=str(p.resolve()),**{k:getattr(before,k) for k in fields},**pin(raw))
def save(path,value):
 raw=(json.dumps(value,sort_keys=True,indent=2)+"\n").encode()
 with path.open("xb") as f:f.write(raw)
 return pin(raw)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated read-only source audit")
 p=argparse.ArgumentParser(allow_abbrev=False)
 p.add_argument("--source",type=Path,required=True);p.add_argument("--native",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
 a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 raw,source_physical=read(a.source);elf,native_physical=read(a.native)
 need(pin(raw)==SOURCE and pin(elf)==NATIVE,"exact actual selected candidate source and ELF")
 parser,parser_physical=read(HERE/"basis-call-checker.py");need(pin(parser)==PARSER,"entire frozen original function parser module")
 spec=importlib.util.spec_from_file_location("fixed_double3395_call_checker",HERE/"basis-call-checker.py")
 mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
 functions=mod.functions(raw.decode());need(len(functions)==3395,"all complete3395 function bodies")
 calls={name:sorted(set(re.findall(r'\{"function":"([^"]+)"\}',body))) for name,body in functions.items()}
 roots=["matmul","command_argument","ranknf64double_inner","ranknf64double_inner_node"]
 need(all(name in functions for name in roots),"all actual public forward and admission roots")
 selected=set();pending=list(roots);external=set()
 while pending:
  name=pending.pop()
  if name in selected:continue
  need(name in functions,"complete internal function closure");selected.add(name)
  for child in calls[name]:
   if child in functions:pending.append(child)
   else:external.add(child)
 extra={name for name in functions if "matmul" in name.lower() or "ranknf64double" in name or name in ("backward","f64ad_backward","dtype_original_backward_execute","gradient_get_public","partial_backward","backward_partial","tensor_row_release","stridedchain2414_incoming_valid","ranknmmad3128_backward")}
 selected.update(extra)
 entries={name:dict(identity=pin(functions[name].encode()),body=functions[name],calls=calls[name]) for name in sorted(selected)}
 census={name:dict(identity=pin(body.encode()),calls=calls[name]) for name,body in sorted(functions.items())}
 evidence=dict(schema="heptatorch.lowrank-double3395.complete-source-audit.v1",source=SOURCE,native=NATIVE,
   roots=roots,root_closure_plus_explicit_math_and_lifetime_functions=entries,entire_function_census=census,
   external_calls_from_root_closure=sorted(external),complete_function_count=len(functions),
   source_physical=source_physical,native_physical=native_physical,parser_physical=parser_physical,
   original_parser_module=PARSER,native_executed=False,Torch_executed=False,numerically_qualified=False)
 evidence_raw=(json.dumps(evidence,sort_keys=True,indent=2)+"\n").encode()
 with (a.output/"complete-source-audit.json").open("xb") as f:f.write(evidence_raw)
 zipped=gzip.compress(evidence_raw,compresslevel=9,mtime=0)
 with (a.output/"complete-source-audit.json.gz").open("xb") as f:f.write(zipped)
 need(gzip.decompress(zipped)==evidence_raw,"complete gzip roundtrip")
 after_source,after_source_physical=read(a.source);after_native,after_native_physical=read(a.native)
 after_parser,after_parser_physical=read(HERE/"basis-call-checker.py")
 need(after_source==raw and after_source_physical==source_physical and after_native==elf and after_native_physical==native_physical
   and after_parser==parser and after_parser_physical==parser_physical,"all complete inputs and physical identities unchanged")
 result=dict(schema="heptatorch.lowrank-double3395.source-audit-result.v1",status="PASS_COMPLETE_SOURCE_AUDIT_ONLY",
    source=SOURCE,native=NATIVE,complete_functions=3395,selected_whole_functions=len(entries),
    complete_evidence=pin(evidence_raw),gzip=pin(zipped),original_parser_module=PARSER,
    all_inputs_unchanged=True,native_executed=False,Torch_executed=False,numerically_qualified=False)
 save(a.output/"report.json",result)
 print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()

#!/usr/bin/env python3
"""Diagnose the pinned compiler's per-function SSA slot capacity before native compilation."""
import argparse,hashlib,importlib.util,json,re,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
LIMIT=2047
NAME=rb"[A-Za-z_][A-Za-z_0-9]*"
TYPED=re.compile(rb"("+NAME+rb"):("+NAME+rb")")
HEADER=re.compile(rb"fn "+NAME+rb"\(([^\n]*)\) -> \([^\n]*\) effects\([^\n]*\) entry\("+NAME+rb"\)\n")
BLOCK=re.compile(rb"block "+NAME+rb"\(([^\n]*)\)")
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def highest_slot(body):
 """Count named typed declarations, excluding instruction attributes and operand uses."""
 head=HEADER.match(body);need(head is not None,"complete defined typed HIA function required")
 names=set()
 def add(raw):
  if not raw:return
  for part in raw.split(b","):
   m=TYPED.fullmatch(part.strip());need(m is not None,"unsupported typed declaration spelling")
   name,kind=m.groups()
   names.add(name)
 add(head[1])
 for line in body[head.end():].splitlines():
  if line.startswith(b"block "):
   m=BLOCK.fullmatch(line);need(m is not None,"complete block declaration required");add(m[1])
  elif line.startswith(b"  ") and b" = " in line:
   lhs=line.split(b" = ",1)[0].strip()
   if lhs==b"_":continue
   if lhs.startswith(b"("):need(lhs.endswith(b")"),"complete multi-result declaration");lhs=lhs[1:-1]
   add(lhs)
 return max(0,len(names)-1)
def inspect_source(raw,parser,unit=False):
 parsed=parser.parse_source(raw,unit=unit)
 rows=[dict(function=name,source=pin(body),highest_ssa_slot=highest_slot(body)) for name,body in parsed["definitions"].items()]
 return rows
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"use Python -I -S -B")
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--source",type=Path,required=True);p.add_argument("--unit",action="store_true");p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 index_raw=(HERE/"source-index.json").read_bytes();index=json.loads(index_raw)
 need(set(x.name for x in HERE.iterdir())==set(index["files"])|{"source-index.json"},"complete source checker package")
 for name,want in index["files"].items():need(pin((HERE/name).read_bytes())==want,"entire checker dependency: "+name)
 profile=json.loads((HERE/"profile.json").read_bytes());need(profile["unchanged_per_unit_limits"]["highest_ssa_slot"]==LIMIT,"original primary compiler bound")
 path=HERE/"basis-build.py";sp=importlib.util.spec_from_file_location("ssa_slots_original_envelope",path);parser=importlib.util.module_from_spec(sp);sp.loader.exec_module(parser)
 raw=a.source.read_bytes();rows=inspect_source(raw,parser,a.unit);violations=[r for r in rows if r["highest_ssa_slot"]>LIMIT]
 result=dict(schema="heptatorch.fixed-compiler-ssa-capacity.r139.v1",status="FAIL_SSA_SLOT_LIMIT" if violations else "PASS_SSA_SLOT_LIMIT",source=pin(raw),functions=len(rows),maximum_highest_ssa_slot=max(r["highest_ssa_slot"] for r in rows),limit=LIMIT,violations=violations,source_index=pin(index_raw),compiler_sha256=profile["compiler"]["executable_sha256"],native_compilation_executed=False,full_pytorch_rewrite_complete=False)
 need(a.source.read_bytes()==raw,"complete source unchanged during inspection")
 for name,want in index["files"].items():need(pin((HERE/name).read_bytes())==want,"entire checker dependency unchanged")
 need((HERE/"source-index.json").read_bytes()==index_raw,"source index unchanged")
 with a.output.open("x") as f:f.write(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n")
 print(json.dumps(result),flush=True);raise SystemExit(int(bool(violations)))
if __name__=="__main__":main()

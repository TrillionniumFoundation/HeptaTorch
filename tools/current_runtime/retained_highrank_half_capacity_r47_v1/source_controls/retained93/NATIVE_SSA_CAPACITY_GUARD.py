"""Supplement original64/14 with the fixed compiler's SSA capacity; never execute native."""
import hashlib,json,re,types
from pathlib import Path
CHECKER={"bytes":3762,"sha256":"512b3ae595821ba00ad3229407495352390ae18e96e29189baa057a95fdedae7"}
PROFILE={"bytes":12361,"sha256":"c09ea156d0c5f52c4e71ed2dd8d5457acb34339575b174fcb8ca993d633bbcd3"}
COMPILER="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LIMIT=2047
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def declaration_inventory(body):
 lines=body.splitlines();need(lines and lines[0].startswith(b"fn ")and lines[-1]==b"end","whole defined function")
 names={};occurrences=0
 def add(raw):
  nonlocal occurrences
  if not raw:return
  for token in raw.split(b","):
   pair=token.strip().split(b":");need(len(pair)==2 and all(re.fullmatch(rb"[A-Za-z_][A-Za-z_0-9]*",x)for x in pair),"typed declaration only")
   name,kind=pair;names.setdefault(name,set()).add(kind);occurrences+=1
 head=lines[0];left=head.index(b"(");right=head.index(b") ->",left);add(head[left+1:right])
 for line in lines[1:-1]:
  if line.startswith(b"block "):
   left=line.index(b"(");need(line.endswith(b")"),"complete block parameter list");add(line[left+1:-1])
  elif line.startswith(b"  ")and b" = "in line:
   lhs=line.partition(b" = ")[0].strip()
   if lhs==b"_":continue
   if lhs.startswith(b"("):need(lhs.endswith(b")"),"complete tuple result");lhs=lhs[1:-1]
   add(lhs)
 return {"distinct_names":len(names),"highest_slot":max(0,len(names)-1),"declaration_occurrences":occurrences,
  "names_with_multiple_declared_types":{n.decode():sorted(t.decode()for t in ts)for n,ts in sorted(names.items())if len(ts)>1}}


def verify(builder,runtime_raw,units,checker_raw,profile_raw):
 need(pin(checker_raw)==CHECKER and pin(profile_raw)==PROFILE,"whole original SSA checker/profile")
 profile=json.loads(profile_raw)
 need(profile["compiler"]["executable_sha256"]==COMPILER and profile["unchanged_per_unit_limits"]["highest_ssa_slot"]==LIMIT,"same original compiler and unchanged SSA limit")
 original=types.ModuleType("frozen_original_ssa_capacity_checker")
 original.__file__=str(Path(__file__).with_name("SSA_CHECK.original.py"))
 exec(compile(checker_raw,original.__file__,"exec"),original.__dict__)
 need(original.LIMIT==LIMIT,"original checker limit")
 rows=[];unit_names=set()
 def collect(scope,unit_name,parsed):
  for name,body in parsed["definitions"].items():
   independent=declaration_inventory(body);actual=original.highest_slot(body)
   need(independent["highest_slot"]==actual,"independent declarations equal original SSA checker: "+name)
   rows.append(dict(scope=scope,unit=unit_name,function=name,source=pin(body),**independent))
 aggregate=builder.parse_source(runtime_raw)
 collect("aggregate",None,aggregate)
 for entry,raw,parsed in units:
  name=entry["name"];need(name not in unit_names,"unique original unit");unit_names.add(name)
  full=builder.parse_source(raw,unit=True)
  need(full["definitions"]==parsed["definitions"],"whole original unit parse")
  collect("unit",name,full)
 need(len(units)==len(unit_names)==64,"all original 64 units")
 violations=[row for row in rows if row["highest_slot"]>LIMIT]
 return dict(schema="r47.original-native-ssa-capacity-supplement.v1",
  status="FAIL_ORIGINAL_NATIVE_SSA_CAPACITY" if violations else "PASS_ORIGINAL_NATIVE_SSA_CAPACITY",
  compiler_sha256=COMPILER,limit_highest_slot=LIMIT,original_checker=CHECKER,original_profile=PROFILE,
  runtime=pin(runtime_raw),aggregate_functions=len(aggregate["definitions"]),units=len(unit_names),
  unit_function_instances=sum(row["scope"]=="unit" for row in rows),
  maximum_highest_slot=max(row["highest_slot"] for row in rows),
  all_original_checker_and_independent_counts_equal=True,original14limits_unchanged=True,
  all_declared_names_counted_including_multi_results=True,rows=rows,violations=violations,
  compiler_executed=False,native_executed=False)

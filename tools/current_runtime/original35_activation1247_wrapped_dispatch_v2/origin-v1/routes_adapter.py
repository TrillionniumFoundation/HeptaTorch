#!/usr/bin/env python3
"""Exact old route-proof derivation for the registered140/141 outer command."""
import ast,hashlib,json,types
from pathlib import Path
SOURCE="241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6"
ORIGINAL_ROUTES="75cffaf9d44a16b22e582a5141d74d86f995f5c4dd3d48cc77d3298bb5d834f9"
WRAPPER="7d16fb215fa2acaa8e6eca8186a1605934b8b5c22e1cd91e1ef158477c7e558e"
PUBLIC_COUNT="c8ae50b421c06628547930e8d99b0cb02a099923bfc7a98f00563b6353371621"
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def segments(raw):
 tree=ast.parse(raw);return {n.name:ast.get_source_segment(raw.decode(),n)for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
def adaptation(raw):
 need(sha(raw)==ORIGINAL_ROUTES,"complete frozen original route checker")
 original=segments(raw);old=original["command_guard"]
 need(old.count("native_parameterized_leaky_unary")==3,"all three exact original unary target predicates")
 prefix='''    actual_map = actual
    need(type(actual_map) is dict and "command" in actual_map
         and "softmin_protocol_previous_command" in actual_map,
         'entire current command and retained complete predecessor')
    wrapper = actual_map["command"]
    need(sha(wrapper) == "7d16fb215fa2acaa8e6eca8186a1605934b8b5c22e1cd91e1ef158477c7e558e",
         'complete fixed read-only140/141 wrapper body')
    entry_label, outer = blocks(wrapper)
    need(entry_label == "start" and set(outer) == {"start","mode","targeted","grad","previous"},
         'complete outer dispatch block inventory')
    need(outer["start"]["lines"][0] == '  v6:u64 = call(v0,v3) {"function":"getr"}\\n',
         'one original full-width opcode read')
    mode_guard = partition_guard(outer["start"]["lines"][1:-1], "v6", "v8", lambda op: op == 140)
    grad_guard = partition_guard(outer["targeted"]["lines"][:-1], "v21", "v23", lambda op: op == 141)
    args = tuple(("argument", i) for i in range(6))
    representatives = sorted(set(mode_guard["comparison_partition_representatives"]
                                 + grad_guard["comparison_partition_representatives"]
                                 + list(range(0, 143))))
    paths = []
    for opcode in representatives:
        def reader(target, operands):
            if target != "getr": return False, None
            need(operands == (args[0], args[3]), "outer wrapper reads only original request opcode")
            return True, opcode
        target, operands, path = trace(wrapper, args, reader)
        expected = ("native_softmin_protocol_mode_command" if opcode == 140 else
                    "native_softmin_protocol_targeted_command" if opcode == 141 else
                    "softmin_protocol_previous_command")
        need(target == expected and target in actual_map, "exact registered branch or prior command")
        need(operands == (args[:5] if opcode in (140,141) else args),
             "all original arguments, including request extent, retain exact order")
        paths.append(dict(opcode=opcode,target=target,arguments=repr(operands),path=path))
    alias = actual_map["softmin_protocol_previous_command"]
    before = b"fn softmin_protocol_previous_command("
    after = b"fn command("
    need(alias.startswith(before) and alias.count(before) == 1 and after not in alias,
         "complete single predecessor function alias")
    actual = alias.replace(before, after, 1)
    need(actual.replace(after,before,1) == alias, "entire predecessor alias byte inverse")
'''
 changed=old.replace("native_parameterized_leaky_unary","native_parameterized_elu_unary")
 need(changed.count("    _, new = blocks(actual); _, old = blocks(canonical)") == 1,"one guard opening")
 changed=changed.replace("    _, new = blocks(actual); _, old = blocks(canonical)",prefix+"    _, new = blocks(actual); _, old = blocks(canonical)",1)
 need(changed.count("    return guard") == 1,"one original return")
 changed=changed.replace("    return guard",'''    guard.update(outer_wrapper_sha256=sha(wrapper),
                 retained_predecessor_sha256=sha(alias),
                 outer_complete_u64_guards=[mode_guard,grad_guard],
                 outer_dispatch_paths=paths,
                 excluded_new_registered_opcodes=[140,141],
                 original_command_body_proved_after_complete_readonly_wrapper=True)
    return guard''',1)
 old_prove=original["prove_routes"]
 new_prove=old_prove.replace("'getr','getw','dptr','scalar_peek_public','scalar_peek_resolved','so_uget'","'getr','getw','dptr','scalar_peek_resolved','so_uget'")
 need(new_prove!=old_prove,"one public-count domain exception, all other helper equality preserved")
 a="    entry=entry_guard(actual['entry'],historical['entry'])"
 b='''    count_body = actual["native_softmin_protocol_public_count"]
    need(sha(count_body) == "c8ae50b421c06628547930e8d99b0cb02a099923bfc7a98f00563b6353371621",
         "entire fixed read-only public-reference count decoder")
    new_count = (b'  peek_public_count:u64 = call(v84) {"function":"native_softmin_protocol_public_count"}\\n'
                 b'  v85:u64 = const() {"value":0}\\n'
                 b'  v86:bool = compare.eq(peek_public_count,v85)\\n')
    old_count = (b'  v85:u64 = const() {"value":1}\\n'
                 b'  v86:bool = compare.ne(v84,v85)\\n')
    peek = actual["scalar_peek_public"]
    need(peek.count(new_count) == 1 and old_count not in peek
         and peek.replace(new_count,old_count,1) == historical["scalar_peek_public"],
         "whole original public lookup inverse, only declared count decoding changes")
    def actual_count(word):
        block, rows = blocks(count_body); incoming = (word,)
        for step in range(8):
            row = rows[block]; need(len(row["params"]) == len(incoming), "count decoder exact arity")
            values = dict(zip(row["params"], incoming))
            for pos,line in enumerate(row["lines"]):
                returned = re.fullmatch(r'  ret\\(([A-Za-z_][A-Za-z0-9_]*)\\)\\n', line)
                if returned:
                    need(pos == len(row["lines"])-1, "one terminal count return")
                    return values[returned[1]]
                edge = re.fullmatch(r'  branch ([A-Za-z_][A-Za-z0-9_]*) ([A-Za-z_][A-Za-z0-9_]*)\\(([^)]*)\\) ([A-Za-z_][A-Za-z0-9_]*)\\(([^)]*)\\)\\n',line)
                if edge:
                    need(pos == len(row["lines"])-1 and type(values[edge[1]]) is bool, "exact count branch")
                    block,spelling=(edge[2],edge[3]) if values[edge[1]] else (edge[4],edge[5])
                    incoming=tuple(values[x] for x in spelling.split(",") if x);break
                name,kind,op,args,extra=instruction(line)
                need(name not in values,"count SSA unique")
                operands=[values[x] for x in args]
                if op=="const":
                    need(kind=="u64" and not args and set(extra)=={"value"},"count unsigned literal");result=extra["value"]
                else:
                    need(not extra,"count operation has no attributes")
                    if op=="compare.eq":result=operands[0]==operands[1]
                    elif op=="compare.ge":result=operands[0]>=operands[1]
                    elif op=="int.shr.checked":
                        need(0<=operands[1]<64,"bounded actual shift");result=operands[0]>>operands[1]
                    elif op=="bit.and":result=operands[0]&operands[1]
                    elif op=="bool.and":result=operands[0] and operands[1]
                    elif op=="select":result=operands[1] if operands[0] else operands[2]
                    else:raise ValueError("unexpected operation in whole count decoder: "+op)
                values[name]=result
            else:raise ValueError("missing actual count branch or return")
        raise ValueError("count decoder did not terminate")
    legacy_count_domain=[]
    for held in (0,1):
        decoded=actual_count(held)
        need(decoded==held and (held!=1)==(decoded==0),"both original public-held states retain exact predicate")
        legacy_count_domain.append(dict(public_word=held,decoded_count=decoded,
            old_rejected=held!=1,new_rejected=decoded==0))
    need(actual["scalar_peek_resolved"] == historical["scalar_peek_resolved"],
         "all original handle resolution and stale-generation checks remain entire")
    entry=entry_guard(actual['entry'],historical['entry'])'''
 need(new_prove.count(a)==1,"one explicit public count proof insertion");new_prove=new_prove.replace(a,b,1)
 a="command=command_guard(actual['command'],historical['command'])";b="command=command_guard(actual,historical['command'])"
 need(new_prove.count(a)==1,"complete wrapper map");new_prove=new_prove.replace(a,b,1)
 a="                unchanged_actual_helper_bodies={n:sha(actual[n]) for n in unchanged},"
 b=a+'''
                scalar_peek_public_inverse=dict(actual_sha256=sha(peek),
                    canonical_sha256=sha(historical["scalar_peek_public"]),
                    actual_count_decoder_sha256=sha(count_body),
                    old_public_held_domain=[0,1],complete_old_predicate_truth_table=legacy_count_domain,
                    complete_old_lookup_body_restored=True,
                    encoded_public_counts_not_claimed_as_old_domain=True),'''
 need(new_prove.count(a)==1,"one proof record");new_prove=new_prove.replace(a,b,1)
 rows=[dict(label="full read-only registered command wrapper and retained whole predecessor",
            before=old,after=changed,count=1),
       dict(label="old0/1 public-reference domain with complete original lookup inverse",
            before=old_prove,after=new_prove,count=1)]
 out=raw
 for e in rows:
  a,b=e["before"].encode(),e["after"].encode();need(out.count(a)==1 and b not in out,"unique complete route edit")
  out=out.replace(a,b,1)
 inverse=out
 for e in reversed(rows):
  a,b=e["before"].encode(),e["after"].encode();need(inverse.count(b)==1,"unique whole route inverse");inverse=inverse.replace(b,a,1)
 need(inverse==raw,"complete original route module restored")
 after=segments(out);need(after.keys()==original.keys(),"all original functions retain names")
 need(sorted(n for n in after if after[n]!=original[n])==["command_guard","prove_routes"],"only declared proof functions changed")
 return out,rows
def derive(rewrite,raw,source,canonical):
 need(sha(source)==SOURCE,"one exact actual compiled successor source")
 proposed,rows=adaptation(raw)
 out,proof=rewrite.derive(raw,rows,["command_guard","prove_routes"])
 need(out==proposed,"actual canonical rewrite produces entire proposed proof module")
 ns=dict(__name__="original35_exact1247_complete_command_route",__file__=str(Path(__file__).resolve().parent/"command_routes.py"))
 exec(compile(out,ns["__file__"],"exec",dont_inherit=True,optimize=0),ns)
 positive={group:ns["prove_routes"](source,canonical,group)for group in("asstrided16","resource7")}
 actual=ns["functions"](source)
 target="native_parameterized_elu_unary"
 need(target in actual and positive["asstrided16"]["command_guard"]["unary3_parameterized_call"].endswith('{"function":"'+target+'"}'),
      "actual complete unary delegation target")
 proof["complete_actual_command_route_proofs"]=positive
 proof["source_sha256"]=sha(source)
 proof["ordinary_original_request_domain_excludes"]=[140,141]
 return out,proof,target

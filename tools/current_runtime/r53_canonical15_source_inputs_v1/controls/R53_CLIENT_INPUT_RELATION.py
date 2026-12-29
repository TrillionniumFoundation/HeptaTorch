"""Complete explicitly selected client input relation. No client model executes.
Every old/new byte is retained for every selected changed file. Every remaining
client file must be identical. AST rows describe complete syntax; they do not
grant behavioral equivalence or replace the original client populations.
"""
import ast,hashlib,json
GROUPS=("client14","canonical_client14")
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encode(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def identity(row):return {k:row[k]for k in("bytes","sha256")}
def syntax(raw):
 text=raw.decode("utf-8");need(text.encode()==raw,"complete UTF8 roundtrip")
 tree=ast.parse(text);rows=[];offsets=[0]
 for line in raw.splitlines(keepends=True):offsets.append(offsets[-1]+len(line))
 def segment(node):
  if not hasattr(node,"end_lineno"):return None
  return raw[offsets[node.lineno-1]+node.col_offset:offsets[node.end_lineno-1]+node.end_col_offset].decode()
 def walk(node,path):
  for i,child in enumerate(ast.iter_child_nodes(node)):
   label=path+"/"+str(i)+":"+type(child).__name__
   if isinstance(child,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):
    label+=":"+child.name
    attributes={k:ast.dump(v,include_attributes=False)if isinstance(v,ast.AST)else
     [ast.dump(x,include_attributes=False)if isinstance(x,ast.AST)else x for x in v]if isinstance(v,list)else v
     for k,v in ast.iter_fields(child)if k!="body"}
    rows.append(dict(path=label,name=child.name,kind=type(child).__name__,
     declaration_fields=attributes,complete_ast=ast.dump(child,include_attributes=True),
     source_segment=segment(child)))
   walk(child,label)
 walk(tree,"module")
 return dict(source=pin(raw),complete_ast=ast.dump(tree,include_attributes=True),definitions=rows,
  calls=[dict(ast=ast.dump(x,include_attributes=True),source_segment=segment(x))
         for x in ast.walk(tree)if isinstance(x,ast.Call)])
def validate_groups(groups,rows):
 need(set(groups)==set(GROUPS)and set(rows)==set(GROUPS),"exact two client roles")
 for group in GROUPS:
  need(type(groups[group])is dict and len(groups[group])==len(rows[group])==14
       and set(groups[group])==set(rows[group]),"complete14 client membership "+group)
  for name,raw in groups[group].items():
   need(type(raw)is bytes and pin(raw)==identity(rows[group][name]),"complete fixed client bytes "+group+"/"+name)
def selected_changes(rows,expected):
 need(set(expected)==set(GROUPS),"both explicitly selected client roles")
 pairs=set()
 for group in GROUPS:
  names=expected[group];need(type(names)is list and names==sorted(set(names))and set(names)<=set(rows[group]),"exact explicit changed member names")
  pairs.update((group,name)for name in names)
 return pairs
def restore(proof,groups,direction,old_rows,new_rows,expected_changes):
 selected=selected_changes(old_rows,expected_changes)
 need(direction in("forward","inverse"),"exact restoration direction")
 need(proof["schema"]=="r53.complete-eight-file-client-input-relation.v1"
      and proof["old_member_rows"]==old_rows and proof["new_member_rows"]==new_rows and proof["expected_changed_files"]==expected_changes,"exact whole client endpoint rows")
 source_rows,target_rows=(old_rows,new_rows)if direction=="forward"else(new_rows,old_rows)
 validate_groups(groups,source_rows);result={g:dict(v)for g,v in groups.items()}
 need(len(proof["changed_files"])==len(selected) and len(proof["unchanged_files"])==28-len(selected),"complete selected/unchanged partition")
 seen=set()
 for r in proof["changed_files"]:
  group,name=r["group"],r["name"];need((group,name)not in seen,"unique whole file relation");seen.add((group,name))
  need((group,name)in selected,"only explicitly selected changed files")
  before=r["before"]["whole_utf8"].encode();after=r["after"]["whole_utf8"].encode()
  need(pin(before)==identity(r["before"])==identity(old_rows[group][name])
       and pin(after)==identity(r["after"])==identity(new_rows[group][name])
       and before!=after,"whole distinct client endpoints")
  actual,want=(before,after)if direction=="forward"else(after,before)
  need(result[group][name]==actual,"entire restoration input");result[group][name]=want
 need(seen==selected,"all explicitly selected complete file changes")
 for r in proof["unchanged_files"]:
  group,name=r["group"],r["name"];need((group,name)not in seen,"complete nonoverlapping client population");seen.add((group,name))
  need(identity(old_rows[group][name])==identity(new_rows[group][name])==r["identity"]
       and result[group][name]==groups[group][name],"all unchanged bytes retained")
 need(seen=={(g,n)for g in GROUPS for n in groups[g]},"exact complete28 file population")
 validate_groups(result,target_rows);return result
def bind(old_groups,new_groups,old_rows,new_rows,expected_changes):
 selected=selected_changes(old_rows,expected_changes)
 validate_groups(old_groups,old_rows);validate_groups(new_groups,new_rows)
 changed=[];same=[];all_syntax={}
 for group in GROUPS:
  all_syntax[group]={}
  for name in sorted(old_groups[group]):
   before,after=old_groups[group][name],new_groups[group][name]
   old_ast,new_ast=syntax(before),syntax(after)
   all_syntax[group][name]=dict(before=old_ast,after=new_ast,whole_bytes_equal=before==after)
   if before==after:same.append(dict(group=group,name=name,identity=pin(before)))
   else:changed.append(dict(group=group,name=name,
    before=dict(**pin(before),whole_utf8=before.decode()),after=dict(**pin(after),whole_utf8=after.decode())))
 need({(r["group"],r["name"])for r in changed}==selected
      and len(same)==28-len(selected),"exact selected changed and unchanged complete client files")
 proof=dict(schema="r53.complete-eight-file-client-input-relation.v1",
  status="PASS_FULL_CLIENT_INPUT_BYTES_AND_SYNTAX_ONLY",old_member_rows=old_rows,new_member_rows=new_rows,expected_changed_files=expected_changes,
  changed_files=changed,unchanged_files=same,all28_complete_syntax=all_syntax,
  all_original_client_files_retained=True,all_selected_complete_forward_inverse=True,
  original_client_population_executed=False,model_behavioral_equivalence=None,
  full_SOURCE_admission=None,native3043_qualification=None,full_PyTorch_qualification=None)
 need(restore(proof,old_groups,"forward",old_rows,new_rows,expected_changes)==new_groups
      and restore(proof,new_groups,"inverse",old_rows,new_rows,expected_changes)==old_groups,"complete28 forward and inverse")
 return proof

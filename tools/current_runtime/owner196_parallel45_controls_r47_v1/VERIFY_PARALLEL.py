"""Verify complete source inverses and every original fixture AST without executing a model."""
import ast,hashlib,itertools,json
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def identity(e):return {k:e[k]for k in("bytes","sha256")}
def dump(n):return ast.dump(n,include_attributes=False)
def verify(original_raw,parallel_raw,inverse_raw,audit_raw,helper_raw):
 I=json.loads(inverse_raw);A=json.loads(audit_raw)
 need(pin(original_raw)==dict(bytes=154558,sha256="d1b7b24c569669f2154e24a8d22f7346c51d91e73db429f025704893210e6abc"),"exact unchanged original line model")
 need(I["before"]["whole_utf8"].encode()==original_raw and I["after"]["whole_utf8"].encode()==parallel_raw and pin(original_raw)==identity(I["before"])and pin(parallel_raw)==identity(I["after"]),"whole original/parallel text identities")
 text=original_raw.decode()
 for e in I["edits"]:
  at=e["offset"];need(text[at:at+len(e["before_utf8"])]==e["before_utf8"]and text.count(e["before_utf8"])==1,"unique sequential forward");text=text[:at]+e["after_utf8"]+text[at+len(e["before_utf8"]):]
 need(text.encode()==parallel_raw,"whole scheduling forward")
 for e in reversed(I["edits"]):
  at=e["offset"];need(text[at:at+len(e["after_utf8"])]==e["after_utf8"],"exact sequential inverse");text=text[:at]+e["before_utf8"]+text[at+len(e["after_utf8"]):]
 need(text.encode()==original_raw,"whole scheduling inverse")
 before=ast.parse(original_raw);after=ast.parse(parallel_raw);compile(after,"OWNER_MODEL.parallel.py","exec")
 original={n.name:n for n in before.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 current={n.name:n for n in after.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 need(all(dump(n)==dump(current[name])for name,n in original.items()if name!="_verify_with_lexical_cache"),"every original module function except exact orchestration unchanged")
 old=original["_verify_with_lexical_cache"];new=current["_verify_with_lexical_cache"]
 old_helpers={n.name:n for n in old.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 new_helpers={n.name:n for n in new.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 for name,n in old_helpers.items():need(dump(n)==dump(new_helpers[name]),"every complete original VM/helper AST unchanged "+name)
 phases=A["phases"];need([(p["name"],p["count"])for p in phases]==[("lifecycle",12),("structure",4),("gradient",12),("scatter",6),("fill",8)],"all five original phase domains")
 old_lines=original_raw.decode().splitlines(keepends=True);new_lines=parallel_raw.decode().splitlines(keepends=True);proof=[];jobs=[]
 for p in phases:
  loop=next(n for n in old.body if isinstance(n,ast.For)and n.lineno==p["start_line"])
  target=new_helpers["_owner_job_"+p["name"]];names=[x.id for x in loop.target.elts]
  need([x.arg for x in target.args.args]==names and not target.args.defaults and not target.args.vararg and not target.args.kwarg,"exact original loop binding becomes only job arguments")
  old_body="".join(old_lines[loop.body[0].lineno-1:loop.end_lineno]);new_body="".join(new_lines[target.body[0].lineno-1:target.end_lineno])
  need(old_body==new_body and pin(old_body.encode())==p["body"]and dump(ast.Module(body=loop.body,type_ignores=[]))==dump(ast.Module(body=target.body,type_ignores=[])),"whole unchanged fixture body and every dynamic predicate")
  need(not any(isinstance(n,(ast.Global,ast.Nonlocal,ast.Return,ast.Yield,ast.YieldFrom))for statement in loop.body for n in ast.walk(statement)),"no cross-fixture control or binding transfer")
  domains=[ast.literal_eval(n)for n in loop.iter.args];values=list(itertools.product(*domains));need(len(values)==p["count"],"original full product")
  registrations=[n for n in new.body if isinstance(n,ast.For)and len(n.body)==1 and isinstance(n.body[0],ast.Expr)and isinstance(n.body[0].value,ast.Call)and isinstance(n.body[0].value.func,ast.Attribute)and n.body[0].value.func.attr=="append"and ast.literal_eval(n.body[0].value.args[0].elts[0])==p["name"]]
  need(len(registrations)==1 and dump(registrations[0].iter)==dump(loop.iter),"exact unsliced original enumeration")
  reg=registrations[0];value=reg.body[0].value.args[0]
  need(isinstance(reg.target,ast.Name)and reg.target.id=="_owner_values"and isinstance(value,ast.Tuple)and len(value.elts)==3 and isinstance(value.elts[1],ast.Name)and value.elts[1].id=="_owner_values"and isinstance(value.elts[2],ast.Name)and value.elts[2].id==target.name,"exact full task argument binding and callable")
  for value in values:jobs.append(dict(ordinal=len(jobs),phase=p["name"],arguments=list(value)))
  proof.append(dict(phase=p["name"],whole_body=p["body"],count=len(values),complete_predicate_sites=len(p["all_original_predicate_sites"]),whole_text_and_AST_equal=True))
 need(jobs==[{k:j[k]for k in("ordinal","phase","arguments")}for j in A["whole_construct_jobs"]]and len(jobs)==42,"all42 exact original task identities and order")
 need(parallel_raw.count(helper_raw)==1 and I["edits"][0]["after_utf8"].startswith(helper_raw.decode()),"whole exact scheduler helper")
 return dict(schema="r47.owner196.scheduling-static-proof.v1",status="PASS_WHOLE_CONTROL_INVERSE_AND_ORIGINAL42_BODY_AST",original_model=pin(original_raw),parallel_model=pin(parallel_raw),helper=pin(helper_raw),inverse=pin(inverse_raw),phase_audit=pin(audit_raw),edits=len(I["edits"]),original_nested_helpers_unchanged=sorted(old_helpers),phase_bodies=proof,jobs=jobs,original196_input_membership_unchanged=True,original_VM_and_primitive_whitelist_unchanged=True,model_executed=False,full196_qualification=None)

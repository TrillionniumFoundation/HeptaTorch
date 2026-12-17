"""Whole original Owner and transport inverses for exact common2662 low-rank view controls."""
import ast
import hashlib
def need(value,message):
    if not value:
        raise AssertionError(message)
def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def last_function(raw,name):
    found=[n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef) and n.name==name]
    need(found,'complete function exists')
    n=found[-1]
    return b''.join(raw.splitlines(keepends=True)[n.lineno-1:n.end_lineno])
def edits(raw,items):
    body=raw;rows=[]
    for old,new,count,label in items:
        need(body.count(old)==count and new not in body,'exact whole source edit '+label)
        body=body.replace(old,new,count)
        rows.append(dict(label=label,old=old.decode(),new=new.decode(),count=count,original=pin(old),derived=pin(new)))
    back=body
    for old,new,count,label in reversed(items):
        need(back.count(new)==count,'one complete inverse '+label)
        back=back.replace(new,old,count)
    need(back==raw,'all original source bytes recovered')
    return body,dict(original=pin(raw),derived=pin(body),exact_inverse_recovered=pin(back),edits=rows)
def owner(raw):
    need(pin(raw)==dict(bytes=83864,sha256='998b16ee4db0d65230007bf21e375f6b336d1f93c5fb07480c19f0107f0d01ee'),
         'entire original low-rank84-word Owner source')
    ordinary=last_function(raw,'half_role')
    new_role=ordinary.replace(b'def half_role(',b'def _unchanged_ordinary_half_role(',1)+b'\n\n'+(
        b'def half_role(snapshot, index):\n'
        b'    return EXACT_LOW_RANK_ROLE(snapshot, index, _unchanged_ordinary_half_role)\n')
    boundary=last_function(raw,'verify_frame_boundary')
    new_boundary=boundary.replace(b'def verify_frame_boundary(',b'def _unchanged_half_frame_boundary(',1)+b'\n\n'+(
        b'def verify_frame_boundary(before,after,commands,frame_status,records,body,*,before_raw=None,after_raw=None):\n'
        b'    if not frame_status and EXACT_LOW_RANK_FE_PREDICATE(commands):\n'
        b'        return EXACT_LOW_RANK_FE_BOUNDARY(before,after,commands,frame_status,records,body,\n'
        b'            before_raw=before_raw,after_raw=after_raw)\n'
        b'    return _unchanged_half_frame_boundary(before,after,commands,frame_status,records,body,\n'
        b'        before_raw=before_raw,after_raw=after_raw)\n')
    items=[
      (b'F64_SOURCE_SHA256 = "51820849f7becec549be15babace00f00687601ae7f53bcee0e636ca02f721f9"',
       b'F64_SOURCE_SHA256 = "7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853"',1,'exact complete current source identity'),
      (b'functions == 736',b'functions == 2662',2,'two exact current function-count guards'),
      (b'PROFILE = "half-generator-current736-%d-full-owner" % functions',
       b'PROFILE = "half47-lowrank-common2662-%d-full-owner-v5" % functions',1,'explicit actual current observation profile'),
      (ordinary,new_role,1,'ordinary predicates remain; add only exact dtype5or6 rank1 view111/base role'),
      (boundary,new_boundary,1,'ordinary boundary retained; exact original two-command FE111 successor only'),
    ]
    body,proof=edits(raw,items)
    for name in ('_parent_decode_owner','_parent_verify_snapshot','_reach','_scc','half_command_metadata'):
        need(last_function(raw,name)==last_function(body,name),'whole original structural and ownership core unchanged')
    proof.update(schema='heptatorch.Half47.lowrank-common2662-owner-inverse.v5',
        original_complete84_word_decoder_and_full_ownership_core_unchanged=True,
        original_ordinary_half_role_body_retained=True,
        exact_new_lowrank_role_predicates_are_separately_bound=True,
        exact_original_FE_literal_words=[1,2],original69_success_inferred=False,
        original47_or239_qualification_transferred=False,old_profile_PASS_transferred=False)
    return body,proof
def native(raw):
    need(pin(raw)==dict(bytes=18912,sha256='67804820e5c8d092e70f7d4eef4662117a488cb6c7d3a4311a4a5c1aaa26ed02'),
         'complete original actual transport and all native field observation source')
    items=[
      (b'from common import HERE, OWNER, SOURCE, Inputs, dump, load, require, sha',
       b'HERE, OWNER, SOURCE, Inputs, dump, load, require, sha = (\n'
       b'    TRANSPORT_CONTEXT.HERE, TRANSPORT_CONTEXT.OWNER, TRANSPORT_CONTEXT.SOURCE,\n'
       b'    TRANSPORT_CONTEXT.Inputs, TRANSPORT_CONTEXT.dump, TRANSPORT_CONTEXT.load,\n'
       b'    TRANSPORT_CONTEXT.require, TRANSPORT_CONTEXT.sha)',1,'explicit unchanged original common at its real physical source'),
      (b"WIRE = load(HERE / 'frozen/protocol.py', 'f64_tensor_original_wire')",
       b"WIRE = load(HERE / 'protocol.py', 'half47_complete_original_wire_v5')",1,'exact same whole wire/client files at explicit new physical paths'),
    ]
    body,proof=edits(raw,items)
    for name in ('CapturingSession','Native'):
        def cls(data):
            n=next(n for n in ast.parse(data).body if isinstance(n,ast.ClassDef) and n.name==name)
            return b''.join(data.splitlines(keepends=True)[n.lineno-1:n.end_lineno])
        need(cls(raw)==cls(body),'complete original native class unchanged: '+name)
    proof.update(schema='heptatorch.Half47.lowrank-complete-native-transport-inverse.v5',
                 complete_native_and_capturing_session_classes_unchanged=True,
                 historical_make_owner_and_candidate_admission_not_invoked=True)
    return body,proof

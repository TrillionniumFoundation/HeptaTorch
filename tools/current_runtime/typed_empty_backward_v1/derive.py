"""Derive explicit empty-gradient HIA bodies from the complete fixed parent."""
import hashlib


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def once(raw, before, after):
    need(raw.count(before) == 1, "one complete declared edit: " + before.decode()[:100])
    result = raw.replace(before, after, 1)
    need(result.count(after) == 1 and result.replace(after, before, 1) == raw,
         "complete literal edit inverse")
    return result


def rename(raw, old, new):
    return once(raw, ("fn " + old + "(").encode(), ("fn " + new + "(").encode())


CONTIGUOUS = b'''fn te_contiguous(s:mutbuf,node:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,node:u64)
  p:u64 = call(s,node) {"function":"dptr"}
  eight:u64 = const() {"value":8}
  count_at:u64 = int.add.wrap(p,eight)
  count:u64 = call(s,count_at) {"function":"getw"}
  zero:u64 = const() {"value":0}
  empty:bool = compare.eq(count,zero)
  branch empty empty(s,node,p) previous(s,node)
block previous(os:mutbuf,on:u64)
  result:u64 = call(os,on) {"function":"u1555_rankn_typed_view_vjp_base_contiguous"}
  ret(result)
block empty(es:mutbuf,en:u64,ep:u64)
  storage_field:u64 = const() {"value":216}
  storage_at:u64 = int.add.wrap(ep,storage_field)
  storage:u64 = call(es,storage_at) {"function":"getw"}
  row:u64 = call(es,storage) {"function":"so_storage_live"}
  length_field:u64 = const() {"value":24}
  length_at:u64 = int.add.wrap(row,length_field)
  length:u64 = call(es,length_at) {"function":"so_uget"}
  offset_field:u64 = const() {"value":232}
  offset_at:u64 = int.add.wrap(ep,offset_field)
  offset:u64 = call(es,offset_at) {"function":"getw"}
  fields:u64 = bit.or(length,offset)
  empty_zero:u64 = const() {"value":0}
  whole:bool = compare.eq(fields,empty_zero)
  branch whole geometry(es,en) no()
block geometry(gs:mutbuf,gn:u64)
  admitted:u64 = call(gs,gn) {"function":"te_empty_contiguous"}
  ret(admitted)
block no()
  refused:u64 = const() {"value":0}
  ret(refused)
end
'''

ADMIT = b'''fn te220_admit(s:mutbuf,root:u64,base:u64,seed:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,root:u64,base:u64,seed:u64)
  p:u64 = call(s,root) {"function":"dptr"}
  eight:u64 = const() {"value":8}
  count_at:u64 = int.add.wrap(p,eight)
  count:u64 = call(s,count_at) {"function":"getw"}
  zero:u64 = const() {"value":0}
  empty:bool = compare.eq(count,zero)
  branch empty empty(s,root,base,seed) previous(s,root,base,seed)
block empty(es:mutbuf,er:u64,eb:u64,eg:u64)
  result:u64 = call(es,er,eb,eg) {"function":"te220_empty_admit"}
  ret(result)
block previous(os:mutbuf,oroot:u64,ob:u64,og:u64)
  original:u64 = call(os,oroot,ob,og) {"function":"u1555_rankn_typed_view_vjp_admit"}
  ret(original)
end
'''

OUTPUT = b'''fn te_output(s:mutbuf,base:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,base:u64)
  p:u64 = call(s,base) {"function":"dptr"}
  eight:u64 = const() {"value":8}
  count_at:u64 = int.add.wrap(p,eight)
  count:u64 = call(s,count_at) {"function":"getw"}
  zero:u64 = const() {"value":0}
  empty:bool = compare.eq(count,zero)
  branch empty empty(s,base) previous(s,base)
block empty(es:mutbuf,eb:u64)
  result:u64 = call(es,eb) {"function":"te_empty_output"}
  ret(result)
block previous(os:mutbuf,ob:u64)
  original:u64 = call(os,ob) {"function":"u1555_rankn_typed_view_vjp_output"}
  ret(original)
end
'''


def derive(parent):
    changed, added, edits = {}, {}, []

    def patch(name, replacements):
        old, current = parent[name], parent[name]
        for before, after in replacements:
            current = once(current, before, after)
        changed[name] = current
        edits.append(dict(function=name, before=identity(old), after=identity(current),
                          replacements=[dict(before=a.decode(), after=b.decode()) for a, b in replacements],
                          complete_literal_inverse=True))

    def copy(name, target, replacements):
        original = parent[name]
        current = rename(original, name, target)
        for before, after in replacements:
            current = once(current, before, after)
        reverse = current
        for before, after in reversed(replacements):
            reverse = once(reverse, after, before)
        need(rename(reverse, target, name) == original, "whole derived function inverse: " + target)
        added[target] = current
        edits.append(dict(function=target, derived_from=name, before=identity(original), after=identity(current),
                          replacements=[dict(before=a.decode(), after=b.decode()) for a, b in replacements],
                          complete_literal_inverse=True))

    copy("u1555_rankn_typed_view_vjp_base_contiguous", "te_empty_contiguous", [
        (b"  av28:bool = compare.gt(av24,av27)\n", b"  av28:bool = compare.ge(av24,av27)\n"),
        (b"  av41:u64 = int.div.checked(av40,av39)\n", b'''  te_zero:u64 = const() {"value":0}
  te_is_zero:bool = compare.eq(av39,te_zero)
  te_one:u64 = const() {"value":1}
  te_factor:u64 = select(te_is_zero,te_one,av39)
  av41:u64 = int.div.checked(av40,te_factor)
'''),
        (b"  branch av42 ok1(av34,av35,av36,av37,av38,av39) bad()\n",
         b"  branch av42 ok1(av34,av35,av36,av37,av38,te_factor) bad()\n")])
    added["te_contiguous"] = CONTIGUOUS
    copy("u1555_rankn_typed_view_vjp_output", "te_empty_output", [
        (b"  av75:u64 = int.mul.wrap(av66,av74)\n", b'''  te_zero:u64 = const() {"value":0}
  te_is_zero:bool = compare.eq(av74,te_zero)
  te_factor:u64 = select(te_is_zero,av67,av74)
  av75:u64 = int.mul.wrap(av66,te_factor)
''')])
    added["te_output"] = OUTPUT
    copy("u1555_rankn_typed_view_vjp_admit", "te220_empty_admit", [
        (b"  av73:bool = compare.gt(av28,av72)\n", b"  av73:bool = compare.eq(av28,av72)\n"),
        (b"  av77:bool = compare.gt(av31,av76)\n", b"  av77:bool = compare.eq(av31,av76)\n"),
        (b"  av118:bool = compare.gt(av115,av117)\n", b"  av118:bool = compare.ge(av115,av117)\n"),
        (b'{"function":"u1555_rankn_typed_view_vjp_base_contiguous"}', b'{"function":"te_contiguous"}'),
        (b'  av125:u64 = call(av109,av111,av110) {"function":"u1555_rankn_typed_view_vjp_view_span"}\n',
         b'  av125:u64 = const() {"value":1}\n'),
        (b'  av128:u64 = call(av109,av110) {"function":"u1555_rankn_typed_view_vjp_nonoverlap"}\n',
         b'  av128:u64 = const() {"value":1}\n')])
    added["te220_admit"] = ADMIT
    copy("u1555_rankn_typed_view_vjp_tensor", "te220_tensor", [
        (b'{"function":"u1555_rankn_typed_view_vjp_admit"}', b'{"function":"te220_admit"}'),
        (b'{"function":"u1555_rankn_typed_view_vjp_output"}', b'{"function":"te_output"}')])

    patch("tb220_grad_valid", [
        (b"  b39:bool = compare.gt(b34,b38)\n", b"  b39:bool = compare.ge(b34,b38)\n"),
        (b'{"function":"u1555_rankn_typed_view_vjp_base_contiguous"}', b'{"function":"te_contiguous"}')])
    patch("tb221_contiguous", [
        (b"  b12:bool = compare.gt(b5,b11)\n", b"  b12:bool = compare.ge(b5,b11)\n"),
        (b'{"function":"u1555_rankn_typed_view_vjp_base_contiguous"}', b'{"function":"te_contiguous"}')])
    patch("tb220_backward", [
        (b'{"function":"u1555_rankn_typed_view_vjp_admit"}', b'{"function":"te220_admit"}'),
        (b'{"function":"u1555_rankn_typed_view_vjp_tensor"}', b'{"function":"te220_tensor"}')])
    patch("tb221_vjp_tensor", [
        (b'{"function":"u1555_rankn_typed_view_vjp_output"}', b'{"function":"te_output"}')])
    patch("tb221_vjp_admit", [
        (b"  b62:bool = bool.and(b61,b57)\n", b'''  te_empty_seed:bool = compare.eq(b50,b56)
  te_available:bool = bool.or(b57,te_empty_seed)
  b62:bool = bool.and(b61,te_available)
''')])
    patch("tsgd229_step", [
        (b"  b38:bool = compare.gt(b27,b37)\n", b"  b38:bool = compare.ge(b27,b37)\n")])
    need(len(changed) == 6 and len(added) == 7, "complete declared extension population")
    need(not (set(added) & set(parent)), "fresh empty-gradient helper namespace")
    return changed, added, edits

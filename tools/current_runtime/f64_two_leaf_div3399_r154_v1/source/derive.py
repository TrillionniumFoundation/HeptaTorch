# HIA-only true-division extension derived from the complete 8773 parent.
# No expected numerical values or metadata overrides are introduced.
DIV_BLOCKS = '''block mul_or_divide(div_route_s:mutbuf,div_route_node:u64,div_route_gradient:u64,div_route_retain:u64,div_route_left:u64,div_route_right:u64,div_route_operation:u64)
  div_route_four:u64 = const() {"value":4}
  div_route_selected:bool = compare.eq(div_route_operation,div_route_four)
  branch div_route_selected div_left(div_route_s,div_route_node,div_route_gradient,div_route_retain,div_route_left,div_route_right) mul_left(div_route_s,div_route_node,div_route_gradient,div_route_retain,div_route_left,div_route_right)
block div_left(div_left_s:mutbuf,div_left_node:u64,div_left_gradient:u64,div_left_retain:u64,div_left_left:u64,div_left_right:u64)
  div_left_four:u64 = const() {"value":4}
  div_left_gl:u64 = call(div_left_s,div_left_four,div_left_gradient,div_left_right) {"function":"f64divad_divide_tensor"}
  div_left_zero:u64 = const() {"value":0}
  div_left_ok:bool = compare.ne(div_left_gl,div_left_zero)
  branch div_left_ok div_negative(div_left_s,div_left_node,div_left_gradient,div_left_retain,div_left_left,div_left_right,div_left_gl) zero()
block div_negative(div_negative_s:mutbuf,div_negative_node:u64,div_negative_gradient:u64,div_negative_retain:u64,div_negative_left:u64,div_negative_right:u64,div_negative_gl:u64)
  div_negative_six:u64 = const() {"value":6}
  div_negative_ng:u64 = call(div_negative_s,div_negative_six,div_negative_gradient) {"function":"f64subad_negate_seed"}
  div_negative_zero:u64 = const() {"value":0}
  div_negative_ok:bool = compare.ne(div_negative_ng,div_negative_zero)
  branch div_negative_ok div_ratio(div_negative_s,div_negative_node,div_negative_retain,div_negative_left,div_negative_right,div_negative_gl,div_negative_ng) zero()
block div_ratio(div_ratio_s:mutbuf,div_ratio_node:u64,div_ratio_retain:u64,div_ratio_left:u64,div_ratio_right:u64,div_ratio_gl:u64,div_ratio_ng:u64)
  div_ratio_four:u64 = const() {"value":4}
  div_ratio_q:u64 = call(div_ratio_s,div_ratio_four,div_ratio_left,div_ratio_right) {"function":"f64divad_divide_tensor"}
  div_ratio_zero:u64 = const() {"value":0}
  div_ratio_ok:bool = compare.ne(div_ratio_q,div_ratio_zero)
  branch div_ratio_ok div_ratio_again(div_ratio_s,div_ratio_node,div_ratio_retain,div_ratio_left,div_ratio_right,div_ratio_gl,div_ratio_ng,div_ratio_q) zero()
block div_ratio_again(div_again_s:mutbuf,div_again_node:u64,div_again_retain:u64,div_again_left:u64,div_again_right:u64,div_again_gl:u64,div_again_ng:u64,div_again_q:u64)
  div_again_four:u64 = const() {"value":4}
  div_again_qq:u64 = call(div_again_s,div_again_four,div_again_q,div_again_right) {"function":"f64divad_divide_tensor"}
  div_again_zero:u64 = const() {"value":0}
  div_again_ok:bool = compare.ne(div_again_qq,div_again_zero)
  branch div_again_ok div_right(div_again_s,div_again_node,div_again_retain,div_again_left,div_again_right,div_again_gl,div_again_ng,div_again_qq) zero()
block div_right(div_right_s:mutbuf,div_right_node:u64,div_right_retain:u64,div_right_left:u64,div_right_right:u64,div_right_gl:u64,div_right_ng:u64,div_right_qq:u64)
  div_right_three:u64 = const() {"value":3}
  div_right_gr:u64 = call(div_right_s,div_right_three,div_right_ng,div_right_qq) {"function":"f64binaryad_multiply_tensor"}
  div_right_zero:u64 = const() {"value":0}
  div_right_ok:bool = compare.ne(div_right_gr,div_right_zero)
  branch div_right_ok mul_kind(div_right_s,div_right_node,div_right_retain,div_right_left,div_right_right,div_right_gl,div_right_gr) zero()
'''

def derive(original):
    current = dict(original)
    proofs = {}
    def edit(name, before, after):
        old = current[name].decode()
        need(before != after and old.count(before) == 1, "one complete division source edit " + name)
        new = old.replace(before, after, 1)
        need(new.count(after) == 1 and new.replace(after, before, 1) == old,
             "one complete division inverse edit " + name)
        current[name] = new.encode()
        proofs.setdefault(name, []).append(dict(before=before, after=after, count=1))

    edit("binary",
         '  v13:bool = bool.or(sub_addmul,sub_selected)\n',
         '  div_four:u64 = const() {"value":4}\n'
         '  div_selected:bool = compare.eq(kind_operation,div_four)\n'
         '  div_previous:bool = bool.or(sub_addmul,sub_selected)\n'
         '  v13:bool = bool.or(div_previous,div_selected)\n')
    edit("binary",
         '  branch v48 add(compute_s,compute_operation,compute_left,compute_right) multiply(compute_s,compute_operation,compute_left,compute_right)\n',
         '  branch v48 add(compute_s,compute_operation,compute_left,compute_right) divide_or_multiply(compute_s,compute_operation,compute_left,compute_right)\n')
    boundary = 'block multiply(multiply_s:mutbuf,multiply_operation:u64,multiply_left:u64,multiply_right:u64)\n'
    forward = '''block divide_or_multiply(divide_route_s:mutbuf,divide_route_operation:u64,divide_route_left:u64,divide_route_right:u64)
  divide_route_four:u64 = const() {"value":4}
  divide_route_selected:bool = compare.eq(divide_route_operation,divide_route_four)
  branch divide_route_selected divide(divide_route_s,divide_route_operation,divide_route_left,divide_route_right) multiply(divide_route_s,divide_route_operation,divide_route_left,divide_route_right)
block divide(divide_s:mutbuf,divide_operation:u64,divide_left:u64,divide_right:u64)
  divide_y:u64 = call(divide_s,divide_operation,divide_left,divide_right) {"function":"f64divad_divide_tensor"}
  jump result(divide_s,divide_operation,divide_left,divide_right,divide_y)
'''
    edit("binary", boundary, forward + boundary)
    edit("f64binaryad_node_valid",
         '  v213:bool = bool.or(sub_node_addmul,sub_node_selected)\n',
         '  div_node_four:u64 = const() {"value":4}\n'
         '  div_node_selected:bool = compare.eq(v206,div_node_four)\n'
         '  div_node_previous:bool = bool.or(sub_node_addmul,sub_node_selected)\n'
         '  v213:bool = bool.or(div_node_previous,div_node_selected)\n')
    edit("f64binaryad_node_valid",
         '  v323:bool = compare.ne(saved_op,v322)\n',
         '  v323:bool = compare.lt(saved_op,v322)\n')
    edit("f64binaryad_saved_check",
         '  v9:bool = compare.ne(v7,v8)\n',
         '  v9:bool = compare.lt(v7,v8)\n')
    edit("f64binaryad_backward",
         '  branch sub_route_selected sub_negate(sub_route_s,sub_route_node,sub_route_gradient,sub_route_retain,sub_route_left,sub_route_right) mul_left(sub_route_s,sub_route_node,sub_route_gradient,sub_route_retain,sub_route_left,sub_route_right)\n',
         '  branch sub_route_selected sub_negate(sub_route_s,sub_route_node,sub_route_gradient,sub_route_retain,sub_route_left,sub_route_right) mul_or_divide(sub_route_s,sub_route_node,sub_route_gradient,sub_route_retain,sub_route_left,sub_route_right,sub_route_operation)\n')
    boundary = 'block sub_negate(sub_negate_s:mutbuf,sub_negate_node:u64,sub_negate_gradient:u64,sub_negate_retain:u64,sub_negate_left:u64,sub_negate_right:u64)\n'
    edit("f64binaryad_backward", boundary, DIV_BLOCKS + boundary)
    edit("f64binaryad_backward",
         '  v84:bool = bool.and(v78,v83)\n',
         '  div_release_four:u64 = const() {"value":4}\n'
         '  div_release_selected:bool = compare.eq(v81,div_release_four)\n'
         '  div_release_saved:bool = bool.or(v83,div_release_selected)\n'
         '  v84:bool = bool.and(v78,div_release_saved)\n')

    need(ADDED not in original, "one new division arithmetic helper")
    current[ADDED] = original["half_div_tensor"]
    edit(ADDED, 'fn half_div_tensor(', 'fn ' + ADDED + '(')
    edit(ADDED, '  needs_grad2:bool = compare.ne(grad2,zero2)\n',
         '  div_grad_limit:u64 = const() {"value":1}\n'
         '  needs_grad2:bool = compare.gt(grad2,div_grad_limit)\n')
    need(set(proofs) == set(CHANGED) | {ADDED}, "exact four replacement functions and one addition")
    need([n for n in original if original[n] != current[n]] ==
         [n for n in original if n in CHANGED], "every other original function unchanged")

    report = {}
    for name, edits in proofs.items():
        basis = original["half_div_tensor" if name == ADDED else name]
        inverse = current[name].decode()
        for change in reversed(edits):
            need(inverse.count(change["after"]) == change["count"], "complete inverse count " + name)
            inverse = inverse.replace(change["after"], change["before"])
        need(inverse.encode() == basis, "all complete original function bytes restored " + name)
        report[name] = dict(original=pin(basis), effective=pin(current[name]),
                           edits=edits, original_text=basis.decode(),
                           effective_text=current[name].decode(), complete_inverse=True,
                           added=name == ADDED)
    return current, report

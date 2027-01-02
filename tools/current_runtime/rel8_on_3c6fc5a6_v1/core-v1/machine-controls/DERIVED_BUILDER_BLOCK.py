    original_builder = groups["source82"]["tools/current_runtime/build.py"]
    builder_row = {"path": str(E.relative(PACKAGE, profile["builder"]["path"])),
                   **ident(profile["builder"])}
    derived_builder = read(builder_row)
    before_constant = b'LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"\n'
    after_constant = b'LINKER = "9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322"\n'
    before_compiler = b'COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"\n'
    after_compiler = b'COMPILER = "77eeb4121a19091d4e61b5572f3dfdffcfef8ea83e2635c2a997816fbae584de"\n'
    need(original_builder.count(before_constant) == derived_builder.count(after_constant) == 1
         and original_builder.count(before_compiler) == derived_builder.count(after_compiler) == 1,
         "both unique fixed compiler and linker bindings")
    linker_bound = original_builder.replace(before_constant, after_constant, 1)
    need(linker_bound.replace(before_compiler, after_compiler, 1) == derived_builder
         and derived_builder.replace(after_compiler, before_compiler, 1).replace(after_constant, before_constant, 1) == original_builder,
         "entire builder forward and inverse retain every algorithm and limit outside the two tool identities")
    builder_edits = [
        {"role": "linker", "before_utf8": before_constant.decode(), "after_utf8": after_constant.decode(),
         "offset": original_builder.index(before_constant)},
        {"role": "compiler", "before_utf8": before_compiler.decode(), "after_utf8": after_compiler.decode(),
         "offset": linker_bound.index(before_compiler)}]
    derived_inspector_row = {"path": str(E.relative(PACKAGE, profile["stack_inspector"]["path"])),
                             **ident(profile["stack_inspector"])}
    need(read(derived_inspector_row) == groups["source82"]["tools/stack_budget/inspect_stack.py"],
         "entire executed and independently reused stack inspectors are identical")
    expected_relation = {"original": pin(original_builder), "derived": pin(derived_builder),
                         "edits": builder_edits, "before_complete_utf8": original_builder.decode(),
                         "after_complete_utf8": derived_builder.decode(),
                         "forward_complete_bytes_equal": True, "reverse_complete_bytes_equal": True,
                         "stack_inspector": pin(groups["source82"]["tools/stack_budget/inspect_stack.py"])}

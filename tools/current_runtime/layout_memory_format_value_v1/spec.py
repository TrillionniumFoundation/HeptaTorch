"""Derive value metadata from complete frozen upstream source, without importing Torch."""
import ast
import hashlib
import re

SOURCE_COMMIT = "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"
WHEEL_COMMIT = "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
REQUIRED = (
    "torch/csrc/Layout.cpp", "torch/csrc/Layout.h",
    "torch/csrc/MemoryFormat.cpp", "torch/csrc/MemoryFormat.h",
    "torch/headeronly/core/Layout.h", "torch/headeronly/core/MemoryFormat.h",
    "c10/core/Layout.h", "c10/core/MemoryFormat.h",
    "torch/csrc/utils/tensor_layouts.cpp", "torch/csrc/utils/tensor_layouts.h",
    "torch/csrc/utils/tensor_memoryformats.cpp", "torch/csrc/utils/tensor_memoryformats.h",
    "torch/serialization.py", "torch/__init__.py",
)


def need(ok, reason):
    if not ok:
        raise ValueError("layout/memory-format upstream specification: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def enum(text, name):
    found = re.findall(r"enum class " + re.escape(name) + r" : int8_t \{([\s\S]*?)\};", text)
    need(len(found) == 1, "one whole original enum declaration " + name)
    values = [item.strip() for item in found[0].split(",") if item.strip()]
    need(values[-1:] == ["NumOptions"]
         and all(re.fullmatch(r"[A-Za-z]\w*", item, flags=re.ASCII) for item in values),
         "original sequential enum values without an inferred assignment")
    return values[:-1]


def python_function(source, name):
    tree = ast.parse(source)
    nodes = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == name]
    need(len(nodes) == 1, "one complete original Python function " + name)
    node = nodes[0]
    return "".join(source.splitlines(keepends=True)[node.lineno-1:node.end_lineno])


def cpp_function(source, declaration):
    need(source.count(declaration) == 1, "one complete original C++ function declaration")
    start = source.index(declaration)
    opening = source.index("{", start)
    depth = 0
    for at in range(opening, len(source)):
        if source[at] == "{":
            depth += 1
        elif source[at] == "}":
            depth -= 1
            if depth == 0:
                need(source[at:at+2] == "}\n", "whole original closing line")
                return source[start:at+2]
    raise ValueError("incomplete original C++ function")


def derive(packet):
    need(packet["schema"] == "heptatorch.layout-memory-format-value.upstream.v1"
         and packet["source_repository"] == "pytorch/pytorch"
         and packet["source_commit"] == SOURCE_COMMIT and packet["wheel_commit"] == WHEEL_COMMIT,
         "separate complete frozen source and actual-wheel source revisions")
    texts, pairs = packet["whole_source_texts"], packet["whole_pairs"]
    need(set(texts) == set(REQUIRED) and len(pairs) == 14
         and {item["path"] for item in pairs} == set(REQUIRED),
         "all14 whole enum, object, registration, alias and serialization sources")
    for item in pairs:
        path = item["path"]
        need(item["source_commit"] == SOURCE_COMMIT and item["wheel_commit"] == WHEEL_COMMIT
             and item["whole_bytes_equal"] is True
             and item["source_git_blob"] == item["wheel_git_blob"]
             and identity(texts[path].encode("utf-8")) == item["complete_source"]
             and item["source_url"] == "https://github.com/pytorch/pytorch/blob/" + SOURCE_COMMIT + "/" + path
             and item["wheel_source_url"] == "https://github.com/pytorch/pytorch/blob/" + WHEEL_COMMIT + "/" + path,
             "entire pinned upstream pair and exact source URLs: " + path)
    need(packet["installed_wheel_header_identity_equivalence_claimed"] is False,
         "identical Git files do not imply identical installed-wheel header bytes")
    layout_enums = enum(texts["torch/headeronly/core/Layout.h"], "Layout")
    memory_enums = enum(texts["torch/headeronly/core/MemoryFormat.h"], "MemoryFormat")
    layout_regs = re.findall(
        r'registerLayout\(\s*torch_module,\s*at::Layout::(\w+),\s*"([^"]+)",\s*"([^"]+)"\);',
        texts["torch/csrc/utils/tensor_layouts.cpp"], flags=re.ASCII)
    memory_regs = [(name, primary, "torch." + primary) for name, primary in re.findall(
        r'add_memory_format\(at::MemoryFormat::(\w+),\s*"([^"]+)"\);',
        texts["torch/csrc/utils/tensor_memoryformats.cpp"], flags=re.ASCII)]
    layout_stream_pairs = re.findall(r'case at::k(\w+):\s*return stream << "([^"]+)";',
        texts["c10/core/Layout.h"], flags=re.ASCII)
    memory_stream_pairs = re.findall(r'case MemoryFormat::(\w+):\s*return stream << "([^"]+)";',
        texts["c10/core/MemoryFormat.h"], flags=re.ASCII)
    aliases = re.findall(r"^legacy_contiguous_format = (\w+)(?:[^\n]*)$",
                         texts["torch/__init__.py"], flags=re.M | re.ASCII)
    need(aliases == ["contiguous_format"],
         "one exact legacy alias assignment, without a new object or enum value")
    need(len(layout_enums) == len(layout_regs) == len(layout_stream_pairs) == 8
         and len(memory_enums) == len(memory_regs) == len(memory_stream_pairs) == 4,
         "complete8+4 enum/registration/C++ stream populations")
    def rows(enumerators, registrations, stream_pairs, family):
        streams = dict(stream_pairs)
        need(len(streams) == len(stream_pairs) == len(enumerators)
             and {item[0] for item in registrations} == set(enumerators)
             and set(streams) == set(enumerators),
             "one complete registration and stream name for every original enum")
        result = []
        for value, name in enumerate(enumerators):
            positions = [index for index, item in enumerate(registrations) if item[0] == name]
            need(len(positions) == 1, "unique original initializer registration")
            position = positions[0]
            _, primary, representation = registrations[position]
            need(representation == "torch." + primary,
                 "whole qualified repr supplied by the actual initializer")
            result.append(dict(id=value, enumerator=name, primary=primary,
                alias="legacy_contiguous_format" if family == 1 and primary == aliases[0] else "",
                enum_name=streams[name], repr=representation,
                registration_position=position, reducer_kind=family))
        return result
    values = dict(layout=rows(layout_enums, layout_regs, layout_stream_pairs, 0),
                  memory_format=rows(memory_enums, memory_regs, memory_stream_pairs, 1))
    bindings = [dict(family=family, value=row["id"], name=name, kind=kind)
        for family, group in values.items() for row in group
        for name, kind in ((row["primary"], "primary"), (row["alias"], "alias")) if name]
    need(len(bindings) == len({item["name"] for item in bindings}) == 13,
         "all13 distinct Python spellings for12 canonical family/value pairs")

    layout_cpp, memory_cpp = texts["torch/csrc/Layout.cpp"], texts["torch/csrc/MemoryFormat.cpp"]
    layout_reduce = python_function(texts["torch/serialization.py"], "_get_layout")
    layout_registration = "copyreg.pickle(torch.layout, lambda obj: (_get_layout, (str(obj),)))"
    need(texts["torch/serialization.py"].count(layout_registration) == 1
         and "if isinstance(v, torch.layout):" in layout_reduce
         and "cache[str(v)] = v" in layout_reduce and "return cache[name]" in layout_reduce
         and "__reduce__" not in layout_cpp,
         "layout uses actual copyreg and whole _get_layout source, not a dtype reducer")
    memory_reduce = cpp_function(memory_cpp,
        "static PyObject* THPMemoryFormat_reduce(PyObject* _self, PyObject* /*noargs*/)")
    need(memory_reduce == (
        "static PyObject* THPMemoryFormat_reduce(PyObject* _self, PyObject* /*noargs*/) {\n"
        "  auto* self = reinterpret_cast<THPMemoryFormat*>(_self);\n"
        "  return THPUtils_packString(self->name);\n"
        "}\n")
        and '{"__reduce__", THPMemoryFormat_reduce, METH_NOARGS, nullptr}' in memory_cpp,
        "memory-format reducer returns the actual stored fully-qualified name")
    for name, text in (("Layout", layout_cpp), ("MemoryFormat", memory_cpp)):
        need("Py_TPFLAGS_DEFAULT, /* tp_flags */" in text
             and "nullptr, /* tp_new */" in text
             and "nullptr, /* tp_richcompare */" in text
             and "nullptr, /* tp_as_number */" in text,
             "original object declaration has no subclass/new/numeric/enum-richcompare extension: " + name)
    need("return Py_TYPE(obj) == &THPLayoutType;" in texts["torch/csrc/Layout.h"]
         and "return Py_TYPE(obj) == &THPMemoryFormatType;" in texts["torch/csrc/MemoryFormat.h"],
         "two distinct exact public object-type checks")
    reducer_source = dict(
        layout=dict(kind=0, route="copyreg _get_layout(str(object))",
                    function=identity(layout_reduce.encode("ascii")),
                    complete_function=layout_reduce, complete_registration=layout_registration),
        memory_format=dict(kind=1, route="METH_NOARGS __reduce__ returns stored torch.<primary>",
                           function=identity(memory_reduce.encode("ascii")),
                           complete_function=memory_reduce),
        actual_copy_pickle_success_claimed=False)
    return dict(rows=values, namespace_bindings=bindings,
        enum_order=dict(layout=layout_enums, memory_format=memory_enums),
        registration_order=dict(layout=[layout_enums.index(item[0]) for item in layout_regs],
                                memory_format=[memory_enums.index(item[0]) for item in memory_regs]),
        serialization_source_contract=reducer_source,
        actual_Torch_executed=False, value_object_identity_qualified=False)

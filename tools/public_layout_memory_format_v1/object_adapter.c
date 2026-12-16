/* Private layout and memory-format CPython transport for fixed CPython 3.12.
 *
 * Two public, statically allocated PyTypeObjects preserve the actual inherited
 * object.__reduce__ path for torch.layout. torch.memory_format alone defines
 * its native __reduce__ method. Neither type is instantiable or subclassable.
 * The adapter uses the documented full C API, not the Limited/Stable ABI.
 *
 * Static types contain no backend or context pointer. Each real singleton
 * owns its exact private context, and that context owns the callable backend.
 * GC traverses both directions. A live instance or bound method therefore
 * retains its backend; a bare static type or unbound descriptor does not
 * unnecessarily retain any particular context and remains usable after it.
 * Multiple private contexts in the main interpreter share types, never values
 * or backends. Sub-interpreters are explicitly not supported by this module.
 *
 * All value counts, primary/alias text, representation text, registration
 * positions and reducer kinds come from the actual HIA callback. The only
 * family constants below select the two CPython transport roles; there is no
 * layout/memory-format name, enumerator-result or property table here.
 *
 * No Tensor, Owner, factory, global-Torch-installation or immortal-refcount
 * compatibility is established by this host-assisted allocation transport.
 *
 * https://docs.python.org/3.12/c-api/typeobj.html
 * https://docs.python.org/3.12/c-api/gcsupport.html
 * https://docs.python.org/3.12/c-api/module.html
 */
#define PY_SSIZE_T_CLEAN
#include <Python.h>
#include <stdint.h>

#if PY_MAJOR_VERSION != 3 || PY_MINOR_VERSION != 12
#error "This transport requires the documented CPython 3.12 full C API"
#endif
#ifdef Py_LIMITED_API
#error "This static-type transport does not claim the Limited API"
#endif

typedef struct {
    PyObject_HEAD
    PyObject *context;
    uint64_t family;
    uint64_t scalar;
} ValueObject;

typedef struct {
    PyObject *backend;
    PyObject *values[2];
    uint64_t counts[2];
    int ready;
} ObjectState;

static struct PyModuleDef context_definition;
static PyTypeObject layout_type;
static PyTypeObject memory_format_type;

static int
context_traverse(PyObject *module, visitproc visit, void *arg)
{
    ObjectState *state = (ObjectState *)PyModule_GetState(module);
    if (state == NULL) return 0;
    Py_VISIT(state->backend);
    Py_VISIT(state->values[0]);
    Py_VISIT(state->values[1]);
    return 0;
}

static int
context_clear(PyObject *module)
{
    ObjectState *state = (ObjectState *)PyModule_GetState(module);
    if (state == NULL) return 0;
    state->ready = 0;
    Py_CLEAR(state->values[0]);
    Py_CLEAR(state->values[1]);
    Py_CLEAR(state->backend);
    state->counts[0] = state->counts[1] = 0;
    return 0;
}

static void
context_free(void *module)
{
    (void)context_clear((PyObject *)module);
}

static struct PyModuleDef context_definition = {
    PyModuleDef_HEAD_INIT,
    "torch",
    "Private HIA layout/memory-format values; no automatic global installation.",
    sizeof(ObjectState),
    NULL, NULL, context_traverse, context_clear, context_free
};

static ObjectState *
context_state(PyObject *context)
{
    if (!PyModule_CheckExact(context) ||
        PyModule_GetDef(context) != &context_definition) {
        PyErr_SetString(PyExc_TypeError, "exact HIA layout/memory-format context required");
        return NULL;
    }
    ObjectState *state = (ObjectState *)PyModule_GetState(context);
    if (state == NULL || !state->ready || state->backend == NULL ||
        state->values[0] == NULL || state->values[1] == NULL) {
        PyErr_SetString(PyExc_RuntimeError, "incomplete HIA layout/memory-format context");
        return NULL;
    }
    for (unsigned family = 0; family < 2; ++family) {
        if (!PyTuple_CheckExact(state->values[family]) ||
            state->counts[family] == 0 || state->counts[family] > 256 ||
            PyTuple_Size(state->values[family]) != (Py_ssize_t)state->counts[family]) {
            PyErr_SetString(PyExc_RuntimeError, "invalid complete HIA value population");
            return NULL;
        }
    }
    return state;
}

static ObjectState *
value_state(PyObject *self)
{
    uint64_t family;
    if (Py_TYPE(self) == &layout_type) {
        family = 0;
    } else if (Py_TYPE(self) == &memory_format_type) {
        family = 1;
    } else {
        PyErr_SetString(PyExc_TypeError, "exact HIA layout or memory-format value required");
        return NULL;
    }
    ValueObject *value = (ValueObject *)self;
    if (value->context == NULL || value->family != family) {
        PyErr_SetString(PyExc_RuntimeError, "missing HIA value context");
        return NULL;
    }
    ObjectState *state = context_state(value->context);
    if (state == NULL) return NULL;
    if (value->scalar >= state->counts[family]) {
        PyErr_SetString(PyExc_RuntimeError, "invalid HIA value index");
        return NULL;
    }
    PyObject *canonical = PyTuple_GetItem(state->values[family],
                                         (Py_ssize_t)value->scalar);
    if (canonical == NULL) return NULL;
    if (canonical != self) {
        PyErr_SetString(PyExc_RuntimeError, "noncanonical HIA value object");
        return NULL;
    }
    return state;
}

static int
native_word(ObjectState *state, uint64_t domain, uint64_t operation,
            uint64_t scalar, uint64_t index, uint64_t *word)
{
    PyObject *domain_object = NULL, *operation_object = NULL;
    PyObject *scalar_object = NULL, *index_object = NULL, *result = NULL;
    int ok = -1;
    if (state->backend == NULL) {
        PyErr_SetString(PyExc_RuntimeError, "closed HIA dtype-object state");
        return -1;
    }
    domain_object = PyLong_FromUnsignedLongLong(domain);
    if (domain_object == NULL) goto done;
    operation_object = PyLong_FromUnsignedLongLong(operation);
    if (operation_object == NULL) goto done;
    scalar_object = PyLong_FromUnsignedLongLong(scalar);
    if (scalar_object == NULL) goto done;
    index_object = PyLong_FromUnsignedLongLong(index);
    if (index_object == NULL) goto done;
    result = PyObject_CallFunctionObjArgs(state->backend, domain_object,
        operation_object, scalar_object, index_object, NULL);
    if (result == NULL) goto done;
    if (!PyLong_CheckExact(result)) {
        PyErr_SetString(PyExc_RuntimeError, "native HIA result is not an exact integer");
        goto done;
    }
    *word = (uint64_t)PyLong_AsUnsignedLongLong(result);
    if (PyErr_Occurred()) goto done;
    ok = 0;
done:
    Py_XDECREF(result);
    Py_XDECREF(index_object);
    Py_XDECREF(scalar_object);
    Py_XDECREF(operation_object);
    Py_XDECREF(domain_object);
    return ok;
}

static PyObject *
native_text(ObjectState *state, uint64_t family, uint64_t length_operation,
            uint64_t byte_operation, uint64_t scalar, int allow_empty)
{
    uint64_t length = 0, word = 0;
    char data[64];
    if (native_word(state, family, length_operation, scalar, 0, &length) < 0)
        return NULL;
    if ((length >> 32) != 0 || length > sizeof(data) ||
        (!allow_empty && length == 0)) {
        PyErr_SetString(PyExc_RuntimeError, "invalid complete HIA value text length");
        return NULL;
    }
    for (uint64_t index = 0; index < length; ++index) {
        if (native_word(state, family, byte_operation, scalar, index, &word) < 0)
            return NULL;
        if ((word >> 32) != 0 || word < 33 || word > 126) {
            PyErr_SetString(PyExc_RuntimeError, "invalid complete HIA value ASCII byte");
            return NULL;
        }
        data[index] = (char)word;
    }
    return PyUnicode_DecodeASCII(data, (Py_ssize_t)length, "strict");
}

static PyObject *
value_repr(PyObject *self)
{
    ObjectState *state = value_state(self);
    if (state == NULL) return NULL;
    ValueObject *value = (ValueObject *)self;
    return native_text(state, value->family, 6, 7, value->scalar, 0);
}

static PyObject *
memory_reduce(PyObject *self, PyObject *ignored)
{
    (void)ignored;
    ObjectState *state = value_state(self);
    if (state == NULL) return NULL;
    ValueObject *value = (ValueObject *)self;
    uint64_t kind = 0;
    if (native_word(state, value->family, 8, value->scalar, 0, &kind) < 0)
        return NULL;
    if (value->family != 1 || kind != 1) {
        PyErr_SetString(PyExc_RuntimeError, "HIA reducer kind does not match the native method slot");
        return NULL;
    }
    /* The actual upstream memory-format reducer returns its qualified name.
     * It does not return the dtype reducer's unqualified primary name. */
    return native_text(state, value->family, 6, 7, value->scalar, 0);
}

static int
value_traverse(PyObject *self, visitproc visit, void *arg)
{
    /* Static types do not own a per-context backend. The only instance edge
     * is its exact context; the tuple/context reverse edge is also visited. */
    Py_VISIT(((ValueObject *)self)->context);
    return 0;
}

static void
value_dealloc(PyObject *self)
{
    PyObject_GC_UnTrack(self);
    Py_CLEAR(((ValueObject *)self)->context);
    PyObject_GC_Del(self);
}

static PyMethodDef memory_methods[] = {
    {"__reduce__", memory_reduce, METH_NOARGS, NULL},
    {NULL, NULL, 0, NULL}
};

static PyTypeObject layout_type = {
    PyVarObject_HEAD_INIT(NULL, 0)
    .tp_name = "torch.layout",
    .tp_basicsize = sizeof(ValueObject),
    .tp_dealloc = value_dealloc,
    .tp_repr = value_repr,
    .tp_flags = Py_TPFLAGS_DEFAULT | Py_TPFLAGS_HAVE_GC |
                Py_TPFLAGS_IMMUTABLETYPE | Py_TPFLAGS_DISALLOW_INSTANTIATION,
    .tp_traverse = value_traverse,
    .tp_free = PyObject_GC_Del
};

static PyTypeObject memory_format_type = {
    PyVarObject_HEAD_INIT(NULL, 0)
    .tp_name = "torch.memory_format",
    .tp_basicsize = sizeof(ValueObject),
    .tp_dealloc = value_dealloc,
    .tp_repr = value_repr,
    .tp_flags = Py_TPFLAGS_DEFAULT | Py_TPFLAGS_HAVE_GC |
                Py_TPFLAGS_IMMUTABLETYPE | Py_TPFLAGS_DISALLOW_INSTANTIATION,
    .tp_traverse = value_traverse,
    .tp_methods = memory_methods,
    .tp_free = PyObject_GC_Del
};

static int
bind_name(PyObject *context, PyObject *name, PyObject *value)
{
    PyObject *previous = PyObject_GetAttr(context, name);
    if (previous != NULL) {
        Py_DECREF(previous);
        PyErr_SetString(PyExc_RuntimeError, "duplicate HIA value namespace name");
        return -1;
    }
    if (!PyErr_ExceptionMatches(PyExc_AttributeError)) return -1;
    PyErr_Clear();
    return PyObject_SetAttr(context, name, value);
}

static PyObject *
create_objects(PyObject *adapter, PyObject *backend)
{
    (void)adapter;
    if (!PyCallable_Check(backend)) {
        PyErr_SetString(PyExc_TypeError, "HIA layout/memory-format backend must be callable");
        return NULL;
    }
    PyObject *context = PyModule_Create(&context_definition);
    PyObject *primary[2] = {NULL, NULL}, *aliases[2] = {NULL, NULL};
    uint64_t order[2][256];
    unsigned char occupied[2][256] = {{0}};
    if (context == NULL) return NULL;
    ObjectState *state = (ObjectState *)PyModule_GetState(context);
    if (state == NULL) goto failed;
    state->backend = Py_NewRef(backend);
    if (PyModule_AddObjectRef(context, "layout", (PyObject *)&layout_type) < 0 ||
        PyModule_AddObjectRef(context, "memory_format", (PyObject *)&memory_format_type) < 0)
        goto failed;

    for (uint64_t family = 0; family < 2; ++family) {
        uint64_t count = 0;
        if (native_word(state, family, 10, 0, 0, &count) < 0) goto failed;
        if ((count >> 32) != 0 || count == 0 || count > 256) {
            PyErr_SetString(PyExc_RuntimeError, "invalid HIA family cardinality");
            goto failed;
        }
        state->counts[family] = count;
        state->values[family] = PyTuple_New((Py_ssize_t)count);
        primary[family] = PyTuple_New((Py_ssize_t)count);
        aliases[family] = PyTuple_New((Py_ssize_t)count);
        if (state->values[family] == NULL || primary[family] == NULL ||
            aliases[family] == NULL) goto failed;
        PyTypeObject *type = family == 0 ? &layout_type : &memory_format_type;
        for (uint64_t scalar = 0; scalar < count; ++scalar) {
            uint64_t kind = 0, position = 0;
            if (native_word(state, family, 8, scalar, 0, &kind) < 0 ||
                native_word(state, family, 9, scalar, 0, &position) < 0) goto failed;
            if (kind != family || (position >> 32) != 0 ||
                position >= count || occupied[family][position]) {
                PyErr_SetString(PyExc_RuntimeError, "invalid HIA reducer role or complete registration permutation");
                goto failed;
            }
            occupied[family][position] = 1;
            order[family][position] = scalar;
            ValueObject *value = PyObject_GC_New(ValueObject, type);
            if (value == NULL) goto failed;
            value->context = Py_NewRef(context);
            value->family = family;
            value->scalar = scalar;
            PyObject_GC_Track(value);
            /* PyTuple_SetItem steals the new instance, including on error. */
            if (PyTuple_SetItem(state->values[family], (Py_ssize_t)scalar,
                                (PyObject *)value) < 0) goto failed;
            PyObject *name = native_text(state, family, 0, 1, scalar, 0);
            if (name == NULL) goto failed;
            if (PyTuple_SetItem(primary[family], (Py_ssize_t)scalar, name) < 0)
                goto failed;
            name = native_text(state, family, 2, 3, scalar, 1);
            if (name == NULL) goto failed;
            if (PyTuple_SetItem(aliases[family], (Py_ssize_t)scalar, name) < 0)
                goto failed;
        }
    }

    /* Native registration position, not scalar/enumerator order or address,
     * determines insertion order. Primaries of both families precede legacy
     * aliases, matching the distinct upstream registration/alias stages. */
    for (uint64_t family = 0; family < 2; ++family) {
        for (uint64_t position = 0; position < state->counts[family]; ++position) {
            if (!occupied[family][position]) {
                PyErr_SetString(PyExc_RuntimeError, "incomplete HIA registration permutation");
                goto failed;
            }
            uint64_t scalar = order[family][position];
            PyObject *name = PyTuple_GetItem(primary[family], (Py_ssize_t)scalar);
            PyObject *value = PyTuple_GetItem(state->values[family], (Py_ssize_t)scalar);
            if (name == NULL || value == NULL || bind_name(context, name, value) < 0)
                goto failed;
        }
    }
    for (uint64_t family = 0; family < 2; ++family) {
        for (uint64_t scalar = 0; scalar < state->counts[family]; ++scalar) {
            PyObject *name = PyTuple_GetItem(aliases[family], (Py_ssize_t)scalar);
            PyObject *value = PyTuple_GetItem(state->values[family], (Py_ssize_t)scalar);
            if (name == NULL || value == NULL) goto failed;
            Py_ssize_t length = PyUnicode_GetLength(name);
            if (length < 0) goto failed;
            if (length != 0 && bind_name(context, name, value) < 0) goto failed;
        }
    }
    for (unsigned family = 0; family < 2; ++family) {
        Py_CLEAR(primary[family]);
        Py_CLEAR(aliases[family]);
    }
    state->ready = 1;
    return context;

failed:
    if (!PyErr_Occurred())
        PyErr_SetString(PyExc_RuntimeError, "layout/memory-format context creation failed");
    PyObject *error = PyErr_GetRaisedException();
    for (unsigned family = 0; family < 2; ++family) {
        Py_XDECREF(primary[family]);
        Py_XDECREF(aliases[family]);
    }
    (void)context_clear(context);
    Py_DECREF(context);
    PyErr_SetRaisedException(error);
    return NULL;
}

static PyObject *
canonical_values(PyObject *adapter, PyObject *context)
{
    (void)adapter;
    ObjectState *state = context_state(context);
    return state == NULL ? NULL : PyTuple_Pack(2, state->values[0], state->values[1]);
}

static PyObject *
value_context(PyObject *adapter, PyObject *value)
{
    (void)adapter;
    if (value_state(value) == NULL) return NULL;
    return Py_NewRef(((ValueObject *)value)->context);
}

static PyMethodDef adapter_methods[] = {
    {"create", create_objects, METH_O,
     "Create one private context whose complete value metadata is read from HIA."},
    {"values", canonical_values, METH_O,
     "Return the two exact per-context canonical tuples in transport family order."},
    {"owner", value_context, METH_O,
     "Return the exact owning context of a live canonical value."},
    {NULL, NULL, 0, NULL}
};

static int
adapter_exec(PyObject *module)
{
    if (PyType_Ready(&layout_type) < 0 ||
        PyType_Ready(&memory_format_type) < 0) return -1;
    if (PyModule_AddIntConstant(module, "API_VERSION", 1) < 0 ||
        PyModule_AddIntConstant(module, "SHARED_STATIC_TYPES", 1) < 0 ||
        PyModule_AddIntConstant(module, "MAIN_INTERPRETER_ONLY", 1) < 0 ||
        PyModule_AddStringConstant(module, "OBJECT_TRANSPORT",
            "CPython-3.12-public-full-C-API/static-types") < 0) return -1;
    return 0;
}

static PyModuleDef_Slot adapter_slots[] = {
    {Py_mod_exec, (void *)adapter_exec},
    {Py_mod_multiple_interpreters, Py_MOD_MULTIPLE_INTERPRETERS_NOT_SUPPORTED},
    {0, NULL}
};

static struct PyModuleDef adapter_definition = {
    PyModuleDef_HEAD_INIT,
    "_heptatorch_layout_memory_format_adapter",
    "Documented CPython transport; actual HIA supplies all value metadata.",
    0, adapter_methods, adapter_slots, NULL, NULL, NULL
};

PyMODINIT_FUNC
PyInit__heptatorch_layout_memory_format_adapter(void)
{
    return PyModuleDef_Init(&adapter_definition);
}

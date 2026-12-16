/* Documented host CPython object transport for HIA dtype semantics.
 *
 * Scalar IDs, property values and all dtype names come from native callbacks.
 * This extension owns CPython allocation, descriptors, references and exception
 * construction. It contains no dtype-name or property table.
 *
 * The private context is not installed as torch. Global installation, pickle
 * lookup, static-type/immortal-refcount parity and a complete Python frontend
 * remain separate, unqualified contracts.
 *
 * https://docs.python.org/3.12/c-api/type.html
 * https://docs.python.org/3.12/c-api/module.html
 * https://docs.python.org/3.12/howto/isolating-extensions.html
 */
#define PY_SSIZE_T_CLEAN
#define Py_LIMITED_API 0x030C0000
#include <Python.h>
#include <stdint.h>

typedef struct {
    PyObject_HEAD
    uint64_t scalar;
} DTypeObject;

typedef struct {
    PyObject *backend;
    PyObject *dtype_type;
    PyObject *values;
} ObjectState;

static struct PyModuleDef context_definition;

static int
context_traverse(PyObject *module, visitproc visit, void *arg)
{
    ObjectState *state = (ObjectState *)PyModule_GetState(module);
    if (state == NULL) return 0;
    Py_VISIT(state->backend);
    Py_VISIT(state->dtype_type);
    Py_VISIT(state->values);
    return 0;
}

static int
context_clear(PyObject *module)
{
    ObjectState *state = (ObjectState *)PyModule_GetState(module);
    if (state == NULL) return 0;
    Py_CLEAR(state->values);
    Py_CLEAR(state->dtype_type);
    Py_CLEAR(state->backend);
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
    "Private HIA dtype-object binding; no global Torch installation.",
    sizeof(ObjectState),
    NULL, NULL, context_traverse, context_clear, context_free
};

static ObjectState *
context_state(PyObject *context)
{
    if (!PyModule_CheckExact(context) ||
        PyModule_GetDef(context) != &context_definition) {
        PyErr_SetString(PyExc_TypeError, "exact HIA dtype-object context required");
        return NULL;
    }
    ObjectState *state = (ObjectState *)PyModule_GetState(context);
    if (state == NULL || state->backend == NULL ||
        state->dtype_type == NULL || state->values == NULL) {
        PyErr_SetString(PyExc_RuntimeError, "incomplete HIA dtype-object context");
        return NULL;
    }
    return state;
}

static ObjectState *
dtype_state(PyObject *self)
{
    /* No BASETYPE flag: a receiver cannot have a subclass's module layout.
     * CPython descriptors check receivers before invoking these slots. */
    ObjectState *state = (ObjectState *)PyType_GetModuleState(Py_TYPE(self));
    if (state == NULL) {
        if (!PyErr_Occurred())
            PyErr_SetString(PyExc_RuntimeError, "missing HIA dtype-object state");
        return NULL;
    }
    uint64_t scalar = ((DTypeObject *)self)->scalar;
    if (state->backend == NULL || state->dtype_type == NULL ||
        state->values == NULL || Py_TYPE(self) != (PyTypeObject *)state->dtype_type ||
        scalar >= 47 || PyTuple_Size(state->values) != 47) {
        PyErr_SetString(PyExc_RuntimeError, "invalid HIA dtype-object association");
        return NULL;
    }
    PyObject *canonical = PyTuple_GetItem(state->values, (Py_ssize_t)scalar);
    if (canonical == NULL) return NULL;
    if (canonical != self) {
        PyErr_SetString(PyExc_RuntimeError, "noncanonical HIA dtype object");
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
native_text(ObjectState *state, uint64_t domain, uint64_t length_operation,
            uint64_t byte_operation, uint64_t scalar, unsigned maximum,
            int allow_empty)
{
    uint64_t length = 0, word = 0;
    char data[16];
    if (native_word(state, domain, length_operation, scalar, 0, &length) < 0)
        return NULL;
    if ((length >> 32) != 0 || length > maximum ||
        maximum > sizeof(data) || (!allow_empty && length == 0)) {
        PyErr_SetString(PyExc_RuntimeError, "invalid complete HIA dtype text length");
        return NULL;
    }
    for (uint64_t index = 0; index < length; ++index) {
        if (native_word(state, domain, byte_operation, scalar, index, &word) < 0)
            return NULL;
        if ((word >> 32) != 0 || word < 33 || word > 126) {
            PyErr_SetString(PyExc_RuntimeError, "invalid complete HIA dtype ASCII byte");
            return NULL;
        }
        data[index] = (char)word;
    }
    return PyUnicode_DecodeASCII(data, (Py_ssize_t)length, "strict");
}

static PyObject *
property_value(PyObject *self, uint64_t operation)
{
    ObjectState *state = dtype_state(self);
    if (state == NULL) return NULL;
    uint64_t scalar = ((DTypeObject *)self)->scalar;
    if (operation == 6)
        return native_text(state, 0, 6, 7, scalar, 10, 0);
    uint64_t word = 0;
    if (native_word(state, 0, operation, scalar, 0, &word) < 0)
        return NULL;
    uint64_t status = word >> 32, value = word & UINT64_C(0xffffffff);
    if (status != 0) {
        if (value != 0) {
            PyErr_SetString(PyExc_RuntimeError, "nonzero payload in HIA dtype error");
            return NULL;
        }
        if (operation == 2 && status == 2) {
            PyErr_SetString(PyExc_RuntimeError, "isSignedType not supported for quantized types");
        } else if (operation == 2 && status == 3) {
            PyErr_SetString(PyExc_RuntimeError, "Bits types are undefined");
        } else if (operation == 5 && status == 4) {
            PyObject *name = native_text(state, 1, 4, 5, scalar, 16, 0);
            if (name == NULL) return NULL;
            PyObject *message = PyUnicode_FromFormat("Unknown Complex ScalarType for %U", name);
            Py_DECREF(name);
            if (message == NULL) return NULL;
            PyErr_SetObject(PyExc_RuntimeError, message);
            Py_DECREF(message);
        } else {
            PyErr_SetString(PyExc_RuntimeError, "unexpected HIA dtype property status");
        }
        return NULL;
    }
    if (operation <= 2) {
        if (value > 1) {
            PyErr_SetString(PyExc_RuntimeError, "nonboolean HIA dtype property");
            return NULL;
        }
        return PyBool_FromLong((long)value);
    }
    if (operation == 3) {
        if (value == 0) {
            PyErr_SetString(PyExc_RuntimeError, "zero HIA dtype itemsize");
            return NULL;
        }
        return PyLong_FromUnsignedLongLong(value);
    }
    if ((operation == 4 || operation == 5) && value < 47) {
        PyObject *result = PyTuple_GetItem(state->values, (Py_ssize_t)value);
        return result == NULL ? NULL : Py_NewRef(result);
    }
    PyErr_SetString(PyExc_RuntimeError, "invalid HIA dtype result object");
    return NULL;
}

static PyObject *
dtype_get(PyObject *self, void *closure)
{
    return property_value(self, (uint64_t)(uintptr_t)closure);
}

static PyObject *
dtype_to_real(PyObject *self, PyObject *ignored)
{
    (void)ignored;
    return property_value(self, 4);
}

static PyObject *
dtype_to_complex(PyObject *self, PyObject *ignored)
{
    (void)ignored;
    return property_value(self, 5);
}

static PyObject *
dtype_reduce(PyObject *self, PyObject *ignored)
{
    (void)ignored;
    ObjectState *state = dtype_state(self);
    if (state == NULL) return NULL;
    return native_text(state, 1, 0, 1, ((DTypeObject *)self)->scalar, 16, 0);
}

static PyObject *
dtype_repr(PyObject *self)
{
    PyObject *name = dtype_reduce(self, NULL);
    if (name == NULL) return NULL;
    PyObject *result = PyUnicode_FromFormat("torch.%U", name);
    Py_DECREF(name);
    return result;
}

static int
dtype_traverse(PyObject *self, visitproc visit, void *arg)
{
    /* Each heap instance owns its type; the type owns its associated module.
     * Visit the type so the module/singleton cycle is collectable after the
     * last external object, type or descriptor dies. Default heap tp_dealloc
     * performs GC untracking, tp_free and the final type DECREF. */
    Py_VISIT(Py_TYPE(self));
    return 0;
}

static PyGetSetDef dtype_properties[] = {
    {"is_floating_point", dtype_get, NULL, NULL, (void *)(uintptr_t)0},
    {"is_complex", dtype_get, NULL, NULL, (void *)(uintptr_t)1},
    {"is_signed", dtype_get, NULL, NULL, (void *)(uintptr_t)2},
    {"itemsize", dtype_get, NULL, NULL, (void *)(uintptr_t)3},
    {"abbr", dtype_get, NULL, NULL, (void *)(uintptr_t)6},
    {NULL, NULL, NULL, NULL, NULL}
};

static PyMethodDef dtype_methods[] = {
    {"__reduce__", dtype_reduce, METH_NOARGS, NULL},
    {"to_real", dtype_to_real, METH_NOARGS, NULL},
    {"to_complex", dtype_to_complex, METH_NOARGS, NULL},
    {NULL, NULL, 0, NULL}
};

static PyType_Slot dtype_slots[] = {
    {Py_tp_repr, (void *)dtype_repr},
    {Py_tp_traverse, (void *)dtype_traverse},
    {Py_tp_methods, dtype_methods},
    {Py_tp_getset, dtype_properties},
    {0, NULL}
};

static PyType_Spec dtype_specification = {
    "torch.dtype", sizeof(DTypeObject), 0,
    Py_TPFLAGS_DEFAULT | Py_TPFLAGS_HAVE_GC |
        Py_TPFLAGS_IMMUTABLETYPE | Py_TPFLAGS_DISALLOW_INSTANTIATION,
    dtype_slots
};

static int
bind_name(PyObject *context, PyObject *name, PyObject *value)
{
    PyObject *previous = PyObject_GetAttr(context, name);
    if (previous != NULL) {
        Py_DECREF(previous);
        PyErr_SetString(PyExc_RuntimeError, "duplicate HIA dtype namespace name");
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
        PyErr_SetString(PyExc_TypeError, "HIA dtype backend must be callable");
        return NULL;
    }
    PyObject *context = PyModule_Create(&context_definition);
    if (context == NULL) return NULL;
    ObjectState *state = (ObjectState *)PyModule_GetState(context);
    if (state == NULL) goto failed;
    state->backend = Py_NewRef(backend);
    state->dtype_type = PyType_FromModuleAndSpec(context, &dtype_specification, NULL);
    if (state->dtype_type == NULL) goto failed;
    state->values = PyTuple_New(47);
    if (state->values == NULL) goto failed;
    for (uint64_t scalar = 0; scalar < 47; ++scalar) {
        DTypeObject *value = (DTypeObject *)PyType_GenericAlloc(
            (PyTypeObject *)state->dtype_type, 0);
        if (value == NULL) goto failed;
        value->scalar = scalar;
        /* PyTuple_SetItem steals value, including on its error path. */
        if (PyTuple_SetItem(state->values, (Py_ssize_t)scalar,
                            (PyObject *)value) < 0) goto failed;
    }
    if (PyModule_AddObjectRef(context, "dtype", state->dtype_type) < 0) goto failed;
    unsigned names = 0;
    for (uint64_t scalar = 0; scalar < 47; ++scalar) {
        PyObject *value = PyTuple_GetItem(state->values, (Py_ssize_t)scalar);
        PyObject *name = NULL;
        if (value == NULL) goto failed;
        name = native_text(state, 1, 0, 1, scalar, 16, 0);
        if (name == NULL) goto failed;
        int assigned = bind_name(context, name, value);
        Py_DECREF(name);
        if (assigned < 0) goto failed;
        ++names;
        name = native_text(state, 1, 2, 3, scalar, 7, 1);
        if (name == NULL) goto failed;
        Py_ssize_t length = PyUnicode_GetLength(name);
        if (length < 0) {
            Py_DECREF(name);
            goto failed;
        }
        if (length != 0) {
            assigned = bind_name(context, name, value);
            Py_DECREF(name);
            if (assigned < 0) goto failed;
            ++names;
        } else {
            Py_DECREF(name);
        }
    }
    if (names != 57) {
        PyErr_SetString(PyExc_RuntimeError, "incomplete HIA dtype namespace");
        goto failed;
    }
    return context;
failed:
    /* Preserve the original exception through partial-state reference cleanup.
     * Get/SetRaisedException are documented CPython3.12 Stable API functions. */
    if (!PyErr_Occurred())
        PyErr_SetString(PyExc_RuntimeError, "dtype-object context creation failed");
    PyObject *error = PyErr_GetRaisedException();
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
    return state == NULL ? NULL : Py_NewRef(state->values);
}

static PyMethodDef adapter_methods[] = {
    {"create", create_objects, METH_O,
     "Create one private47-singleton namespace backed by real HIA calls."},
    {"values", canonical_values, METH_O,
     "Return the exact canonical tuple owned by an admitted private context."},
    {NULL, NULL, 0, NULL}
};

static struct PyModuleDef adapter_definition = {
    PyModuleDef_HEAD_INIT,
    "_heptatorch_dtype_object_adapter",
    "Documented CPython object transport; HIA owns dtype values and metadata.",
    0, adapter_methods, NULL, NULL, NULL, NULL
};

PyMODINIT_FUNC
PyInit__heptatorch_dtype_object_adapter(void)
{
    PyObject *module = PyModule_Create(&adapter_definition);
    if (module == NULL) return NULL;
    if (PyModule_AddIntConstant(module, "API_VERSION", 1) < 0 ||
        PyModule_AddIntConstant(module, "CANONICAL_DTYPES", 47) < 0 ||
        PyModule_AddIntConstant(module, "NAMESPACE_BINDINGS", 57) < 0 ||
        PyModule_AddStringConstant(module, "OBJECT_TRANSPORT",
            "PyType_FromModuleAndSpec/CPython-3.12-Limited-API") < 0) {
        Py_DECREF(module);
        return NULL;
    }
    return module;
}

/* CPython3.12 full public-C-API transport for real HIA device values.
 *
 * No host device enum/name/result table. Every value, string byte, signed index,
 * hash and device comparison is supplied by the actual HIA callback.
 * Static type objects hold no context/backend reference. Each instance owns its
 * exact context; construction uses explicit adapter activation, never a hidden
 * owner slot. Context/adapter cycles participate in ordinary documented GC.
 *
 * This extension supports the main interpreter only. Its installation lifetime
 * and the separate Python argument/context protocol are tested independently.
 * https://docs.python.org/3.12/c-api/gcsupport.html
 * https://docs.python.org/3.12/c-api/module.html
 * https://docs.python.org/3.12/c-api/typeobj.html
 */
#define PY_SSIZE_T_CLEAN
#include <Python.h>
#include <stdint.h>

typedef struct {
    PyObject_HEAD
    PyObject *context;
    uint64_t descriptor;
} DeviceObject;

typedef struct {
    PyObject *backend;
    PyObject *constructor;
    PyObject *enter;
    PyObject *exit;
    PyObject *adapter;
    int ready;
} ObjectState;

typedef struct {
    PyObject *active;
} AdapterState;

static struct PyModuleDef context_definition;
static struct PyModuleDef adapter_definition;
static PyTypeObject device_type;
/* Borrowed module pointer, cleared by adapter_free. The module state owns the
 * active context and is fully traversed; this pointer is never an extra owner. */
static PyObject *installed_adapter = NULL;

static int
context_traverse(PyObject *module, visitproc visit, void *arg)
{
    ObjectState *state = (ObjectState *)PyModule_GetState(module);
    if (state == NULL) return 0;
    Py_VISIT(state->backend);
    Py_VISIT(state->constructor);
    Py_VISIT(state->enter);
    Py_VISIT(state->exit);
    Py_VISIT(state->adapter);
    return 0;
}

static int
context_clear(PyObject *module)
{
    ObjectState *state = (ObjectState *)PyModule_GetState(module);
    if (state == NULL) return 0;
    state->ready = 0;
    Py_CLEAR(state->constructor);
    Py_CLEAR(state->enter);
    Py_CLEAR(state->exit);
    Py_CLEAR(state->backend);
    Py_CLEAR(state->adapter);
    return 0;
}

static void
context_free(void *module)
{
    (void)context_clear((PyObject *)module);
}

static struct PyModuleDef context_definition = {
    PyModuleDef_HEAD_INIT, "torch",
    "Explicit HIA device namespace; installing it is a separate operation.",
    sizeof(ObjectState), NULL, NULL,
    context_traverse, context_clear, context_free
};

static ObjectState *
context_state(PyObject *context)
{
    if (!PyModule_CheckExact(context) ||
        PyModule_GetDef(context) != &context_definition) {
        PyErr_SetString(PyExc_TypeError, "exact HIA device context required");
        return NULL;
    }
    ObjectState *state = (ObjectState *)PyModule_GetState(context);
    if (state == NULL || !state->ready || state->backend == NULL ||
        state->constructor == NULL || state->enter == NULL ||
        state->exit == NULL || state->adapter == NULL) {
        PyErr_SetString(PyExc_RuntimeError, "closed or incomplete HIA device context");
        return NULL;
    }
    return state;
}

static ObjectState *
value_state(PyObject *self)
{
    if (Py_TYPE(self) != &device_type || ((DeviceObject *)self)->context == NULL) {
        PyErr_SetString(PyExc_TypeError, "live exact HIA device instance required");
        return NULL;
    }
    return context_state(((DeviceObject *)self)->context);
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


static int
valid_word(uint64_t word)
{
    if ((word >> 32) != 0) {
        PyErr_SetString(PyExc_RuntimeError, "unexpected HIA device value status");
        return -1;
    }
    return 0;
}

static PyObject *
native_text(ObjectState *state, uint64_t descriptor, uint64_t style)
{
    uint64_t length = 0, word = 0;
    char data[128];
    uint64_t length_operation = style == 0 ? 5 : style == 1 ? 6 : 7;
    if (native_word(state, 4, descriptor, length_operation, 0, &length) < 0)
        return NULL;
    if (valid_word(length) < 0) return NULL;
    if (length == 0 || length > sizeof(data)) {
        PyErr_SetString(PyExc_RuntimeError, "invalid complete HIA device text length");
        return NULL;
    }
    for (uint64_t index = 0; index < length; ++index) {
        if (native_word(state, 5, descriptor, style, index, &word) < 0)
            return NULL;
        if (valid_word(word) < 0) return NULL;
        if (word < 32 || word > 126) {
            PyErr_SetString(PyExc_RuntimeError, "invalid complete HIA device ASCII byte");
            return NULL;
        }
        data[index] = (char)word;
    }
    return PyUnicode_DecodeASCII(data, (Py_ssize_t)length, "strict");
}

static PyObject *
device_repr(PyObject *self)
{
    ObjectState *state = value_state(self);
    return state == NULL ? NULL :
        native_text(state, ((DeviceObject *)self)->descriptor, 1);
}

static PyObject *
device_str(PyObject *self)
{
    ObjectState *state = value_state(self);
    return state == NULL ? NULL :
        native_text(state, ((DeviceObject *)self)->descriptor, 0);
}

static PyObject *
device_name(PyObject *self, void *closure)
{
    (void)closure;
    ObjectState *state = value_state(self);
    return state == NULL ? NULL :
        native_text(state, ((DeviceObject *)self)->descriptor, 2);
}

static PyObject *
device_index(PyObject *self, void *closure)
{
    (void)closure;
    ObjectState *state = value_state(self);
    uint64_t present = 0, word = 0;
    if (state == NULL) return NULL;
    uint64_t descriptor = ((DeviceObject *)self)->descriptor;
    if (native_word(state, 4, descriptor, 2, 0, &present) < 0)
        return NULL;
    if (valid_word(present) < 0) return NULL;
    if (present > 1) {
        PyErr_SetString(PyExc_RuntimeError, "invalid HIA has-index boolean");
        return NULL;
    }
    if (!present) Py_RETURN_NONE;
    if (native_word(state, 4, descriptor, 1, 0, &word) < 0)
        return NULL;
    /* Property1 is signed-u64 data, not packed status. No signed overflow or
     * implementation-defined uint64-to-int64 conversion is used here. */
    if (word <= 127)
        return PyLong_FromLongLong((long long)word);
    if (word >= UINT64_MAX - UINT64_C(127))
        return PyLong_FromLongLong(-1 - (long long)(UINT64_MAX - word));
    PyErr_SetString(PyExc_RuntimeError, "invalid HIA signed DeviceIndex word");
    return NULL;
}

static Py_hash_t
device_hash(PyObject *self)
{
    ObjectState *state = value_state(self);
    uint64_t word = 0;
    if (state == NULL ||
        native_word(state, 4, ((DeviceObject *)self)->descriptor, 3, 0, &word) < 0)
        return -1;
    if (valid_word(word) < 0) return -1;
    return (Py_hash_t)(word % (uint64_t)PY_SSIZE_T_MAX);
}

static PyObject *
device_compare(PyObject *left, PyObject *right, int operation)
{
    if (Py_TYPE(left) != &device_type || Py_TYPE(right) != &device_type)
        Py_RETURN_NOTIMPLEMENTED;
    ObjectState *state = value_state(left);
    if (state == NULL || value_state(right) == NULL) return NULL;
    uint64_t op, word = 0;
    switch (operation) {
        case Py_EQ: op = 0; break;
        case Py_NE: op = 1; break;
        case Py_LT: op = 2; break;
        case Py_LE: op = 3; break;
        case Py_GT: op = 4; break;
        case Py_GE: op = 5; break;
        default:
            PyErr_SetString(PyExc_TypeError, "unexpected comparison op");
            return NULL;
    }
    if (native_word(state, 6, ((DeviceObject *)left)->descriptor,
                    ((DeviceObject *)right)->descriptor, op, &word) < 0)
        return NULL;
    if ((word >> 32) == 14 && (word & UINT64_C(0xffffffff)) == 0) {
        PyErr_SetString(PyExc_TypeError, "comparison not implemented");
        return NULL;
    }
    if (valid_word(word) < 0) return NULL;
    if (word > 1) {
        PyErr_SetString(PyExc_RuntimeError, "invalid HIA comparison boolean");
        return NULL;
    }
    return PyBool_FromLong((long)word);
}

static PyObject *
device_new(PyTypeObject *type, PyObject *args, PyObject *kwargs)
{
    if (type != &device_type) {
        PyErr_SetString(PyExc_TypeError, "exact torch.device type required");
        return NULL;
    }
    AdapterState *adapter = installed_adapter == NULL ? NULL :
        (AdapterState *)PyModule_GetState(installed_adapter);
    if (adapter == NULL || adapter->active == NULL) {
        PyErr_SetString(PyExc_RuntimeError, "no active HIA device context");
        return NULL;
    }
    /* The exact active context is retained across arbitrary Python callbacks.
     * A reentrant activation change never changes this construction's owner. */
    PyObject *context = Py_NewRef(adapter->active);
    ObjectState *state = context_state(context);
    if (state == NULL) { Py_DECREF(context); return NULL; }
    PyObject *result = PyObject_CallFunctionObjArgs(state->constructor,
        state->backend, args, kwargs == NULL ? Py_None : kwargs, NULL);
    if (result == NULL) { Py_DECREF(context); return NULL; }
    if (!PyLong_CheckExact(result)) {
        Py_DECREF(result); Py_DECREF(context);
        PyErr_SetString(PyExc_RuntimeError, "device constructor returned noninteger descriptor");
        return NULL;
    }
    uint64_t descriptor = (uint64_t)PyLong_AsUnsignedLongLong(result);
    Py_DECREF(result);
    if (PyErr_Occurred()) { Py_DECREF(context); return NULL; }
    uint64_t checked = 0;
    if (native_word(state, 4, descriptor, 0, 0, &checked) < 0 ||
        valid_word(checked) < 0) {
        Py_DECREF(context); return NULL;
    }
    DeviceObject *value = PyObject_GC_New(DeviceObject, &device_type);
    if (value == NULL) { Py_DECREF(context); return NULL; }
    value->context = context;
    value->descriptor = descriptor;
    PyObject_GC_Track(value);
    return (PyObject *)value;
}

static PyObject *
device_reduce(PyObject *self, PyObject *unused)
{
    (void)unused;
    if (value_state(self) == NULL) return NULL;
    PyObject *module = PyImport_ImportModule("torch");
    if (module == NULL) return NULL;
    PyObject *constructor = PyObject_GetAttrString(module, "device");
    Py_DECREF(module);
    if (constructor == NULL) return NULL;
    PyObject *name = device_name(self, NULL);
    if (name == NULL) { Py_DECREF(constructor); return NULL; }
    PyObject *index = device_index(self, NULL);
    if (index == NULL) { Py_DECREF(name); Py_DECREF(constructor); return NULL; }
    PyObject *args = index == Py_None ? PyTuple_Pack(1, name) :
                                      PyTuple_Pack(2, name, index);
    Py_DECREF(name); Py_DECREF(index);
    if (args == NULL) { Py_DECREF(constructor); return NULL; }
    PyObject *result = PyTuple_Pack(2, constructor, args);
    Py_DECREF(constructor); Py_DECREF(args);
    return result;
}

static PyObject *
device_enter(PyObject *self, PyObject *unused)
{
    (void)unused;
    ObjectState *state = value_state(self);
    if (state == NULL) return NULL;
    PyObject *result = PyObject_CallFunctionObjArgs(state->enter,
        ((DeviceObject *)self)->context, self, NULL);
    if (result == NULL) return NULL;
    if (result != Py_None) {
        Py_DECREF(result);
        PyErr_SetString(PyExc_RuntimeError, "device context enter returned unexpected value");
        return NULL;
    }
    Py_DECREF(result);
    return Py_NewRef(self);
}

static PyObject *
device_exit(PyObject *self, PyObject *args)
{
    ObjectState *state = value_state(self);
    if (state == NULL) return NULL;
    PyObject *result = PyObject_CallFunctionObjArgs(state->exit,
        ((DeviceObject *)self)->context, self, args, NULL);
    if (result == NULL) return NULL;
    if (result != Py_None) {
        Py_DECREF(result);
        PyErr_SetString(PyExc_RuntimeError, "device context exit returned unexpected value");
        return NULL;
    }
    return result;
}

static int
device_traverse(PyObject *self, visitproc visit, void *arg)
{
    Py_VISIT(((DeviceObject *)self)->context);
    return 0;
}

static int
device_clear(PyObject *self)
{
    Py_CLEAR(((DeviceObject *)self)->context);
    return 0;
}

static void
device_dealloc(PyObject *self)
{
    PyObject_GC_UnTrack(self);
    (void)device_clear(self);
    PyObject_GC_Del(self);
}

static PyMethodDef device_methods[] = {
    {"__reduce__", device_reduce, METH_NOARGS, NULL},
    {"__enter__", device_enter, METH_NOARGS, NULL},
    {"__exit__", device_exit, METH_VARARGS, NULL},
    {NULL, NULL, 0, NULL}
};

static PyGetSetDef device_getset[] = {
    {"type", device_name, NULL, NULL, NULL},
    {"index", device_index, NULL, NULL, NULL},
    {NULL, NULL, NULL, NULL, NULL}
};

static PyTypeObject device_type = {
    PyVarObject_HEAD_INIT(NULL, 0)
    .tp_name = "torch.device",
    .tp_basicsize = sizeof(DeviceObject),
    .tp_dealloc = device_dealloc,
    .tp_repr = device_repr,
    .tp_hash = device_hash,
    .tp_str = device_str,
    .tp_flags = Py_TPFLAGS_DEFAULT | Py_TPFLAGS_HAVE_GC | Py_TPFLAGS_IMMUTABLETYPE,
    .tp_traverse = device_traverse,
    .tp_clear = device_clear,
    .tp_richcompare = device_compare,
    .tp_methods = device_methods,
    .tp_getset = device_getset,
    .tp_new = device_new,
    .tp_free = PyObject_GC_Del
};

static PyObject *
create_context(PyObject *adapter, PyObject *args)
{
    PyObject *backend, *constructor, *enter, *exit;
    if (!PyArg_ParseTuple(args, "OOOO:create", &backend, &constructor, &enter, &exit))
        return NULL;
    if (!PyCallable_Check(backend) || !PyCallable_Check(constructor) ||
        !PyCallable_Check(enter) || !PyCallable_Check(exit)) {
        PyErr_SetString(PyExc_TypeError, "four callable HIA device transports required");
        return NULL;
    }
    PyObject *context = PyModule_Create(&context_definition);
    if (context == NULL) return NULL;
    ObjectState *state = (ObjectState *)PyModule_GetState(context);
    if (state == NULL) { Py_DECREF(context); return NULL; }
    state->backend = Py_NewRef(backend);
    state->constructor = Py_NewRef(constructor);
    state->enter = Py_NewRef(enter);
    state->exit = Py_NewRef(exit);
    state->adapter = Py_NewRef(adapter);
    uint64_t count = 0;
    if (native_word(state, 7, 0, 0, 0, &count) < 0) goto failed;
    if (valid_word(count) < 0) goto failed;
    if (count == 0 || count > 256) {
        PyErr_SetString(PyExc_RuntimeError, "invalid complete HIA registration count");
        goto failed;
    }
    if (PyModule_AddObjectRef(context, "device", (PyObject *)&device_type) < 0)
        goto failed;
    state->ready = 1;
    return context;
failed:
    if (!PyErr_Occurred())
        PyErr_SetString(PyExc_RuntimeError, "HIA device context construction failed");
    PyObject *error = PyErr_GetRaisedException();
    (void)context_clear(context);
    Py_DECREF(context);
    PyErr_SetRaisedException(error);
    return NULL;
}

static PyObject *
activate_context(PyObject *module, PyObject *context)
{
    AdapterState *state = (AdapterState *)PyModule_GetState(module);
    if (state == NULL) return NULL;
    if (context != Py_None) {
        ObjectState *candidate = context_state(context);
        if (candidate == NULL) return NULL;
        if (candidate->adapter != module) {
            PyErr_SetString(PyExc_TypeError, "context belongs to a different HIA adapter");
            return NULL;
        }
    }
    PyObject *previous = state->active == NULL ? Py_NewRef(Py_None) :
                                                Py_NewRef(state->active);
    PyObject *replacement = context == Py_None ? NULL : Py_NewRef(context);
    Py_XSETREF(state->active, replacement);
    return previous;
}

static PyObject *
current_context(PyObject *module, PyObject *unused)
{
    (void)unused;
    AdapterState *state = (AdapterState *)PyModule_GetState(module);
    if (state == NULL) return NULL;
    return state->active == NULL ? Py_NewRef(Py_None) : Py_NewRef(state->active);
}

static PyObject *
value_context(PyObject *module, PyObject *value)
{
    (void)module;
    if (value_state(value) == NULL) return NULL;
    return Py_NewRef(((DeviceObject *)value)->context);
}

static PyObject *
value_descriptor(PyObject *module, PyObject *value)
{
    (void)module;
    if (value_state(value) == NULL) return NULL;
    return PyLong_FromUnsignedLongLong(((DeviceObject *)value)->descriptor);
}

static PyObject *
is_device(PyObject *module, PyObject *value)
{
    (void)module;
    return PyBool_FromLong(Py_TYPE(value) == &device_type);
}

static PyObject *
scalar_kind(PyObject *module, PyObject *value)
{
    (void)module;
    /* These are transport argument categories, never DeviceType values. */
    long kind = Py_TYPE(value) == &device_type ? 4 :
                PyUnicode_Check(value) ? 1 :
                PyBytes_Check(value) ? 2 :
                PyLong_Check(value) && !PyBool_Check(value) ? 3 : 0;
    return PyLong_FromLong(kind);
}

static PyObject *
python_typename(PyObject *module, PyObject *value)
{
    (void)module;
    return PyUnicode_FromString(Py_TYPE(value)->tp_name);
}

static PyObject *
string_bytes(PyObject *module, PyObject *value)
{
    (void)module;
    if (PyBytes_Check(value))
        return PyBytes_FromStringAndSize(PyBytes_AS_STRING(value), PyBytes_GET_SIZE(value));
    if (PyUnicode_Check(value)) {
        Py_ssize_t length = 0;
        const char *data = PyUnicode_AsUTF8AndSize(value, &length);
        if (data == NULL) {
            PyErr_SetString(PyExc_RuntimeError, "error unpacking string as utf-8");
            return NULL;
        }
        return PyBytes_FromStringAndSize(data, length);
    }
    PyErr_SetString(PyExc_RuntimeError, "unpackString: expected bytes or unicode object");
    return NULL;
}

static PyMethodDef adapter_methods[] = {
    {"create", create_context, METH_VARARGS, "Create an inactive explicit HIA device context."},
    {"activate", activate_context, METH_O, "Select a context or deactivate with None; return the previous owner."},
    {"current", current_context, METH_NOARGS, "Return the exact active owner or None."},
    {"owner", value_context, METH_O, "Return an instance's exact retained context."},
    {"descriptor", value_descriptor, METH_O, "Read the immutable native-produced transport descriptor."},
    {"is_device", is_device, METH_O, "Exact extension-type identity, with no host conversion."},
    {"scalar_kind", scalar_kind, METH_O, "Actual CPython argument category; no device enum data."},
    {"typename", python_typename, METH_O, "Actual CPython tp_name for argument errors."},
    {"string_bytes", string_bytes, METH_O, "Unpack the entire real CPython bytes or Unicode payload."},
    {NULL, NULL, 0, NULL}
};

static int
adapter_traverse(PyObject *module, visitproc visit, void *arg)
{
    AdapterState *state = (AdapterState *)PyModule_GetState(module);
    if (state != NULL) Py_VISIT(state->active);
    return 0;
}

static int
adapter_clear(PyObject *module)
{
    AdapterState *state = (AdapterState *)PyModule_GetState(module);
    if (state != NULL) Py_CLEAR(state->active);
    return 0;
}

static void
adapter_free(void *module)
{
    if (installed_adapter == (PyObject *)module) installed_adapter = NULL;
    (void)adapter_clear((PyObject *)module);
}

static int
adapter_exec(PyObject *module)
{
    if (installed_adapter != NULL && installed_adapter != module) {
        PyErr_SetString(PyExc_RuntimeError, "one explicit HIA device adapter per interpreter");
        return -1;
    }
    if (PyType_Ready(&device_type) < 0) return -1;
    if (PyModule_AddObjectRef(module, "device", (PyObject *)&device_type) < 0 ||
        PyModule_AddIntConstant(module, "API_VERSION", 1) < 0 ||
        PyModule_AddIntConstant(module, "MAIN_INTERPRETER_ONLY", 1) < 0 ||
        PyModule_AddStringConstant(module, "OBJECT_TRANSPORT",
            "CPython-3.12-public-full-C-API/static-device-type") < 0)
        return -1;
    installed_adapter = module;
    return 0;
}

static PyModuleDef_Slot adapter_slots[] = {
    {Py_mod_exec, (void *)adapter_exec},
    {Py_mod_multiple_interpreters, Py_MOD_MULTIPLE_INTERPRETERS_NOT_SUPPORTED},
    {0, NULL}
};

static struct PyModuleDef adapter_definition = {
    PyModuleDef_HEAD_INIT, "_heptatorch_device_object_adapter",
    "Actual HIA device semantics through documented CPython3.12 object transport.",
    sizeof(AdapterState), adapter_methods, adapter_slots,
    adapter_traverse, adapter_clear, adapter_free
};

PyMODINIT_FUNC
PyInit__heptatorch_device_object_adapter(void)
{
    return PyModuleDef_Init(&adapter_definition);
}

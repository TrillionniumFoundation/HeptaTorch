/* Host-assisted CPython call adapter for the bounded dtype test bridge.
 *
 * This is ordinary extension infrastructure, not a HIA frontend or a dtype
 * implementation. Public call objects are forwarded without binding, key
 * validation, result conversion, or exception translation. The Python _entry
 * receiver and the unchanged HIA exports retain all dtype decisions.
 *
 * Only the documented CPython 3.12 Limited API is used:
 * https://docs.python.org/3.12/c-api/structures.html
 * https://docs.python.org/3.12/c-api/call.html
 * https://docs.python.org/3.12/c-api/module.html
 */
#define PY_SSIZE_T_CLEAN
#define Py_LIMITED_API 0x030C0000
#include <Python.h>

static PyObject *
forward_call(PyObject *context, PyObject *args, PyObject *kwargs,
             long api, const char *name)
{
    PyObject *entry = NULL, *native = NULL, *function = NULL;
    PyObject *number = NULL, *mapping = NULL, *result = NULL;

    entry = PyObject_GetAttrString(context, "_entry");
    if (entry == NULL) goto done;
    native = PyObject_GetAttrString(context, "_native");
    if (native == NULL) goto done;
    function = PyObject_GetAttrString(context, name);
    if (function == NULL) goto done;
    number = PyLong_FromLong(api);
    if (number == NULL) goto done;
    mapping = kwargs == NULL ? PyDict_New() : Py_NewRef(kwargs);
    if (mapping == NULL) goto done;

    /* args and mapping are positional objects, never expanded as keywords. */
    result = PyObject_CallFunctionObjArgs(
        entry, native, number, function, args, mapping, NULL);

done:
    Py_XDECREF(mapping);
    Py_XDECREF(number);
    Py_XDECREF(function);
    Py_XDECREF(native);
    Py_XDECREF(entry);
    return result;  /* Preserve the new result reference or the original error. */
}

static PyObject *
can_cast_call(PyObject *context, PyObject *args, PyObject *kwargs)
{
    return forward_call(context, args, kwargs, 0, "can_cast");
}

static PyObject *
promote_types_call(PyObject *context, PyObject *args, PyObject *kwargs)
{
    return forward_call(context, args, kwargs, 1, "promote_types");
}

static PyMethodDef can_cast_method = {
    "can_cast", (PyCFunction)can_cast_call, METH_VARARGS | METH_KEYWORDS,
    "Forward complete call objects to the explicit HIA dtype bridge."
};
static PyMethodDef promote_types_method = {
    "promote_types", (PyCFunction)promote_types_call, METH_VARARGS | METH_KEYWORDS,
    "Forward complete call objects to the explicit HIA dtype bridge."
};

static PyObject *
bind_calls(PyObject *module, PyObject *args)
{
    PyObject *entry, *native;
    PyObject *context = NULL, *public_name = NULL;
    PyObject *can_cast = NULL, *promote_types = NULL, *result = NULL;
    (void)module;

    if (!PyArg_ParseTuple(args, "OO:bind", &entry, &native)) return NULL;
    if (!PyCallable_Check(entry)) {
        PyErr_SetString(PyExc_TypeError, "adapter entry must be callable");
        return NULL;
    }
    /* A private ordinary module keeps each binding's references independent.
     * It is never inserted into sys.modules as torch or imported as Torch. */
    context = PyModule_New("torch");
    if (context == NULL) goto done;
    if (PyModule_AddObjectRef(context, "_entry", entry) < 0 ||
        PyModule_AddObjectRef(context, "_native", native) < 0) goto done;
    public_name = PyUnicode_FromString("torch");
    if (public_name == NULL) goto done;
    can_cast = PyCFunction_NewEx(&can_cast_method, context, public_name);
    if (can_cast == NULL) goto done;
    promote_types = PyCFunction_NewEx(&promote_types_method, context, public_name);
    if (promote_types == NULL) goto done;
    if (PyModule_AddObjectRef(context, "can_cast", can_cast) < 0 ||
        PyModule_AddObjectRef(context, "promote_types", promote_types) < 0) goto done;
    result = context;
    context = NULL;

done:
    Py_XDECREF(promote_types);
    Py_XDECREF(can_cast);
    Py_XDECREF(public_name);
    Py_XDECREF(context);
    return result;
}

static PyMethodDef adapter_methods[] = {
    {"bind", bind_calls, METH_VARARGS,
     "Create two host-assisted builtins forwarding to one explicit receiver."},
    {NULL, NULL, 0, NULL}
};

static struct PyModuleDef adapter_module = {
    PyModuleDef_HEAD_INIT,
    "_heptatorch_dtype_call_adapter",
    "Host-assisted CPython call transport; no dtype rules or HIA qualification.",
    0,
    adapter_methods,
    NULL, NULL, NULL, NULL
};

PyMODINIT_FUNC
PyInit__heptatorch_dtype_call_adapter(void)
{
    PyObject *module = PyModule_Create(&adapter_module);
    if (module == NULL) return NULL;
    if (PyModule_AddIntConstant(module, "API_VERSION", 1) < 0 ||
        PyModule_AddStringConstant(module, "CALL_CONVENTION",
                                   "METH_VARARGS|METH_KEYWORDS") < 0) {
        Py_DECREF(module);
        return NULL;
    }
    return module;
}

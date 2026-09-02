#include <Python.h>

static PyObject *
hello(PyObject *self, PyObject *args)
{
    Py_RETURN_NONE;
}

static PyMethodDef methods[] = {
    {"hello", hello, METH_NOARGS, "Return None."},
    {NULL, NULL, 0, NULL},
};

static struct PyModuleDef module = {
    PyModuleDef_HEAD_INIT,
    "hello",
    NULL,
    -1,
    methods,
};

PyMODINIT_FUNC
PyInit_hello(void)
{
    return PyModule_Create(&module);
}

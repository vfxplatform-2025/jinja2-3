# -*- coding: utf-8 -*-
name = "jinja2"
version = "3.1.2"
authors = ["Pallets Projects"]
description = "Jinja2 templating engine for Python"

variants = [
    ["python-3.9"],
    ["python-3.10"],
    ["python-3.11"],
    ["python-3.12"],
    ["python-3.13"],
]

build_requires = []

build_command = "python {root}/rezbuild.py {install}"

def commands():
    py_pkg = resolve["python"]
    py_ver = f"{py_pkg.version.major}.{py_pkg.version.minor}"
    env.PYTHONPATH.prepend(f"{{root}}/lib/python{py_ver}/site-packages")

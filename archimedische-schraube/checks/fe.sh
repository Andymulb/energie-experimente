#!/bin/sh
exec uv run --no-project --python 3.11 --with taichi --with numpy --with scipy --with gmsh python "$@"

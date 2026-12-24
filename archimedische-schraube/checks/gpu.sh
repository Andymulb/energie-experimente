#!/bin/sh
exec uv run --no-project --python 3.11 --with taichi --with numpy --with scipy --with trimesh --with shapely --with networkx --with rtree --with pillow python "$@"

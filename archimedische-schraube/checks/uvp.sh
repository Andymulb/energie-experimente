#!/bin/sh
exec uv run --no-project --python 3.13 --with numpy --with trimesh --with manifold3d --with scipy --with shapely --with networkx --with rtree --with numba --with pillow python "$@"

#!/usr/bin/env python

import os

from numpy import get_include
from setuptools import setup
from setuptools.command.egg_info import egg_info
from setuptools.extension import Extension

ROOT = os.path.abspath(os.path.dirname(__file__))
cdir = os.path.join("shenfun", "optimization", "cython")


def get_extensions():
    numpy_include = get_include()
    ext = [
        Extension(
            "shenfun.legendre.fastgl.fastgl_wrap",
            libraries=["m"],
            language="c++",
            sources=[os.path.join("shenfun", "legendre", "fastgl", "fastgl_wrap.pyx")],
            include_dirs=[numpy_include],
            define_macros=[("NPY_NO_DEPRECATED_API", "NPY_1_7_API_VERSION")],
        )
    ]
    for s in ("transforms", "leg2chebm", "Matvec", "la", "evaluate"):
        ext.append(
            Extension(
                f"shenfun.optimization.cython.{s}",
                libraries=["m"],
                sources=[os.path.join(cdir, f"{s}.pyx")],
                language="c++",
                include_dirs=[numpy_include],
                define_macros=[("NPY_NO_DEPRECATED_API", "NPY_1_7_API_VERSION")],
            )
        )  # , define_macros=define_macros

    [e.extra_link_args.extend(["-std=c++11"]) for e in ext]
    # [e.extra_link_args.extend(["-std=c++11", "-fopenmp"]) for e in ext]
    for s in ("Cheb", "convolve", "outer", "applymask", "cross"):
        ext.append(
            Extension(
                f"shenfun.optimization.cython.{s}",
                libraries=["m"],
                sources=[os.path.join(cdir, f"{s}.pyx")],
                include_dirs=[numpy_include],
                define_macros=[("NPY_NO_DEPRECATED_API", "NPY_1_7_API_VERSION")],
            )
        )

    return ext


class egg_info_subclass(egg_info):
    def run(self):
        super().run()
        sources_path = os.path.join(self.egg_info, "SOURCES.txt")  # ty:ignore[no-matching-overload]
        if not os.path.exists(sources_path):
            return

        root_prefix = ROOT + os.sep
        with open(sources_path, encoding="utf-8") as f:
            lines = f.read().splitlines()

        changed = False
        normalized = []
        for line in lines:
            if os.path.isabs(line) and line.startswith(root_prefix):
                rel_line = os.path.relpath(line, ROOT).replace(os.sep, "/")
                normalized.append(rel_line)
                changed = True
            else:
                normalized.append(line)

        if changed:
            with open(sources_path, "w", encoding="utf-8") as f:
                f.write("\n".join(normalized) + "\n")


if __name__ == "__main__":
    setup(ext_modules=get_extensions(), cmdclass={"egg_info": egg_info_subclass})

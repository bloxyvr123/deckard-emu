#!/usr/bin/env python3
"""Build PRoot's talloc library from its pinned source with the Android NDK."""
import argparse
from pathlib import Path
import re
import subprocess
import tarfile
import tempfile

# Replaces Samba's portability header with the few definitions talloc.c needs
# on Android 29.
REPLACE = """#pragma once
#include <errno.h>
#include <limits.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <sys/types.h>
#include <unistd.h>
#define HAVE_VA_COPY 1
#define HAVE_CONSTRUCTOR_ATTRIBUTE 1
#define HAVE_SYS_AUXV_H 1
#define HAVE_GETAUXVAL 1
#define TALLOC_BUILD_VERSION_MAJOR {0}
#define TALLOC_BUILD_VERSION_MINOR {1}
#define TALLOC_BUILD_VERSION_RELEASE {2}
#define _PUBLIC_ __attribute__((visibility("default")))
/* C23; missing from Android's libc. The barrier keeps the write. */
static inline void *memset_explicit(void *block, int value, size_t size) {{
    memset(block, value, size);
    __asm__ __volatile__("" : : "r"(block) : "memory");
    return block;
}}
#ifndef MIN
#define MIN(a, b) ((a) < (b) ? (a) : (b))
#endif
#ifndef MAX
#define MAX(a, b) ((a) > (b) ? (a) : (b))
#endif
"""


def build(archive, compiler, prefix):
    with tempfile.TemporaryDirectory() as directory:
        source = Path(directory)
        with tarfile.open(archive) as bundle:
            root = bundle.getnames()[0].split("/")[0]
            version = re.fullmatch(r"talloc-(\d+)\.(\d+)\.(\d+)", root)
            if not version:
                raise ValueError("Unexpected talloc source archive: " + root)
            for name in ("talloc.c", "talloc.h"):
                (source / name).write_bytes(bundle.extractfile(f"{root}/{name}").read())
        (source / "replace.h").write_text(REPLACE.format(*version.groups()))
        for name in ("lib", "include"):
            (prefix / name).mkdir(parents=True, exist_ok=True)
        subprocess.run([compiler, "-O2", "-fPIC", "-shared", "-fvisibility=hidden", "-I", source,
                        source / "talloc.c", "-Wl,-soname,libtalloc.so.2", "-Wl,--no-undefined",
                        "-o", prefix / "lib/libtalloc.so"], check=True)
        (prefix / "include/talloc.h").write_bytes((source / "talloc.h").read_bytes())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--compiler", type=Path, required=True)
    parser.add_argument("--prefix", type=Path, required=True)
    args = parser.parse_args()
    build(args.archive, args.compiler, args.prefix)

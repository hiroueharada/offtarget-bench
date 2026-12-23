"""Read tensor values out of an HDF5 artifact, as data.

Paper I never needed values: structure is names and shapes. Re-executing a
published model from its own weights does need them, and reading them keeps
the same discipline — the HDF5 C library parses the file, nothing in it is
deserialised into Python objects, and no modelling framework is loaded.

Values are returned as numpy arrays. Nothing is written back.
"""

from __future__ import annotations

import ctypes
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inspect_hdf5 import _load, inspect, HID  # noqa: E402

H5P_DEFAULT = 0
H5S_ALL = 0
H5T_FLOAT = 1
H5T_INTEGER = 0


def _native(lib, name):
    """HDF5's native type identifiers are globals, not functions."""
    return ctypes.c_longlong.in_dll(lib, name).value


def read_tensors(path, names=None):
    """Return {dataset name: numpy array} for the datasets requested."""
    info = inspect(path)
    wanted = {t["name"]: t for t in info["tensors"]}
    if names is not None:
        wanted = {n: wanted[n] for n in names if n in wanted}

    lib = _load()
    lib.H5Dread.argtypes = [HID, HID, HID, HID, HID, ctypes.c_void_p]
    fid = lib.H5Fopen(path.encode(), ctypes.c_uint(0), HID(H5P_DEFAULT))
    if fid < 0:
        raise ValueError(f"{path} is not readable as HDF5")

    f64 = _native(lib, "H5T_NATIVE_DOUBLE_g")
    i64 = _native(lib, "H5T_NATIVE_LLONG_g")

    out = {}
    try:
        for name, meta in wanted.items():
            shape = tuple(meta["shape"])
            count = 1
            for d in shape:
                count *= d
            cls = (meta.get("dtype") or {}).get("class")
            # Everything is read at the widest native width and narrowed
            # afterwards, so the reader needs no per-file type negotiation.
            if cls == H5T_INTEGER:
                mem_type, np_type = i64, np.int64
            else:
                mem_type, np_type = f64, np.float64
            buf = np.empty(count or 1, dtype=np_type)
            did = lib.H5Dopen2(HID(fid), name.encode(), HID(H5P_DEFAULT))
            if did < 0:
                continue
            try:
                rc = lib.H5Dread(HID(did), HID(mem_type), HID(H5S_ALL),
                                 HID(H5S_ALL), HID(H5P_DEFAULT),
                                 buf.ctypes.data_as(ctypes.c_void_p))
                if rc < 0:
                    raise ValueError(f"{path}: could not read {name}")
            finally:
                lib.H5Dclose(HID(did))
            out[name] = buf.reshape(shape) if shape else buf[0]
    finally:
        lib.H5Fclose(HID(fid))
    return out


def layer_weights(path):
    """Group the tensors by the layer they belong to.

    The key inside a layer is everything below the layer's own group, not the
    leaf name. A bidirectional wrapper stores a forward and a backward cell
    under one layer, and both call their tensors kernel, recurrent_kernel and
    bias; keying on the leaf alone silently drops one direction.
    """
    tensors = read_tensors(path)
    groups = {}
    for name, arr in tensors.items():
        parts = name.split("/")
        if parts[0] == "optimizer_weights":
            continue
        if parts[0] == "model_weights" and len(parts) > 1:
            layer, rest = parts[1], parts[2:]
        elif len(parts) > 1:
            layer, rest = parts[0], parts[1:]
        else:
            continue
        # Keras repeats the layer's own name directly under it; drop that one
        # level so the key is the path that actually distinguishes tensors.
        if rest and rest[0] == layer:
            rest = rest[1:]
        key = "/".join(rest).split(":")[0]
        if key in groups.get(layer, {}):
            raise ValueError(f"{path}: two tensors collide at {layer}/{key}")
        groups.setdefault(layer, {})[key] = arr
    return groups


def main(argv):
    path = argv[1]
    groups = layer_weights(path)
    total = 0
    for layer in sorted(groups):
        for leaf, arr in sorted(groups[layer].items()):
            total += arr.size
            print(f"{layer:<28} {leaf:<22} {str(arr.shape):<18} "
                  f"min {arr.min():+.4f}  max {arr.max():+.4f}  "
                  f"mean {arr.mean():+.6f}")
    print(f"\n{len(groups)} layers, {total:,} parameters read")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

"""Report the structure of a Keras/HDF5 weights file without running Keras.

The file is parsed by the HDF5 C library through ctypes. Nothing in it is
deserialised into Python objects and no framework is loaded, so a weights file
of unknown provenance can be examined without executing it — the same
principle as reading a PyTorch checkpoint with pickletools.

What comes out is the layer names and tensor shapes the file actually holds,
and, where Keras stored it, the architecture configuration string the file
claims to belong to. Those two can then be compared with each other and with
the architecture the paper describes.
"""

from __future__ import annotations

import argparse
import ctypes
import json
import os
import sys

H5F_ACC_RDONLY = 0x0000
H5P_DEFAULT = 0
H5_INDEX_NAME = 0
H5_ITER_NATIVE = 2
H5O_TYPE_DATASET = 1
H5T_C_S1_CLASS = 3  # H5T_STRING

_LIB_CANDIDATES = [
    "libhdf5_serial.so.103", "libhdf5.so.103", "libhdf5_serial.so",
    "libhdf5.so", "libhdf5_serial.so.310", "libhdf5.so.310",
]


class Hdf5Unavailable(RuntimeError):
    pass


HID = ctypes.c_longlong   # hid_t is a 64-bit handle; the default c_int truncates it


def _signatures(lib):
    """hid_t-returning calls must be declared, or ctypes truncates the handle."""
    lib.H5Fopen.restype = HID
    lib.H5Fopen.argtypes = [ctypes.c_char_p, ctypes.c_uint, HID]
    lib.H5Fclose.argtypes = [HID]
    lib.H5Dopen2.restype = HID
    lib.H5Dopen2.argtypes = [HID, ctypes.c_char_p, HID]
    lib.H5Dclose.argtypes = [HID]
    lib.H5Dget_space.restype = HID
    lib.H5Dget_space.argtypes = [HID]
    lib.H5Dget_type.restype = HID
    lib.H5Dget_type.argtypes = [HID]
    lib.H5Sget_simple_extent_ndims.argtypes = [HID]
    lib.H5Sget_simple_extent_dims.argtypes = [
        HID, ctypes.POINTER(ctypes.c_ulonglong), ctypes.POINTER(ctypes.c_ulonglong)]
    lib.H5Tget_class.argtypes = [HID]
    lib.H5Tget_size.restype = ctypes.c_size_t
    lib.H5Tget_size.argtypes = [HID]
    lib.H5Tis_variable_str.argtypes = [HID]
    lib.H5Aopen_by_name.restype = HID
    lib.H5Aopen_by_name.argtypes = [HID, ctypes.c_char_p, ctypes.c_char_p, HID, HID]
    lib.H5Aget_type.restype = HID
    lib.H5Aget_type.argtypes = [HID]
    lib.H5Aread.argtypes = [HID, HID, ctypes.c_void_p]
    lib.H5Aclose.argtypes = [HID]
    lib.H5Ovisit.argtypes = [HID, ctypes.c_int, ctypes.c_int, ITER_CB, ctypes.c_void_p]


def _load():
    for name in _LIB_CANDIDATES:
        try:
            lib = ctypes.CDLL(name)
        except OSError:
            continue
        lib.H5open()
        _signatures(lib)
        # A missing optional attribute is an ordinary outcome here, not an
        # error worth printing to the terminal.
        try:
            lib.H5Eset_auto2.argtypes = [HID, ctypes.c_void_p, ctypes.c_void_p]
            lib.H5Eset_auto2(HID(0), None, None)
        except AttributeError:
            pass
        return lib
    raise Hdf5Unavailable(
        "no HDF5 shared library found; install libhdf5 or h5py to inspect .h5 files"
    )


class H5OInfo1(ctypes.Structure):
    # Only the leading fields are read; the tail is padding we never touch.
    _fields_ = [("fileno", ctypes.c_ulong),
                ("addr", ctypes.c_ulonglong),
                ("type", ctypes.c_int),
                ("rc", ctypes.c_uint),
                ("_pad", ctypes.c_byte * 256)]


ITER_CB = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_longlong, ctypes.c_char_p,
                           ctypes.POINTER(H5OInfo1), ctypes.c_void_p)


def _dataset_shape(lib, fid, name):
    did = lib.H5Dopen2(HID(fid), name.encode(), HID(H5P_DEFAULT))
    if did < 0:
        return None, None
    try:
        sid = lib.H5Dget_space(HID(did))
        ndims = lib.H5Sget_simple_extent_ndims(HID(sid))
        dims = (ctypes.c_ulonglong * max(ndims, 1))()
        lib.H5Sget_simple_extent_dims(HID(sid), dims, None)
        shape = tuple(int(dims[i]) for i in range(ndims))
        tid = lib.H5Dget_type(HID(did))
        tclass = lib.H5Tget_class(HID(tid))
        tsize = lib.H5Tget_size(HID(tid))
        return shape, {"class": int(tclass), "bytes": int(tsize)}
    finally:
        lib.H5Dclose(HID(did))


def _read_string_attr(lib, fid, name):
    """Read a root-level string attribute, such as Keras's model_config."""
    aid = lib.H5Aopen_by_name(HID(fid), b".", name.encode(),
                              HID(H5P_DEFAULT), HID(H5P_DEFAULT))
    if aid < 0:
        return None
    try:
        tid = lib.H5Aget_type(HID(aid))
        if lib.H5Tget_class(HID(tid)) != H5T_C_S1_CLASS:
            return None
        if lib.H5Tis_variable_str(HID(tid)) > 0:
            buf = ctypes.c_char_p()
            if lib.H5Aread(HID(aid), HID(tid),
                           ctypes.byref(buf)) < 0:
                return None
            return buf.value.decode("utf-8", "replace") if buf.value else None
        size = lib.H5Tget_size(HID(tid))
        buf = ctypes.create_string_buffer(size + 1)
        if lib.H5Aread(HID(aid), HID(tid), buf) < 0:
            return None
        return buf.value.decode("utf-8", "replace")
    finally:
        lib.H5Aclose(HID(aid))


def inspect(path):
    lib = _load()
    fid = lib.H5Fopen(path.encode(), ctypes.c_uint(H5F_ACC_RDONLY),
                      HID(H5P_DEFAULT))
    if fid < 0:
        raise ValueError(f"{path} is not readable as HDF5")

    datasets = []

    def visit(_obj, name, info, _data):
        try:
            if info.contents.type == H5O_TYPE_DATASET:
                datasets.append(name.decode("utf-8", "replace"))
        except Exception:
            pass
        return 0

    cb = ITER_CB(visit)
    rc = lib.H5Ovisit(HID(fid), ctypes.c_int(H5_INDEX_NAME),
                      ctypes.c_int(H5_ITER_NATIVE), cb, None)
    if rc < 0:
        lib.H5Fclose(HID(fid))
        raise ValueError(f"{path}: HDF5 object traversal failed")

    out = {
        "file": os.path.basename(path),
        "bytes": os.path.getsize(path),
        "dataset_count": len(datasets),
        "tensors": [],
        "parameters": 0,
        "top_level_groups": sorted({d.split("/")[0] for d in datasets if "/" in d}),
    }
    for name in sorted(datasets):
        shape, dtype = _dataset_shape(lib, fid, name)
        if shape is None:
            continue
        n = 1
        for d in shape:
            n *= d
        out["parameters"] += n if shape else 0
        out["tensors"].append({"name": name, "shape": list(shape), "dtype": dtype})

    for attr in ("model_config", "keras_version", "backend", "training_config"):
        val = _read_string_attr(lib, fid, attr)
        if val is not None:
            out[attr] = val

    lib.H5Fclose(HID(fid))
    return out


# Keras layer classes that hold no trained parameters. A declared layer of one
# of these classes is expected to have no weight group, so its absence is not a
# discrepancy. Anything else is parametric unless it is listed here.
PARAMETERLESS = {
    "InputLayer", "Activation", "ReLU", "LeakyReLU", "PReLU", "ELU",
    "ThresholdedReLU", "Softmax", "Dropout", "SpatialDropout1D",
    "SpatialDropout2D", "SpatialDropout3D", "GaussianDropout", "GaussianNoise",
    "Flatten", "Reshape", "Permute", "RepeatVector", "Lambda", "Cropping1D",
    "Cropping2D", "Cropping3D", "UpSampling1D", "UpSampling2D", "UpSampling3D",
    "ZeroPadding1D", "ZeroPadding2D", "ZeroPadding3D",
    "MaxPooling1D", "MaxPooling2D", "MaxPooling3D",
    "AveragePooling1D", "AveragePooling2D", "AveragePooling3D",
    "GlobalMaxPooling1D", "GlobalMaxPooling2D", "GlobalMaxPooling3D",
    "GlobalAveragePooling1D", "GlobalAveragePooling2D", "GlobalAveragePooling3D",
    "Concatenate", "Add", "Subtract", "Multiply", "Average", "Maximum",
    "Minimum", "Dot", "Masking", "Flatten2D",
}


def layer_names_from_config(config_json):
    """Layer names and class names declared in a Keras architecture config."""
    try:
        cfg = json.loads(config_json)
    except Exception:
        return None
    layers = (cfg.get("config") or {}).get("layers")
    if layers is None:
        return None
    return [(l.get("name") or (l.get("config") or {}).get("name"),
             l.get("class_name")) for l in layers]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("path")
    ap.add_argument("--config", help="an architecture JSON published beside the weights")
    ap.add_argument("--json", action="store_true", help="emit the full record as JSON")
    args = ap.parse_args(argv)

    rec = inspect(args.path)

    if args.json:
        json.dump(rec, sys.stdout, indent=1)
        print()
        return 0

    print(f"{rec['file']}  {rec['bytes']:,} bytes  "
          f"{rec['dataset_count']} datasets  {rec['parameters']:,} parameters")
    if rec["top_level_groups"]:
        print(f"  top-level groups: {', '.join(rec['top_level_groups'][:12])}")
    for t in rec["tensors"][:40]:
        print(f"    {t['name']:<60} {tuple(t['shape'])}")
    if len(rec["tensors"]) > 40:
        print(f"    … {len(rec['tensors']) - 40} more")

    declared = None
    if "model_config" in rec:
        declared = layer_names_from_config(rec["model_config"])
        print(f"  the file carries its own model_config "
              f"({len(declared) if declared else 0} layers declared)")
    if args.config:
        with open(args.config, encoding="utf-8") as fh:
            declared = layer_names_from_config(fh.read())
        print(f"  architecture published beside it: {args.config} "
              f"({len(declared) if declared else 0} layers declared)")

    if declared:
        groups = set(rec["top_level_groups"])
        parametric = [(n, c) for n, c in declared if n and c not in PARAMETERLESS]
        missing = [n for n, _ in parametric if n not in groups]
        extra = sorted(groups - {n for n, _ in declared if n})
        print(f"  layers declared: {len(declared)} "
              f"({len(parametric)} of them parametric)")
        print(f"  parametric layers with no weight group: {len(missing)}"
              + (f" — {', '.join(missing[:8])}" if missing else ""))
        print(f"  weight groups absent from the architecture: {len(extra)}"
              + (f" — {', '.join(extra[:8])}" if extra else ""))
        verdict = "match" if not missing and not extra else "mismatch"
        print(f"  correspondence: {verdict}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Execute a published Keras model from its architecture and weights alone.

Paper I established that an artifact's structure is what its publication says.
This re-executes the model from that same structure and the weight values, in
numpy, without Keras or TensorFlow. Two things follow. A model whose framework
can no longer be installed can still be run. And the output of a published
predictor can be compared between two independent implementations, which asks
whether its behaviour is a property of the weights or of the software stack.

The interpreter is deliberately narrow: it supports the layer types present in
the corpus and refuses anything else rather than approximating it. A silent
approximation would make every later comparison meaningless.

Conventions that matter and are easy to get wrong, all taken from the
configuration rather than assumed: the recurrent activation of an LSTM saved by
Keras 2.x is hard sigmoid, not logistic; the gate order inside a stored kernel
is input, forget, cell, output; and `same` padding places the extra column on
the right.
"""

from __future__ import annotations

import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inspect_hdf5 import inspect  # noqa: E402
from read_weights import layer_weights  # noqa: E402


class Unsupported(NotImplementedError):
    """A layer this interpreter will not approximate."""


# --- activations --------------------------------------------------------------

def _sigmoid(x):
    return 1.0 / (1.0 + np.exp(-x))


def _hard_sigmoid(x):
    # Keras 2.x: clip(0.2 x + 0.5, 0, 1).
    return np.clip(0.2 * x + 0.5, 0.0, 1.0)


def _softmax(x, axis=-1):
    m = np.max(x, axis=axis, keepdims=True)
    e = np.exp(x - m)
    return e / np.sum(e, axis=axis, keepdims=True)


ACTIVATIONS = {
    "linear": lambda x: x,
    "relu": lambda x: np.maximum(x, 0.0),
    "tanh": np.tanh,
    "sigmoid": _sigmoid,
    "hard_sigmoid": _hard_sigmoid,
    "softmax": _softmax,
    "elu": lambda x: np.where(x > 0, x, np.expm1(x)),
    "softplus": lambda x: np.logaddexp(0.0, x),
    "selu": lambda x: 1.0507009873554805 * np.where(
        x > 0, x, 1.6732632423543772 * np.expm1(x)),
}


def activation(name):
    if name is None:
        return ACTIVATIONS["linear"]
    if name not in ACTIVATIONS:
        raise Unsupported(f"activation {name!r}")
    return ACTIVATIONS[name]


# --- layers -------------------------------------------------------------------

def _same_pad(width, k, stride):
    out = -(-width // stride)
    total = max((out - 1) * stride + k - width, 0)
    return total // 2, total - total // 2


def conv2d(x, w, cfg):
    kernel, bias = w["kernel"], w.get("bias")
    kh, kw = cfg["kernel_size"]
    sh, sw = cfg.get("strides", [1, 1])
    # A kernel is stored the same way whatever the data format; only the
    # activation map's axis order differs, so the map is moved and moved back.
    first = cfg.get("data_format", "channels_last") == "channels_first"
    if first:
        x = np.transpose(x, (0, 2, 3, 1))
    if tuple(cfg.get("dilation_rate", [1, 1])) != (1, 1):
        raise Unsupported("dilated convolution")
    n, h, wd, c = x.shape
    if cfg.get("padding") == "same":
        pt, pb = _same_pad(h, kh, sh)
        pl, pr = _same_pad(wd, kw, sw)
        x = np.pad(x, ((0, 0), (pt, pb), (pl, pr), (0, 0)))
    elif cfg.get("padding") != "valid":
        raise Unsupported(f"padding {cfg.get('padding')!r}")
    _, H, W, _ = x.shape
    oh = (H - kh) // sh + 1
    ow = (W - kw) // sw + 1
    cols = np.lib.stride_tricks.sliding_window_view(x, (kh, kw), axis=(1, 2))
    cols = cols[:, ::sh, ::sw]                      # n, oh, ow, c, kh, kw
    cols = np.transpose(cols, (0, 1, 2, 4, 5, 3))   # n, oh, ow, kh, kw, c
    out = np.tensordot(cols, kernel, axes=([3, 4, 5], [0, 1, 2]))
    if bias is not None:
        out = out + bias
    out = activation(cfg.get("activation"))(out).reshape(n, oh, ow, -1)
    return np.transpose(out, (0, 3, 1, 2)) if first else out


def conv1d(x, w, cfg):
    kernel, bias = w["kernel"], w.get("bias")
    k = cfg["kernel_size"][0] if isinstance(cfg["kernel_size"], (list, tuple)) \
        else cfg["kernel_size"]
    stride = cfg.get("strides", [1])
    stride = stride[0] if isinstance(stride, (list, tuple)) else stride
    if cfg.get("data_format", "channels_last") != "channels_last":
        raise Unsupported("channels_first 1-D convolution")
    dil = cfg.get("dilation_rate", [1])
    if (dil[0] if isinstance(dil, (list, tuple)) else dil) != 1:
        raise Unsupported("dilated 1-D convolution")
    n, length, _ = x.shape
    if cfg.get("padding") == "same":
        pl, pr = _same_pad(length, k, stride)
        x = np.pad(x, ((0, 0), (pl, pr), (0, 0)))
    elif cfg.get("padding") == "causal":
        x = np.pad(x, ((0, 0), (k - 1, 0), (0, 0)))
    elif cfg.get("padding") != "valid":
        raise Unsupported(f"padding {cfg.get('padding')!r}")
    windows = np.lib.stride_tricks.sliding_window_view(x, k, axis=1)[:, ::stride]
    windows = np.transpose(windows, (0, 1, 3, 2))      # n, out, k, channels
    out = np.tensordot(windows, kernel, axes=([2, 3], [0, 1]))
    if bias is not None:
        out = out + bias
    return activation(cfg.get("activation"))(out)


def dense(x, w, cfg):
    out = x @ w["kernel"]
    if "bias" in w:
        out = out + w["bias"]
    return activation(cfg.get("activation"))(out)


def batchnorm(x, w, cfg):
    # Keras stores the axis as a list in some versions and an integer in others.
    axis = cfg.get("axis", -1)
    if isinstance(axis, (list, tuple)):
        if len(axis) != 1:
            raise Unsupported(f"batch normalisation over axes {axis}")
        axis = axis[0]
    eps = cfg.get("epsilon", 1e-3)
    if axis % x.ndim != x.ndim - 1:
        raise Unsupported(f"batch normalisation on axis {axis} of {x.ndim}")
    mean, var = w["moving_mean"], w["moving_variance"]
    gamma = w.get("gamma", 1.0)
    beta = w.get("beta", 0.0)
    return gamma * (x - mean) / np.sqrt(var + eps) + beta


def lstm_pass(x, kernel, recurrent, bias, cfg, backward=False):
    """One LSTM direction. Gate order in a stored kernel is i, f, c, o."""
    units = cfg["units"]
    act = activation(cfg.get("activation", "tanh"))
    rec = activation(cfg.get("recurrent_activation", "hard_sigmoid"))
    n, steps, _ = x.shape
    z_all = x @ kernel + (bias if bias is not None else 0.0)
    h = np.zeros((n, units))
    c = np.zeros((n, units))
    order = range(steps - 1, -1, -1) if backward else range(steps)
    outs = []
    for t in order:
        z = z_all[:, t, :] + h @ recurrent
        i = rec(z[:, :units])
        f = rec(z[:, units:2 * units])
        g = act(z[:, 2 * units:3 * units])
        o = rec(z[:, 3 * units:])
        c = f * c + i * g
        h = o * act(c)
        outs.append(h)
    if backward:
        outs = outs[::-1]
    if cfg.get("return_sequences"):
        return np.stack(outs, axis=1)
    return outs[-1] if not backward else outs[0]


def bidirectional(x, w, cfg):
    inner = cfg["layer"]
    if inner.get("class_name") != "LSTM":
        raise Unsupported(f"bidirectional {inner.get('class_name')}")
    icfg = inner["config"]
    fwd = lstm_pass(x, w["forward_" + icfg["name"] + "/kernel"],
                    w["forward_" + icfg["name"] + "/recurrent_kernel"],
                    w.get("forward_" + icfg["name"] + "/bias"), icfg, False)
    bwd = lstm_pass(x, w["backward_" + icfg["name"] + "/kernel"],
                    w["backward_" + icfg["name"] + "/recurrent_kernel"],
                    w.get("backward_" + icfg["name"] + "/bias"), icfg, True)
    mode = cfg.get("merge_mode", "concat")
    if mode == "concat":
        return np.concatenate([fwd, bwd], axis=-1)
    if mode == "sum":
        return fwd + bwd
    if mode == "ave":
        return (fwd + bwd) / 2.0
    if mode == "mul":
        return fwd * bwd
    raise Unsupported(f"merge mode {mode!r}")


# Layers with no parameters and no behaviour at inference.
IDENTITY = {"Dropout", "SpatialDropout1D", "SpatialDropout2D", "GaussianNoise",
            "GaussianDropout", "ActivityRegularization"}


def apply_layer(cls, cfg, w, inputs):
    x = inputs[0] if len(inputs) == 1 else inputs
    if cls == "InputLayer":
        return x
    if cls in IDENTITY:
        return x
    if cls == "Activation":
        return activation(cfg.get("activation"))(x)
    if cls == "Conv2D":
        return conv2d(x, w, cfg)
    if cls == "Conv1D":
        return conv1d(x, w, cfg)
    if cls == "Dense":
        return dense(x, w, cfg)
    if cls == "Embedding":
        idx = np.asarray(x).astype(np.int64)
        table = w["embeddings"]
        if idx.min() < 0 or idx.max() >= table.shape[0]:
            raise ValueError("embedding index outside the published table")
        return table[idx]
    if cls == "BatchNormalization":
        return batchnorm(x, w, cfg)
    if cls == "Bidirectional":
        return bidirectional(x, w, cfg)
    if cls == "LSTM":
        return lstm_pass(x, w["kernel"], w["recurrent_kernel"], w.get("bias"), cfg)
    if cls == "Flatten":
        return x.reshape(x.shape[0], -1)
    if cls == "Reshape":
        return x.reshape((x.shape[0],) + tuple(cfg["target_shape"]))
    if cls == "Concatenate":
        axis = cfg.get("axis", -1)
        return np.concatenate(list(inputs), axis=axis)
    if cls in ("Add", "Average", "Multiply"):
        acc = inputs[0]
        for other in inputs[1:]:
            acc = acc + other if cls != "Multiply" else acc * other
        return acc / len(inputs) if cls == "Average" else acc
    raise Unsupported(f"layer type {cls!r}")


# --- the graph ----------------------------------------------------------------

# "Model" is the Keras 2.2-era name for the functional graph; later versions
# call the same thing "Functional". "Sequential" is a chain, with no recorded
# edges because every layer consumes the one before it.
FUNCTIONAL = {"Model", "Functional"}
SEQUENTIAL = {"Sequential"}


class Model:
    def __init__(self, config, weights):
        self.cfg = config
        self.weights = weights
        self.sequential = config.get("class_name") in SEQUENTIAL
        layers = config["config"]["layers"]
        self.layers, self.order = {}, []
        for i, l in enumerate(layers):
            name = (l.get("config") or {}).get("name") or l.get("name") or f"layer_{i}"
            l.setdefault("config", {}).setdefault("name", name)
            self.layers[name] = l
            self.order.append(name)
        if self.sequential:
            first = layers[0]
            shape = (first.get("config") or {}).get("batch_input_shape") \
                or config["config"].get("build_input_shape")
            if shape and first["class_name"] != "InputLayer":
                # A chain saved without an explicit input layer still records
                # the shape it was built for; keep it where the runner looks.
                first["config"]["batch_input_shape"] = list(shape)
            self.inputs = [self.order[0]]
            self.outputs = [self.order[-1]]
        else:
            self.inputs = [e[0] for e in config["config"]["input_layers"]]
            self.outputs = [e[0] for e in config["config"]["output_layers"]]

    @classmethod
    def from_artifact(cls, weights_path, config_path=None):
        if config_path:
            with open(config_path, encoding="utf-8") as fh:
                config = json.load(fh)
        else:
            carried = inspect(weights_path).get("model_config")
            if not carried:
                raise ValueError(f"{weights_path} carries no architecture; "
                                 "supply one published beside it")
            config = json.loads(carried)
        kind = config.get("class_name")
        if kind not in FUNCTIONAL | SEQUENTIAL:
            raise Unsupported(f"top-level {kind!r}; only a functional graph "
                              "or a sequential chain is interpreted")
        return cls(config, layer_weights(weights_path))

    def _sources(self, name):
        if self.sequential:
            i = self.order.index(name)
            return [] if i == 0 else [self.order[i - 1]]
        inb = self.layers[name].get("inbound_nodes") or []
        return [e[0] for node in inb for e in node if isinstance(e, list)]

    def predict(self, x, dtype=np.float64):
        """x is one array, or one per declared input, in the declared order."""
        xs = list(x) if isinstance(x, (list, tuple)) else [x]
        if len(xs) != len(self.inputs):
            raise ValueError(f"model declares {len(self.inputs)} inputs, "
                             f"{len(xs)} given")
        xs = [np.asarray(a, dtype=dtype) if a.dtype.kind == "f" else np.asarray(a)
              for a in map(np.asarray, xs)]
        first = self.order[0]
        values = {}
        if self.layers[first]["class_name"] == "InputLayer" or not self.sequential:
            values = dict(zip(self.inputs, xs))
        for name in self.order:
            if name in values:
                continue
            if self.sequential and name == first:
                values[name] = apply_layer(self.layers[name]["class_name"],
                                           self.layers[name]["config"],
                                           self.weights.get(name, {}), [xs[0]])
                continue
            layer = self.layers[name]
            srcs = self._sources(name)
            missing = [s for s in srcs if s not in values]
            if missing:
                raise ValueError(f"{name}: inputs not yet computed: {missing}")
            values[name] = apply_layer(layer["class_name"],
                                       layer["config"],
                                       self.weights.get(name, {}),
                                       [values[s] for s in srcs] or [None])
        return values[self.outputs[0]]


def main(argv):
    import argparse
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("weights")
    ap.add_argument("--config")
    ap.add_argument("--shape", help="comma-separated input shape without the batch axis")
    ap.add_argument("--n", type=int, default=4)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args(argv[1:])

    model = Model.from_artifact(args.weights, args.config)
    if args.shape:
        shape = tuple(int(s) for s in args.shape.split(","))
    else:
        bis = model.layers[model.inputs[0]]["config"].get("batch_input_shape")
        shape = tuple(d for d in bis[1:])
    rng = np.random.default_rng(args.seed)
    x = rng.random((args.n,) + shape)
    y = model.predict(x)
    print(f"input {(args.n,) + shape} -> output {y.shape}")
    print(np.array2string(np.asarray(y).ravel()[:12], precision=8))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

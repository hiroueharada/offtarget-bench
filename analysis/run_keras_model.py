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
    if cfg.get("data_format", "channels_last") != "channels_last":
        raise Unsupported("channels_first convolution")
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
    return activation(cfg.get("activation"))(out).reshape(n, oh, ow, -1)


def dense(x, w, cfg):
    out = x @ w["kernel"]
    if "bias" in w:
        out = out + w["bias"]
    return activation(cfg.get("activation"))(out)


def batchnorm(x, w, cfg):
    axis = cfg.get("axis", -1)
    eps = cfg.get("epsilon", 1e-3)
    if axis not in (-1, x.ndim - 1):
        raise Unsupported(f"batch normalisation on axis {axis}")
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
    if cls == "Dense":
        return dense(x, w, cfg)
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

class Model:
    def __init__(self, config, weights):
        self.cfg = config
        self.weights = weights
        self.layers = {l["config"]["name"]: l for l in config["config"]["layers"]}
        self.order = [l["config"]["name"] for l in config["config"]["layers"]]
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
        if config.get("class_name") != "Model":
            raise Unsupported(f"top-level {config.get('class_name')!r}; "
                              "only the functional graph is interpreted")
        return cls(config, layer_weights(weights_path))

    def _sources(self, name):
        inb = self.layers[name].get("inbound_nodes") or []
        return [e[0] for node in inb for e in node if isinstance(e, list)]

    def predict(self, x, dtype=np.float64):
        values = {self.inputs[0]: np.asarray(x, dtype=dtype)}
        for name in self.order:
            if name in values:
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

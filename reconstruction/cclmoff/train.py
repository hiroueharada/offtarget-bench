"""Train the CCLMoff architecture from the published data.

The published checkpoint is a different model and the original training script is absent,
so this is a rebuild from the paper's Methods plus the architecture left in the repository.
Every choice the paper does not state is a flag here with its default written down, so a
run can be reported as a reimplementation rather than passed off as a replication.

Smoke run (no GPU, no backbone download, a few minutes):

    python train.py --data CCLMoff_dataset.csv --smoke

Full fold:

    python train.py --data CCLMoff_dataset.csv --fold 0 --out runs/fold0
"""

from __future__ import annotations

import argparse
import json
import math
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, Dataset

from data import PAD, TOKENS, BalancedSampler, encode_pair, load, make_split
from metrics import evaluate


class PairDataset(Dataset):
    def __init__(self, frame, max_len: int):
        self.sg = frame["sgRNA_seq"].to_numpy()
        self.off = frame["off_seq"].to_numpy()
        self.y = frame["label"].to_numpy().astype(np.float32)
        self.max_len = max_len

    def __len__(self) -> int:
        return len(self.y)

    def __getitem__(self, i: int):
        ids = encode_pair(self.sg[i], self.off[i], self.max_len)
        return torch.tensor(ids, dtype=torch.long), torch.tensor(self.y[i])


class RandomBackbone(nn.Module):
    """Stand-in for RNA-FM, for smoke runs and for isolating backbone effects."""

    def __init__(self, dim: int = 640, layers: int = 2, vocab: int = len(TOKENS)):
        super().__init__()
        self.embed = nn.Embedding(vocab, dim, padding_idx=PAD)
        layer = nn.TransformerEncoderLayer(dim, 8, dim * 2, batch_first=True)
        self.encoder = nn.TransformerEncoder(layer, layers)

    def forward(self, tokens, repr_layers=None, return_contacts=False):
        h = self.encoder(self.embed(tokens), src_key_padding_mask=tokens.eq(PAD))
        return {"representations": {12: h}}


class CCLMoff(nn.Module):
    """RNA-FM backbone, [CLS] of the final layer, then the MLP head from my_model.py."""

    def __init__(self, backbone: nn.Module, dim: int = 640, dropout: float = 0.2):
        super().__init__()
        self.backbone = backbone
        self.dense1 = nn.Linear(dim, 64)
        self.dense2 = nn.Linear(64, 1)
        self.dropout = nn.Dropout(dropout)
        self.elu = nn.ELU()
        for m in (self.dense1, self.dense2):
            nn.init.kaiming_uniform_(m.weight.data)

    def forward(self, tokens):
        out = self.backbone(tokens, repr_layers=[12], return_contacts=False)
        cls = out["representations"][12][:, 0, :]
        h = self.elu(self.dropout(self.dense1(cls)))
        return self.dense2(self.dropout(h)).squeeze(-1)


def build_backbone(kind: str):
    if kind == "random":
        return RandomBackbone(), 640
    from fm import pretrained  # rna-fm==0.2.2 installs as `fm`

    loader = getattr(pretrained, "rna_fm_t12", None) or pretrained.esm1b_rna_t12
    model, _alphabet = loader(None)
    return model, 640


def lr_lambda(step: int, steps_per_epoch: int, warmup_epochs: int, total_epochs: int):
    """Linear warm-up over the first `warmup_epochs`, then cosine decay.

    The paper states warm-up over 5 epochs and says nothing about what follows. Cosine is
    this rebuild's choice; `--no-decay` holds the rate flat instead.
    """
    warmup = max(1, warmup_epochs * steps_per_epoch)
    if step < warmup:
        return step / warmup
    total = max(warmup + 1, total_epochs * steps_per_epoch)
    progress = min(1.0, (step - warmup) / (total - warmup))
    return 0.5 * (1 + math.cos(math.pi * progress))


@torch.no_grad()
def predict(model, frame, max_len, batch_size, device):
    model.eval()
    loader = DataLoader(PairDataset(frame, max_len), batch_size=batch_size, num_workers=2)
    scores, labels = [], []
    for tokens, y in loader:
        logits = model(tokens.to(device))
        scores.append(torch.sigmoid(logits).float().cpu().numpy())
        labels.append(y.numpy())
    return np.concatenate(labels), np.concatenate(scores)


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", required=True, type=Path)
    p.add_argument("--out", type=Path, default=Path("runs/run"))
    p.add_argument("--fold", type=int, default=0)
    p.add_argument("--folds", type=int, default=5)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--backbone", choices=["rna-fm", "random"], default="rna-fm")
    p.add_argument("--max-len", type=int, default=64)
    p.add_argument("--batch-size", type=int, default=128)
    p.add_argument("--epochs", type=int, default=10)
    p.add_argument("--warmup-epochs", type=int, default=5)
    p.add_argument("--lr-backbone", type=float, default=5e-4)
    p.add_argument("--lr-head", type=float, default=1e-3)
    p.add_argument("--weight-decay", type=float, default=0.01,
                   help="Not stated in the paper; AdamW's default.")
    p.add_argument("--no-decay", action="store_true", help="Hold the rate flat after warm-up.")
    p.add_argument("--eval-cap", type=int, default=400_000,
                   help="Subsample the held-out fold for evaluation; 0 evaluates all of it.")
    p.add_argument("--smoke", action="store_true",
                   help="Tiny CPU run: random backbone, 20k rows, 1 epoch, 20 steps.")
    args = p.parse_args()

    if args.smoke:
        args.backbone, args.epochs, args.warmup_epochs = "random", 1, 1
        args.eval_cap = min(args.eval_cap, 20_000)

    torch.manual_seed(args.seed)
    np.random.seed(args.seed)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    args.out.mkdir(parents=True, exist_ok=True)

    print(f"device={device}  backbone={args.backbone}  fold={args.fold}/{args.folds}")
    df = load(str(args.data))
    if args.smoke:
        df = pd.concat(
            [df[df.label == 1].head(2_000), df[df.label == 0].head(18_000)],
            ignore_index=True,
        )
    split = make_split(df, fold=args.fold, n_folds=args.folds)
    print(f"train {len(split.train):,} rows / {split.n_train_guides} guides   "
          f"test {len(split.test):,} rows / {split.n_test_guides} guides")
    if len(split.test) == 0 or split.test.label.nunique() < 2:
        print("held-out fold has no positives or no negatives; pick another fold")
        return 2

    backbone, dim = build_backbone(args.backbone)
    model = CCLMoff(backbone, dim=dim).to(device)
    head = [p_ for n, p_ in model.named_parameters() if not n.startswith("backbone")]
    body = [p_ for n, p_ in model.named_parameters() if n.startswith("backbone")]
    opt = torch.optim.AdamW(
        [{"params": body, "lr": args.lr_backbone}, {"params": head, "lr": args.lr_head}],
        weight_decay=args.weight_decay,
    )
    loss_fn = nn.BCEWithLogitsLoss()

    sampler = BalancedSampler(split.train.label.to_numpy(), args.batch_size, args.seed)
    steps_per_epoch = 20 if args.smoke else len(sampler)
    sched = torch.optim.lr_scheduler.LambdaLR(
        opt,
        lambda s: 1.0 if args.no_decay and s >= args.warmup_epochs * steps_per_epoch
        else lr_lambda(s, steps_per_epoch, args.warmup_epochs, args.epochs),
    )
    print(f"{steps_per_epoch:,} steps/epoch x {args.epochs} epochs")

    sg = split.train["sgRNA_seq"].to_numpy()
    off = split.train["off_seq"].to_numpy()
    y_all = split.train["label"].to_numpy().astype(np.float32)

    history = []
    for epoch in range(args.epochs):
        model.train()
        t0, running = time.time(), 0.0
        for step, idx in enumerate(sampler.epoch()):
            if step >= steps_per_epoch:
                break
            tokens = torch.tensor(
                [encode_pair(sg[i], off[i], args.max_len) for i in idx], dtype=torch.long
            ).to(device)
            target = torch.tensor(y_all[idx], dtype=torch.float32).to(device)
            loss = loss_fn(model(tokens), target)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
            sched.step()
            running += loss.item()
        test = split.test
        if args.eval_cap and len(test) > args.eval_cap:
            test = test.sample(args.eval_cap, random_state=args.seed)
        y, s = predict(model, test, args.max_len, args.batch_size * 4, device)
        row = {"epoch": epoch, "loss": running / max(1, steps_per_epoch),
               "seconds": round(time.time() - t0, 1), **evaluate(y, s)}
        history.append(row)
        print(f"epoch {epoch}: loss {row['loss']:.4f}  AUROC {row['auroc']:.4f}  "
              f"AUPRC {row['auprc']:.4f}  ({row['seconds']}s)")

    torch.save({"state_dict": model.state_dict(), "config": vars(args) | {"out": str(args.out)}},
               args.out / "model.pt")
    (args.out / "history.json").write_text(
        json.dumps({"config": {k: str(v) for k, v in vars(args).items()}, "history": history},
                   indent=2))
    print(f"wrote {args.out}/model.pt and history.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

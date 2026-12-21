"""Tests for the checkpoint inspector's no-PyTorch path.

The fixture is a minimal zip in the shape torch.save produces: an archive holding a
data.pkl that pickles a state_dict. Tensor storages are not needed, because this path
reads key names only.
"""
import pickle
import subprocess
import sys
import zipfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "analysis" / "inspect_checkpoint.py"

# Keys as reported for the CCLMoff checkpoint in duwa2/CCLMoff issue #4.
MASS_SPEC_KEYS = [
    "encoder.latent_spectrum",
    "encoder.peak_encoder.mz_encoder.weight",
    "encoder.transformer_encoder.layers.0.self_attn.in_proj_weight",
    "encoder.transformer_encoder.layers.0.linear1.bias",
]


def make_checkpoint(path: Path, keys: list[str]) -> Path:
    payload = pickle.dumps({k: [0.0] for k in keys}, protocol=4)
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("archive/data.pkl", payload)
    return path


def run(path: Path, *args: str) -> str:
    result = subprocess.run(
        [sys.executable, str(SCRIPT), str(path), *args],
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout


def test_recovers_keys_without_torch(tmp_path):
    ckpt = make_checkpoint(tmp_path / "model.ckpt", MASS_SPEC_KEYS)
    out = run(ckpt)
    for key in MASS_SPEC_KEYS:
        assert key in out


def test_identifies_mass_spectrometry_family(tmp_path):
    ckpt = make_checkpoint(tmp_path / "model.ckpt", MASS_SPEC_KEYS)
    out = run(ckpt)
    assert "tandem mass spectrometry" in out


def test_reports_missing_expected_prefixes(tmp_path):
    """The CCLMoff case: published architecture keys absent from the checkpoint."""
    ckpt = make_checkpoint(tmp_path / "model.ckpt", MASS_SPEC_KEYS)
    out = run(ckpt, "--expect", "rna_model", "--expect", "dense1")
    assert "W2" in out
    assert "rna_model" in out
    assert "dense1" in out


def test_accepts_matching_architecture(tmp_path):
    ckpt = make_checkpoint(
        tmp_path / "ok.ckpt",
        ["rna_model.embed_tokens.weight", "dense1.weight", "dense2.bias"],
    )
    out = run(ckpt, "--expect", "rna_model", "--expect", "dense1")
    assert "All expected prefixes are present." in out


def test_rejects_a_file_that_is_not_an_archive(tmp_path):
    bad = tmp_path / "plain.ckpt"
    bad.write_bytes(b"not a zip")
    result = subprocess.run(
        [sys.executable, str(SCRIPT), str(bad)], capture_output=True, text=True
    )
    assert result.returncode != 0

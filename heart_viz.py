"""Zeta'nın biyometrik kalp vitrini için Streamlit bileşen adaptörü."""
from __future__ import annotations

from pathlib import Path
import streamlit.components.v1 as components

ROOT = Path(__file__).parent
COMPONENT_DIR = ROOT / "heart_component"
_component = components.declare_component("spektral_nabiz_heart", path=str(COMPONENT_DIR))

REMOTE_MODELS = {
    "surface": "https://cdn.mint.gg/owned-artifacts/8d176044750daa7a9674dc01a416e8e50bc4294d2c99ee1c87c2587ec9d1dae9",
    "cross": "https://cdn.mint.gg/owned-artifacts/50f62b18db3b3c88de3d770f25ac186a7f8b7e9f612c83cb053cda8106b1c861",
    "high": "https://grab3d.com/dl/human-heart/human-heart.glb",
}


def _model_url(filename: str, fallback: str) -> str:
    local = COMPONENT_DIR / "assets" / "models" / filename
    return f"./assets/models/{filename}" if local.is_file() else fallback


def render_heart(metrics: dict, signal_status: str, is_test_mode: bool = False, is_live: bool = False) -> None:
    valid = bool(metrics and metrics.get("is_valid") and metrics.get("bpm") is not None)
    bpm = float(metrics["bpm"]) if valid else None
    source = "SENTETİK TEST" if is_test_mode else ("CANLI SENSÖR" if is_live else "VERİ BEKLENİYOR")
    _component(
        data={
            "bpm": bpm,
            "valid": valid,
            "hrv_valid": bool(metrics.get("hrv_valid")) if metrics else False,
            "source": source,
            "signal_status": str(signal_status or "Bekleniyor")[:120],
            "frequency": None,
            "models": {
                "surface": _model_url("sn-heart-surface.glb", REMOTE_MODELS["surface"]),
                "cross": _model_url("sn-heart-cross-section.glb", REMOTE_MODELS["cross"]),
                "high": _model_url("sn-heart-high-detail.glb", REMOTE_MODELS["high"]),
            },
        },
        key="spektral_nabiz_heart_viewer",
        default=None,
    )

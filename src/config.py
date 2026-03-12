from dataclasses import dataclass
from pathlib import Path

@dataclass(frozen=True)
class Paths:
    project_root: Path
    data_raw: Path
    outputs: Path
    scored: Path
    metrics: Path
    models: Path
    logs: Path

def build_paths() -> Paths:
    root = Path(__file__).resolve().parents[1]
    outputs = root / "outputs"
    return Paths(
        project_root=root,
        data_raw=root / "data" / "raw",
        outputs=outputs,
        scored=outputs / "scored",
        metrics=outputs / "metrics",
        models=outputs / "models",
        logs=outputs / "logs",
    )
    
@dataclass(frozen=True)
class ModelConfig:
    test_size: float = 0.30
    random_state: int = 42
    thr_low: float = 0.30
    thr_high: float = 0.70


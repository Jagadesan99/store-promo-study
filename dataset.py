"""Load the same CSV on every run and fail loudly on an upstream change."""
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen

import pandas as pd

URL = "https://raw.githubusercontent.com/SarahShafqat/Kaggle-Datasets/f20fd12b065e2aa8d4ee436e984d275655b2de50/WA_Marketing-Campaign.csv"
SHA = "4caaf6f222d364f5a88ce3876521edc7c7a725e19b93c59b701fab981565fd24"


def load():
    path = Path(__file__).parent / ".cache" / "input.csv"
    if path.exists():
        data = path.read_bytes()
    else:
        with urlopen(URL, timeout=30) as response:
            data = response.read()
    if sha256(data).hexdigest() != SHA:
        raise ValueError("CSV differs from the pinned source")
    if not path.exists():
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(data)
    return pd.read_csv(path)

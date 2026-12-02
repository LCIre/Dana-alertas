"""Atajo: ejecuta el backtest de Valencia 2024 del paquete (la lógica vive en src/dana_alertas/backtest_valencia.py).

Uso:  python src/backtest_valencia.py   (desde la carpeta del repositorio)"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.dana_alertas.backtest_valencia import principal  # noqa: E402

if __name__ == "__main__":
    principal()

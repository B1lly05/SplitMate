from pathlib import Path
import shutil
import subprocess

import pytest


def test_confirmacion_del_borrado_en_los_modulos_reales():
    node = shutil.which("node")
    if node is None:
        pytest.skip("Las pruebas del controlador necesitan Node.js con vm.SourceTextModule")
    raiz = Path(__file__).resolve().parent.parent
    resultado = subprocess.run(
        [node, "--experimental-vm-modules", "--test", "tests/front_borrado_gasto.cjs"],
        cwd=raiz, capture_output=True, text=True, timeout=30, encoding="utf-8",
    )
    assert resultado.returncode == 0, resultado.stdout + resultado.stderr

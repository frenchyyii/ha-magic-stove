"""Tests dans un vrai Home Assistant (pytest-homeassistant-custom-component).

Ignorés si le paquet n'est pas installé :
    pip install pytest-homeassistant-custom-component
    pytest tests/ha -p pytest_homeassistant_custom_component
"""

from pathlib import Path

import pytest

ROOT = Path(__file__).parents[2]


@pytest.fixture(autouse=True)
def _repo_custom_components():
    """Rend custom_components/magic_stove du dépôt visible par Home Assistant."""
    try:
        import custom_components
    except ImportError:
        yield
        return
    path = str(ROOT / "custom_components")
    if path not in list(custom_components.__path__):
        custom_components.__path__.append(path)
    yield

"""Lazy translations should use the same caller as eager translations."""

from pathlib import Path
from unittest.mock import patch

from babel.messages.catalog import Catalog
from babel.messages.mofile import write_mo

import i18n_core
from i18n_core.registry import _Registry


def test_lazy_gettext_keeps_the_caller_but_uses_the_current_locale(tmp_path: Path):
    registry = _Registry()
    with patch.object(i18n_core, "REGISTRY", registry):
        label = i18n_core.__("Open")

        for language, text in [("fr", "Ouvrir"), ("de", "Öffnen")]:
            catalog = Catalog(locale=language)
            catalog.add("Open", text)
            directory = tmp_path / language / "LC_MESSAGES"
            directory.mkdir(parents=True)
            with (directory / "library.mo").open("wb") as output:
                write_mo(output, catalog)

        # The library may register after creating its labels.
        registry.register_domain("library", str(tmp_path))
        registry.set_module_domain(__name__, "library")
        registry.set_default_domain("app")
        registry.set_locale("fr")
        assert str(label) == i18n_core._("Open") == "Ouvrir"
        registry.set_locale("de")
        assert str(label) == i18n_core._("Open") == "Öffnen"

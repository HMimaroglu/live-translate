import argostranslate.package
import argostranslate.translate
from server.config import Config


class Translator:
    """Local text translation using Argos Translate."""

    def __init__(self, config: Config):
        print("  Loading translation models...")
        self._installed_pairs: set = set()
        try:
            argostranslate.package.update_package_index()
        except Exception:
            pass  # May fail offline; packages might already be installed

    def _ensure_pair(self, source: str, target: str):
        pair = (source, target)
        if pair in self._installed_pairs:
            return

        # Check if already installed
        installed = argostranslate.translate.get_installed_languages()
        source_lang = next((l for l in installed if l.code == source), None)
        if source_lang:
            target_lang = next(
                (t for t in source_lang.translations_to if t.to_lang.code == target), None
            )
            if target_lang:
                self._installed_pairs.add(pair)
                return

        # Try to install on the fly
        available = argostranslate.package.get_available_packages()
        pkg = next(
            (p for p in available if p.from_code == source and p.to_code == target),
            None,
        )
        if pkg:
            print(f"  Installing translation package: {source} -> {target}")
            argostranslate.package.install_from_path(pkg.download())
            self._installed_pairs.add(pair)
        else:
            raise ValueError(
                f"No translation package available for {source} -> {target}. "
                f"Run: python setup_models.py --source {source} --target {target}"
            )

    def translate(self, text: str, source: str, target: str) -> str:
        self._ensure_pair(source, target)
        return argostranslate.translate.translate(text, source, target)

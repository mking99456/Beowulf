# level_loader.py
import importlib

def load_level(level_id: str):
    module = importlib.import_module(
        f"Levels.{level_id}"
    )

    if not hasattr(module, "build_level"):
        raise AttributeError(
            f"Levels.{level_id} must define build_level()."
        )

    return module.build_level()
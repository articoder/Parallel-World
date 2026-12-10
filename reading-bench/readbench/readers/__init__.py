"""Reader construction; optional implementations are imported only when selected."""

from importlib import import_module


def make_reader(spec):
    routes = {"claude_cli": ("claude_cli", "ClaudeReader"), "codex_cli": ("codex_cli", "CodexReader"),
              "agy_cli": ("agy_cli", "AntigravityReader"), "brightness": ("baselines", "BrightnessReader"),
              "cnn_prototype": ("cnn", "CNNReader")}
    if spec.route == "ollama":
        raise ValueError("Ollama readers are deferred until Phase L")
    module, name = routes[spec.route]
    return getattr(import_module(f"{__name__}.{module}"), name)(spec)

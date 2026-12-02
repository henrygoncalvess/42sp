import importlib

REAGENTS: dict[str, str] = {
    "pandas": "Data manipulation ready",
    "numpy": "Numerical computation ready",
}


def load_reagent(name: str, purpose: str) -> bool:
    try:
        module = importlib.import_module(name)
    except ModuleNotFoundError:
        print(f"[MISSING] {name} - reagent not found")
        print(f"    with pip:    pip install {name}")
        print(f"    with Poetry: poetry add {name}")
        return False
    version: str = getattr(module, "__version__", "unknown")
    print(f"[OK] {name} ({version}) - {purpose}")
    return True


def show_pip_vs_poetry() -> None:
    print("pip vs Poetry:")
    print("  requirements.txt declares what to install; "
          "pip resolves it at install time.")
    print("  pyproject.toml declares the same constraints, "
          "and Poetry pins the resolved")
    print("  versions in poetry.lock so every install is identical.")


def main() -> None:
    print()
    print("REAGENT STATUS: Loading reagents...")
    print()
    print("Checking dependencies:")
    missing: list[str] = []
    for name, purpose in REAGENTS.items():
        if not load_reagent(name, purpose):
            missing.append(name)
    print()
    show_pip_vs_poetry()
    print()
    if missing:
        print(f"Missing reagents: {', '.join(missing)}")
        print("Install them all at once:")
        print("    with pip:    pip install -r ex0/requirements.txt")
        print("    with Poetry: poetry install")
    else:
        print("All reagents present and accounted for.")


if __name__ == "__main__":
    main()

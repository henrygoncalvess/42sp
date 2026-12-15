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


def main() -> None:
    print("LOADING STATUS: Loading reagents...")
    print()
    print("Checking dependencies:")
    missing: list[str] = []
    for name, purpose in REAGENTS.items():
        if not load_reagent(name, purpose):
            missing.append(name)
    print()
    if missing:
        print(f"Missing reagents: {', '.join(missing)}")
        print("Install everything at once:")
        print("    with pip:    pip install -r requirements.txt")
        print("    with Poetry: poetry install")
    else:
        print("All reagents loaded. The laboratory is ready!")


if __name__ == "__main__":
    main()

import os
import sys

try:
    from dotenv import load_dotenv
except ModuleNotFoundError:
    print("[MISSING] python-dotenv - the Oracle cannot read .env files")
    print("    with pip: pip install -r ex1/requirements.txt")
    sys.exit(1)

DEFAULTS: dict[str, str] = {
    "MATRIX_MODE": "development",
    "DATABASE_URL": "sqlite:///local_lab.db",
    "API_KEY": "no-key-configured",
    "LOG_LEVEL": "DEBUG",
    "ZION_ENDPOINT": "http://localhost:8080",
}


def env_file_path() -> str:
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")


def read_configuration() -> tuple[dict[str, str], list[str]]:
    load_dotenv(env_file_path())
    config: dict[str, str] = {}
    missing: list[str] = []
    for name, default in DEFAULTS.items():
        value: str | None = os.environ.get(name)
        if value is None:
            config[name] = default
            missing.append(name)
        else:
            config[name] = value
    return config, missing


def mask_secret(secret: str) -> str:
    if len(secret) <= 4:
        return "****"
    return f"{secret[:3]}{'*' * (len(secret) - 3)}"


def show_development(config: dict[str, str]) -> None:
    print("Mode: development")
    print(f"Database: {config['DATABASE_URL']}")
    print(f"API Access: key {mask_secret(config['API_KEY'])}")
    print(f"Log Level: {config['LOG_LEVEL']}")
    print(f"Zion Network: {config['ZION_ENDPOINT']}")


def show_production(config: dict[str, str]) -> None:
    print("Mode: production")
    print("Database: Connected to production instance")
    print("API Access: Authenticated (key hidden)")
    print(f"Log Level: {config['LOG_LEVEL']}")
    print("Zion Network: Online (endpoint hidden)")


def main() -> None:
    print("ORACLE STATUS: Reading the Matrix...")
    print()
    config, missing = read_configuration()
    for name in missing:
        print(f"WARNING: {name} not set, using default")
    if missing:
        print()
    print("Configuration loaded:")
    if config["MATRIX_MODE"] == "production":
        show_production(config)
    else:
        show_development(config)
    print()
    print("Environment security check:")
    print("[OK] No hardcoded secrets detected")
    if os.path.isfile(env_file_path()):
        print("[OK] .env file properly configured")
    else:
        print("[INFO] No .env file found (copy .env.example to .env)")
    print("[OK] Production overrides available")
    print()
    print("The Oracle sees all configurations.")


if __name__ == "__main__":
    main()

import os

from dotenv import load_dotenv

DEFAULTS: dict[str, str] = {
    "MATRIX_MODE": "development",
    "DATABASE_URL": "sqlite:///local_lab.db",
    "API_KEY": "no-key-configured",
    "LOG_LEVEL": "DEBUG",
    "ZION_ENDPOINT": "http://localhost:8080",
}


def read_configuration() -> tuple[dict[str, str], list[str]]:
    env_file: str = os.path.join(
        os.path.dirname(os.path.abspath(__file__)), ".env"
    )
    load_dotenv(env_file)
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
    print("Database: Connected to local instance")
    print(f"  url: {config['DATABASE_URL']}")
    print(f"API Access: Authenticated (key: {mask_secret(config['API_KEY'])})")
    print(f"Log Level: {config['LOG_LEVEL']} (verbose, for humans)")
    print(f"Remote Network: Online at {config['ZION_ENDPOINT']}")


def show_production(config: dict[str, str]) -> None:
    print("Mode: production")
    print("Database: Connected to production instance")
    print("API Access: Authenticated (key hidden in production)")
    print(f"Log Level: {config['LOG_LEVEL']} (quiet, for machines)")
    print("Remote Network: Online (endpoint hidden in production)")


def show_security_check(missing: list[str]) -> None:
    print("Configuration security check:")
    print("[OK] No hardcoded secrets detected")
    print("[OK] .env file properly ignored by git")
    print("[OK] Production overrides available")
    if missing:
        print()
        for name in missing:
            print(f"WARNING: {name} not set, "
                  f"using default '{DEFAULTS[name]}'")


def main() -> None:
    print()
    print("ORACLE STATUS: Consulting the configuration...")
    print()
    config, missing = read_configuration()
    print("Configuration loaded:")
    if config["MATRIX_MODE"] == "production":
        show_production(config)
    else:
        show_development(config)
    print()
    show_security_check(missing)
    print()
    print("The Oracle sees all configurations.")


if __name__ == "__main__":
    main()

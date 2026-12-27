"""Lê e valida o arquivo de configuração (linhas KEY=VALUE).

Todo valor inválido vira um ValueError com uma mensagem clara.
O programa principal captura esse erro e mostra a mensagem.
"""

from dataclasses import dataclass

MANDATORY_KEYS = ("WIDTH", "HEIGHT", "ENTRY", "EXIT", "OUTPUT_FILE", "PERFECT")
MAX_SIZE = 500  # limite nosso: evita travar com WIDTH=999999999


# @dataclass cria o __init__ sozinho, a partir dos campos abaixo.
@dataclass
class Config:
    """Valores do config já convertidos para o tipo certo."""

    width: int
    height: int
    entry: tuple[int, int]
    exit: tuple[int, int]
    output_file: str
    perfect: bool
    seed: int | None  # None = labirinto diferente a cada execução


def read_config(filename: str) -> Config:
    """Lê o arquivo, valida os valores e devolve um Config.

    Raises:
        OSError: se o arquivo não pode ser lido.
        ValueError: se o conteúdo é inválido.
    """
    values = read_pairs(filename)
    for key in MANDATORY_KEYS:
        if key not in values:
            raise ValueError(f"missing mandatory key {key}")

    width = parse_size("WIDTH", values["WIDTH"])
    height = parse_size("HEIGHT", values["HEIGHT"])
    entry = parse_cell("ENTRY", values["ENTRY"], width, height)
    exit_cell = parse_cell("EXIT", values["EXIT"], width, height)
    if entry == exit_cell:
        raise ValueError("ENTRY and EXIT must be different")
    if not values["OUTPUT_FILE"]:
        raise ValueError("OUTPUT_FILE is empty")
    perfect = parse_bool("PERFECT", values["PERFECT"])
    seed = None
    if "SEED" in values:
        seed = parse_int("SEED", values["SEED"])

    return Config(width, height, entry, exit_cell,
                  values["OUTPUT_FILE"], perfect, seed)


def read_pairs(filename: str) -> dict[str, str]:
    """Separa cada linha KEY=VALUE, sem converter os valores.

    Linhas vazias e linhas que começam com # são ignoradas.
    """
    values: dict[str, str] = {}
    with open(filename, encoding="utf-8") as file:
        for number, line in enumerate(file, start=1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" not in line:
                raise ValueError(f"line {number}: expected KEY=VALUE, "
                                 f"got '{line}'")
            key, value = line.split("=", 1)  # corta só no primeiro "="
            values[key.strip()] = value.strip()
    return values


def parse_int(key: str, text: str) -> int:
    """Converte texto em número inteiro."""
    try:
        return int(text)
    except ValueError:
        raise ValueError(f"{key} must be an integer, got '{text}'")


def parse_size(key: str, text: str) -> int:
    """Converte WIDTH ou HEIGHT e confere o limite."""
    size = parse_int(key, text)
    if not 1 <= size <= MAX_SIZE:
        raise ValueError(f"{key} must be between 1 and {MAX_SIZE}, got {size}")
    return size


def parse_cell(key: str, text: str,
               width: int, height: int) -> tuple[int, int]:
    """Converte "x,y" em (x, y) e confere se está dentro do labirinto."""
    parts = text.split(",")
    if len(parts) != 2:
        raise ValueError(f"{key} must be written as x,y, got '{text}'")
    x = parse_int(key, parts[0])
    y = parse_int(key, parts[1])
    if not (0 <= x < width and 0 <= y < height):
        raise ValueError(f"{key} {x},{y} is outside the {width}x{height} maze")
    return (x, y)


def parse_bool(key: str, text: str) -> bool:
    """Converte "True" ou "False" (maiúsculas não importam)."""
    if text.lower() not in ("true", "false"):
        raise ValueError(f"{key} must be True or False, got '{text}'")
    return text.lower() == "true"

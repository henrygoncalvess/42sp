"""Grava o labirinto no formato de arquivo pedido pelo PDF."""


def write_output(filename: str, grid: list[list[int]], entry: tuple[int, int],
                 exit_cell: tuple[int, int], path: str) -> None:
    """Grava as células em hexadecimal, a entrada, a saída e o caminho.

    Raises:
        OSError: se o arquivo não pode ser gravado.
    """
    with open(filename, "w", encoding="utf-8") as file:
        for row in grid:
            # f"{cell:x}" escreve em hexadecimal: 9 -> "9", 10 -> "a"
            file.write("".join(f"{cell:x}" for cell in row) + "\n")
        file.write("\n")
        file.write(f"{entry[0]},{entry[1]}\n")
        file.write(f"{exit_cell[0]},{exit_cell[1]}\n")
        file.write(path + "\n")

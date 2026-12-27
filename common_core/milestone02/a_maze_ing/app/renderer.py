"""Desenha o labirinto no terminal com blocos coloridos.

As paredes também ocupam blocos. Por isso, um labirinto de 3 células de
largura usa 7 blocos: parede, célula, parede, célula, parede, célula, parede.
A célula (x, y) fica no bloco da coluna 2 * x + 1 e da linha 2 * y + 1.
"""

from mazegen import WALL_E, WALL_S, MazeGenerator

# Códigos ANSI de cor de fundo. O terminal pinta o que vier depois deles.
FLOOR = 40  # preto
PATTERN = 100  # cinza
PATH = 46  # ciano
ENTRY = 45  # magenta
EXIT = 41  # vermelho
WALL_COLORS = (47, 43, 44, 42)  # branco, amarelo, azul, verde

STEPS = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}


def draw(maze: MazeGenerator, entry: tuple[int, int],
         exit_cell: tuple[int, int], path: str, wall_color: int) -> None:
    """Monta a tabela de cores do labirinto e imprime.

    Args:
        maze: o labirinto.
        entry: célula de entrada (x, y).
        exit_cell: célula de saída (x, y).
        path: letras do caminho, ou "" para não mostrar.
        wall_color: código ANSI da cor das paredes.
    """
    # 1. Tudo começa como parede.
    canvas = [[wall_color] * (2 * maze.width + 1)
              for _ in range(2 * maze.height + 1)]

    # 2. Pinta cada célula. Se a parede Leste ou Sul está aberta, pinta também
    #    o bloco dela. Norte e Oeste são o Sul e o Leste das vizinhas.
    for x, y in maze.corridors:
        column, line = 2 * x + 1, 2 * y + 1
        canvas[line][column] = FLOOR
        if (maze.grid[y][x] & WALL_E) == 0:
            canvas[line][column + 1] = FLOOR
        if (maze.grid[y][x] & WALL_S) == 0:
            canvas[line + 1][column] = FLOOR
    for x, y in maze.pattern:
        canvas[2 * y + 1][2 * x + 1] = PATTERN

    # 3. Segue as letras do caminho. Ir de uma célula à outra são 2 blocos.
    column, line = 2 * entry[0] + 1, 2 * entry[1] + 1
    for letter in path:
        dx, dy = STEPS[letter]
        for _ in range(2):
            column, line = column + dx, line + dy
            canvas[line][column] = PATH

    # 4. Entrada e saída por último, para ficarem por cima do caminho.
    canvas[2 * entry[1] + 1][2 * entry[0] + 1] = ENTRY
    canvas[2 * exit_cell[1] + 1][2 * exit_cell[0] + 1] = EXIT

    # Cada bloco são 2 espaços com cor de fundo. "\033[0m" desliga a cor.
    for row in canvas:
        print("".join(f"\033[{color}m  " for color in row) + "\033[0m")

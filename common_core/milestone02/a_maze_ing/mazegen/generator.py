"""Gera e resolve labirintos. Não lê config, não grava arquivo, não imprime.

Cada célula é um número de 0 a 15: a soma das paredes FECHADAS.
    Norte = 1, Leste = 2, Sul = 4, Oeste = 8
Exemplo: Norte e Oeste fechadas -> 1 + 8 = 9.
"""

import random
from collections import deque

Cell = tuple[int, int]  # posição (x, y): x = coluna, y = linha

WALL_N, WALL_E, WALL_S, WALL_W = 1, 2, 4, 8
ALL_CLOSED = 15  # 1 + 2 + 4 + 8

# Quanto x e y mudam ao andar em cada direção (y cresce para baixo).
DELTA = {WALL_N: (0, -1), WALL_E: (1, 0), WALL_S: (0, 1), WALL_W: (-1, 0)}
# A parede Leste de uma célula é a parede Oeste da vizinha, e assim por diante.
OPPOSITE = {WALL_N: WALL_S, WALL_S: WALL_N, WALL_E: WALL_W, WALL_W: WALL_E}
LETTER = {WALL_N: "N", WALL_E: "E", WALL_S: "S", WALL_W: "W"}

# Beco sem saída = 3 paredes fechadas: 15 - 8, 15 - 4, 15 - 2, 15 - 1.
DEAD_ENDS = (7, 11, 13, 14)

# Cada "#" é uma célula totalmente fechada. A coluna do meio fica livre.
PATTERN_42 = (
    "#...###",
    "#.....#",
    "#.....#",
    "###.###",
    "..#.#..",
    "..#.#..",
    "..#.###",
)
PATTERN_SIZE = 7


class MazeGenerator:
    """Labirinto aleatório, pronto para usar assim que o objeto é criado.

    Attributes:
        grid: paredes de cada célula, acessadas como grid[y][x].
        pattern: células do "42" (vazio se o labirinto for pequeno demais).
        corridors: todas as células que não são do "42".
    """

    def __init__(self, width: int, height: int, seed: int | None = None,
                 perfect: bool = False) -> None:
        """Guarda os parâmetros e gera o primeiro labirinto.

        Args:
            width: número de colunas.
            height: número de linhas.
            seed: número do sorteio. A mesma seed gera o mesmo labirinto.
            perfect: True = um único caminho. False = com loops, sem becos.

        Raises:
            ValueError: se o tamanho não permite o labirinto pedido.
        """
        if width < 1 or height < 1:
            raise ValueError("maze width and height must be at least 1")
        # 2x2 só tem espaço para 1 loop; 2x3 já tem para 2.
        if not perfect and (width - 1) * (height - 1) < 2:
            raise ValueError("maze is too small to have two independent "
                             "routes: use at least 2x3 or a perfect maze")
        self.width: int = width
        self.height: int = height
        self.perfect: bool = perfect
        self.rng: random.Random = random.Random(seed)
        self.pattern: set[Cell] = self._find_pattern_cells()
        self.corridors: list[Cell] = [
            (x, y) for y in range(height) for x in range(width)
            if (x, y) not in self.pattern
        ]
        self.grid: list[list[int]] = []
        self.generate()

    def generate(self) -> None:
        """Gera um novo labirinto e substitui o anterior."""
        self._build()
        while self._has_open_area():
            self._build()

    def solve(self, start: Cell, goal: Cell) -> str:
        """Acha o caminho mais curto com BFS (busca em largura).

        Args:
            start: célula inicial (x, y).
            goal: célula final (x, y).

        Returns:
            Os passos em letras. Exemplo: "EES" = leste, leste, sul.

        Raises:
            ValueError: se start ou goal não for uma célula de corredor.
        """
        for cell in (start, goal):
            if cell not in self.corridors:
                raise ValueError(f"cell {cell} is outside the maze or "
                                 "inside the '42' pattern")
        # Cada item da fila: a célula e o caminho andado até ela.
        queue: deque[tuple[Cell, str]] = deque([(start, "")])
        visited: set[Cell] = {start}
        while queue:
            cell, path = queue.popleft()  # sai o mais antigo = o mais perto
            if cell == goal:
                return path
            x, y = cell
            for wall, neighbor in self._neighbors(cell):
                is_open = (self.grid[y][x] & wall) == 0
                if is_open and neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, path + LETTER[wall]))
        return ""  # não acontece: todos os corredores são ligados

    def _find_pattern_cells(self) -> set[Cell]:
        """Calcula as células do "42", centralizado no labirinto.

        Returns:
            As células do desenho, ou um set vazio se ele não couber com
            uma célula de folga em cada lado.
        """
        if min(self.width, self.height) < PATTERN_SIZE + 2:
            return set()
        # O meio do desenho (coluna livre) cai no centro do labirinto.
        left = self.width // 2 - PATTERN_SIZE // 2
        top = self.height // 2 - PATTERN_SIZE // 2
        cells: set[Cell] = set()
        for y, row in enumerate(PATTERN_42):
            for x, char in enumerate(row):
                if char == "#":
                    cells.add((left + x, top + y))
        return cells

    def _neighbors(self, cell: Cell) -> list[tuple[int, Cell]]:
        """Lista os vizinhos que existem e não são do "42".

        Returns:
            Pares (parede entre as duas células, célula vizinha).
        """
        x, y = cell
        result: list[tuple[int, Cell]] = []
        for wall, (dx, dy) in DELTA.items():
            nx, ny = x + dx, y + dy
            inside = 0 <= nx < self.width and 0 <= ny < self.height
            if inside and (nx, ny) not in self.pattern:
                result.append((wall, (nx, ny)))
        return result

    def _open_wall(self, cell: Cell, wall: int) -> None:
        """Abre uma parede nos dois lados: na célula e na vizinha."""
        x, y = cell
        dx, dy = DELTA[wall]
        self.grid[y][x] -= wall
        self.grid[y + dy][x + dx] -= OPPOSITE[wall]

    def _build(self) -> None:
        """Monta um labirinto completo, a partir de tudo fechado."""
        # O for cria uma lista nova por linha. Com "* self.height", todas as
        # linhas seriam a mesma lista.
        self.grid = [[ALL_CLOSED] * self.width for _ in range(self.height)]
        self._carve()
        if not self.perfect:
            self._braid()

    def _carve(self) -> None:
        """Cria um labirinto perfeito (recursive backtracker, com pilha).

        Anda para um vizinho sorteado ainda não visitado e abre a parede.
        Sem vizinho novo, volta uma célula. Termina quando a pilha esvazia.
        """
        start: Cell = (0, 0)
        stack: list[Cell] = [start]
        visited: set[Cell] = {start}
        while stack:
            cell = stack[-1]
            options = [(wall, neighbor)
                       for wall, neighbor in self._neighbors(cell)
                       if neighbor not in visited]
            if options:
                wall, neighbor = self.rng.choice(options)
                self._open_wall(cell, wall)
                visited.add(neighbor)
                stack.append(neighbor)
            else:
                stack.pop()

    def _braid(self) -> None:
        """Abre uma parede em cada beco sem saída.

        No labirinto perfeito já existe um caminho entre duas células
        quaisquer. Por isso, cada parede aberta aqui cria um loop.
        """
        loops = 0
        for x, y in self.corridors:
            if self.grid[y][x] in DEAD_ENDS:
                self._open_random_wall((x, y))
                loops += 1
        # Abrir a parede entre 2 becos vizinhos resolve os dois de uma vez e
        # cria só 1 loop. Nesse caso, abre mais uma parede sorteada.
        while loops < 2:
            if self._open_random_wall(self.rng.choice(self.corridors)):
                loops += 1

    def _open_random_wall(self, cell: Cell) -> bool:
        """Abre uma parede fechada sorteada da célula.

        Returns:
            False se a célula não tinha nenhuma parede que possa abrir.
        """
        x, y = cell
        closed = [wall for wall, _ in self._neighbors(cell)
                  if self.grid[y][x] & wall]
        if not closed:
            return False
        self._open_wall(cell, self.rng.choice(closed))
        return True

    def _has_open_area(self) -> bool:
        """Procura uma área 3x3 aberta, que o PDF proíbe.

        Um bloco 3x3 tem 12 paredes internas: 6 "Leste" e 6 "Sul".
        Se a soma delas é 0, todas estão abertas.
        """
        for y in range(self.height - 2):
            for x in range(self.width - 2):
                walls = 0
                for i in range(3):
                    for j in range(2):
                        walls += self.grid[y + i][x + j] & WALL_E
                        walls += self.grid[y + j][x + i] & WALL_S
                if walls == 0:
                    return True
        return False

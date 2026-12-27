# mazegen

Gerador de labirintos em Python puro (3.10+), sem dependências.

## Instalar

```sh
pip install mazegen-1.0.0-py3-none-any.whl
```

## Usar

```python
from mazegen import MazeGenerator

maze = MazeGenerator(width=20, height=15, seed=42, perfect=True)

print(maze.grid[0][0])                # paredes da célula x=0, y=0
print(maze.solve((0, 0), (19, 14)))   # caminho mais curto, "EESEN..."

maze.generate()                       # troca por um novo labirinto
```

## Parâmetros

| Parâmetro | Significado | Padrão |
|---|---|---|
| `width`, `height` | tamanho em células | obrigatórios |
| `seed` | mesma seed = mesmo labirinto | `None` (sempre diferente) |
| `perfect` | `True`: um único caminho. `False`: com loops e sem becos | `False` |

## Estrutura gerada

- `maze.grid[y][x]`: soma das paredes fechadas da célula.
  Norte = 1, Leste = 2, Sul = 4, Oeste = 8. Exemplo: 9 = 1 + 8 = Norte e Oeste.
- `maze.pattern`: células do "42". Fica vazio se o labirinto for menor que 9x9.
- `maze.corridors`: todas as outras células.
- `maze.solve(start, goal)`: caminho mais curto em letras `N`, `E`, `S`, `W`.

Parâmetros impossíveis geram `ValueError`.

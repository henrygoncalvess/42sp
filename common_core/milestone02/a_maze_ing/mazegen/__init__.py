"""Pacote reutilizável: gera e resolve labirintos."""

from .generator import WALL_E, WALL_N, WALL_S, WALL_W, MazeGenerator

__all__ = ["MazeGenerator", "WALL_N", "WALL_E", "WALL_S", "WALL_W"]

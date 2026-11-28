from game.terrain.plain import Plain
from game.terrain.terrain import Terrain


from game.terrain.terrain_proxy import TerrainProxy


class TerrainMap:
    def __init__(self, width: int, height: int) -> None:
        if width <= 0 or height <= 0:
            raise ValueError("Размеры карты должны быть положительными")
        self._width = width
        self._height = height
        self._cells = [[Plain() for _ in range(width)] for _ in range(height)]

    def get_terrain(self, x: int, y: int) -> Terrain:
        self._check_inside(x, y)
        return TerrainProxy(self._cells[y][x])

    def set_terrain(self, x: int, y: int, terrain: Terrain) -> None:
        self._check_inside(x, y)
        if not isinstance(terrain, Terrain):
            raise TypeError("Клетке нужен объект ландшафта")
        self._cells[y][x] = terrain

    def _check_inside(self, x: int, y: int) -> None:
        if not 0 <= x < self._width or not 0 <= y < self._height:
            raise IndexError(f"Клетка ({x}, {y}) за пределами карты")

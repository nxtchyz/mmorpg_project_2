from game.objects.neutral_object import NeutralObject
from game.terrain.plain import Plain
from game.terrain.terrain import Terrain


from game.terrain.terrain_proxy import TerrainProxy


class TerrainMap:
    def __init__(self, width: int, height: int) -> None:
        if width <= 0 or height <= 0:
            raise ValueError("Размеры карты должны быть положительными")
        self._base_sites: set[tuple[int, int]] = set()
        self._objects: dict[tuple[int, int], NeutralObject] = {}
        self._width = width
        self._height = height
        self._cells = [[Plain() for _ in range(width)] for _ in range(height)]

    def has_base(self, x: int, y: int) -> bool:
        return (x, y) in self._base_sites

    def _mark_base(self, x: int, y: int) -> None:
        self._check_inside(x, y)
        if self.has_base(x, y) or (x, y) in self._objects:
            raise ValueError("Клетка базы занята")
        self._base_sites.add((x, y))

    def place_neutral_object(self, x: int, y: int, obj: NeutralObject) -> None:
        self._check_inside(x, y)
        if not isinstance(obj, NeutralObject):
            raise TypeError("Ожидался нейтральный объект")
        if self.has_base(x, y) or (x, y) in self._objects or obj in self._objects.values():
            raise ValueError("Клетка занята объектом или объект уже размещён")
        self._objects[x, y] = obj

    def get_neutral_object_at(self, x: int, y: int) -> NeutralObject | None:
        self._check_inside(x, y)
        return self._objects.get((x, y))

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

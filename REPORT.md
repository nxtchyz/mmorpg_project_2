# Отчёт по лабораторной работе №2

## Цель

Расширить игровую модель первой лабораторной так, чтобы база учитывала войска, местность влияла на ход и бой, а нейтральные объекты применяли разные эффекты к существующим категориям юнитов.

## Архитектура

### Поле, база и события

```mermaid
classDiagram
    class GameField {
        +move_unit(from_x, from_y, to_x, to_y)
    }
    class Base {
        +create_unit(factory, kind, x, y)
    }
    class Unit {
        +hit(target)
    }
    class TerrainMap {
        +get_terrain(x, y)
    }
    class UnitFactory
    class Observer {
        +on_unit_event(event)
    }
    class Observable {
        +subscribe(observer)
    }
    class UnitEvent
    class Infantry
    class Archer
    class Cavalry
    GameField o-- Base
    GameField o-- Unit
    GameField *-- TerrainMap
    Base --> UnitFactory
    Base --> Unit
    Observer <|-- Base
    Observable <|-- Unit
    Observable --> Observer
    Observable --> UnitEvent
    Unit <|-- Infantry
    Unit <|-- Archer
    Unit <|-- Cavalry
```

### Ландшафт и прокси

```mermaid
classDiagram
    class TerrainMap {
        +get_terrain(x, y)
    }
    class TerrainProxy {
        +can_enter(unit)
    }
    class Terrain
    class Plain
    class Forest
    class Swamp
    TerrainMap --> TerrainProxy
    Terrain <|-- TerrainProxy
    TerrainProxy --> Terrain
    Terrain <|-- Plain
    Terrain <|-- Forest
    Terrain <|-- Swamp
```

### Нейтральные объекты и стратегии

```mermaid
classDiagram
    class TerrainMap {
        +get_terrain(x, y)
    }
    class NeutralObject {
        +interact(unit)
    }
    class TreasureChest
    class Trap
    class EnergySource
    class Altar
    class InteractionStrategy {
        +apply(unit)
    }
    class ArmorBlessing
    class AttackBlessing
    class SpeedBlessing
    TerrainMap o-- NeutralObject
    NeutralObject <|-- TreasureChest
    NeutralObject <|-- Trap
    NeutralObject <|-- EnergySource
    NeutralObject <|-- Altar
    Altar o-- InteractionStrategy
    InteractionStrategy <|-- ArmorBlessing
    InteractionStrategy <|-- AttackBlessing
    InteractionStrategy <|-- SpeedBlessing
```

Три фабрики создают шесть прежних видов. Base хранит ресурсы, здоровье, защиту, лимит и реестр. GameField проверяет занятость и перемещает юнита только после успешной проверки. Сетка юнитов и слой объектов разделены: юнит может стоять на источнике, а клетка базы занята для размещения и движения.

## Паттерны

**Наблюдатель.** Unit публикует UnitEvent с видом события, ID, величиной урона и временем. База подписывается после успешного размещения. Damaged сохраняет состав войск. На Destroyed база снимает юнита с учёта и отписывается. Повторный урон при нулевом здоровье не посылает второе событие гибели. Консольный BattleLog использует тот же интерфейс.

**Прокси.** Клиент получает TerrainProxy через TerrainMap.get_terrain. Прокси проверяет живость при запросе прохода и вызывает методы реального ландшафта. Поле применяет множитель к скорости текущего юнита и бонус укрытия к защите цели. Чтение клетки не меняет базовых параметров.

**Стратегия.** Один Altar хранит стратегии для трёх категорий. Все реализуют apply(unit). При обращении пехотинца алтарь выбирает ArmorBlessing, при обращении лучника — AttackBlessing, при обращении конницы — SpeedBlessing. Сундук, ловушка и источник реализуют свои операции через общий interact. Игровой эффект применяется один раз за вызов.

## Результаты сценариев

| Сценарий | Наблюдаемый результат |
|---|---|
| Размещение | База в (0, 0), здоровье 300, защита 10. Три фабрики размещают мечника, лучника и катафракта. Лимит базы заполнен: 3/3. |
| Ландшафт | При отказе входа в лес катафракт остаётся на (4, 0). Затем проходит две клетки в болото до (6, 0). |
| Объекты | Сундук выдаёт 25 ресурсов, при повторном обращении 0. Ловушка снимает 30 HP, источник возвращает 20. |
| Один алтарь | После двух обращений броня мечника равна 9. После хода она снова равна 6. Атака лучника возрастает до 18: выстрел снимает 12 HP и возвращает атаку к 14. Скорость катафракта возрастает до 5. |
| Бой и база | Удары катафракта порождают Damaged. При гибели мечника приходит Destroyed, число войск меняется с 3 на 2. Повторный урон равен 0. На освободившееся место принят копейщик. Лучник вручную снят с учёта, его последующая гибель сохраняет счёт 2/3. |
| Снимок и итератор | Урон в снимке оставляет оригинальному катафракту 160 HP, в снимке остаётся 150. Итератор оригинала выдаёт катафракта и копейщика. |

## Проверка

Команда `python main.py` воспроизводит сценарии таблицы. `python main.py --lab1` запускает прежние сценарии клонирования, переноса и обхода с удалением. `python -m unittest discover -s tests -v` проверяет также пограничные случаи: отказ при занятой клетке и полном лимите, независимое состояние снимка, сохранение бонуса при отказе, повторное уведомление, защиту клетки базы и перенос владения.

## Вывод

Общий интерфейс Unit позволил сохранить все шесть реализаций из первой работы. Наблюдатель связывает изменение здоровья с учётом на базе, прокси централизует доступ к правилам местности, а выбор стратегии алтаря зависит от категории пришедшего юнита. Интеграционные сценарии проверяют эти механизмы на одних и тех же объектах игрового поля.

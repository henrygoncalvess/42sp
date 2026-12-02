from ex3 import CreatureFactory, FlameFactory, TransformCreatureFactory
from ex3.creature import Creature
from ex4 import (
    AggressiveStrategy,
    BattleStrategy,
    InvalidCreatureError,
    NormalStrategy,
)


def battle(opponents: list[tuple[CreatureFactory, BattleStrategy]]) -> None:
    print("*** Tournament ***")
    print(f"{len(opponents)} opponents involved")
    total: int = len(opponents)
    for first in range(total):
        for second in range(first + 1, total):
            print()
            print("* Battle *")
            one: Creature = opponents[first][0].create_base()
            two: Creature = opponents[second][0].create_base()
            print(one.describe())
            print(" vs.")
            print(two.describe())
            print(" now fight!")
            try:
                opponents[first][1].act(one)
                opponents[second][1].act(two)
            except InvalidCreatureError as error:
                print(f"Battle error, aborting tournament: {error}")
                return


def main() -> None:
    flame: FlameFactory = FlameFactory()
    shifter: TransformCreatureFactory = TransformCreatureFactory()
    normal: NormalStrategy = NormalStrategy()
    aggressive: AggressiveStrategy = AggressiveStrategy()
    print("Tournament 0 (basic)")
    print(" [ (Flameling+Normal), (Shiftling+Aggressive) ]")
    battle([(flame, normal), (shifter, aggressive)])
    print()
    print("Tournament 1 (error)")
    print(" [ (Shiftling+Aggressive), (Flameling+Aggressive) ]")
    battle([(shifter, aggressive), (flame, aggressive)])


if __name__ == "__main__":
    main()

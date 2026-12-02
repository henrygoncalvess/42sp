from ex3 import CreatureFactory, FlameFactory, TransformCreatureFactory
from ex3.creature import Creature


def test_factory(factory: CreatureFactory) -> None:
    print("Testing factory")
    base: Creature = factory.create_base()
    print(base.describe())
    print(base.attack())
    evolved: Creature = factory.create_evolved()
    print(evolved.describe())
    print(evolved.attack())


def fight(first: CreatureFactory, second: CreatureFactory) -> None:
    print("Testing battle")
    one: Creature = first.create_base()
    two: Creature = second.create_base()
    print(one.describe())
    print(" vs.")
    print(two.describe())
    print(" fight!")
    print(one.attack())
    print(two.attack())


def main() -> None:
    flame: FlameFactory = FlameFactory()
    shifter: TransformCreatureFactory = TransformCreatureFactory()
    test_factory(flame)
    print()
    test_factory(shifter)
    print()
    fight(flame, shifter)


if __name__ == "__main__":
    main()

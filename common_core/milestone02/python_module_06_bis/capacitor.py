from ex3 import TransformCreatureFactory
from ex3.capability import TransformCapability
from ex3.creature import Creature


def exercise_capability(creature: Creature) -> None:
    print(creature.describe())
    print(creature.attack())
    if isinstance(creature, TransformCapability):
        print(creature.transform())
        print(creature.attack())
        print(creature.revert())


def main() -> None:
    factory: TransformCreatureFactory = TransformCreatureFactory()
    print("Testing Creature with transform capability")
    print(" base:")
    exercise_capability(factory.create_base())
    print(" evolved:")
    exercise_capability(factory.create_evolved())


if __name__ == "__main__":
    main()

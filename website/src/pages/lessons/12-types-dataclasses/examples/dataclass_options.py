from dataclasses import dataclass, field


@dataclass
class Person:
    first_name: str
    last_name: str
    full_name: str = field(init=False)

    def __post_init__(self):
        self.full_name = f"{self.first_name} {self.last_name}"


@dataclass(frozen=True)
class Coordinates:
    latitude: float
    longitude: float


print(Person("Ada", "Lovelace").full_name)
print(hash(Coordinates(51.5, -0.1)) != 0)

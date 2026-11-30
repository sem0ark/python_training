from dataclasses import asdict, dataclass


@dataclass
class Point:
    x: int
    y: int


point = Point(2, 3)
print(point)
print(asdict(point))

import pytest

from environment import Environment, Event, Sensor


@pytest.fixture
def env() -> Environment:
    sensors = [
        Sensor(id=0, x=0.25, y=0.5),
        Sensor(id=1, x=0.5, y=0.5),
        Sensor(id=2, x=0.875, y=0.5),
    ]

    return Environment(sensors, sensing_radius=0.25, communication_radius=0.5)


def test_example(env: Environment) -> None:
    assert env.sensing_radius == 0.25
    assert env.communication_radius == 0.5


@pytest.mark.parametrize(
    "event_x, event_y, expected",
    [(0.5, 0.5, True), (0.6, 0.7, True), (1, 0.5, True), (1, 0.6, False)],
    ids=["on top", "inside", "boundary", "outside"],
)
def test_covers(event_x: float, event_y: float, expected: bool) -> None:
    sensor = Sensor(id=0, x=0.5, y=0.5)
    event = Event(id=0, x=event_x, y=event_y, start_time=0, duration=1)
    env = Environment([sensor], 0.5, 1.0)

    result = env.covers(sensor, event)

    assert result is expected

import pytest

from environment import Environment, Event, Sensor


@pytest.fixture
def sensor() -> Sensor:
    return Sensor(id=0, x=0.5, y=0.5)


@pytest.fixture
def env(sensor: Sensor) -> Environment:
    return Environment(
        [sensor], sensing_radius=0.5, communication_radius=1.0, num_temporal_slots=4
    )


def test_example(env: Environment) -> None:
    assert env.sensing_radius == 0.5
    assert env.communication_radius == 1.0


@pytest.mark.parametrize(
    "event_x, event_y, expected",
    [(0.5, 0.5, True), (0.6, 0.7, True), (1, 0.5, True), (1, 0.6, False)],
    ids=["on top", "inside", "boundary", "outside"],
)
def test_covers(
    env: Environment, sensor: Sensor, event_x: float, event_y: float, expected: bool
) -> None:
    event = Event(id=0, x=event_x, y=event_y, start_time=0, duration=1)

    result = env.covers(sensor, event)

    assert result is expected


@pytest.mark.parametrize(
    "starting_time, expected",
    [
        (0.125, 0.125),
        (0.250, 0),
        (0.375, 0),
        (0.500, 0),
        (0.875, 0.375),
        (1.125, 0.125),
        (1.250, 0),
        (2.375, 0),
        (3.500, 0),
        (2.875, 0.375),
    ],
    ids=[
        "before",
        "start",
        "between",
        "end",
        "outside",
        "before after period",
        "start after period",
        "inside after period",
        "end after period",
        "outside after period",
    ],
)
def test_time_unitl_active(
    env: Environment, starting_time: float, expected: bool
) -> None:
    result = env.time_until_active(starting_time, 1)

    assert result == expected


@pytest.mark.parametrize(
    "event_x, event_y, starting_time, duration, expected",
    [
        (0.6, 0.7, 0.125, 0.125, True),
        (0.6, 0.7, 0.250, 0.1, True),
        (0.6, 0.7, 0.375, 0.1, True),
        (0.6, 0.7, 0.500, 0.1, True),
        (0.6, 0.7, 0.875, 0.400, True),
        (0.6, 0.7, 0.125, 0.05, False),
        (0.6, 0.7, 0.875, 0.1, False),
        (1, 0.9, 0.300, 0, False),
    ],
    ids=[
        "covered before with enough duration",
        "covered at the beginning",
        "covered inside",
        "covered at the end",
        "covered after with enough duration",
        "covered before not enough duration",
        "covered after not enough duration",
        "not covered inside",
    ],
)
def test_detects(
    env: Environment,
    sensor: Sensor,
    event_x: float,
    event_y: float,
    starting_time: float,
    duration: float,
    expected: bool,
) -> None:
    event = Event(
        id=0, x=event_x, y=event_y, start_time=starting_time, duration=duration
    )
    result = env.detects(sensor=sensor, event=event, slot=1)

    assert result == expected

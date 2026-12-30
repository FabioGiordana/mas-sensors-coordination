import pytest

from environment import Environment, Event, Sensor, generate_sensors


@pytest.fixture
def sensor() -> Sensor:
    return Sensor(id=0, x=0.5, y=0.5)


@pytest.fixture
def env(sensor: Sensor) -> Environment:
    return Environment(
        [sensor],
        sensing_radius=0.5,
        num_temporal_slots=4,
        duration_rate=20.0,
        seed=42,
    )


@pytest.mark.parametrize(
    "num_slots, duration_rate, sensing_radius",
    [
        (0, 20.0, 0.12),
        (4, 0.0, 0.12),
        (4, 20.0, -0.12),
    ],
)
def test_invalid_environment(
    num_slots: int,
    duration_rate: float,
    sensing_radius: float,
) -> None:
    with pytest.raises(ValueError):
        Environment(
            sensors=[],
            sensing_radius=sensing_radius,
            num_temporal_slots=num_slots,
            duration_rate=duration_rate,
            seed=42,
        )


def test_duplicate_sensor_ids() -> None:
    sensors = [
        Sensor(id=0, x=0.2, y=0.2),
        Sensor(id=0, x=0.5, y=0.5),
    ]

    with pytest.raises(ValueError):
        Environment(
            sensors=sensors,
            sensing_radius=0.12,
            num_temporal_slots=4,
            duration_rate=20.0,
            seed=42,
        )


@pytest.mark.parametrize("slot", [-1, 4])
def test_invalid_slot(env: Environment, slot: int) -> None:
    with pytest.raises(ValueError):
        env.time_until_active(0.5, slot)


def test_negative_num_sensors() -> None:
    with pytest.raises(ValueError):
        generate_sensors(-1, seed=42)


def test_negative_num_events(env: Environment) -> None:
    with pytest.raises(ValueError):
        env.generate_events(-1)


@pytest.mark.parametrize(
    "event_x, event_y, expected",
    [
        (0.6, 0.7, True),
        (1.0, 0.5, True),
        (1.0, 0.6, False),
    ],
)
def test_covers(
    env: Environment,
    sensor: Sensor,
    event_x: float,
    event_y: float,
    expected: bool,
) -> None:
    event = Event(id=0, x=event_x, y=event_y, start_time=0, duration=1)

    assert env.covers(sensor, event) == expected


def test_communicate() -> None:
    first = Sensor(id=0, x=0.5, y=0.5)
    second = Sensor(id=1, x=0.75, y=0.5)
    third = Sensor(id=2, x=0.875, y=0.5)

    env = Environment(
        sensors=[first, second, third],
        sensing_radius=0.125,
        num_temporal_slots=4,
        duration_rate=20.0,
        seed=42,
    )

    assert env.communicate(first, second)
    assert env.communicate(second, first)
    assert not env.communicate(first, third)


def test_get_neighbours() -> None:
    first = Sensor(id=0, x=0.25, y=0.5)
    second = Sensor(id=1, x=0.375, y=0.5)
    third = Sensor(id=2, x=0.875, y=0.875)

    env = Environment(
        sensors=[first, second, third],
        sensing_radius=0.125,
        num_temporal_slots=4,
        duration_rate=20.0,
        seed=42,
    )

    assert env.get_neighbours(first) == [second]
    assert env.get_neighbours(third) == []


def test_get_covering_sensors() -> None:
    first = Sensor(id=0, x=0.25, y=0.5)
    second = Sensor(id=1, x=0.5, y=0.5)
    third = Sensor(id=2, x=0.875, y=0.875)

    env = Environment(
        sensors=[first, second, third],
        sensing_radius=0.125,
        num_temporal_slots=4,
        duration_rate=20.0,
        seed=42,
    )

    event = Event(id=0, x=0.375, y=0.5, start_time=0, duration=1)

    assert set(env.get_covering_sensors(event)) == {first, second}


@pytest.mark.parametrize(
    "starting_time, expected",
    [
        (0.125, 0.125),
        (0.250, 0.0),
        (0.375, 0.0),
        (0.500, 0.750),
        (0.875, 0.375),
        (1.125, 0.125),
    ],
)
def test_time_until_active(
    env: Environment, starting_time: float, expected: float
) -> None:
    assert env.time_until_active(starting_time, 1) == expected


@pytest.mark.parametrize(
    "event_x, event_y, starting_time, duration, expected",
    [
        (0.6, 0.6, 0.125, 0.150, True),
        (0.6, 0.6, 0.125, 0.125, False),
        (0.6, 0.7, 0.375, 0.100, True),
        (0.6, 0.7, 0.375, 0.000, False),
        (0.6, 0.7, 0.875, 0.400, True),
        (0.6, 0.7, 0.875, 0.100, False),
        (1.0, 0.9, 0.300, 0.100, False),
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

    assert env.detects(sensor=sensor, event=event, slot=1) == expected


def test_generate_events(env: Environment) -> None:
    first = env.generate_events(10)
    second = env.generate_events(20)

    assert len(first) == 10
    assert len(second) == 20

    events = first + second

    assert len({event.id for event in events}) == len(events)

    for event in events:
        assert 0.0 <= event.x <= 1.0
        assert 0.0 <= event.y <= 1.0
        assert 0.0 <= event.start_time < 1.0
        assert event.duration >= 0.0


def test_event_generation_is_reproducible() -> None:
    first = Environment(
        sensors=[],
        sensing_radius=0.12,
        num_temporal_slots=4,
        duration_rate=20.0,
        seed=42,
    )
    second = Environment(
        sensors=[],
        sensing_radius=0.12,
        num_temporal_slots=4,
        duration_rate=20.0,
        seed=42,
    )

    assert first.generate_events(10) == second.generate_events(10)


def test_generate_sensors() -> None:
    sensors = generate_sensors(16, seed=42)

    assert len(sensors) == 16
    assert len({sensor.id for sensor in sensors}) == len(sensors)

    for sensor in sensors:
        assert 0.0 <= sensor.x <= 1.0
        assert 0.0 <= sensor.y <= 1.0

    assert sensors == generate_sensors(16, seed=42)

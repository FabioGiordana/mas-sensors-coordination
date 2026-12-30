import math
from dataclasses import dataclass
from random import Random


@dataclass(frozen=True)
class Sensor:
    # physical sensor described by unique ID and position in (x,y) coordinates
    id: int
    x: float
    y: float


@dataclass(frozen=True)
class Event:
    # event to be detected described by unique ID, poisition in (x,y) coordinates, starting time, and duration
    id: int
    x: float
    y: float
    start_time: float
    duration: float


class Environment:
    # class that simulates the environment in which events appear and the sensors work.
    def __init__(
        self,
        sensors: list[Sensor],
        sensing_radius: float,
        communication_radius: float,
        num_temporal_slots: int,
        duration_rate: float,
        seed: int,
    ) -> None:
        self.sensors = sensors
        self.sensing_radius = sensing_radius
        self.communication_radius = communication_radius
        self.num_temporal_slots = num_temporal_slots
        self.event_duration_rate = duration_rate
        self._rng = Random(seed)
        self._next_event_id = 0

    def covers(self, sensor: Sensor, event: Event) -> bool:
        # return true if the event is inside the sensing radius of the sensor
        dist = math.dist((sensor.x, sensor.y), (event.x, event.y))
        return dist <= self.sensing_radius

    def get_covering_sensors(self, event: Event) -> list[Sensor]:
        # return all the sensors that are able to cover a specific event
        return [sensor for sensor in self.sensors if self.covers(sensor, event)]

    def communicate(self, sensor_one: Sensor, sensor_two: Sensor) -> bool:
        # return true if the two sensors are inside their communication's area
        dist = math.dist((sensor_one.x, sensor_one.y), (sensor_two.x, sensor_two.y))
        return dist <= self.communication_radius

    def get_neighbours(self, sensor: Sensor) -> list[Sensor]:
        # return the list of sensors able to communicate with the one given to the method
        return [
            neighbour
            for neighbour in self.sensors
            if self.communicate(sensor, neighbour) and sensor != neighbour
        ]

    def time_until_active(self, time: float, slot: int) -> float:
        # time to wait for a sensor before it is active given a time and the slot selected by the sensor to be active.
        phase = time % 1
        a = slot / self.num_temporal_slots
        b = (slot + 1) / self.num_temporal_slots
        if phase < a:
            return a - phase
        elif phase > b:
            return 1 + a - phase
        else:
            return 0

    def detects(self, sensor: Sensor, event: Event, slot: int) -> bool:
        # return true if the sensor is able to detect the event.
        # it requires the event to be in the sensing radius of the sensor
        # and the duration of the event to be lower than the waiting time before the sensor is active again.
        return (
            self.covers(sensor, event)
            and self.time_until_active(event.start_time, slot) <= event.duration
        )

    def generate_events(self, num_events: int) -> list[Event]:
        # generate a number of events specified by num_events
        events = []

        for _ in range(num_events):
            event = Event(
                id=self._next_event_id,
                x=self._rng.random(),
                y=self._rng.random(),
                start_time=self._rng.random(),
                duration=self._rng.expovariate(self.event_duration_rate),
            )

            events.append(event)
            self._next_event_id += 1

        return events

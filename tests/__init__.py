import pytest
from contextlib import AbstractContextManager, nullcontext
from fly_in import Hub
from fly_in.exceptions import *
from typing import Any

def hubs_precisely_equals(a: Hub, b: Hub) -> bool:
    return (a.name == b.name
            and a.zone == b.zone
            and a.x == b.x
            and a.y == b.y
            and a.max_drones == b.max_drones
            and a.expected_load == b.expected_load)

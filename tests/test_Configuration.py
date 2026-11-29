from . import pytest, AbstractContextManager, nullcontext, ParsingError, Any, Hub, hubs_precisely_equals
from typing import Callable
from fly_in import Configuration

def hubs_list_precisely_equals(a: list[Hub], b: list[Hub]) -> bool:
    if len(a) != len(b):
        return False
    for h1, h2 in zip(a, b):
        if not hubs_precisely_equals(h1, h2):
            return False
    return True

@pytest.fixture
def init_config_file(tmp_path):
    def _write(content: str) -> str:
        path = tmp_path / "config.txt"
        path.write_text(content)
        return str(path)
    return _write
#
# @pytest.mark.parametrize(
#     "config_content,expected,context",
#     [
#         pytest.param("hub: a 1 2\nhub:a 3 4", [], pytest.raises(ParsingError), id="repeated hub"),
#         pytest.param("hub: a 1 2", [Hub("a", 1, 2)], nullcontext(), id="single hub"),
#         pytest.param("hub: a 1 2\nhub: b 4 4", [Hub("a", 1, 2), Hub("b", 4, 4)], nullcontext(), id="multi hubs")
#     ],
# )
# def test_hubs_creation(
#     init_config_file: Callable[..., str],
#     config_content:str,
#     expected: list[Hub],
#     context: AbstractContextManager[Any]) -> None:
#     with context:
#         assert hubs_list_precisely_equals(Configuration(init_config_file(config_content)).hubs, expected)
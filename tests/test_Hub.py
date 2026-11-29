from . import pytest, AbstractContextManager, nullcontext, Any, ParsingError
from fly_in import Hub


def precisely_equals(a: Hub, b: Hub) -> bool:
    return (a.name == b.name
            and a.zone == b.zone
            and a.x == b.x
            and a.y == b.y
            and a.max_drones == b.max_drones
            and a.expected_load == b.expected_load)

@pytest.mark.parametrize(
    "line",
    [
        pytest.param("a 1 2 [color=liege]", id="invalid color"),
        pytest.param("a 1 2 [zone=idk]", id="invalid zone"),
        pytest.param("a 1 2 [max_drones=-1]", id="negative max_drones"),
        pytest.param("a 1 2 [max_drones=0]", id="zero max_drones"),
        pytest.param("a 1 2 [max_drones=abc]", id="non numeric max_drones"),
        pytest.param("a 1 2 [max_drones=1.5]", id="float max_drones"),
        pytest.param("a 1 2 []", id="empty brackets"),
        pytest.param("a 1 2 [zone=normal", id="missing closing bracket"),
        pytest.param("a 1 2 zone=normal]", id="missing opening bracket"),
        pytest.param("a 1 2 [zone=normal] extra", id="text after metadata"),
        pytest.param("a 1 2 [zone=normal][color=red]", id="two blocks"),
    ],
)
def test_from_str_invalid(line: str) -> None:
    with pytest.raises(ParsingError):
        Hub.from_str(line)

@pytest.mark.parametrize(
    "metadata_string,expected,context",
    [
        # ---------- válidos ----------
        pytest.param("", {}, nullcontext(), id="empty"),
        pytest.param("   ", {}, nullcontext(), id="only spaces"),
        pytest.param("\t", {}, nullcontext(), id="only tab"),
        pytest.param("zone=normal", {"zone": "normal"},
                     nullcontext(), id="single zone"),
        pytest.param("zone=priority", {"zone": "priority"},
                     nullcontext(), id="single zone priority"),
        pytest.param("color=red", {"color": "red"},
                     nullcontext(), id="single color"),
        pytest.param("max_drones=3", {"max_drones": "3"},
                     nullcontext(), id="single max_drones"),
        pytest.param("zone=restricted color=red",
                     {"zone": "restricted", "color": "red"},
                     nullcontext(), id="two keys"),
        pytest.param("color=red zone=restricted",
                     {"zone": "restricted", "color": "red"},
                     nullcontext(), id="two keys, other order"),
        pytest.param("zone=priority color=green max_drones=2",
                     {"zone": "priority", "color": "green",
                      "max_drones": "2"},
                     nullcontext(), id="all keys"),
        pytest.param("max_drones=2 color=green zone=priority",
                     {"zone": "priority", "color": "green",
                      "max_drones": "2"},
                     nullcontext(), id="all keys, reversed order"),
        pytest.param("  zone=normal  ", {"zone": "normal"},
                     nullcontext(), id="leading/trailing spaces"),
        pytest.param("zone=normal     color=red",
                     {"zone": "normal", "color": "red"},
                     nullcontext(), id="multiple spaces between tokens"),
        pytest.param("zone=normal\tcolor=red",
                     {"zone": "normal", "color": "red"},
                     nullcontext(), id="tab between tokens"),

        # valores NÃO são validados aqui (isso é papel do from_str)
        pytest.param("zone=idk", {"zone": "idk"},
                     nullcontext(), id="invalid zone passes through"),
        pytest.param("color=liege", {"color": "liege"},
                     nullcontext(), id="invalid color passes through"),
        pytest.param("max_drones=-1", {"max_drones": "-1"},
                     nullcontext(), id="negative max_drones passes through"),
        pytest.param("max_drones=0", {"max_drones": "0"},
                     nullcontext(), id="zero max_drones passes through"),
        pytest.param("max_drones=abc", {"max_drones": "abc"},
                     nullcontext(), id="non numeric max_drones passes"),

        # ---------- chave=valor malformado ----------
        pytest.param("color", {}, pytest.raises(ParsingError),
                     id="key without '='"),
        pytest.param("color=", {}, pytest.raises(ParsingError),
                     id="empty value"),
        pytest.param("=red", {}, pytest.raises(ParsingError),
                     id="empty key"),
        pytest.param("=", {}, pytest.raises(ParsingError),
                     id="only '='"),
        pytest.param("color =red", {}, pytest.raises(ParsingError),
                     id="space before '='"),
        pytest.param("color= red", {}, pytest.raises(ParsingError),
                     id="space after '='"),
        pytest.param("zone=normal color", {}, pytest.raises(ParsingError),
                     id="valid token followed by invalid one"),
        pytest.param("-color=red", {}, pytest.raises(ParsingError),
                     id="key starting with dash"),
        pytest.param("co-lor=red", {}, pytest.raises(ParsingError),
                     id="dash inside key"),

        # ---------- chaves desconhecidas ----------
        pytest.param("unknown=1", {}, pytest.raises(ParsingError),
                     id="unknown key"),
        pytest.param("Zone=normal", {}, pytest.raises(ParsingError),
                     id="key is case sensitive"),
        pytest.param("max_link_capacity=2", {}, pytest.raises(ParsingError),
                     id="connection key on a hub"),
        pytest.param("zone=normal name=a", {}, pytest.raises(ParsingError),
                     id="valid key followed by unknown key"),

        # ---------- chaves repetidas ----------
        pytest.param("zone=normal zone=restricted", {},
                     pytest.raises(ParsingError),
                     id="duplicate key, different value"),
        pytest.param("zone=normal zone=normal", {},
                     pytest.raises(ParsingError),
                     id="duplicate key, same value"),
        pytest.param("color=red zone=normal color=blue", {},
                     pytest.raises(ParsingError),
                     id="duplicate key, not adjacent"),

        # ---------- colchetes (não deveriam chegar aqui) ----------
        pytest.param("[]", {}, pytest.raises(ParsingError),
                     id="empty brackets"),
        pytest.param("[color=red]", {}, pytest.raises(ParsingError),
                     id="brackets not stripped"),
        pytest.param("[color=white", {}, pytest.raises(ParsingError),
                     id="only opening bracket"),
        pytest.param("]color=white[", {}, pytest.raises(ParsingError),
                     id="wrongly formatted closure 01"),
        pytest.param("]color=white]", {}, pytest.raises(ParsingError),
                     id="wrongly formatted closure 02"),
    ],
)
def test__parse_metadata(
    metadata_string: str,
    expected: dict[str, str],
    context: AbstractContextManager[Any],
) -> None:
    with context:
        assert Hub._parse_metadata(metadata_string) == expected


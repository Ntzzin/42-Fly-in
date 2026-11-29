from fly_in.enums import Color, Zone
from fly_in.exceptions import ParsingError
from typing import Any
import re


class Hub:
    _LINE_RE: re.Pattern[str] = re.compile(
        r"^(?P<name>[^\s\[\]-]+)\s+"
        r"(?P<x>[^\s\[\]]+)\s+"
        r"(?P<y>[^\s\[\]]+)"
        r"(?:\s*\[(?P<meta>[^\[\]]*)\])?$"
    )
    _META_RE: re.Pattern[str] = re.compile(r"(?P<key>\w+)=(?P<value>\S+)")
    _META_KEYS: tuple[str, str, str] = ("zone", "color", "max_drones")

    def __init__(self,
                 name: str,
                 x: int,
                 y: int,
                 color: Color = Color.WHITE,
                 zone: Zone = Zone.NORMAL,
                 max_drones: int = 1) -> None:
        self.__name = name
        self.__x = x
        self.__y = y
        self.__color = color
        self.__zone = zone
        self.__max_drones = max_drones
        self.__connections: list[Hub] = []
        self.__expected_load: int = 0

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Hub):
            return NotImplemented
        return self.name == other.name

    def __hash__(self) -> int:
        return hash(self.name)

    @property
    def name(self) -> str:
        return self.__name

    @property
    def x(self) -> int:
        return self.__x

    @property
    def y(self) -> int:
        return self.__y

    @property
    def color(self) -> Color:
        return self.__color

    @property
    def zone(self) -> Zone:
        return self.__zone

    @property
    def cost(self) -> int:
        return self.zone.cost

    @property
    def max_drones(self) -> int:
        return self.__max_drones

    @property
    def connections(self) -> list[Hub]:
        return self.__connections

    @property
    def expected_load(self) -> int:
        return self.__expected_load

    @classmethod
    def from_str(cls, line: str) -> Hub:
        line = line.split("#", 1)[0].strip()
        match = cls._LINE_RE.match(line)
        if match is None:
            raise ParsingError("expected '<name> <x> <y> [metadata]'")

        try:
            x, y = int(match["x"]), int(match["y"])
        except ValueError:
            raise ParsingError("coordinates must be integers")

        raw_meta = match["meta"]
        if raw_meta is not None and not raw_meta.strip():
            raise ParsingError("empty metadata block")
        meta = cls._parse_metadata(raw_meta or "")

        options: dict[str, Any] = {}

        if "zone" in meta:
            try:
                options["zone"] = Zone(meta["zone"])
            except ValueError:
                raise ParsingError("invalid zone type")

        if "max_drones" in meta:
            try:
                options["max_drones"] = int(meta["max_drones"])
                if options["max_drones"] < 1:
                    raise ValueError
            except ValueError:
                raise ParsingError("max_drones must be a positive integer")

        if "color" in meta:
            try:
                options["color"] = Color(meta["color"])
            except ValueError:
                raise ParsingError("invalid color type")

        return cls(match["name"], x, y, **options)

    @classmethod
    def _parse_metadata(cls, raw: str) -> dict[str, str]:
        result: dict[str, str] = {}
        for token in raw.split():
            meta = cls._META_RE.fullmatch(token)
            if meta is None:
                raise ParsingError("invalid metadata format")
            key = meta["key"]
            if key not in cls._META_KEYS:
                raise ParsingError("unknown metadata key")
            if key in result:
                raise ParsingError("duplicate metadata key")
            result[key] = meta["value"]
        return result

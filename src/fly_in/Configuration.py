from .Hub import Hub
from fly_in.exceptions import ParsingError


class Configuration:
    def __init__(self, config_file: str) -> None:
        with open(config_file, "r") as file:
            lines = [
                line.split("#", 1)[0].strip() for line in file.readlines()
            ]
        self.__lines: list[str] = lines
        parsed_hubs = self.__parse_hubs()
        self.__nb_drones: int
        self.__start_hub: Hub = parsed_hubs[0]
        self.__end_hub: Hub = parsed_hubs[1]
        self.__hubs: list[Hub] = parsed_hubs[2]

    @property
    def hubs(self) -> list[Hub]:
        return self.__hubs

    @property
    def lines(self) -> list[str]:
        return self.__lines

    @property
    def start_hub(self) -> Hub:
        return self.__start_hub

    def __parse_hubs(self) -> tuple[Hub, Hub, list[Hub]]:
        hub_lines: list[str] = [
            line for line in self.lines if line.startswith("hub:")
        ]
        hubs: list[Hub] = list()
        for line in hub_lines:
            hub: Hub = Hub.from_str(line[4:])
            if hub in hubs:
                raise ParsingError("duplicate hub")
            hubs.append(hub)
        if len(hubs) == 0:
            raise ParsingError("no hubs")
        self.__lines = [
            line for line in self.lines if line not in hub_lines
        ]

        start_hub = self.__parse_unique_hub("start_hub")
        if start_hub in hubs:
            raise ParsingError("duplicate hub")
        end_hub = self.__parse_unique_hub("end_hub")
        if end_hub in hubs:
            raise ParsingError("duplicate hub")
        return start_hub, end_hub, hubs

    def __parse_unique_hub(self, hub_type: str) -> Hub:
        hub_lines: list[str] = [
            line for line in self.lines if line.startswith(f"{hub_type}:")
        ]
        if len(hub_lines) != 1:
            raise ParsingError(f"invalid {hub_type} definition")
        hub: Hub = Hub.from_str(hub_lines[0][len(hub_type) + 1:])
        return hub

    # def read(self, filename: str) -> None:
    #     with open(filename, "r") as file:
    #         for line_no, line in enumerate(file, start=1):
    #             print(f"{line_no}: {line.rstrip()}")

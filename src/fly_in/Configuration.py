from .Hub import Hub
from fly_in.exceptions import ParsingError


class Configuration:
    def __init__(self, config_file: str) -> None:
        with open(config_file, "r") as file:
            lines = file.readlines()
        self.__lines: list[str] = lines
        self.__nb_drones: int
        self.__start_hub: str
        self.__end_hub: str
        self.__hubs: list[Hub] = self.__parse_hubs()

    @property
    def hubs(self) -> list[Hub]:
        return self.__hubs

    def __parse_hubs(self) -> list[Hub]:
        hub_lines: list[str] = [
            line for line in self.__lines if line.startswith("hub:")
        ]
        hubs: list[Hub] = list()
        for line in hub_lines:
            hub: Hub = Hub.from_str(line[4:])
            if hub in hubs:
                raise ParsingError("duplicate hub")
            hubs.append(hub)
        if len(hubs) == 0:
            raise ParsingError("no hubs")
        return hubs

    # def read(self, filename: str) -> None:
    #     with open(filename, "r") as file:
    #         for line_no, line in enumerate(file, start=1):
    #             print(f"{line_no}: {line.rstrip()}")

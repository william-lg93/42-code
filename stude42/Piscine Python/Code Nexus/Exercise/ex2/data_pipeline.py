import typing
from typing import Any
from abc import ABC, abstractmethod


class DataProcessor(ABC):

    def __init__(self) -> None:
        self.storage: list[str] = []
        self.index = 0
        self.total = 0
        self.name = "Processor"

    @abstractmethod
    def validate(self, data: Any) -> bool:
        pass

    @abstractmethod
    def ingest(self, data: Any) -> None:
        pass

    def output(self) -> tuple[int, str]:
        if not self.storage:
            raise IndexError("No data to output")
        rank = self.index
        self.index += 1
        return (rank, self.storage.pop(0))


class NumericProcessor(DataProcessor):

    def __init__(self) -> None:
        super().__init__()
        self.name = "Numeric Processor"

    def validate(self, data: Any) -> bool:
        if isinstance(data, (int, float)):
            return True
        elif isinstance(data, list):
            for i in data:
                if not isinstance(i, (int, float)):
                    return False
            return True
        else:
            return False

    def ingest(self, data: int | float | list[int | float]) -> None:
        if not self.validate(data):
            raise ValueError("Improper numeric data")
        if isinstance(data, (int, float)):
            self.storage.append(str(data))
            self.total += 1
        else:
            for i in data:
                self.storage.append(str(i))
                self.total += 1


class TextProcessor(DataProcessor):

    def __init__(self) -> None:
        super().__init__()
        self.name = "Text Processor"

    def validate(self, data: Any) -> bool:
        if isinstance(data, (str)):
            return True
        elif isinstance(data, list):
            for i in data:
                if not isinstance(i, str):
                    return False
            return True
        else:
            return False

    def ingest(self, data: str | list[str]) -> None:
        if not self.validate(data):
            raise ValueError("Improper string data")
        if isinstance(data, str):
            self.storage.append(data)
            self.total += 1
        else:
            for i in data:
                self.storage.append(i)
                self.total += 1


class LogProcessor(DataProcessor):

    def __init__(self) -> None:
        super().__init__()
        self.name = "Log Processor"

    def validate(self, data: Any) -> bool:
        if isinstance(data, dict):
            if 'log_level' not in data or 'log_message' not in data:
                return False
            return True
        elif isinstance(data, list):
            for key in data:
                if not isinstance(key, dict):
                    return False
                else:
                    if 'log_level' not in key or 'log_message' not in key:
                        return False
            return True
        else:
            return False

    def ingest(self, data: dict[str, str] | list[dict[str, str]]) -> None:
        if not self.validate(data):
            raise ValueError("Improper log data")
        if isinstance(data, dict):
            self.storage.append(f"{data['log_level']}: {data['log_message']}")
            self.total += 1
        else:
            for key in data:
                self.storage.append(f"{key['log_level']}:"
                                    f" {key['log_message']}")
                self.total += 1


class DataStream():

    def __init__(self) -> None:
        self.processors: list[DataProcessor] = []

    def register_processor(self, proc: DataProcessor) -> None:
        self.processors.append(proc)

    def process_stream(self, stream: list[Any]) -> None:
        for element in stream:
            handled = False
            for proc in self.processors:
                if proc.validate(element):
                    proc.ingest(element)
                    handled = True
                    break
            if not handled:
                print(f"DataStream error - Can't process "
                      f"element in stream: {element}")

    def print_processors_stats(self) -> None:
        print("== DataStream statistics ==")
        if not self.processors:
            print("No processor found, no data")
            return
        for proc in self.processors:
            print(f"{proc.name}: total {proc.total} items processed, "
                  f"remaining {len(proc.storage)} on processor")

    def output_pipeline(self, nb: int, plugin: ExportPlugin) -> None:
        for proc in self.processors:
            liste: list[tuple[int, str]] = []
            for in_proc in range(nb):
                if not proc.storage:
                    break
                liste.append(proc.output())
            plugin.process_output(liste)


class ExportPlugin(typing.Protocol):

    def process_output(self, data: list[tuple[int, str]]) -> None:
        pass


class CSVPlugin:

    def process_output(self, data: list[tuple[int, str]]) -> None:
        print("CSV Output:")
        tmp: list[str] = []
        for rank, valeur in data:
            tmp.append(valeur)
        print(",".join(tmp))


class JSONPlugin:

    def process_output(self, data: list[tuple[int, str]]) -> None:
        print("JSON Output:")
        paires: list[str] = []
        for rank, valeur in data:
            paires.append(f'"item_{rank}": "{valeur}"')
        print("{" + ", ".join(paires) + "}")


if __name__ == "__main__":
    print("=== Code Nexus - Data Pipeline ===\n")
    print("Initialize Data Stream...")
    stream = DataStream()
    stream.print_processors_stats()

    print("\nRegistering Processors")
    stream.register_processor(NumericProcessor())
    stream.register_processor(TextProcessor())
    stream.register_processor(LogProcessor())

    log1 = {'log_level': 'WARNING',
            'log_message': 'Telnet access! Use ssh instead'}
    log2 = {'log_level': 'INFO', 'log_message': 'User wil is connected'}
    batch1: list[typing.Any] = ['Hello world', [3.14, -1, 2.71],
                                [log1, log2], 42, ['Hi', 'five']]

    print(f"\nSend first batch of data on stream: {batch1}")
    stream.process_stream(batch1)
    print()
    stream.print_processors_stats()

    print("\nSend 3 processed data from each processor to a CSV plugin:")
    stream.output_pipeline(3, CSVPlugin())
    print()
    stream.print_processors_stats()

    log3 = {'log_level': 'ERROR', 'log_message': '500 server crash'}
    log4 = {'log_level': 'NOTICE',
            'log_message': 'Certificate expires in 10 days'}
    batch2: list[typing.Any] = [21,
                                ['I love AI', 'LLMs are wonderful',
                                 'Stay healthy'],
                                [log3, log4],
                                [32, 42, 64, 84, 128, 168],
                                'World hello']

    print(f"\nSend another batch of data: {batch2}")
    stream.process_stream(batch2)
    print()
    stream.print_processors_stats()

    print("\nSend 5 processed data from each processor to a JSON plugin:")
    stream.output_pipeline(5, JSONPlugin())
    print()
    stream.print_processors_stats()

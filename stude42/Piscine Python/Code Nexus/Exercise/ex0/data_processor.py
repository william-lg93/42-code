from typing import Any
from abc import ABC, abstractmethod


class DataProcessor(ABC):

    def __init__(self) -> None:
        self.storage: list[str] = []
        self.index = 0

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
        else:
            for i in data:
                self.storage.append(str(i))


class TextProcessor(DataProcessor):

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
        else:
            for i in data:
                self.storage.append(i)


class LogProcessor(DataProcessor):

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
        else:
            for key in data:
                self.storage.append(f"{key['log_level']}:"
                                    f" {key['log_message']}")


if __name__ == "__main__":
    print("=== Code Nexus - Data Processor ===\n")
    print("Testing Numeric Processor...")
    num_pros = NumericProcessor()
    print(f"Trying to validate input '42': {num_pros.validate(42)}")
    print(f"Trying to validate input 'Hello': {num_pros.validate('Hello')}")
    try:
        num_pros.ingest('foo')
    except Exception as err:
        print("Test invalid ingestion of string"
              " 'foo' without prior validation:")
        print(f"Got exception: {err}")
    num_pros.ingest([1, 2, 3, 4, 5])
    print("Processing data: [1, 2, 3, 4, 5]\nExtracting 3 values...")
    for _ in range(3):
        tmp = num_pros.output()
        print(f"Numeric value {tmp[0]}: {tmp[1]}")
    print("\nTesting Text Processor...")
    txt_pros = TextProcessor()
    print(f"Trying to validate input '42': {txt_pros.validate(42)}")
    print(f"Trying to validate input 'Hello': {txt_pros.validate('Hello')}")
    txt_pros.ingest(["Hello", "Nexus", "World"])
    print("Processing data: ['Hello', 'Nexus', 'World']")
    print("Extracting 1 value...")
    for _ in range(1):
        tmp = txt_pros.output()
        print(f"Text value {tmp[0]}: {tmp[1]}")
    print("\nTesting Log Processor...")
    log_pros = LogProcessor()
    print(f"Trying to validate input 'Hello': {log_pros.validate('Hello')}")
    print("Processing data: [{'log_level': 'NOTICE', 'log_message': "
          "'Connection to server'}, {'log_level': 'ERROR', "
          "'log_message': 'Unauthorized access!!'}]")
    good_log = {'log_level': 'INFO', 'log_message': 'ok'}
    print("Trying to validate a valid log dict: "
          f"{log_pros.validate(good_log)}")
    log_pros.ingest([{"log_level": "NOTICE", "log_message":
                      "Connection to server"},
                     {"log_level": "ERROR", "log_message":
                      "Unauthorized access!!"}])
    print("Extracting 2 values...")
    for _ in range(2):
        tmp = log_pros.output()
        print(f"Log entry {tmp[0]}: {tmp[1]}")

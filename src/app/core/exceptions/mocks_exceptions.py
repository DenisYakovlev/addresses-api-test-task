class MissingMocksFileException(Exception):
    def __init__(self, message: str = "No mocks file specified") -> None:
        self.message = message
        super().__init__(self.message)

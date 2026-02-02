class NLPInitException(Exception):
    def __init__(self, message: str = "Failed to initialize spaCy model") -> None:
        self.message = message
        super().__init__(self.message)


class NLPModelNotLoadedException(Exception):
    def __init__(self, message: str = "spaCy model is not loaded") -> None:
        self.message = message
        super().__init__(self.message)

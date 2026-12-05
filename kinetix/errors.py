class KinetixError(Exception):
    def __init__(self, message, line=None, column=None):
        super().__init__(message)
        self.message = message
        self.line = line
        self.column = column


class KinetixRuntimeError(KinetixError):
    pass


class KinetixSyntaxError(KinetixError):
    pass
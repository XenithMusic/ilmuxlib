class InvariantError(Exception):
    def __init__(self, *args):
        super().__init__(*args)

def invariantAssert(condition):
    if condition: return
    raise InvariantError()
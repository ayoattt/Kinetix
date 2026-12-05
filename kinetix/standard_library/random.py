import random as _random


def integer(minimum, maximum):
    if minimum > maximum:
        raise ValueError("The minimum cannot be greater than the maximum.")
    return _random.randint(minimum, maximum)


def randint(minimum, maximum):
    return integer(minimum, maximum)


def decimal(minimum=0.0, maximum=1.0):
    if minimum > maximum:
        raise ValueError("The minimum cannot be greater than the maximum.")
    return _random.uniform(minimum, maximum)


def choice(items):
    if not items:
        raise ValueError("Cannot choose from an empty list.")
    return _random.choice(items)


def shuffle(items):
    result = list(items)
    _random.shuffle(result)
    return result


def chance(probability):
    if not 0 <= probability <= 100:
        raise ValueError("Probability must be between 0 and 100.")
    return _random.random() * 100 < probability


def number():
    return _random.random()
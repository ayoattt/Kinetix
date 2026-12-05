import time as _time
from datetime import datetime


def wait(seconds):
    if seconds < 0:
        raise ValueError("Wait duration cannot be negative.")
    _time.sleep(seconds)


def milliseconds(value):
    if value < 0:
        raise ValueError("Duration cannot be negative.")
    _time.sleep(value / 1000)


def now():
    return datetime.now().strftime("%H:%M:%S")


def date():
    return datetime.now().strftime("%Y-%m-%d")


def year():
    return datetime.now().year


def month():
    return datetime.now().month


def day():
    return datetime.now().day


def timestamp():
    return _time.time()
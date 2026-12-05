import os
import time as _time


def clear():
    os.system("cls" if os.name == "nt" else "clear")


def title(text):
    text = str(text)
    width = max(len(text) + 4, 20)
    border = "=" * width
    print(border)
    print(f"  {text}")
    print(border)


def pause(message="Press Enter to continue..."):
    input(message)


def countdown(seconds):
    if isinstance(seconds, bool) or not isinstance(seconds, int) or seconds < 0:
        raise ValueError("Countdown must be a non-negative whole number.")

    for number in range(seconds, 0, -1):
        print(number)
        _time.sleep(1)

    print("Go!")


def score(value):
    print(f"Score: {value}")


def progress(current, total, width=30):
    if total <= 0:
        raise ValueError("Progress total must be greater than zero.")

    if width <= 0:
        raise ValueError("Progress width must be greater than zero.")

    current = max(0, min(current, total))
    filled = int(width * current / total)
    bar = "#" * filled + "-" * (width - filled)
    percentage = current / total * 100

    print(f"[{bar}] {percentage:.1f}%")
# Kinetix

**A beginner-friendly programming language built for creativity, simplicity, and flexibility.**

Kinetix is an experimental general-purpose programming language designed to make programming approachable without sacrificing functionality. It features original syntax, automatic typing, readable code, built-in modules, and a growing standard library.

> **Current version:** 1.0.0

---

## Features

- **Automatic typing** — Variables automatically receive their types.
- **Explicit types** — Optionally declare variable types.
- **Functions** — Create reusable functions with parameters and return values.
- **Conditions** — Make decisions using `check` and `otherwise`.
- **Loops** — Use `repeat`, `while`, and `for`.
- **Lists** — Create and manipulate collections of values.
- **String operations** — Concatenate, interpolate, and modify strings.
- **Modules** — Load built-in functionality when needed.
- **File operations** — Read, write, and check files.
- **Friendly errors** — Receive understandable error messages with source locations.

## Getting Started

### Requirements

- Python 3.10 or newer

### Installation

Clone the repository:

```bash
git clone <https://github.com/ayoattt/Kinetix>
cd Kinetix
```

Install Kinetix:

```bash
python -m pip install -e .
```

You can now run Kinetix using:

```bash
kinetix program.knx
```

Display the help menu:

```bash
kinetix --help
```

Check the installed version:

```bash
kinetix --version
```

## Your First Kinetix Program

Create a file named `hello.knx`:

```kinetix
$language = "Kinetix"

show "Hello, World!"
show "Welcome to {language}!"
```

Run it:

```bash
kinetix hello.knx
```

Output:

```text
Hello, World!
Welcome to Kinetix!
```

## Language Syntax

### Variables

Kinetix uses `$` to identify variables.

```kinetix
$name = "Alex"
$age = 18
$price = 9.99
$active = true
```

Variables can also have explicitly declared types:

```kinetix
$level: integer = 10
$title: string = "Kinetix"
$enabled: boolean = true
```

### Output

Use `show` to display information.

```kinetix
show "Hello!"
show 100
show $name
```

### Conditions

Use `check` and `otherwise` to control program execution.

```kinetix
$age = 18

check $age >= 18 {
    show "You are an adult."
} otherwise {
    show "You are a minor."
}
```

### Loops

Kinetix supports three types of loops.

**Repeat:**

```kinetix
repeat 3 {
    show "Hello!"
}
```

**While:**

```kinetix
$count = 1

while $count <= 5 {
    show $count
    $count++
}
```

**For:**

```kinetix
$games = ("Minecraft", "Terraria", "Geometry Dash")

for $game in $games {
    show $game
}
```

### Functions

Define reusable functions using `func`.

```kinetix
func greet($name) {
    show "Hello, {name}!"
}

func add($a, $b) {
    give $a + $b
}

greet("Alex")

$result = add(10, 5)
show $result
```

### Lists

Lists use parentheses.

```kinetix
$games = ("Minecraft", "Terraria", "Roblox")

show $games.length

$games.add("Geometry Dash")
$games.remove("Terraria")

show $games.get(0)
show $games.contains("Roblox")
```

Available list operations include:

| Operation | Description |
|---|---|
| `.add(value)` | Add an item |
| `.remove(value)` | Remove an item |
| `.get(index)` | Retrieve an item |
| `.set(index, value)` | Replace an item |
| `.contains(value)` | Check whether an item exists |
| `.clear()` | Remove all items |
| `.length` | Get the number of items |

### Strings

Strings support concatenation, interpolation, and several methods.

```kinetix
$name = "Kinetix"
$text = "Hello World"

show "Welcome to {name}!"
show $text.uppercase()
show $text.lowercase()
show $text.replace("World", "Kinetix")
show $text.contains("Hello")
show $text.length
```

## Standard Library

Kinetix includes built-in modules that can be loaded with `load`.

### Math

```kinetix
load "math"

show math.sqrt(25)
show math.floor(4.8)
show math.ceil(4.2)
```

### Random

```kinetix
load "random"

$number = random.randint(1, 10)
show $number
```

Other available random functions include:

- `random.integer(minimum, maximum)`
- `random.decimal(minimum, maximum)`
- `random.choice(items)`
- `random.shuffle(items)`
- `random.chance(probability)`
- `random.number()`

### Time

```kinetix
load "time"

show time.now()
```

### Files

```kinetix
load "file"

file.write("hello.txt", "Hello from Kinetix!")

$content = file.read("hello.txt")

show $content
show file.exists("hello.txt")
```

Existing files are protected from accidental overwriting by default.

## Error Handling

Kinetix provides readable errors with source locations.

For example, attempting to divide by zero produces:

```text
Kinetix Error at line 2, column 20:
You cannot divide a number by zero.
```

Syntax errors and runtime errors are reported separately, helping developers understand what went wrong.

## File Extension

Kinetix source files use the `.knx` extension.

Example:

```text
hello.knx
game.knx
calculator.knx
```

## Project Status

Kinetix is currently in early development.

Version 1.0.0 focuses on establishing the core language, interpreter, and standard library.

The language is actively being tested and improved. Features and syntax may change as development continues.

## License

Kinetix is open-source. See the [LICENSE](https://www.apache.org/licenses/LICENSE-2.0.txt) for license information.

---

**Built with Python. Designed as Kinetix.**
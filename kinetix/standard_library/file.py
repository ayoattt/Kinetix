from pathlib import Path


def _safe_path(path):
    root = Path.cwd().resolve()
    target = (root / path).resolve()

    if not target.is_relative_to(root):
        raise PermissionError(
            "Kinetix file access is restricted to the current working directory."
        )

    return target


def read(path):
    target = _safe_path(path)

    if not target.is_file():
        raise FileNotFoundError(f"File not found: {path}")

    return target.read_text(encoding="utf-8")


def write(path, content, overwrite=False):
    target = _safe_path(path)

    if target.exists() and not overwrite:
        raise FileExistsError(
            f"File already exists: {path}. Use overwrite=True to replace it."
        )

    target.parent.mkdir(parents=True, exist_ok=True)

    if overwrite:
        target.write_text(str(content), encoding="utf-8")
    else:
        with target.open("x", encoding="utf-8") as file:
            file.write(str(content))

    return True


def exists(path):
    return _safe_path(path).is_file()


def name(path):
    return _safe_path(path).name


def extension(path):
    return _safe_path(path).suffix
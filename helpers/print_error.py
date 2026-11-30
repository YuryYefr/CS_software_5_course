def print_errors(errors: list[tuple[int, str]]) -> None:
    for idx, (position, txt) in enumerate(errors, start=1):
        print(f"Помилка №{idx}. Позиція {position} — {txt}")

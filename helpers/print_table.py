def print_table(rows: list) -> None:
    headers = ("№", "Форма АВ", "T1", "Межа Tp", "Tp", "Прискорення", "Ефективність")
    table = [headers]
    for idx, (expression, sequential_time, bound, parallel_time, speedup, efficiency) in enumerate(rows, start=1):
        table.append((
            str(idx), expression, str(sequential_time), str(bound), str(parallel_time),
            f"{speedup:.2f}" if speedup is not None else "—",
            f"{efficiency:.2%}" if efficiency is not None else "—",
        ))
    widths = [max(map(len, column)) for column in zip(*table)]
    for idx, row in enumerate(table):
        print(" | ".join(txt.ljust(width) for txt, width in zip(row, widths)).rstrip())
        if idx == 0:
            print("-+-".join("-" * width for width in widths))

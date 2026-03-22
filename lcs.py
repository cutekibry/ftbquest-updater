import Levenshtein
import json
from rich.console import Console
from pathlib import Path

console = Console()


def get_data(path: str) -> list[tuple[str, str]]:
    data: dict[str, str] = json.load(open(path, "r", encoding="utf-8"))
    return list(data.items())


def main():

    a = get_data("translations/old/en_us.json")
    b = get_data("translations/new/en_us.json")

    n = len(a)
    m = len(b)

    console.print("[bold green]Running LCS...[/bold green]")
    console.print(f"[blue]Old `en_us.json` entries:[/blue] [bold]{n}[/bold]")
    console.print(f"[magenta]New `en_us.json` entries:[/magenta] [bold]{m}[/bold]")

    f: list[list[int]] = [[0 for j in range(m)] for i in range(n)]
    prev: list[list[tuple[int, int]]] = [[(-1, -1) for j in range(m)] for i in range(n)]

    def is_similar(a: str, b: str):
        return b.find(a) != -1 or a.find(b) != -1 or Levenshtein.ratio(a, b) >= 0.9

    def check(i: int, j: int, prev_i: int, prev_j: int, add: int):
        prev_f: int = 0 if prev_i < 0 or prev_j < 0 else f[prev_i][prev_j]
        if f[i][j] < prev_f + add:
            f[i][j] = prev_f + add
            prev[i][j] = (prev_i, prev_j)

    for i in range(n):
        for j in range(m):
            check(i, j, i - 1, j - 1, is_similar(a[i][1], b[j][1]))
            check(i, j, i - 1, j, 0)
            check(i, j, i, j - 1, 0)

    i = n - 1
    j = m - 1

    results: list[dict] = []

    while i >= 0 and j >= 0:
        prev_i, prev_j = prev[i][j]
        prev_f: int = 0 if prev_i < 0 or prev_j < 0 else f[prev_i][prev_j]
        if f[i][j] != prev_f:
            results.append(
                {
                    "old_key": a[i][0],
                    "new_key": b[j][0],
                    "old_text": a[i][1],
                    "new_text": b[j][1],
                }
            )
        i, j = prev_i, prev_j

    duplicant = [x for x in results if x["old_text"] == x["new_text"]]
    substr = [
        x
        for x in results
        if x["old_text"] != x["new_text"]
        and (
            x["old_text"].find(x["new_text"]) != -1
            or x["new_text"].find(x["old_text"]) != -1
        )
    ]

    b_values = {y[1] for y in b}
    appearance_as_duplicant = [x[1] for x in a if x[1] in b_values]

    console.print()
    console.print("-" * 32)
    console.print("[bold yellow]Summary of LCS Results:[/bold yellow]")
    console.print("-" * 32)
    console.print(f"[blue]Old entries:[/blue] [bold]{n}[/bold]")
    console.print(f"[magenta]New entries:[/magenta] [bold]{m}[/bold]")
    console.print(
        f"[green]Matched entries (LCS):[/green] [bold]{len(results)}[/bold] ([bold]{len(results) / m * 100:.2f}%[/bold] of new)"
    )
    console.print(
        f"[cyan]Exact matches:[/cyan] [bold]{len(duplicant)}[/bold] ([bold]{len(duplicant) / m * 100:.2f}%[/bold] of new)"
    )
    console.print(
        f"[red]Strict substring matches:[/red] [bold]{len(substr)}[/bold] ([bold]{len(substr) / m * 100:.2f}%[/bold] of new)"
    )
    console.print(
        f"[yellow]Similar matches:[/yellow] [bold]{(len(results) - len(duplicant) - len(substr))}[/bold] ([bold]{(len(results) - len(duplicant) - len(substr)) / m * 100:.2f}%[/bold] of new)"
    )
    console.print("-" * 32)
    console.print(
        f"[yellow]Unordered exact matches:[/yellow] [bold]{len(appearance_as_duplicant)}[/bold] ([bold]{len(appearance_as_duplicant) / m * 100:.2f}%[/bold] of new)"
    )

    def dump_json(obj, path: str) -> None:
        with open(path, "w", encoding="utf-8") as file:
            json.dump(obj, file, ensure_ascii=False, indent=2)

    Path("lcs_infos").mkdir(parents=True, exist_ok=True)
    dump_json(results, "lcs_infos/lcs.json")
    # dump_json(duplicant, "lcs_infos/duplicant.json")
    # dump_json(substr, "lcs_infos/substr.json")


if __name__ == "__main__":
    main()

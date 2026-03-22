from pathlib import Path
import json

def load_json(path: str | Path):
    return json.load(Path(path).open("r", encoding="utf-8"))


def get_meta() -> dict[str, dict]:
    lcs_data = load_json("lcs_infos/lcs.json")

    return {
        x["new_key"]: {"old": x["old_key"], "changed": x["old_text"] != x["new_text"]}
        for x in lcs_data
    }


def main():
    meta = get_meta()

    new_json = load_json("translations/new/en_us.json")
    old_json = load_json("translations/old/en_us.json")

    for old_file in Path("translations/old").glob("*.json"):
        if old_file.name == "en_us.json":
            continue
        print(f"Generating {old_file.name}")

        old_translated_json = load_json(old_file)
        new_translated_json = {}
        for new_key in new_json:
            if new_key not in meta:
                new_translated_json[new_key] = ""
                continue

            old_key = meta[new_key]["old"]
            if old_json[old_key] == old_translated_json[old_key]:
                new_translated_json[new_key] = ""
                continue

            new_translated_json[new_key] = (
                "[REQUIRE UPDATE]" if meta[new_key]["changed"] else ""
            ) + old_translated_json[old_key]

        new_file = Path(f"translations/new/{old_file.name}")
        new_file.parent.mkdir(parents=True, exist_ok=True)
        json.dump(
            new_translated_json,
            new_file.open("w", encoding="utf-8"),
            ensure_ascii=False,
            indent=2,
        )

if __name__ == "__main__":
    main()
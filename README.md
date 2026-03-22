# FTBQuest Updater

Update translations from an old version to a new version based on the differences between the `en_us.json` files of the two versions, while preserving as much of the original translations as possible.

## Usage

1. Place translated old `<lang>.json` files (e.g., `zh_cn.json`) under the `translations/old` directory.
2. Place the old `en_us.json` file under the `translations/old` directory.
3. Place the new `en_us.json` file under the `translations/new` directory.
4. Run the following commands to install dependencies (requires `Python 3`):

```bash
uv sync
source ~/.venv/bin/activate
```

If `uv` is not available, you can directly install dependencies from an existing `requirements.txt` file using:

```bash
pip install -r requirements.txt
```

5. Run the python scripts:

```bash
python lcs.py
python gen.py
```

All translations corresponding to original texts that have changed after the transition will be prefixed with `[REQUIRE UPDATE]`.

## Principle

The calculation of the differences is based on finding the Longest Common Subsequence (LCS) between the old and new versions. Two values are considered equal if and only if one is a substring of the other, or their Levenshtein ratio is greater than or equal to 0.9:

```python
def is_similar(a: str, b: str):
    return b.find(a) != -1 or a.find(b) != -1 or Levenshtein.ratio(a, b) >= 0.9
```

In the new translation JSON files, only the values that appear in the LCS are retained. Additionally:

- If the old original text and the old translation are identical, the field is considered untranslated.
- All untranslated fields will have their values set to an empty string (`""`).
- Only the transferred text strings will have non-empty values.

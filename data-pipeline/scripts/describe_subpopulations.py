"""Print every library condition beside its official Census meaning.

PUMS codes are bare numbers, so a wrong one (2 is "Bus", not "carpool") still
scores without complaint. This puts the Census Bureau's own label next to each
code so the definition can be read and checked. Exits 1 if a code does not
exist. Run after editing web/lib/library.json:

    python3 data-pipeline/scripts/describe_subpopulations.py
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

_DATA_PIPELINE_DIR = Path(__file__).resolve().parent.parent
if str(_DATA_PIPELINE_DIR) not in sys.path:
    sys.path.insert(0, str(_DATA_PIPELINE_DIR))

from data_prep import _download  # noqa: E402
from paths import CENSUS_CACHE, LIBRARY  # noqa: E402
from scoring import CODE_GROUPS  # noqa: E402

DICTIONARY_URL = (
    "https://www2.census.gov/programs-surveys/acs/tech_docs/pums/data_dict/"
    "PUMS_Data_Dictionary_2019-2023.txt"
)


def read_dictionary(text: str) -> dict[str, dict[int, str]]:
    """{field: {code: label}} for fields whose values are listed one by one."""
    fields: dict[str, dict[int, str]] = {}
    codes: dict[int, str] = {}
    for line in text.splitlines():
        if m := re.match(r"([A-Z][A-Z0-9]*)\s+(Character|Numeric)\s+\d+", line):
            codes = {}
            if m[2] == "Character":
                fields[m[1]] = codes
        elif m := re.match(r"\s+(\d+)\s+\.(.*)", line):
            codes[int(m[1])] = m[2].strip()
    return fields


def main() -> int:
    path = _download(DICTIONARY_URL, CENSUS_CACHE / "pums_dictionary_2019_2023.txt")
    dictionary = read_dictionary(path.read_text(encoding="latin-1"))
    unknown = 0
    for subpopulation in json.loads(LIBRARY.read_text()):
        print(f"\n{subpopulation['name']}")
        conditions = [
            (c["field"], c, "required, any of these" if "any" in entry else "required")
            for entry in subpopulation["required"]
            for c in entry.get("any", [entry])
        ] + [
            (trait["field"], answer, f"weight {answer['weight']}")
            for trait in subpopulation.get("optional", [])
            for answer in trait["answers"]
        ]
        for field, cond, role in conditions:
            op, value = cond["op"], cond["value"]
            print(f"  {field} {op} {value}  ({role})")
            if op in CODE_GROUPS:
                labels = {number: group["name"] for number, group in CODE_GROUPS[op].items()}
            elif field in dictionary and op in {"eq", "in", "gte", "lte"}:
                labels = dictionary[field]
            else:
                continue
            for code in value if isinstance(value, list) else [value]:
                label = labels.get(code)
                unknown += label is None
                print(f"      {code}: {label or '*** NO SUCH CODE ***'}")
    return 1 if unknown else 0


if __name__ == "__main__":
    sys.exit(main())

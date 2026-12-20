"""Check the reported totals in a saved VariantTrust run without running any cells."""

import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
import re


class TableReader(HTMLParser):
    """Read the first HTML table printed by a notebook output."""

    def __init__(self):
        super().__init__()
        self.rows = []
        self.active = False
        self.finished = False
        self.field = None

    def handle_starttag(self, tag, attrs):
        if tag == "table" and not self.finished:
            self.active = True
        if self.active:
            if tag == "tr":
                self.row = []
            elif tag in {"td", "th"}:
                self.field = []

    def handle_data(self, text):
        if self.field is not None:
            self.field.append(text)

    def handle_endtag(self, tag):
        if not self.active:
            return
        if tag in {"td", "th"}:
            self.row.append("".join(self.field).strip())
            self.field = None
        elif tag == "tr":
            self.rows.append(self.row)
        elif tag == "table":
            self.active = False
            self.finished = True


def saved_outputs(notebook, source):
    for cell in notebook["cells"]:
        if cell["cell_type"] == "code" and source in "".join(cell["source"]):
            outputs = cell.get("outputs", [])
            if outputs:
                return outputs
    raise ValueError(f"No saved output for {source!r}. Use the original executed notebook.")


def table(notebook, source, number=0):
    outputs = saved_outputs(notebook, source)
    tables = []
    for out in outputs:
        reader = TableReader()
        reader.feed("".join(out.get("data", {}).get("text/html", "")))
        if reader.rows:
            tables.append(reader.rows)
    if len(tables) <= number:
        raise ValueError(f"Missing result table for {source!r}.")
    return tables[number]


def stream(notebook, source):
    return "".join("".join(out.get("text", "")) for out in saved_outputs(notebook, source))


def count_from_rate(total, displayed):
    """Recover a count only if exactly one count gives the saved rounded rate."""
    fmt = ".1%" if displayed.endswith("%") else ".3f"
    counts = [i for i in range(total + 1) if total and format(i / total, fmt) == displayed]
    if len(counts) != 1:
        raise ValueError(f"Cannot identify a unique count from {displayed} of {total}.")
    return counts[0]


def read_run(notebook):
    if "mode: real" not in stream(notebook, "cp.set_style()"):
        raise ValueError("Expected the recorded real-data run.")
    counts = table(notebook, "E.build_eval_set(", 1)
    rows = [[int(value) for value in row[1:]] for row in counts[1:] if row[1]]
    if any(sum(row[:-1]) != row[-1] for row in rows):
        raise ValueError("An evidence group does not add up.")
    if [sum(col) for col in zip(*rows[:-1])] != rows[-1]:
        raise ValueError("The expert totals do not add up.")
    total = rows[-1][-1]
    rules = [int(row[1]) for row in table(notebook, "E.build_eval_set(")[1:] if row[1]]
    eligible, earlier, kept, _, later, duplicates = rules
    if eligible - later != earlier or earlier - duplicates != kept:
        raise ValueError("The submission filters do not add up.")
    comparison = dict(table(notebook, "E.clinvar_comparison(")[1:])
    test = int(comparison["Cases (test half)"])
    run = stream(notebook, "E.build_eval_set(").replace(",", "")
    if f"{total} expert-reviewed cases" not in run or f"test half: {test}" not in run:
        raise ValueError("The split and comparison counts differ.")
    stress = stream(notebook, "E.stress_test(").replace(",", "")
    answered = int(stress.split(" answered test cases")[0].strip())
    main = table(notebook, "E.run_all(")
    results = {row[0].split()[0]: dict(zip(main[0][1:], row[1:])) for row in main[1:] if row[1]}
    if round(answered / test, 3) != float(results["P"]["coverage"]):
        raise ValueError("Answer count and reported coverage differ.")
    for system, label in (("P", "P"), ("B1", "ClinVar rule")):
        if f"{float(results[system]['coverage']):.1%}" != comparison[label + " answers"]:
            raise ValueError(f"{system} coverage differs across tables.")
        if results[system]["selective_acc"] != comparison[label + " accuracy when it answers"]:
            raise ValueError(f"{system} accuracy differs across tables.")
    interval = comparison["Accuracy gain at matched coverage (95% CI)"]
    gap, low, high = map(float, re.findall(r"-?\d+\.\d+", interval))
    if not low <= gap <= high:
        raise ValueError("Check the matched coverage interval.")
    matched_p = float(comparison["P accuracy at ClinVar's coverage (top-k by confidence)"])
    matched_b1 = float(results["B1"]["selective_acc"])
    # Each accuracy and the difference are rounded to three decimal places.
    if abs(matched_p - matched_b1 - gap) > 0.0015:
        raise ValueError("The matched scores and their difference disagree.")
    conflicts = int(comparison["Cases ClinVar calls conflicting"])
    attempts = count_from_rate(conflicts, comparison["... P answers"])
    matches = count_from_rate(attempts, comparison["... P correct when it answers"])
    if f"{1 - conflicts / test:.1%}" != comparison["ClinVar rule answers"]:
        raise ValueError("The conflict count disagrees with ClinVar rule coverage.")
    sample = table(notebook, "L.calibrate_llm(")
    size = int(next(row[1] for row in sample[1:] if row[1]))
    explanations = table(notebook, "CL.explanation_table(")
    if any(int(float(row[1])) != size for row in explanations[1:] if row[1]):
        raise ValueError("The explanation count differs from the model sample.")
    print(f"Eligible lab records: {eligible:,}. Earlier: {earlier:,}. After duplicates: {kept:,}.")
    print(f"Cases: {total:,}. Calibration: {total-test:,}. Test: {test:,}.")
    print(f"VariantTrust answered {answered:,} and skipped {test-answered:,}.")
    print("System     Coverage    Accuracy among answers")
    for key in ("B1", "B3", "B4", "P", "P+R", "A3", "A4"):
        row = results[key]
        print(f"{key:10} {float(row['coverage']):8.1%}  {float(row['selective_acc']):12.1%}")
    print(f"Matched difference (P minus B1), 95% interval: {interval}")
    print(f"Equal coverage accuracy: P {matched_p:.1%}, B1 {matched_b1:.1%}.")
    print(f"Of {conflicts} conflicts: {matches} correct, {attempts - matches} wrong, "
          f"{conflicts - attempts} skipped.")
    print(f"Separate language model sample: {size} cases.")
    print("The saved tables agree on these checks. No experiment was rerun.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("notebook", type=Path, help="Path to the original notebook with outputs")
    args = parser.parse_args()
    try:
        read_run(json.loads(args.notebook.read_text(encoding="utf-8")))
    except (OSError, ValueError, KeyError, IndexError) as error:
        parser.error(str(error))

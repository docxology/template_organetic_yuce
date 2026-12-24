"""Render the author's review queue from observed journal states."""

from .refunds import MANUSCRIPT


def render(bindings, traces):
    lines = [
        "# Refund policy | Sentence review",
        "",
        "Each column tracks one manuscript sentence. **Review** means that the",
        "recorded support is no longer current. It does not mean the sentence is false.",
        "",
        "| Source change | Stage | Refund window | Order number |",
        "|---|---|---|---|",
    ]
    labels = {"withdrawal": "Withdraw the refund line", "hours": "Add office hours",
              "shortened": "Remove the refund line"}
    keys = ("refund-window", "order-number")
    for case, steps in traces.items():
        for step in steps:
            cells = ["Supported" if step["rows"][k]["grounded"] else "**Review**" for k in keys]
            lines.append(f"| {labels[case]} | {step['stage']} | {cells[0]} | {cells[1]} |")

    lines += ["", "## Sentences to check", ""]
    for key in keys:
        item = bindings[key]
        lines += [f"### {key}", "",
                  f"[{MANUSCRIPT}, line {item['line']}](../../{MANUSCRIPT}#L{item['line']})",
                  "", f"> {item['sentence']}", "",
                  f"Original evidence in [original.md](../../sources/original.md): "
                  f"\"{item['quote']}\"", ""]
        for case, steps in traces.items():
            changes = [s["rows"][key] for s in steps[1:]]
            if changes[0]["grounded"]:
                continue
            reason = changes[0]["cause"]
            if reason == "withdrawn":
                advice = "Review. The notice withdrew this passage."
            elif changes[-1]["grounded"]:
                advice = "Review on replacement. Rechecked against the new version and supported again."
            else:
                advice = "Review. The revised policy no longer contains this passage."
            lines.append(f"- {labels[case]} (`{reason}`): {advice}")
        lines.append("")
    lines += [
        "## Reading the evidence", "",
        "The original observations belong to one version of the policy. Even an",
        "unrelated addition replaces that version. Rechecking creates fresh records",
        "for the same sentence IDs. Each scenario starts from its own clean journal.",
        "",
        "The example uses public, synthetic text. Original quotations above come",
        "from the fixture, including the withdrawn line. Withdrawal does not erase it.",
    ]
    return "\n".join(lines) + "\n"

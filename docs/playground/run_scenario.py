"""The playground's one call into the calculator: a form's typed inputs in, the calculator's report out, as JSON.

``playground.js`` runs this file in Pyodide, in the browser, after unpacking ``equity_calculator.zip`` (built from
``equity_calculator/src`` by ``scripts/build_playground_bundle.py``), and calls ``run`` with the form as JSON. Each
typed number goes through the command line's own reader (``equity_calculator.cli_numbers``), so ``$8,000,000``,
``8_000_000`` and ``10%`` read as they do on the command line; the inputs then go through the scenario's model, the
scenario and the printed report exactly as ``equity_calculator <scenario>`` runs them. Only the scenarios, the
layout, the printed report, the models, the errors, the number readers and the Check it yourself writer
(``equity_calculator.reproduce``) are imported: never ``__main__`` (it
imports the workbook writer, openpyxl) or ``mcp_server`` (the MCP SDK). ``scripts/test_playground.py`` runs this file
on CPython from the zip, checks that neither library is imported, and checks that each tab's example prints what its
command prints.

The form arrives as ``{"scenario": NAME, "fields": {FIELD: NODE}}``. A node is ``{"kind": KIND, "text": TEXT}`` for
a typed value (empty text leaves the model's default), ``{"kind": "choice", "value": V}``, ``{"kind": "flag",
"value": true}`` (an unticked box leaves the model's default), ``{"kind": "object", "fields": {...}}`` for one nested
model, or ``{"kind": "list", "items": [{"tag": TAG, "fields": {...}}]}`` for a repeated one, ``TAG`` the item's
``kind`` in a union (``safe``, ``note``) or ``null`` in a list of one model (a use-of-funds line), or ``{"kind":
"values", "items": [NODE, ...]}`` for a list of plain typed values (exit values). ``run`` returns
``{"ok": true, ...}`` with the report, its lines and the whole result, or ``{"ok": false, "errors": [{"path": P,
"message": M}]}``, where ``P`` names the field (``instruments.0.valuation_cap``), empty for the inputs as a whole.

An answer also carries its Check it yourself parts, from the package's own ``equity_calculator.reproduce``, exactly as
an MCP tool writes them: ``command``, the command line that prints the same report; ``inputs``, the same inputs as the
one ``--inputs`` JSON, which the page puts after a tab's id to make a link that opens that tab with exactly them; and
``version``, the calculator's version that worked the answer.
"""

from __future__ import annotations

import argparse
import json
from collections.abc import Callable
from typing import Any, get_args

from equity_calculator import __version__
from equity_calculator.cli_numbers import parse_count, parse_decimal, parse_months, parse_percent, parse_whole
from equity_calculator.errors import EquityComputeError
from equity_calculator.layout import sheet_for
from equity_calculator.reproduce import command_for, inputs_json
from equity_calculator.scenarios import compute
from equity_calculator.schemas.equity import ScenarioInput
from equity_calculator.text import display, render_sheet
from pydantic import BaseModel, ValidationError

# Each typed kind and the command line's reader for it (the flag of the same field uses the same one).
READERS: dict[str, Callable[[str], object]] = {
    "money": parse_decimal,
    "decimal": parse_decimal,
    "percent": parse_percent,
    "shares": parse_whole,
    "months": parse_months,
    "count": parse_count,
}
TEXT_KIND = "text"
_CHOICE = "choice"
_FLAG = "flag"
_OBJECT = "object"
_LIST = "list"
_VALUES = "values"
_ITEM_KIND = "kind"
_TAG = "tag"
_VALUE_ERROR_PREFIX = "Value error, "
_OUT_OF_RANGE = "a number is outside the range the calculator can work with: use a smaller magnitude"
_JSON_INDENT = 2
_SEPARATOR = "."
MODELS: dict[str, type[BaseModel]] = {
    model.model_fields["scenario"].default: model for model in get_args(ScenarioInput)
}


class _FieldError(Exception):
    """A typed value the command line's reader refuses, with the field it was typed in."""

    def __init__(self, path: tuple[str | int, ...], message: str) -> None:
        super().__init__(message)
        self.path = path
        self.message = message


def _path(parts: tuple[str | int, ...] | list[str | int]) -> str:
    return _SEPARATOR.join(str(part) for part in parts)


def _value(node: dict[str, Any], path: tuple[str | int, ...]) -> object | None:
    """One node as the model takes it; ``None`` for an empty typed value, which leaves the model's default."""
    kind = node[_ITEM_KIND]
    if kind == _CHOICE:
        return node["value"] or None
    if kind == _FLAG:
        # A ticked box sends True; an empty one leaves the model's default (False, or "not said" where None is).
        return True if node["value"] else None
    if kind == _OBJECT:
        return _fields(node["fields"], path)
    if kind == _LIST:
        return [_item(item, (*path, index)) for index, item in enumerate(node["items"])]
    if kind == _VALUES:
        # An empty row stays in the list, so the model's refusal names the row it is in.
        return [_value(item, (*path, index)) for index, item in enumerate(node["items"])]

    text = str(node.get("text", "")).strip()
    if not text:
        return None
    if kind == TEXT_KIND:
        return text
    try:
        return READERS[kind](text)
    except argparse.ArgumentTypeError as error:
        raise _FieldError(path, str(error)) from None


def _item(item: dict[str, Any], path: tuple[str | int, ...]) -> dict[str, object]:
    """One list item's fields, with its ``kind`` when the list is a union of kinds (a SAFE or a note)."""
    fields = _fields(item["fields"], path)

    return fields if item[_TAG] is None else {_ITEM_KIND: item[_TAG], **fields}


def _fields(nodes: dict[str, dict[str, Any]], path: tuple[str | int, ...] = ()) -> dict[str, object]:
    """The model fields a set of nodes gives, the empty ones left out."""
    given = {name: _value(node, (*path, name)) for name, node in nodes.items()}

    return {name: value for name, value in given.items() if value is not None}


def _where(location: tuple[int | str, ...], tags: set[str]) -> str:
    """A validation failure's field: a union item's tag (``instruments.0.safe.valuation_cap``) is dropped."""
    parts: list[str | int] = []
    for part in location:
        if parts and isinstance(parts[-1], int) and part in tags:
            continue
        parts.append(part)

    return _path(parts)


def _tags(nodes: dict[str, dict[str, Any]]) -> set[str]:
    """Every list item's kind anywhere in the form (the tags a union's location may carry)."""
    tags: set[str] = set()
    for node in nodes.values():
        if node[_ITEM_KIND] == _LIST:
            for item in node["items"]:
                if item[_TAG] is not None:
                    tags.add(item[_TAG])
                tags |= _tags(item["fields"])
        elif node[_ITEM_KIND] == _OBJECT:
            tags |= _tags(node["fields"])

    return tags


def _refused(errors: list[dict[str, str]]) -> str:
    return json.dumps({"ok": False, "errors": errors})


def run(payload: str) -> str:
    """The calculator's answer to one form (JSON in, JSON out; see the module docstring for both shapes)."""
    form = json.loads(payload)
    model = MODELS[form["scenario"]]
    try:
        given = _fields(form["fields"])
    except _FieldError as error:
        return _refused([{"path": _path(error.path), "message": error.message}])

    try:
        inputs = model.model_validate(given)
    except ValidationError as error:
        tags = _tags(form["fields"])
        return _refused(
            [
                {"path": _where(failure["loc"], tags), "message": failure["msg"].removeprefix(_VALUE_ERROR_PREFIX)}
                for failure in error.errors(include_url=False)
            ]
        )

    try:
        result = compute(inputs)
    except EquityComputeError as error:
        return _refused([{"path": "", "message": f"no answer for these inputs: {error}"}])
    except (ArithmeticError, ValueError):
        return _refused([{"path": "", "message": _OUT_OF_RANGE}])

    sheet = sheet_for(result)
    rows = [
        {"label": line.label, "values": [display(value) for value in line.values], "how": line.how}
        for line in sheet.lines
    ]

    return json.dumps(
        {
            "ok": True,
            "heading": sheet.heading,
            "columns": list(sheet.columns),
            "rows": rows,
            "report": render_sheet(sheet),
            "result": result.model_dump_json(indent=_JSON_INDENT),
            "command": command_for(inputs),
            "inputs": inputs_json(inputs),
            "version": __version__,
        }
    )

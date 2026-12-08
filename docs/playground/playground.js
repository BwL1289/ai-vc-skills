// The playground: each tab's form comes from scenarios.json; the first Run loads Pyodide and the calculator
// (equity_calculator.zip, run_scenario.py) and every Run after that calls run_scenario.run in the browser.
// Nothing typed is sent anywhere: the page fetches only its own files and the pinned Pyodide folder. The visit counter
// (GoatCounter's pinned count.v5.js, in index.html) counts the visit by a fixed path, never what follows the #.
//
// A new tab is one object in scenarios.json's "tabs": its scenario, its fields (each a model field with a kind:
// money, decimal, percent, shares, months, count, text, choice, flag, list, object or values), its made-up example,
// the report rows its card shows and the row that holds its verdict, if any. A list's items name entries of "items"
// (each a model with its own fields, tagged with its kind in a union or untagged); an object holds its own "fields";
// a values field is a list of plain numbers of the kind its "of" names (exit values, say).
// A card entry takes every report row with its label, every row that starts with its "starts", or every row that
// matches its "pattern": a row whose label holds something typed (a founder's number and role) needs the pattern.
// A tab whose card shows only part of the report gives the card a "card_heading" of its own, naming that part.
// A tab may name its folded inputs ("more_label", else "More inputs (optional)") and show its card's rows on the page
// too, above the report, under a "summary_heading" of its own (the exit tab: what each holder takes home), with its
// "card_note" above them; a card entry marked "total" closes that table as its total row.
// A choice field marked "card_alone" shows its chosen words alone on the card, since they name the term themselves
// ("non-participating", not "participation non-participating").
//
// Every answer ends with its Check it yourself parts, as an MCP tool writes them: the command that prints the same
// report, and a link that opens the tab with exactly the inputs run.
//
// A link "#<tab id>?inputs=<JSON>" (the calculator's Check it yourself text writes one) opens that tab with exactly
// those inputs, every other field empty or at its default; inputs it cannot place leave the made-up example.

const CARD_LINE = "Exact arithmetic on your inputs, not advice.";
// The card's last line: the pack's name as plain text, with no address, link or call to action.
const CARD_SOURCE = "founder-deal-skills";
const MORE_INPUTS = "More inputs (optional)";
// The import map pins this file to a hash it does not have, so a browser that checks import-map hashes refuses it.
const INTEGRITY_PROBE = "./integrity-probe.mjs";
// The import map pins this file to its own hash, so every browser loads it: the positive control for the probe.
const INTEGRITY_CONTROL = "./integrity-ok.mjs";
const UNCHECKED_BROWSER =
  "This browser does not check the hashes this page pins for Pyodide's two modules, so the playground will not " +
  "load them. Use Chrome or Edge 127 or later, Firefox 138 or later, or Safari 18 or later.";
const PROBE_NOT_SERVED =
  "The playground could not load its own test files (integrity-probe.mjs, integrity-ok.mjs) as JavaScript, so it " +
  "cannot tell whether this browser checks the hashes it pins for Pyodide's two modules, and will not load them. " +
  "Reload the page to try again; a content blocker can also stop those files.";
const STALE =
  "You changed the inputs after this run: the figures below are for the inputs you ran. Run the calculator again " +
  "to see and copy figures for the inputs as they are now.";
const TYPED_KINDS = new Set([
  "money",
  "decimal",
  "percent",
  "shares",
  "months",
  "count",
  "text",
]);
const WIDE_KINDS = new Set(["list", "object", "values"]);
const NUMBER = /^([+-]?)(\d+)(\.\d+)?$/;
// Field names without an underscore that the calculator's refusals use only to name the field.
const FIELD_WORDS = new Set(["instruments", "investment", "mfn"]);
// The two places a refusal names any field: the list in "give exactly one of percent, weight, shares (got 2)", and
// brackets of its own, "points (weight)". Anything else is one word of the message.
const FIELDS_OR_WORD =
  /((?<=give exactly one of )[\w, ]+(?= \(got )|(?<=\()\w+(?=\)))|\w+/g;
const PLAYGROUND_DIR = "/home/pyodide/playground";
// A link to a tab can carry inputs, as the calculator's Check it yourself text writes it: "#<tab id>?inputs=<the
// command's --inputs JSON, percent-encoded>". The tab then shows exactly those inputs, never its made-up example.
const LINK = /^#([\w-]+)(?:\?inputs=(.*))?$/s;
const LINK_FILLED =
  "Filled in from the link: only the inputs it gives, every other field empty or at its default. Run the " +
  "calculator to see the result.";
const LINK_UNREAD =
  "The link's inputs could not be read, so the form shows the made-up example: ";
const LINK_UNPLACED =
  "This tab has no place for some of the link's inputs, so the form shows the made-up example; the command line " +
  "takes them all. Not placed: ";
const pins = JSON.parse(document.getElementById("pyodide-pins").textContent);

let specs = null;
let calculator = null;
let stopLoading = null;

/** The tab a link names and the inputs it carries: inputs null when it carries none, error set when they do not
 * read as a JSON object. */
function linkTarget(hash) {
  const match = LINK.exec(hash);
  if (!match) return { id: null, inputs: null, error: null };
  if (match[2] === undefined)
    return { id: match[1], inputs: null, error: null };
  try {
    const inputs = JSON.parse(decodeURIComponent(match[2]));
    if (inputs === null || typeof inputs !== "object" || Array.isArray(inputs))
      return { id: match[1], inputs: null, error: "not a JSON object" };
    return { id: match[1], inputs, error: null };
  } catch (error) {
    return { id: match[1], inputs: null, error: error.message };
  }
}

/** The link that opens tab `id` of the page at `page` with exactly `inputs` (the command's --inputs JSON), as the
 * calculator's Check it yourself text writes one: the JSON percent-encoded after "#<id>?inputs=", commas and colons
 * kept as written, every other character but letters, digits and - _ . ~ encoded. */
function inputsLink(page, id, inputs) {
  const encoded = encodeURIComponent(inputs)
    .replace(
      /[!'()*]/g,
      (char) => `%${char.charCodeAt(0).toString(16).toUpperCase()}`,
    )
    .replace(/%2C/g, ",")
    .replace(/%3A/g, ":");
  return `${page}#${id}?inputs=${encoded}`;
}

/** A call's inputs as a form of these fields takes them, and every input given (not null) that the form has no place
 * for, as its path. A list item's kind becomes the entry of "items" with that tag (an untagged item, its list's entry
 * with none), as an example names it. A field the inputs leave out stays out, so the form shows it empty. */
function asFormValues(fieldSpecs, inputs, path = "") {
  const values = {};
  const unplaced = [];
  const byName = new Map(fieldSpecs.map((spec) => [spec.name, spec]));
  const isObject = (value) =>
    value !== null && typeof value === "object" && !Array.isArray(value);
  for (const [name, value] of Object.entries(inputs)) {
    if (value === null) continue;
    const spec = byName.get(name);
    const at = `${path}${name}`;
    if (spec === undefined) {
      unplaced.push(at);
    } else if (spec.kind === "object") {
      if (!isObject(value)) {
        unplaced.push(at);
        continue;
      }
      const inner = asFormValues(spec.fields, value, `${at}.`);
      values[name] = inner.values;
      unplaced.push(...inner.unplaced);
    } else if (spec.kind === "list") {
      if (!Array.isArray(value)) {
        unplaced.push(at);
        continue;
      }
      values[name] = [];
      value.forEach((item, index) => {
        const { kind = null, ...fields } = isObject(item) ? item : {};
        const entry = spec.items.find((key) => specs.items[key].tag === kind);
        if (!isObject(item) || entry === undefined) {
          unplaced.push(`${at}.${index}`);
          return;
        }
        const inner = asFormValues(
          specs.items[entry].fields,
          fields,
          `${at}.${index}.`,
        );
        values[name].push({ kind: entry, ...inner.values });
        unplaced.push(...inner.unplaced);
      });
    } else {
      values[name] = value;
    }
  }
  return { values, unplaced };
}

// ---------- Loading Pyodide and the calculator ----------

/** Every request to the CDN carries its pinned hash; any other origin than the page's own is refused. */
function pinFetches() {
  const native = window.fetch.bind(window);
  window.fetch = (resource, init = {}) => {
    const href = resource instanceof Request ? resource.url : String(resource);
    const url = new URL(href, location.href);
    if (url.href.startsWith(pins.base)) {
      const name = url.href.slice(pins.base.length);
      // A package's hash comes from the pinned lock file, passed by Pyodide itself.
      const integrity = pins.files[name] ?? init.integrity;
      if (!integrity) {
        return Promise.reject(
          new Error(`refused ${name}: it has no pinned hash`),
        );
      }
      return native(resource, { ...init, integrity }).catch((error) => {
        // Pyodide waits for ever on a file that never arrives: stop the load and say which file failed.
        stopLoading?.(
          new Error(
            `${name} did not download, or did not match its pinned hash (${error.message})`,
          ),
        );
        throw error;
      });
    }
    if (url.origin !== location.origin) {
      return Promise.reject(
        new Error(
          `refused ${url.origin}: this page fetches only its own files and Pyodide`,
        ),
      );
    }
    return native(resource, init);
  };
}

/** Whether the page's own server returns the integrity probe, as JavaScript. */
async function probeIsServed() {
  try {
    const response = await fetch(INTEGRITY_PROBE, { cache: "no-store" });
    const type = response.headers.get("content-type") ?? "";
    return response.ok && /javascript|ecmascript/i.test(type);
  } catch {
    return false;
  }
}

async function ownFile(name, as) {
  const response = await fetch(name);
  if (!response.ok) {
    throw new Error(`${name}: ${response.status}`);
  }
  return as === "bytes"
    ? new Uint8Array(await response.arrayBuffer())
    : response.text();
}

/** Load Pyodide, pydantic and the calculator once; resolves to a function from a form to the calculator's answer. */
function loadCalculator(say) {
  if (calculator === null) {
    const stopped = new Promise((_, reject) => {
      stopLoading = reject;
    });
    stopped.catch(() => {});
    calculator = Promise.race([load(say), stopped]);
    calculator.catch(() => {
      calculator = null;
    });
  }
  return calculator;
}

async function load(say) {
  const version = pins.base.match(/v([\d.]+)\//)[1];
  say(
    `Loading Python (Pyodide ${version}) from the CDN, each file checked against its pinned hash…`,
  );
  // Only the import map checks Pyodide's two modules. A browser that loads the probe ignores its hashes and would
  // run them unchecked, with access to what is typed here, so the playground stops before it downloads anything.
  // A refused import alone does not prove the browser checks: a network error, a content blocker or a server that
  // does not serve the probe as JavaScript refuses it too. So the probe is first fetched as a plain file, and a
  // refused import counts as a hash check only when that fetch brought it back as JavaScript and the control, pinned
  // to its own hash and imported in the same pass, loaded: a blocker scoped to script requests, or a failed download
  // of module imports, refuses the control too. Still read as a check: a failure that refuses the probe's import
  // alone, in a browser too old to check the hashes.
  if (!(await probeIsServed())) throw new Error(PROBE_NOT_SERVED);
  const [unchecked, controlLoaded] = await Promise.all([
    import(INTEGRITY_PROBE).then(
      () => true,
      () => false,
    ),
    import(INTEGRITY_CONTROL).then(
      () => true,
      () => false,
    ),
  ]);
  if (unchecked) throw new Error(UNCHECKED_BROWSER);
  if (!controlLoaded) throw new Error(PROBE_NOT_SERVED);
  const { loadPyodide } = await import(`${pins.base}pyodide.mjs`);
  const pyodide = await loadPyodide({
    indexURL: pins.base,
    packages: ["pydantic"],
  });
  say("Loading the calculator…");
  const [bundle, entry] = await Promise.all([
    ownFile("equity_calculator.zip", "bytes"),
    ownFile("run_scenario.py"),
  ]);
  pyodide.unpackArchive(bundle, "zip", { extractDir: PLAYGROUND_DIR });
  pyodide.FS.writeFile(`${PLAYGROUND_DIR}/run_scenario.py`, entry);
  pyodide.runPython(`import sys; sys.path.insert(0, "${PLAYGROUND_DIR}")`);
  const module = pyodide.pyimport("run_scenario");
  return (form) => JSON.parse(module.run(JSON.stringify(form)));
}

// ---------- The form ----------

function element(tag, attributes = {}, ...children) {
  const node = document.createElement(tag);
  for (const [name, value] of Object.entries(attributes)) {
    if (value === false || value === null || value === undefined) continue;
    if (name === "class") node.className = value;
    else if (name === "text") node.textContent = value;
    else node.setAttribute(name, value === true ? "" : value);
  }
  node.append(
    ...children.filter((child) => child !== null && child !== undefined),
  );
  return node;
}

let uniqueId = 0;
function nextId(prefix) {
  uniqueId += 1;
  return `${prefix}-${uniqueId}`;
}

/** A control for one field: its element, how to fill it, and the node it sends (registering where errors go). */
function control(spec, onChange) {
  if (spec.kind === "list") return listControl(spec, onChange);
  if (spec.kind === "object") return objectControl(spec, onChange);
  if (spec.kind === "values") return valuesControl(spec, onChange);

  const id = nextId("field");
  const help = spec.help
    ? element("span", { class: "help", id: `${id}-help`, text: spec.help })
    : null;
  const error = element("span", {
    class: "field-error",
    id: `${id}-error`,
    hidden: true,
  });
  const described = [help && `${id}-help`, `${id}-error`]
    .filter(Boolean)
    .join(" ");
  let input;
  if (spec.kind === "choice") {
    input = element("select", {
      id,
      name: spec.name,
      "aria-describedby": described,
    });
    for (const [value, label] of spec.choices)
      input.append(element("option", { value, text: label }));
  } else if (spec.kind === "flag") {
    input = element("input", {
      id,
      name: spec.name,
      type: "checkbox",
      "aria-describedby": described,
    });
  } else if (TYPED_KINDS.has(spec.kind)) {
    const numeric = spec.kind !== "text";
    input = element("input", {
      id,
      name: spec.name,
      type: "text",
      inputmode: numeric ? "decimal" : null,
      autocomplete: "off",
      spellcheck: "false",
      "aria-describedby": described,
    });
  } else {
    throw new Error(`unknown field kind ${spec.kind}`);
  }
  input.addEventListener("input", onChange);
  input.addEventListener("change", onChange);

  const label = element("label", { for: id, text: spec.label });
  const wrapper =
    spec.kind === "flag"
      ? element("div", { class: "field flag" }, input, label, help, error)
      : element("div", { class: "field" }, label, input, help, error);

  return {
    spec,
    element: wrapper,
    set(value) {
      if (spec.kind === "choice") input.value = value ?? spec.choices[0][0];
      else if (spec.kind === "flag") input.checked = Boolean(value);
      else input.value = value ?? "";
    },
    node(path, places) {
      places.set(path.join("."), { input, error });
      if (spec.kind === "choice") return { kind: "choice", value: input.value };
      if (spec.kind === "flag") return { kind: "flag", value: input.checked };
      return { kind: spec.kind, text: input.value };
    },
    shown() {
      if (spec.kind === "flag") return input.checked ? "yes" : "";
      // A "not given" choice sends nothing, so the card leaves it out.
      if (spec.kind === "choice")
        return input.value === ""
          ? ""
          : input.selectedOptions[0]?.textContent ?? "";
      return typedForCard(spec.kind, input.value, spec.label);
    },
  };
}

function fieldsGrid(fieldSpecs, onChange, moreLabel = MORE_INPUTS) {
  const controls = fieldSpecs.map((spec) => control(spec, onChange));
  const grid = element("div", { class: "fields" });
  const more = controls.filter((item) => item.spec.more);
  for (const item of controls.filter((each) => !each.spec.more)) {
    if (WIDE_KINDS.has(item.spec.kind)) item.element.classList.add("wide");
    grid.append(item.element);
  }
  if (more.length > 0) {
    const inner = element("div", { class: "fields" });
    for (const item of more) {
      if (WIDE_KINDS.has(item.spec.kind)) item.element.classList.add("wide");
      inner.append(item.element);
    }
    grid.append(
      element(
        "details",
        { class: "more" },
        element("summary", { text: moreLabel }),
        inner,
      ),
    );
  }
  return { grid, controls };
}

function objectControl(spec, onChange) {
  const { grid, controls } = fieldsGrid(spec.fields, onChange);
  const error = element("span", { class: "field-error", hidden: true });
  const wrapper = element(
    "fieldset",
    { class: "field item" },
    element("legend", { class: "label", text: spec.label }),
    error,
    grid,
  );
  return {
    spec,
    element: wrapper,
    set(value) {
      for (const item of controls) item.set(value?.[item.spec.name]);
    },
    node(path, places) {
      places.set(path.join("."), { input: null, error });
      return {
        kind: "object",
        fields: Object.fromEntries(
          controls.map((item) => [
            item.spec.name,
            item.node([...path, item.spec.name], places),
          ]),
        ),
      };
    },
    shown() {
      return cardParts(controls).join("; ");
    },
    controls,
  };
}

/** The card's words for one item's fields: "label value" for each one given, a ticked box by its label alone, a choice
 * marked "card_alone" by its chosen words alone ("non-participating"), an object's own parts in brackets. A nested
 * list is left out here: listControl puts its items on rows of their own. */
function cardParts(controls) {
  const parts = [];
  for (const each of controls) {
    if (each.spec.kind === "list") continue;
    const value = each.shown();
    if (value === "") continue;
    const name = each.spec.label.toLowerCase();
    if (each.spec.kind === "flag") parts.push(name);
    else if (each.spec.card_alone) parts.push(value);
    else if (each.spec.kind === "object") parts.push(`${name} (${value})`);
    else parts.push(`${name} ${value}`);
  }
  return parts;
}

function listControl(spec, onChange) {
  const items = [];
  const list = element("div", { class: "list" });
  const error = element("span", { class: "field-error", hidden: true });
  const buttons = element("div", { class: "list-actions" });
  const label = element("span", { class: "label", text: spec.label });
  const wrapper = element(
    "div",
    { class: "field" },
    label,
    error,
    list,
    buttons,
  );

  function renumber() {
    items.forEach((item, index) => {
      item.title.textContent = `${index + 1}. ${item.itemSpec.label}`;
    });
  }

  function add(kind, value) {
    const itemSpec = specs.items[kind];
    const { grid, controls } = fieldsGrid(itemSpec.fields, onChange);
    const title = element("h3");
    const itemError = element("span", { class: "field-error", hidden: true });
    const remove = element("button", {
      type: "button",
      class: "button secondary small",
      text: "Remove",
    });
    const box = element(
      "div",
      { class: "item" },
      element("div", { class: "item-head" }, title, remove),
      itemError,
      grid,
    );
    const item = { kind, itemSpec, controls, title, box, error: itemError };
    remove.addEventListener("click", () => {
      items.splice(items.indexOf(item), 1);
      box.remove();
      renumber();
      onChange();
    });
    for (const each of controls) each.set(value?.[each.spec.name]);
    items.push(item);
    list.append(box);
    renumber();
  }

  for (const kind of spec.items) {
    const button = element("button", {
      type: "button",
      class: "button secondary small",
      text: `Add ${article(specs.items[kind].label)}`,
    });
    button.addEventListener("click", () => {
      add(kind);
      onChange();
      items.at(-1).controls[0]?.element.querySelector("input, select")?.focus();
    });
    buttons.append(button);
  }

  return {
    spec,
    element: wrapper,
    set(values) {
      items.splice(0).forEach((item) => item.box.remove());
      for (const value of values ?? []) add(value.kind, value);
    },
    node(path, places) {
      places.set(path.join("."), { input: null, error });
      return {
        kind: "list",
        items: items.map((item, index) => {
          places.set([...path, index].join("."), {
            input: null,
            error: item.error,
          });
          const fields = item.controls.map((each) => [
            each.spec.name,
            each.node([...path, index, each.spec.name], places),
          ]);
          return { tag: item.itemSpec.tag, fields: Object.fromEntries(fields) };
        }),
      };
    },
    // One card row per item, numbered "1.", and its own lists' items after it, numbered "1.1." and so on.
    shown(prefix = "") {
      const rows = [];
      items.forEach((item, index) => {
        const number = `${prefix}${index + 1}.`;
        rows.push([
          `${number} ${item.itemSpec.label}`,
          cardParts(item.controls).join("; "),
        ]);
        for (const each of item.controls)
          if (each.spec.kind === "list") rows.push(...each.shown(number));
      });
      return rows;
    },
  };
}

/** A list of typed values of one kind (exit values, say): one input per value, added and removed by the user. */
function valuesControl(spec, onChange) {
  const rows = [];
  const list = element("div", { class: "list" });
  const error = element("span", { class: "field-error", hidden: true });
  const add = element("button", {
    type: "button",
    class: "button secondary small",
    text: `Add ${article(spec.item_label ?? "value")}`,
  });
  const label = element("span", { class: "label", text: spec.label });
  const wrapper = element(
    "div",
    { class: "field" },
    label,
    error,
    list,
    element("div", { class: "list-actions" }, add),
  );

  function append(value) {
    const input = element("input", {
      type: "text",
      inputmode: "decimal",
      autocomplete: "off",
      spellcheck: "false",
      "aria-label": spec.item_label ?? spec.label,
    });
    const rowError = element("span", { class: "field-error", hidden: true });
    const remove = element("button", {
      type: "button",
      class: "button secondary small",
      text: "Remove",
    });
    const box = element("div", { class: "item-head" }, input, remove);
    const row = { input, error: rowError, box };
    input.value = value ?? "";
    input.addEventListener("input", onChange);
    remove.addEventListener("click", () => {
      rows.splice(rows.indexOf(row), 1);
      box.remove();
      rowError.remove();
      onChange();
    });
    rows.push(row);
    list.append(box, rowError);
  }

  add.addEventListener("click", () => {
    append();
    onChange();
    rows.at(-1).input.focus();
  });

  return {
    spec,
    element: wrapper,
    set(values) {
      rows.splice(0).forEach((row) => {
        row.box.remove();
        row.error.remove();
      });
      for (const value of values ?? []) append(value);
    },
    node(path, places) {
      places.set(path.join("."), { input: null, error });
      return {
        kind: "values",
        of: spec.of,
        items: rows.map((row, index) => {
          places.set([...path, index].join("."), {
            input: row.input,
            error: row.error,
          });
          return { kind: spec.of, text: row.input.value };
        }),
      };
    },
    shown() {
      return rows
        .map((row) => typedForCard(spec.of, row.input.value))
        .filter((text) => text !== "")
        .join(", ");
    },
  };
}

/** "a SAFE", "a convertible note": a capitalised word is lowered, an acronym kept. */
function article(label) {
  const noun = /^[A-Z][a-z]/.test(label)
    ? label[0].toLowerCase() + label.slice(1)
    : label;
  return /^[aeiou]/i.test(noun) ? `an ${noun}` : `a ${noun}`;
}

/** A typed number as the card shows it: grouped by thousands from its own digits (no floating point), with $ or %.
 * Months say their unit once: a label that names months already ("Cliff, months") takes the number alone, and one
 * that names a single month, a point on the clock ("Month asked about"), reads "month 18". */
function typedForCard(kind, text, label = "") {
  const raw = text.trim();
  if (raw === "" || kind === "text") return raw;
  const cleaned = raw.replace(/[$,_\s]/g, "").replace(/%$/, "");
  const match = NUMBER.exec(cleaned);
  if (!match) return raw;
  const [, sign, whole, fraction = ""] = match;
  const grouped = whole.replace(/\B(?=(\d{3})+(?!\d))/g, ",");
  const number = `${sign}${grouped}${fraction}`;
  if (kind === "money") return `${sign}$${grouped}${fraction}`;
  if (kind === "percent") return `${number}%`;
  if (kind === "months") {
    if (/\bmonths\b/i.test(label)) return number;
    if (/\bmonth\b/i.test(label)) return `month ${number}`;
    return `${number} months`;
  }
  return number;
}

// ---------- One tab ----------

function labelsByName(tab) {
  const labels = new Map();
  const visit = (fields) => {
    for (const field of fields) {
      if (!labels.has(field.name)) labels.set(field.name, field.label);
      if (field.fields) visit(field.fields);
      for (const kind of field.items ?? []) visit(specs.items[kind].fields);
    }
  };
  visit(tab.fields);
  return labels;
}

/** A refusal with each field it names shown by its label on the page. Many field names are plain words too (founders,
 * shares, percent), so a word without an underscore stays as it is unless the message uses it to name the field. */
function namesAsLabels(message, labels) {
  const asLabel = (name) => (labels.has(name) ? `“${labels.get(name)}”` : name);
  return message.replace(FIELDS_OR_WORD, (word, fields) => {
    if (fields !== undefined) return fields.replace(/\w+/g, asLabel);
    return word.includes("_") || FIELD_WORDS.has(word) ? asLabel(word) : word;
  });
}

function buildTab(tab, tabButton, panel) {
  // ran: the form, the card's inputs and its made-up label as they were when state.result was worked out.
  const state = { result: null, ran: null, places: new Map(), example: null };
  const say = (text) => {
    status.textContent = text;
  };
  const onChange = () => {
    const now = JSON.stringify(form());
    provenance.textContent =
      now !== state.example ? "Your inputs" : "Made-up example";
    if (state.ran) markStale(now !== state.ran.form);
  };

  const provenance = element("span", {
    class: "provenance",
    text: "Made-up example",
  });
  const head = element(
    "div",
    { class: "panel-head" },
    element("h2", { text: tab.title }),
    provenance,
  );
  const intro = element("p", { class: "tab-intro", text: tab.intro });
  const source = element(
    "details",
    { class: "json" },
    element("summary", { text: "The same example from the command line" }),
    element("pre", { tabindex: "0", text: tab.command }),
  );
  const { grid, controls } = fieldsGrid(tab.fields, onChange, tab.more_label);
  const run = element("button", {
    type: "submit",
    class: "button primary",
    text: "Run the calculator",
  });
  const reset = element("button", {
    type: "button",
    class: "button secondary",
    text: "Reset to the example",
  });
  const status = element("p", {
    class: "status",
    role: "status",
    "aria-live": "polite",
  });
  const errors = element("div", {
    class: "errors",
    role: "alert",
    hidden: true,
  });
  const formElement = element(
    "form",
    { novalidate: true, "aria-label": `${tab.title}: inputs` },
    grid,
    element("div", { class: "actions" }, run, reset),
    status,
    errors,
  );

  const verdict = element("p", { class: "verdict", hidden: true });
  const report = element("pre", {
    class: "report",
    tabindex: "0",
    "aria-label": "The calculator's report",
  });
  const copyImage = element("button", {
    type: "button",
    class: "button primary",
    text: "Copy result as image",
  });
  const copyText = element("button", {
    type: "button",
    class: "button secondary",
    text: "Copy the report as text",
  });
  const copyStatus = element("p", {
    class: "status",
    role: "status",
    "aria-live": "polite",
  });
  const json = element("pre", { class: "json", tabindex: "0" });
  const summaryRows = element("tbody");
  const summaryTotal = element("tfoot");
  const summary = tab.summary_heading
    ? element(
        "div",
        { class: "summary" },
        element("h3", { text: tab.summary_heading }),
        tab.card_note
          ? element("p", { class: "summary-note", text: tab.card_note })
          : null,
        element("table", {}, summaryRows, summaryTotal),
      )
    : null;
  const checkNote = element("p", { class: "result-note" });
  const checkCommand = element("pre", {
    class: "command",
    tabindex: "0",
    "aria-label": "The command that prints the same report",
  });
  const copyCommand = element("button", {
    type: "button",
    class: "button secondary",
    text: "Copy the command",
  });
  const copyLink = element("button", {
    type: "button",
    class: "button secondary",
    text: "Copy a link to these inputs",
  });
  const checkStatus = element("p", {
    class: "status",
    role: "status",
    "aria-live": "polite",
  });
  const staleNote = element("p", {
    class: "stale-note",
    hidden: true,
    text: STALE,
  });
  const result = element(
    "section",
    {
      class: "panel result",
      hidden: true,
      "aria-label": `${tab.title}: the calculator's answer`,
    },
    element("h2", { text: "The calculator's answer" }),
    staleNote,
    verdict,
    summary,
    report,
    element("p", { class: "result-note", text: CARD_LINE }),
    element("div", { class: "actions" }, copyImage, copyText),
    copyStatus,
    element(
      "div",
      { class: "check" },
      element("h3", { text: "Check it yourself" }),
      checkNote,
      checkCommand,
      element("div", { class: "actions" }, copyCommand, copyLink),
      checkStatus,
    ),
    element(
      "details",
      { class: "json" },
      element("summary", {
        text: "The whole result as JSON (what --json prints)",
      }),
      json,
    ),
  );

  panel.append(
    element("div", { class: "panel" }, head, intro, source, formElement),
    result,
  );

  function form() {
    state.places = new Map();
    const fields = Object.fromEntries(
      controls.map((item) => [
        item.spec.name,
        item.node([item.spec.name], state.places),
      ]),
    );
    return { scenario: tab.scenario, fields };
  }

  function fill(values) {
    for (const item of controls) item.set(values[item.spec.name]);
  }

  function clearErrors() {
    errors.hidden = true;
    errors.replaceChildren();
    for (const place of state.places.values()) {
      place.error.hidden = true;
      place.error.textContent = "";
      place.input?.removeAttribute("aria-invalid");
    }
  }

  function showErrors(list) {
    const labels = labelsByName(tab);
    const unplaced = [];
    for (const { path, message } of list) {
      const text = namesAsLabels(message, labels);
      const place = state.places.get(path);
      if (!place) {
        unplaced.push(text);
        continue;
      }
      place.error.hidden = false;
      place.error.textContent = place.error.textContent
        ? `${place.error.textContent} ${text}`
        : text;
      place.input?.setAttribute("aria-invalid", "true");
      // A refusal inside a folded part (the cap table, more inputs) opens it, so the field it names shows.
      for (
        let folded = place.error.closest("details");
        folded;
        folded = folded.parentElement?.closest("details")
      )
        folded.open = true;
    }
    errors.hidden = false;
    errors.append(
      element("b", { text: "The calculator refused these inputs." }),
    );
    if (unplaced.length > 0)
      errors.append(
        element("ul", {}, ...unplaced.map((text) => element("li", { text }))),
      );
    else
      errors.append(
        element("span", { text: " Each field it named says why." }),
      );
    say("");
  }

  /** After an edit, the answer no longer matches the form: say so and copy nothing until the next run. */
  function markStale(stale) {
    staleNote.hidden = !stale;
    result.classList.toggle("stale", stale);
    for (const button of [copyImage, copyText, copyCommand, copyLink])
      button.disabled = stale;
    if (stale) {
      copyStatus.textContent = "";
      checkStatus.textContent = "";
    }
  }

  function hideResult() {
    state.result = null;
    state.ran = null;
    result.hidden = true;
    markStale(false);
  }

  function showResult(answer, ran) {
    state.result = answer;
    state.ran = ran;
    markStale(false);
    report.textContent = answer.report;
    json.textContent = answer.result;
    const row = tab.verdict
      ? answer.rows.find((each) => each.label === tab.verdict)
      : null;
    verdict.hidden = !row;
    if (row)
      verdict.replaceChildren(
        `${row.label}: `,
        element("code", { text: row.values.join(", ") }),
        ` (${row.how})`,
      );
    if (summary) {
      const [holders, totals] = summaryParts(tab, answer);
      const tableRow = ([label, value]) =>
        element(
          "tr",
          {},
          element("th", { scope: "row", text: label }),
          element("td", { text: value }),
        );
      summaryRows.replaceChildren(...holders.map(tableRow));
      summaryTotal.replaceChildren(...totals.map(tableRow));
    }
    checkNote.textContent =
      `This command prints the same report, with equity_calculator ${answer.version} or later on PATH ` +
      "(pip install equity_calculator). The link opens this tab with exactly these inputs; they ride after the #, so " +
      "your browser never sends them anywhere.";
    checkCommand.textContent = answer.command;
    copyStatus.textContent = "";
    checkStatus.textContent = "";
    result.hidden = false;
  }

  formElement.addEventListener("submit", async (event) => {
    event.preventDefault();
    clearErrors();
    run.disabled = true;
    try {
      const calculate = await loadCalculator(say);
      say("Working…");
      await new Promise((resolve) =>
        requestAnimationFrame(() => setTimeout(resolve)),
      );
      // The card's inputs are saved with the answer they produced, so a later edit never pairs them with old figures.
      const submitted = form();
      const sent = JSON.stringify(submitted);
      const ran = {
        form: sent,
        inputs: cardInputs(controls),
        madeUp: sent === state.example,
      };
      const answer = calculate(submitted);
      if (answer.ok) {
        showResult(answer, ran);
        say("Done. Change any figure and run it again.");
      } else {
        hideResult();
        showErrors(answer.errors);
      }
    } catch (error) {
      hideResult();
      errors.hidden = false;
      errors.replaceChildren(
        element("b", { text: "The calculator could not load or run. " }),
        String(error.message ?? error),
      );
      say("");
    } finally {
      run.disabled = false;
    }
  });

  reset.addEventListener("click", () => {
    fill(tab.example);
    clearErrors();
    onChange();
  });

  copyText.addEventListener("click", async () => {
    if (state.result === null || copyText.disabled) return;
    try {
      await navigator.clipboard.writeText(state.result.report);
      copyStatus.textContent = "Copied the report.";
    } catch {
      copyStatus.textContent =
        "Your browser would not copy text here: select the report and copy it.";
    }
  });

  /** Copy what `text` gives for the answer shown, and say so in the Check it yourself part's status line. */
  async function copyCheck(button, textFor, copied) {
    if (state.result === null || button.disabled) return;
    const text = textFor(state.result);
    try {
      await navigator.clipboard.writeText(text);
      checkStatus.textContent = copied;
    } catch {
      checkStatus.textContent = `Your browser would not copy text here: ${text}`;
    }
  }

  copyCommand.addEventListener("click", () =>
    copyCheck(copyCommand, (answer) => answer.command, "Copied the command."),
  );

  copyLink.addEventListener("click", () =>
    copyCheck(
      copyLink,
      (answer) =>
        inputsLink(location.href.split("#")[0], tab.id, answer.inputs),
      "Copied a link that opens this tab with exactly these inputs.",
    ),
  );

  copyImage.addEventListener("click", async () => {
    if (state.result === null || copyImage.disabled) return;
    const canvas = drawCard(
      tab,
      state.result,
      state.ran.inputs,
      state.ran.madeUp,
    );
    copyStatus.textContent = await shareImage(
      canvas,
      `${tab.scenario}-result.png`,
    );
  });

  /** Show exactly a link's inputs, every other field empty or at its default. Inputs that do not read, or that the
   * form has no place for, leave the example in place, and the status says so. */
  function fillFromLink(target) {
    if (target.error !== null) {
      say(`${LINK_UNREAD}${target.error}.`);
      return;
    }
    const { values, unplaced } = asFormValues(tab.fields, target.inputs);
    if (unplaced.length > 0) {
      say(`${LINK_UNPLACED}${unplaced.join(", ")}.`);
      return;
    }
    fill(values);
    onChange();
    say(LINK_FILLED);
  }

  fill(tab.example);
  state.example = JSON.stringify(form());
  onChange();
  return { tabButton, panel, fillFromLink };
}

function cardInputs(controls) {
  const lines = [];
  for (const item of controls) {
    const shown = item.shown();
    if (Array.isArray(shown)) lines.push(...shown);
    else if (shown !== "") lines.push([item.spec.label, shown]);
  }
  return lines;
}

// ---------- The result card ----------

function cardRowMatches(wanted, label) {
  if (wanted.label !== undefined) return label === wanted.label;
  if (wanted.starts !== undefined) return label.startsWith(wanted.starts);
  return new RegExp(wanted.pattern).test(label);
}

function cardRows(tab, answer) {
  const rows = [];
  for (const wanted of tab.card) {
    for (const row of answer.rows) {
      if (cardRowMatches(wanted, row.label))
        rows.push([row.label, row.values.join("  ")]);
    }
  }
  return rows;
}

/** The card's rows as the page's own table above the report shows them: each holder's rows, then the total rows (the
 * card entries marked "total"), which close the table on a row of their own. */
function summaryParts(tab, answer) {
  return [
    cardRows({ card: tab.card.filter((wanted) => !wanted.total) }, answer),
    cardRows({ card: tab.card.filter((wanted) => wanted.total) }, answer),
  ];
}

function wrapText(context, text, width) {
  const words = text.split(" ");
  const lines = [];
  let line = "";
  for (const word of words) {
    const candidate = line ? `${line} ${word}` : word;
    if (line && context.measureText(candidate).width > width) {
      lines.push(line);
      line = word;
    } else {
      line = candidate;
    }
  }
  if (line) lines.push(line);
  return lines;
}

/** What the result card says, top to bottom, and nothing else: the scenario, the heading, the inputs of the run (each a
 * [label, value] row), a tab's note on how its inputs and figures meet, the calculator's figures, the not-advice line
 * and the pack's name. Each step is a text block, a table of rows or a gap; drawCard gives each style its font and
 * colour. No score, no call to action, no address. */
function cardPlan(tab, answer, inputs, madeUp) {
  const text = (style, words) => ({ type: "text", style, text: words });
  const plan = [
    text("eyebrow", `EQUITY CALCULATOR · ${tab.scenario}`),
    // A tab whose card shows only part of the report names that part (the founder split leaves out vesting).
    text("heading", tab.card_heading ?? answer.heading),
    text("label", madeUp ? "MADE-UP INPUTS" : "INPUTS"),
    { type: "rows", style: "inputs", rows: inputs },
  ];
  // A tab whose inputs and figures name one group two ways says how they meet (founders = the holder group).
  if (tab.card_note)
    plan.push({ type: "gap", height: 4 }, text("note", tab.card_note));
  plan.push(
    { type: "gap", height: 18 },
    text("label", "THE CALCULATOR'S FIGURES"),
    { type: "rows", style: "figures", rows: cardRows(tab, answer) },
    { type: "gap", height: 22 },
    text("line", CARD_LINE),
    { type: "gap", height: 14 },
    text("source", CARD_SOURCE),
  );
  return plan;
}

/** The result card drawn from its plan, in the page's colours. */
function drawCard(tab, answer, inputs, madeUp) {
  const style = getComputedStyle(document.documentElement);
  const color = (name) => style.getPropertyValue(name).trim();
  const sans = style.getPropertyValue("--sans").trim();
  const mono = style.getPropertyValue("--mono").trim();
  const scale = 2;
  const width = 1080;
  const pad = 56;
  const valueWidth = 330;
  const labelWidth = width - 2 * pad - valueWidth - 24;
  // Each text style's font, line height, colour and the space after it.
  const textStyles = {
    eyebrow: [`700 18px ${sans}`, 26, color("--accent"), 10],
    heading: [`750 32px ${sans}`, 40, color("--text"), 26],
    label: [`700 17px ${sans}`, 26, color("--muted"), 6],
    note: [`500 19px ${sans}`, 28, color("--muted"), 0],
    line: [`700 22px ${sans}`, 30, color("--text"), 0],
    source: [`600 18px ${sans}`, 26, color("--muted"), 0],
  };
  const valueFonts = {
    inputs: `600 20px ${sans}`,
    figures: `700 21px ${mono}`,
  };

  const plan = [];
  const measure = document.createElement("canvas").getContext("2d");
  for (const step of cardPlan(tab, answer, inputs, madeUp)) {
    if (step.type === "gap") {
      plan.push(step);
    } else if (step.type === "text") {
      const [font, lineHeight, colour, gapAfter] = textStyles[step.style];
      measure.font = font;
      const lines = wrapText(measure, step.text, width - 2 * pad);
      plan.push({ type: "text", font, lines, lineHeight, colour, gapAfter });
    } else {
      const valueFont = valueFonts[step.style];
      for (const [label, value] of step.rows) {
        measure.font = `500 21px ${sans}`;
        const labelLines = wrapText(measure, label, labelWidth);
        measure.font = valueFont;
        const valueLines = wrapText(measure, value, valueWidth);
        plan.push({
          type: "row",
          labelLines,
          valueLines,
          valueFont,
          lineHeight: 30,
          gapAfter: 8,
        });
      }
    }
  }

  let height = pad * 2;
  for (const step of plan) {
    if (step.type === "gap") height += step.height;
    else if (step.type === "text")
      height += step.lines.length * step.lineHeight + step.gapAfter;
    else
      height +=
        Math.max(step.labelLines.length, step.valueLines.length) *
          step.lineHeight +
        step.gapAfter;
  }

  const canvas = document.createElement("canvas");
  canvas.width = width * scale;
  canvas.height = Math.ceil(height) * scale;
  const context = canvas.getContext("2d");
  context.scale(scale, scale);
  context.fillStyle = color("--surface");
  context.fillRect(0, 0, width, height);
  context.fillStyle = color("--accent");
  context.fillRect(0, 0, width, 8);
  context.textBaseline = "top";

  let y = pad;
  for (const step of plan) {
    if (step.type === "gap") {
      y += step.height;
      continue;
    }
    if (step.type === "text") {
      context.font = step.font;
      context.fillStyle = step.colour;
      for (const line of step.lines) {
        context.fillText(line, pad, y);
        y += step.lineHeight;
      }
      y += step.gapAfter;
      continue;
    }
    context.font = `500 21px ${sans}`;
    context.fillStyle = color("--muted");
    step.labelLines.forEach((line, index) =>
      context.fillText(line, pad, y + index * step.lineHeight),
    );
    context.font = step.valueFont;
    context.fillStyle = color("--text");
    context.textAlign = "right";
    step.valueLines.forEach((line, index) =>
      context.fillText(line, width - pad, y + index * step.lineHeight),
    );
    context.textAlign = "left";
    const rowHeight =
      Math.max(step.labelLines.length, step.valueLines.length) *
      step.lineHeight;
    context.fillStyle = color("--border");
    context.fillRect(
      pad,
      y + rowHeight + step.gapAfter / 2 - 1,
      width - 2 * pad,
      1,
    );
    y += rowHeight + step.gapAfter;
  }
  return canvas;
}

async function shareImage(canvas, fileName) {
  const png = new Promise((resolve, reject) => {
    canvas.toBlob(
      (blob) => (blob ? resolve(blob) : reject(new Error("no image"))),
      "image/png",
    );
  });
  try {
    if (!navigator.clipboard?.write || typeof ClipboardItem === "undefined")
      throw new Error("no clipboard");
    await navigator.clipboard.write([new ClipboardItem({ "image/png": png })]);
    return "Copied an image of this result: paste it anywhere.";
  } catch {
    const url = URL.createObjectURL(await png);
    const link = element("a", { href: url, download: fileName });
    document.body.append(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 10_000);
    return `Your browser would not copy an image, so it downloaded ${fileName} instead.`;
  }
}

// ---------- Tabs ----------

function selectTab(tabs, chosen, focus) {
  for (const { tabButton, panel } of tabs) {
    const selected = tabButton === chosen.tabButton;
    tabButton.setAttribute("aria-selected", String(selected));
    tabButton.tabIndex = selected ? 0 : -1;
    panel.hidden = !selected;
  }
  if (focus) chosen.tabButton.focus();
}

async function main() {
  const tabList = document.getElementById("tabs");
  const panels = document.getElementById("panels");
  try {
    specs = await (await fetch("scenarios.json")).json();
  } catch (error) {
    document.getElementById(
      "page-status",
    ).textContent = `Could not load the scenarios: ${error.message}`;
    return;
  }
  panels.replaceChildren();
  const tabs = specs.tabs.map((tab) => {
    const tabButton = element("button", {
      type: "button",
      role: "tab",
      class: "tab",
      id: `tab-${tab.id}`,
      "aria-controls": `panel-${tab.id}`,
      text: tab.title,
    });
    const panel = element("div", {
      role: "tabpanel",
      id: `panel-${tab.id}`,
      "aria-labelledby": `tab-${tab.id}`,
    });
    tabList.append(tabButton);
    panels.append(panel);
    return { id: tab.id, ...buildTab(tab, tabButton, panel) };
  });
  tabs.forEach((each, index) => {
    each.tabButton.addEventListener("click", () => {
      selectTab(tabs, each, false);
      history.replaceState(null, "", `#${each.id}`);
    });
    each.tabButton.addEventListener("keydown", (event) => {
      const step = { ArrowRight: 1, ArrowLeft: -1 }[event.key];
      if (step) {
        const next = tabs[(index + step + tabs.length) % tabs.length];
        selectTab(tabs, next, true);
        history.replaceState(null, "", `#${next.id}`);
      }
    });
  });
  const target = linkTarget(location.hash);
  const wanted = tabs.find((each) => each.id === target.id);
  selectTab(tabs, wanted ?? tabs[0], false);
  if (wanted && (target.inputs !== null || target.error !== null))
    wanted.fillFromLink(target);
}

pinFetches();
main();

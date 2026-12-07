// playground.js imports this file before Pyodide, to learn whether the browser checks the import map's hashes. The
// import map in index.html pins it to a hash it does not have (the hash of an empty file), so a browser that checks
// refuses it. A browser that loads it ignores those hashes, and would run Pyodide's two modules unchecked: the
// playground then stops before it downloads anything and says which browsers check them.
export const unchecked = true;

// playground.js imports this file beside integrity-probe.mjs. The import map in index.html pins it to its own hash, so
// every browser loads it, whether or not it checks the hashes. A refused probe counts as a hash check only when this
// file loaded in the same pass: a blocker or a failed download that refuses module imports refuses this file too, and
// the playground then stops before it downloads anything.
export const loaded = true;

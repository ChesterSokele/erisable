// Generates scripts/map-data.json (SVG outline of Namibia + neighbours, and pin positions) from Natural Earth data.
// Usage: NODE_PATH=<dir with world-atlas, topojson-client, d3-geo> node scripts/build_map.js
// Data: Natural Earth (public domain) via the world-atlas npm package.
const fs = require("fs"), path = require("path");
const topo = require("topojson-client"), d3 = require("d3-geo");
const load = f => { const w = JSON.parse(fs.readFileSync(require.resolve("world-atlas/" + f))); return topo.feature(w, w.objects.countries).features; };
const feats = load("countries-50m.json");          // drawn (small)
const precise = load("countries-10m.json");        // used only to check pins sit inside the border
const byName = n => feats.find(f => f.properties.name === n);
const nam = byName("Namibia");
const namPrecise = precise.find(f => f.properties.name === "Namibia");
const W = 640, H = 660;
// lon, lat of each destination (town/gateway or park centre)
const PINS = {
  "windhoek": [17.08, -22.56], "sossusvlei": [15.29, -24.73], "namib-naukluft": [15.8, -24.35], "swakopmund": [14.53, -22.68],
  "walvis-bay": [14.51, -22.96], "sandwich-harbour": [14.50, -23.38], "cape-cross": [13.96, -21.78], "skeleton-coast": [13.25, -20.1],
  "damaraland": [14.4, -20.6], "spitzkoppe": [15.19, -21.83], "waterberg": [17.23, -20.40], "etosha": [16.3, -18.9],
  "kaokoland": [13.84, -18.06], "caprivi": [22.5, -17.9], "luderitz": [15.16, -26.65], "kolmanskop": [15.23, -26.70], "fish-river-canyon": [17.69, -27.62],
};
const proj = d3.geoMercator().fitExtent([[20, 20], [W - 20, H - 20]], nam);
const gen = d3.geoPath(proj).digits(1);
const out = { viewBox: [W, H], namibia: gen(nam), neighbours: {}, pins: {}, problems: [] };
for (const n of ["Angola", "Botswana", "South Africa", "Zambia", "Zimbabwe"]) { const f = byName(n); if (f) out.neighbours[n] = gen(f); }
for (const [k, ll] of Object.entries(PINS)) {
  const [x, y] = proj(ll);
  out.pins[k] = [Math.round(x * 10) / 10, Math.round(y * 10) / 10];
  if (!d3.geoContains(namPrecise, ll)) out.problems.push(k + " is outside Namibia's border at " + ll);
}
// ocean label anchor
out.atlantic = proj([11.9, -23.0]);
fs.writeFileSync(path.join(__dirname, "map-data.json"), JSON.stringify(out));
console.log("pins:", Object.keys(out.pins).length, "problems:", out.problems.length ? out.problems : "none", "path bytes:", out.namibia.length + Object.values(out.neighbours).join("").length);

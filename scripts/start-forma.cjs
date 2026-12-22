const fs = require("node:fs");
const path = require("node:path");
const source = path.resolve(__dirname, "../templates/forma");
const arg = process.argv[2];
if (!arg) throw Error("Run node scripts/start-forma.cjs NEW_DIRECTORY");
const dest = path.resolve(arg);
const parent = fs.realpathSync(path.dirname(dest));
if (parent === source || parent.startsWith(source + path.sep))
  throw Error("Choose a project directory outside the template");
fs.mkdirSync(dest); // Intentionally fail if anything already exists.
fs.cpSync(source, dest, {
  recursive: true,
  filter: file => !["node_modules", "out"].includes(path.basename(file)),
});
console.log("Created", dest, "– run npm ci there and edit brief.json");

/** Optional CommonJS theme extension. Copy tokens.css and add it to your CSS entry. */
const tokens = require("./tokens.json");
const entries = (object, convert) =>
  Object.fromEntries(Object.entries(object).map(([name, value]) => [name, convert(name, value)]));

module.exports = {
  content: ["./frontend/src/**/*.{ts,tsx}", "./frontend/public/*.html"],
  theme: {
    extend: {
      colors: {
        eh: {
          ...tokens.palette,
          ...entries(tokens.surface.light, name => "var(--eh-" + name + ")"),
          status: entries(tokens.status, name => ({
            ink: "var(--eh-status-" + name + "-ink)",
            fill: "var(--eh-status-" + name + "-fill)",
          })),
        }
      },
      fontFamily: entries(tokens.font, (_, family) =>
        family.map(name => name.includes(" ") ? '"' + name + '"' : name)),
      fontSize: entries(tokens.type, (_, spec) => [
        spec.sizeRem + "rem", { lineHeight: String(spec.lineHeight) },
      ]),
      spacing: Object.fromEntries(tokens.spacing.map(n => ["eh-" + n, n + "px"])),
      transitionDuration: entries(tokens.motion, (_, ms) => ms + "ms"),
    }
  }
};


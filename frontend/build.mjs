import {build} from "esbuild";
import {cp, mkdir, rm} from "node:fs/promises";
await rm("dist", {force:true, recursive:true});
await mkdir("dist");
await cp("public", "dist", {recursive:true});
await build({
  entryPoints: ["src/main.tsx", "src/theme.css"],
  outdir: "dist/assets",
  bundle: true,
  minify: true,
  legalComments: "eof",
  jsx: "automatic",
  external: ["/assets/*"],
  define: {"process.env.NODE_ENV": '"production"'},
  target: ["es2022"],
  logLevel:"info"
});

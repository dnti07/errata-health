/** Run from project root after npm run build. No external network assets. */
import {createRequire} from "node:module";
import {readFileSync,writeFileSync,mkdirSync} from "node:fs";
import {execFileSync} from "node:child_process";
const require = createRequire(new URL("../frontend/package.json",import.meta.url));
const {build} = require("esbuild");
const text = f => readFileSync(f,"utf8");
const asset = (f) => {
  const mime = {svg:"image/svg+xml",woff2:"font/woff2",webp:"image/webp"}[f.split(".").at(-1)];
  if (!mime) throw Error(f);
  return "data:"+mime+";base64,"+readFileSync("frontend/public"+f).toString("base64");
};
const fixtures=execFileSync(process.env.PYTHON||"python",["-m","scripts.preview_data"],{encoding:"utf8"});
const result=await build({
  entryPoints:["frontend/src/main.tsx"],write:false,bundle:true,minify:true,jsx:"automatic",target:"es2022",
  define:{"process.env.NODE_ENV":'"production"',EXERCISE_FIXTURES:fixtures.trim()},
  plugins:[{name:"local-rehearsal",setup(builder){
    builder.onLoad({filter:/[\\/]api\.ts$/},()=>({loader:"js",contents:text("scripts/preview_transport.js")}));
    builder.onLoad({filter:/[\\/]Governance\.tsx$/},({path})=>({loader:"tsx",contents:text(path)
      .replace("Integrity check passed","Simulated events")
      .replace("check record integrity","inspect example counts")
      .replace("Local checks cover the hash chain and signed snapshots.","Only the Python version checks event hashes and signed snapshots.")
    }));
  }}]
});
let js=result.outputFiles[0].text;
if(js.includes("/api/v1")||js.includes("Integrity check passed"))throw Error("Offline adapter was not applied");
const css=text("frontend/dist/assets/theme.css").replace(/url\(["']?(\/assets\/[\w.-]+)["']?\)/g,(_,path)=>"url("+asset(path)+")");
if(css.includes("/assets/"))throw Error("Unbundled CSS asset");
const page=text("frontend/public/index.html")
  .replace(/.*<link rel="preload".*\n/g,"")
  .replace("/assets/mark.svg",()=>asset("/assets/mark.svg"))
  .replace(/<link rel="stylesheet"[^>]+>/,()=>'<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; img-src data:; font-src data:; style-src \'unsafe-inline\'; script-src \'unsafe-inline\'; connect-src \'none\'; form-action \'none\'; base-uri \'none\'"><style>'+css+'</style>')
  .replace(/<script defer[^<]+<\/script>/,"")
  .replace("<body>",'<body><aside aria-label="Walkthrough mode" style="text-align:center;background:#4F0E1B;color:#FFFCF6;padding:6px 10px;font:13px/1.55 Arial,sans-serif;letter-spacing:.02em">Offline walkthrough · Simulated roles and records · Reload to reset</aside>')
  .replace(" and start the local Errata Health server","")
  .replace("</body>",()=>'<script>'+js.replaceAll(/<\/script/gi,"<\\/script")+'</script></body>')
  .concat("\n<!--\n"+text("frontend/public/assets/FONT-LICENSES.txt").replaceAll("--","—")+"\n"+text("frontend/node_modules/react/LICENSE")+"\n-->\n");
mkdirSync("demo",{recursive:true});
writeFileSync("demo/Errata-Health.html",page);
console.log("Offline walkthrough built.");


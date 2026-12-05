"""Build the official Aceternity cloud component locally, without changing Python analytics.
Requires Node.js 20.19+ or 22.12+ and npm. Registry source stays on this computer.
"""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT=Path(__file__).resolve().parent
TARGET=ROOT/"data"/"processed"/"cloud-ui"
NPM=shutil.which("npm.cmd" if os.name=="nt" else "npm")
NPX=shutil.which("npx.cmd" if os.name=="nt" else "npx")

def write(name,content):
    dest=TARGET/name
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(content,encoding="utf-8")

def run(executable,*args):
    command=[executable,*args]
    if os.name=="nt":
        command=["cmd.exe","/d","/c",subprocess.list2cmdline(command)]
    subprocess.run(command,cwd=TARGET,check=True)

def main():
    if not NPM or not NPX:
        sys.exit("Install Node.js LTS from https://nodejs.org/ then reopen CMD. The Python dashboard still works with the CSS fallback.")
    TARGET.mkdir(parents=True,exist_ok=True)
    write("package.json",json.dumps({"name":"retail-cloud-hero","private":True,"type":"module","scripts":{"build":"vite build"},"dependencies":{"react":"^19.0.0","react-dom":"^19.0.0","gsap":"^3.12.0","clsx":"^2.1.1","tailwind-merge":"^3.0.0","lucide-react":"^0.468.0"},"devDependencies":{"vite":"^6.0.0","@vitejs/plugin-react":"^4.3.0","vite-plugin-singlefile":"^2.2.0","tailwindcss":"^4.0.0","@tailwindcss/vite":"^4.0.0","typescript":"^5.7.0","@types/react":"^19.0.0","@types/react-dom":"^19.0.0","@types/node":"^22.0.0"}},indent=2))
    write("tsconfig.json",json.dumps({"compilerOptions":{"target":"ES2022","module":"ESNext","moduleResolution":"Bundler","jsx":"react-jsx","strict":True,"skipLibCheck":True,"baseUrl":".","paths":{"@/*":["./src/*"]}},"include":["src","vite.config.ts"]},indent=2))
    write("components.json",json.dumps({"$schema":"https://ui.shadcn.com/schema.json","style":"new-york","rsc":False,"tsx":True,"tailwind":{"config":"","css":"src/index.css","baseColor":"slate","cssVariables":True,"prefix":""},"aliases":{"components":"@/components","utils":"@/lib/utils","ui":"@/components/ui","lib":"@/lib","hooks":"@/hooks"},"iconLibrary":"lucide","registries":{"@aceternity":"https://ui.aceternity.com/registry/{name}.json"}},indent=2))
    write("vite.config.ts",'''import {defineConfig} from "vite";
import react from "@vitejs/plugin-react";
import tailwind from "@tailwindcss/vite";
import {viteSingleFile} from "vite-plugin-singlefile";
import {fileURLToPath,URL} from "node:url";
export default defineConfig({plugins:[react(),tailwind(),viteSingleFile()],resolve:{alias:{"@":fileURLToPath(new URL("./src",import.meta.url))}},build:{assetsInlineLimit:100000000}});
''')
    write("index.html",'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Retail IQ</title></head><body><div id="root"></div><script type="module" src="/src/main.tsx"></script></body></html>''')
    write("src/index.css",'''@import "tailwindcss";
html,body,#root{margin:0;width:100%;height:100%;overflow:hidden;font-family:system-ui,sans-serif}
body{background:transparent}
''')
    write("src/lib/utils.ts",'''import {clsx,type ClassValue} from "clsx";
import {twMerge} from "tailwind-merge";
export function cn(...inputs:ClassValue[]){return twMerge(clsx(inputs))}
''')
    write("src/main.tsx",'''import React,{useEffect,useRef,useState} from "react";
import {createRoot} from "react-dom/client";
import {CloudShader} from "@/components/ui/cloud-shader";
import gsap from "gsap";
import "./index.css";

function App(){
  const copy=useRef<HTMLDivElement>(null);
  const [motion,setMotion]=useState(!window.matchMedia("(prefers-reduced-motion: reduce)").matches);
  useEffect(()=>{
    if(!motion||!copy.current)return;
    const animation=gsap.fromTo(copy.current,{opacity:0,y:12},{opacity:1,y:0,duration:0.65,ease:"power2.out"});
    return ()=>{animation.kill()};
  },[motion]);
  return <section className="relative h-[254px] overflow-hidden rounded-2xl bg-gradient-to-br from-slate-900 to-sky-700 text-white">
    {motion&&<div aria-hidden="true" className="absolute inset-0"><CloudShader className="h-full w-full" speed={0.35} count={4} skyTopColor="#274d79" skyBottomColor="#86b5d4" cloudColor="#e9f2ff"/></div>}
    <div aria-hidden="true" className="absolute inset-0 bg-gradient-to-r from-slate-950/80 via-slate-900/40 to-transparent"/>
    <div ref={copy} className="relative z-10 flex h-full max-w-[760px] flex-col justify-center px-8">
      <span className="text-xs font-semibold tracking-[.2em] text-sky-100">RETAIL / IQ — INTELLIGENCE WORKSPACE</span>
      <h1 className="my-3 text-4xl font-semibold tracking-tight sm:text-5xl">Clarity above the noise.</h1>
      <p className="max-w-xl text-sm leading-relaxed text-slate-100">Turn every purchase into a clearer picture of your business. Explore sales, understand customers and discover your next opportunity.</p>
    </div>
    <button type="button" className="absolute bottom-4 right-4 z-20 rounded-lg border border-white/40 bg-slate-900/60 px-3 py-2 text-xs" onClick={()=>setMotion(!motion)}>{motion?"Pause effects":"Enable effects"}</button>
  </section>
}
createRoot(document.getElementById("root")!).render(<App/>);
''')
    run(NPM,"install","--no-fund","--no-audit")
    demo="https://ui.aceternity.com/registry/cloud-shader-demo.json"
    try:
        run(NPX,"--yes","shadcn@latest","add",demo,"--yes","--overwrite")
    except subprocess.CalledProcessError:
        print("Demo registry installation failed; attempting the official core component.")
    if not (TARGET/"src/components/ui/cloud-shader.tsx").exists():
        run(NPX,"--yes","shadcn@latest","add","@aceternity/cloud-shader","--yes","--overwrite")
    run(NPM,"run","build")
    if not (TARGET/"dist/index.html").exists():
        sys.exit("Cloud build missing. The Streamlit CSS fallback remains available.")
    print("Cloud hero built successfully. Restart Streamlit to activate it.")

if __name__=="__main__":
    main()

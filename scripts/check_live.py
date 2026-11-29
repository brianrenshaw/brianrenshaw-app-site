#!/usr/bin/env python3
"""Verify TLS, that every deployed page matches the local build, that moved routes redirect, and that www resolves."""
from pathlib import Path
from urllib.parse import urlsplit
import subprocess,hashlib,concurrent.futures,sys
from build_portfolio_site import main as build_portfolio
ROOT=Path(__file__).resolve().parents[1]
DEPLOYMENT=ROOT/'dist/portfolio'
# Ordinary DNS: brianrenshaw.app is served by Cloudflare Pages (HOSTING.md). TLS verification stays on.
def fetch(url):
 r=subprocess.run(['curl','--silent','--show-error','--fail','--location','--connect-timeout','5','--max-time','20',url],capture_output=True)
 if r.returncode:raise RuntimeError(url+': '+r.stderr.decode().strip())
 return r.stdout
def redirect(url):
 r=subprocess.run(['curl','--silent','--show-error','--output','/dev/null','--write-out','%{http_code} %{redirect_url}','--connect-timeout','5','--max-time','20',url],capture_output=True)
 if r.returncode:raise RuntimeError(url+': '+r.stderr.decode().strip())
 return r.stdout.decode().split(' ',1)
# Routes the build answers with a redirect (old app pages moved to their own domains).
def redirects():
 table={}
 for line in (DEPLOYMENT/'_redirects').read_text().splitlines():
  parts=line.split()
  if len(parts)==3 and not line.startswith('#'):table[parts[0]]=(parts[2],parts[1])
 return table
if __name__=='__main__':
 try:
  build_portfolio()
  index=fetch('https://brianrenshaw.app/')
  assert index==(DEPLOYMENT/'index.html').read_bytes(),'Homepage differs from local deployment'
  pages=list(DEPLOYMENT.rglob('index.html'))
  moved=redirects()
  def check(p):
   path='/'+p.relative_to(DEPLOYMENT).as_posix().removesuffix('index.html')
   url='https://brianrenshaw.app'+path
   if path in moved:
    status,target=moved[path]
    if redirect(url)!=[status,target]:raise RuntimeError('Redirect differs: '+url+' should be '+status+' to '+target)
    return url+' -> '+target
   if fetch(url)!=p.read_bytes():raise RuntimeError('Deployed page differs: '+url)
   return url
  for url in concurrent.futures.ThreadPoolExecutor(max_workers=4).map(check,pages):print('PASS',url)
  assert fetch('https://www.brianrenshaw.app/')==index,'www content differs'
  print('PASS: TLS and all deployed routes match the local site; www resolves.')
 except Exception as e:
  print('NOT READY:',e);sys.exit(1)

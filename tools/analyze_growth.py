#!/usr/bin/env python3
"""Read GROWN event-direction logs and optional ASE geometry; no ML required."""
from __future__ import annotations
import argparse,csv,json
from pathlib import Path
from collections import Counter
from math import isfinite

def direction_report(log:Path, window:int=250)->dict:
 if window<1:raise ValueError("window must be positive")
 with log.open(newline="",encoding="utf-8-sig",errors="replace") as f:
  reader=csv.DictReader(f)
  if not reader.fieldnames or "growth_axis" not in reader.fieldnames:
   raise ValueError(f"{log}: CSV lacks growth_axis")
  fieldnames=reader.fieldnames
  rows=list(reader)
 if not rows:raise ValueError("No accepted events in the log")
 axes=[]
 for j,r in enumerate(rows,1):
  ax=(r.get("growth_axis") or "").strip().lower()
  if ax not in ("x","y","z"):raise ValueError(f"event {j}: invalid growth_axis={ax!r}")
  axes.append(ax)
 total=len(axes);counts=Counter(axes)
 windows=[]
 for start in range(0,total,window):
  n=Counter(axes[start:start+window])
  windows.append({"first_event":start+1,"last_event":min(start+window,total),
   **{ax:n[ax] for ax in "xyz"}})
 maxima={}
 for ax in "xyz":
  key=f"{ax}_event_A"
  if key not in fieldnames:continue
  vals=[]
  for r in rows:
   if r.get(key) in ("",None):continue
   try:v=float(r[key])
   except ValueError:continue
   if isfinite(v):vals.append(v)
  if vals:maxima[ax]=max(vals)
 return {"log":str(log),"accepted_events":total,
  "direction_counts":{ax:counts[ax] for ax in "xyz"},
  "direction_fractions":{ax:counts[ax]/total for ax in "xyz"},
  "windows":windows,"max_deposition_coordinates_A":maxima,
  "warning":"Event labels reflect site selection in a finite domain, not experimental velocities or crystallinity."}

def geometry_report(traj:Path,frame:int=-1,cutoff:float=1.85,min_threshold:float=1.30)->dict:
 from ase.io import read
 from ase.neighborlist import neighbor_list
 import numpy as np
 atoms=read(str(traj),index=frame)
 syms=atoms.get_chemical_symbols()
 i,j,d=neighbor_list("ijd",atoms,cutoff)
 mask=i<j
 i,j,d=i[mask],j[mask],d[mask]
 short=[{"indices":[int(a),int(b)],"species":[syms[a],syms[b]],"distance_A":float(dis)}
        for a,b,dis in zip(i,j,d) if dis<min_threshold]
 cn=np.zeros(len(atoms),dtype=int)
 for a,b in zip(i,j):
  if syms[a]==syms[b]=="C":cn[a]+=1;cn[b]+=1
 distribution=Counter(int(cn[k]) for k,s in enumerate(syms) if s=="C")
 return {"atoms":len(atoms),"composition":dict(Counter(syms)),"pbc":list(map(int,atoms.pbc)),
 "min_neighbor_distance_A":float(d.min()) if len(d) else None,
 "short_contacts_total":len(short),"short_contacts_first_20":short[:20],
 "carbon_coordination_counts":dict(distribution),"coordination_cutoff_A":cutoff,
 "warning":"Fixed-radius coordination is a diagnostic, not a validated crystallinity metric."}

def main(argv=None):
 p=argparse.ArgumentParser(description="Analyze GROWN event direction and optional bond geometry without an ML calculator")
 p.add_argument("growth_log",type=Path)
 p.add_argument("--window",type=int,default=250)
 p.add_argument("--traj",type=Path)
 p.add_argument("--frame",type=int,default=-1)
 p.add_argument("--cutoff",type=float,default=1.85)
 p.add_argument("--json",type=Path)
 args=p.parse_args(argv)
 report=direction_report(args.growth_log,args.window)
 if args.traj:report["geometry"]=geometry_report(args.traj,args.frame,args.cutoff)
 print(f"Accepted: {report['accepted_events']}")
 print("Directional events:",report["direction_counts"])
 print("Fraction:",{a:round(v,4) for a,v in report["direction_fractions"].items()})
 print("Last interval:",report["windows"][-1])
 print("Maximum event coordinates:",report["max_deposition_coordinates_A"])
 if "geometry" in report:print("Geometry:",report["geometry"])
 print("Caution:",report["warning"])
 if args.json:
  if args.json.exists():p.error(f"Refusing to overwrite existing report: {args.json}")
  args.json.parent.mkdir(parents=True,exist_ok=True)
  args.json.write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n")
  print("Saved report:",args.json)
 return report
if __name__=="__main__":main()

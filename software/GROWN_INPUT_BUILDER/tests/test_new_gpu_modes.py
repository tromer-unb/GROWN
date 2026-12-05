#!/usr/bin/env python3
"""Tests for opt-in GPU/PBS, template-free and per-axis growth setup (no ML)."""
import csv,json,sys,tempfile,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent
B=HERE.parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(B))
sys.path.insert(0,str(ROOT/"tools"))
import grown_input as g
import analyze_growth

class Options(unittest.TestCase):
 def mkconfig(self,**overrides):
  base=json.loads((B/"examples"/"graphene_X.json").read_text())
  base.update(overrides)
  return base
 def test_cuda_pbs_script_and_template_mode(self):
  raw=self.mkconfig(backend="mace",backend_device="cuda",pbs_gpus=1,
                    pbs_walltime="12:30:00",site_mode="template")
  with tempfile.TemporaryDirectory() as td:
   raw["structure"]=str(B/"examples/graphene_C128_periodicY.cif")
   raw["run_directory"]=str(Path(td)/"new")
   case=Path(td)/"case.json"
   case.write_text(json.dumps(raw))
   g.generate(case)
   cmd=(Path(td)/"new"/"run.sh").read_text()
   pbs=(Path(td)/"new"/"job.pbs").read_text()
   self.assertIn("--backend-device cuda",cmd)
   self.assertIn("--site-mode template",cmd)
   self.assertIn("#PBS -l select=1:ncpus=1:ngpus=1:mem=16gb",pbs)
   self.assertIn("#PBS -l walltime=12:30:00",pbs)
 def test_random_mode_no_crystal_template(self):
  raw=self.mkconfig(site_mode="random",template=None,backend="mace",
   backend_device="cuda",pbs_gpus=1,events=20,surface_grid=[3,3],
   deposition_candidates=1,height_min_A=1.45,height_max_A=2.1)
  path=B/"examples/graphene_X.json"
  c,_=g.check_config(raw,path)
  geom=g.structure_validation(c)
  self.assertEqual(geom["atoms"],128)
  axes,warnings=g.advisor_validate(c)
  self.assertEqual(axes,[])
  self.assertIn("random-grid mode",warnings[0])
  command=g.generated_command(c,"input.cif","input.cif",g.ENGINE.name)
  self.assertIn("random",command)
  self.assertIn("--surface-grid",command)
  self.assertNotIn("--template-cif",command)
  self.assertNotIn("--template-extend-ncols",command)
  self.assertNotIn("--match-cell-to-template",command)
 def test_random_allows_new_species_not_in_seed(self):
  raw=self.mkconfig(site_mode="random",template=None,
                    deposition_species=["N"],impurities={})
  c,_=g.check_config(raw,B/"examples/graphene_X.json")
  g.structure_validation(c)
 def test_inactive_template_budget_rejected(self):
  with self.assertRaisesRegex(ValueError,"inactive axis"):
   g.check_config(self.mkconfig(template_extend_ncols_by_axis={"z":8}),
                  B/"examples/graphene_X.json")
 def test_independent_axis_budget_in_generated_command(self):
  raw=self.mkconfig(dimension="3d",growth_axis="xy",
  template_extend_ncols_by_axis={"x":64,"y":16})
  c,_=g.check_config(raw,B/"examples/graphene_X.json")
  cmd=g.generated_command(c,"seed.cif","template.cif",g.ENGINE.name)
  self.assertEqual(cmd[cmd.index("--template-extend-ncols-x")+1],"64")
  self.assertEqual(cmd[cmd.index("--template-extend-ncols-y")+1],"16")
  self.assertNotIn("--template-extend-ncols-z",cmd)
 def test_invalid_walltime_and_gpus(self):
  for val in ["overnight","8:99:00","02:15"]:
   with self.subTest(val=val):
    with self.assertRaisesRegex(ValueError,"pbs_walltime"):
     g.check_config(self.mkconfig(pbs_walltime=val),B/"examples/graphene_X.json")
  with self.assertRaisesRegex(ValueError,"requires backend_device"):
   g.check_config(self.mkconfig(pbs_gpus=1),B/"examples/graphene_X.json")
 def test_axially_distinct_template_counts(self):
  from mc_flux_corrigido_multiaxis_v4 import build_template_sites_multiaxis_from_cif
  f=str(ROOT/"examples/paper/graphite_ab/AB_C256_X.cif")
  kw=dict(cif_path=f,growth_axes=[0,2],pbc_override=[0,1,0],
    growth_direction="plus",column_tol=.2,allowed_site_species=["C"])
  a=build_template_sites_multiaxis_from_cif(**kw,extend_ncols=1)
  b=build_template_sites_multiaxis_from_cif(**kw,extend_ncols=1,
    extend_ncols_by_axis={"x":3,"z":1})
  self.assertGreater(len(b),len(a))
  self.assertGreater(float(b.positions[:,0].max()),float(a.positions[:,0].max()))
  self.assertAlmostEqual(float(b.positions[:,2].max()),float(a.positions[:,2].max()),places=2)
 def test_axis_log_report(self):
  with tempfile.TemporaryDirectory() as td:
   log=Path(td)/"growth_log.csv"
   with log.open("w",newline="") as f:
    w=csv.writer(f);w.writerow(["growth_axis","x_event_A","z_event_A"])
    w.writerows([["z",0,1],["z",0,2],["x",2,2],["x",3,2],["z",3,3]])
   r=analyze_growth.direction_report(log,2)
   self.assertEqual(r["accepted_events"],5)
   self.assertEqual(r["direction_counts"],{"x":2,"y":0,"z":3})
   self.assertEqual(r["windows"][1]["x"],2)
   self.assertEqual(r["max_deposition_coordinates_A"]["x"],3)
if __name__=="__main__":unittest.main(verbosity=2)

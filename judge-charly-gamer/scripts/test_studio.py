import copy
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from studio import AXES, brief_digest, gate, route

BASE = {"target": "web", "dimension": "2d", "intent": "build", "available": ["phaser","phaser4-core","playwright"]}
PLAN = b"Collect three coins using arrow keys, then touch the exit. Reset if time runs out."
GO = {"verdict":"GO","plan_sha256":hashlib.sha256(PLAN).hexdigest(),"brief_sha256":brief_digest(BASE),
      "axes":{k:{"assessment":"pass","evidence":"Fixture evidence (not a live game review)"} for k in AXES},
      "findings":[],"acceptance":["Three coin pickups unlock exit and restart clears coins."]}

class StudioTests(unittest.TestCase):
    def test_web_2d_specialist_and_qa(self):
        r=route(BASE)
        self.assertEqual((r["engine"],r["specialist"],r["state"]),("phaser","phaser4-core","ready-for-judge"))
        self.assertEqual(r["support"],[{"name":"playwright","available":True}])

    def test_web_3d_phase_minimal(self):
        r=route(dict(BASE,dimension="3d",features=["physics","pixel-vfx"],available=["three","threejs-game-director","rapier"]))
        self.assertEqual((r["engine"],r["specialist"]),("three","threejs-game-director"))
        self.assertEqual({x["name"]:x["available"] for x in r["support"]},{"playwright":False,"rapier":True})

    def test_t3_art_qa_support_requires_explicit_feature_and_available_tool(self):
        for feature in ("spine-animation", "spine-rig", "2d-art-qa", "vfx-png"):
            for available in (BASE["available"], BASE["available"] + ["t3-game-art-lab"]):
                r = route(dict(BASE, features=[feature], available=available))
                self.assertEqual(r["engine"], "phaser")
                self.assertEqual(r["state"], "ready-for-judge")
                self.assertFalse(r["executes"])
                self.assertEqual(r["support"].count({"name":"t3-game-art-lab","available":"t3-game-art-lab" in available}), 1)
        r = route(dict(BASE, dimension="3d", available=["three","t3-game-art-lab"]))
        self.assertNotIn("t3-game-art-lab", [x["name"] for x in r["support"]])
        r = route(dict(BASE, dimension="3d", features=["vfx-png","2d-art-qa"], available=["three","t3-game-art-lab"]))
        self.assertEqual(r["support"].count({"name":"t3-game-art-lab","available":True}), 1)

    def test_native_godot_prefer_one_bridge(self):
        r=route(dict(BASE,target="desktop",available=["godot","engine-guide","godot-ai"]))
        self.assertEqual((r["engine"],r["specialist"]),("godot","engine-guide"))

    def test_existing_unity_is_not_replaced(self):
        r=route(dict(BASE,target="mobile",existing_engine="unity",available=["unity"]))
        self.assertEqual(r["engine"],"unity")
        self.assertIsNotNone(r["fallback"])
        self.assertFalse(r["executes"])

    def test_unreal_required_offline(self):
        b=dict(BASE,target="desktop",dimension="3d",required_engine="unreal")
        self.assertEqual(route(b)["state"],"blocked")
        self.assertFalse(gate(b,PLAN,GO)["allowed"])

    def test_unreal_existing_verified(self):
        r=route(dict(BASE,target="desktop",dimension="3d",existing_engine="unreal",available=["unreal","unreal-mcp"]))
        self.assertEqual((r["engine"],r["specialist"]),("unreal","unreal-mcp"))

    def test_no_silent_migration(self):
        self.assertEqual(route(dict(BASE,existing_engine="godot",required_engine="unity"))["state"],"blocked")

    def test_unsupported_target_export(self):
        r=route(dict(BASE, target="console", available=["godot"]))
        self.assertEqual(r["state"],"blocked")
        self.assertTrue(any("Console" in reason for reason in r["blockers"]))

    def test_intent_default_and_review_cannot_build(self):
        for intent in ("review","plan"):
            b=dict(BASE,intent=intent)
            self.assertEqual(route(b)["state"],"plan-only")
            self.assertFalse(gate(b,PLAN,dict(GO,brief_sha256=brief_digest(b)))["allowed"])
        b={k:v for k,v in BASE.items() if k!="intent"}
        self.assertEqual(route(b)["intent"],"plan")

    def test_approved_plan_and_stale_plan(self):
        self.assertTrue(gate(BASE,PLAN,GO)["allowed"])
        self.assertFalse(gate(BASE,PLAN+b" Add online pvp.",GO)["allowed"])
        self.assertFalse(gate(dict(BASE,features=["music"]),PLAN,GO)["allowed"])

    def test_bad_plan_revise_and_stop(self):
        bad=b"Build a 100-player MMO soon. No game loop or budget yet."
        for verdict in ("REVISE","STOP"):
            receipt=copy.deepcopy(GO)
            receipt.update(verdict=verdict,plan_sha256=hashlib.sha256(bad).hexdigest())
            receipt["axes"]["slice"]={"assessment":"block","evidence":"100-player scope; no playable hypothesis"}
            receipt["findings"]=[{"priority":"critical","resolved":False}]
            self.assertFalse(gate(BASE,bad,receipt)["allowed"])

    def test_go_with_unresolved_risk_or_bad_shape_denied(self):
        for additions in ({"findings":[{"priority":"high","resolved":False}]},{"axes":[]},{"acceptance":[]},{"findings":[{"priority":"wrong","resolved":True}]}):
            self.assertFalse(gate(BASE,PLAN,dict(GO,**additions))["allowed"])

    def test_cli_exit_codes(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            (p/"b").write_text(json.dumps(BASE)); (p/"p").write_bytes(PLAN)
            for verdict,rc in (("GO",0),("STOP",1)):
                (p/"j").write_text(json.dumps(dict(GO,verdict=verdict)))
                x=subprocess.run([sys.executable,str(Path(__file__).with_name("studio.py")),"gate",p/"b",p/"p",p/"j"],capture_output=True)
                self.assertEqual(x.returncode,rc)
                self.assertEqual(json.loads(x.stdout)["allowed"],rc==0)

if __name__=="__main__":
    unittest.main()

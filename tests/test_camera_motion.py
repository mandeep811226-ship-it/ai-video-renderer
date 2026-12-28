import unittest
from scripts.camera_motion import camera_pose,camera_progress,transform_visual
class CameraMotionTests(unittest.TestCase):
 def test_stationary_before_after(self):
  c={"start":1,"duration":2,"from":{"x":0},"to":{"x":.2}}
  self.assertEqual(camera_pose(c,0),(0.0,0.0,1.0)); self.assertEqual(camera_pose(c,3),(.2,0.0,1.0))
 def test_smooth_midpoint(self):
  self.assertAlmostEqual(camera_progress(2,1,2),.5)
  self.assertAlmostEqual(camera_pose({"duration":2,"from":{},"to":{"x":.2}},1)[0],.1)
 def test_near_layer_moves_more(self):
  n=transform_visual({"x":.5,"depth":1},(.2,0,1)); f=transform_visual({"x":.5,"depth":5},(.2,0,1))
  self.assertGreater(abs(n["x"]-.5),abs(f["x"]-.5))
 def test_near_layer_scales_more(self):
  n=transform_visual({"x":.6,"size":.1,"depth":1},(0,0,1.5)); f=transform_visual({"x":.6,"size":.1,"depth":5},(0,0,1.5))
  self.assertGreater(n["size"],f["size"])
 def test_camera_transforms_both_route_endpoints(self):
  v=transform_visual({"x":.2,"y":.3,"x2":.8,"y2":.7,"depth":2},(.1,-.1,1.2))
  self.assertNotEqual(v["x"],.2); self.assertNotEqual(v["x2"],.8)
  self.assertNotEqual(v["y"],.3); self.assertNotEqual(v["y2"],.7)
 def test_rejects_incomplete_endpoint(self):
  with self.assertRaises(ValueError): transform_visual({"x":.2,"x2":.8,"depth":1},(0,0,1))
 def test_input_unchanged(self):
  v={"x":.4,"y":.6,"size":.1,"depth":2}; old=dict(v); transform_visual(v,(.1,.1,1.1)); self.assertEqual(v,old)
 def test_invalid_inputs(self):
  with self.assertRaises(ValueError): transform_visual({"depth":6},(0,0,1))
  with self.assertRaises(ValueError): camera_progress(1,0,0)
if __name__=="__main__": unittest.main()

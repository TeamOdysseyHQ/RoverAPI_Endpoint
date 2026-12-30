import unittest
from unittest.mock import Mock, patch

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.arm import encoder_joints
from app.ros.manager import RosbridgeManager

ANGLES = "/arm_encoder/joint_angles"
VALUES = "/arm_encoder/joint_values"
NAMES = ["base", "joint_5", "joint_3", "joint_4", "joint_2", "trigger", "joint_1"]


class ArmEncoderJointsTests(unittest.TestCase):
    def setUp(self):
        self.manager = object.__new__(RosbridgeManager)
        self.manager.__init__()
        self.manager.is_connected = True
        self.manager.client = Mock()
        self.topics = {}

        def topic(_client, name, message_type):
            self.topics[name] = Mock(message_type=message_type)
            return self.topics[name]

        for patcher in (
            patch("app.ros.manager.roslibpy.Topic", side_effect=topic),
            patch.object(encoder_joints, "ros_manager", self.manager),
        ):
            patcher.start()
            self.addCleanup(patcher.stop)
        app = FastAPI()
        app.include_router(encoder_joints.router, prefix="/api/arm")
        self.client = TestClient(app)

    def body(self, **changes):
        joints = [{"name": name, "angle": 90.0, "raw": 1024} for name in NAMES]
        joints[0].update(changes)
        return {"joints": joints}

    def post(self, body):
        return self.client.post("/api/arm/arm_encoder_joints", json=body)

    def message(self, topic):
        return self.topics[topic].publish.call_args.args[0]

    def test_publishes_angles_and_raw_values_by_name(self):
        self.assertEqual(self.post(self.body()).json(), {"success": True, "published": 7})
        self.assertEqual(set(self.topics), {ANGLES, VALUES})
        for topic, position in ((ANGLES, 90.0), (VALUES, 1024.0)):
            self.assertEqual(self.topics[topic].message_type, "sensor_msgs/JointState")
            self.assertEqual(self.message(topic)["name"], NAMES)
            self.assertEqual(self.message(topic)["position"], [position] * 7)

    def test_missing_encoder_is_left_out_of_both_topics(self):
        self.assertEqual(self.post(self.body(angle=None, raw=None)).json()["published"], 6)
        for topic in (ANGLES, VALUES):
            self.assertEqual(self.message(topic)["name"], NAMES[1:])
            self.assertEqual(len(self.message(topic)["position"]), 6)

    def test_a_new_mapping_needs_no_api_change(self):
        joints = [{"name": "elbow", "angle": 45.0, "raw": 512}, {"name": "wrist", "angle": 0, "raw": 0}]
        self.assertEqual(self.post({"joints": joints}).status_code, 200)
        self.assertEqual(self.message(ANGLES)["name"], ["elbow", "wrist"])

    def test_rejects_bad_readings(self):
        for body in (self.body(angle=360), self.body(raw=4096), self.body(raw=None),
                     self.body(name="joint_1"), self.body(name="a/b"), {"joints": []}):
            self.assertEqual(self.post(body).status_code, 422)
        self.assertEqual(self.topics, {})

    def test_reports_ros_disconnected(self):
        self.manager.is_connected = False
        self.assertEqual(self.post(self.body()).status_code, 503)


if __name__ == "__main__":
    unittest.main()

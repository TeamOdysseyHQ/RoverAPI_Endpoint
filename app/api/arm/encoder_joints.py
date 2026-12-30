"""Joint readings from the arm controller's encoders, forwarded by the dashboard."""

from typing import Annotated, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, model_validator

from app.ros.manager import ros_manager

router = APIRouter()


class EncoderJoint(BaseModel):
    """One encoder. Both values are null when it has no valid reading."""

    # Names come from the ENCODERS table in the arm controller firmware.
    name: Annotated[str, Field(pattern=r"^[A-Za-z0-9_]{1,32}$")]
    angle: Optional[Annotated[float, Field(ge=0, lt=360)]] = None  # degrees
    raw: Optional[Annotated[int, Field(ge=0, le=4095)]] = None  # 12-bit count

    @model_validator(mode="after")
    def both_or_neither(self):
        if (self.angle is None) != (self.raw is None):
            raise ValueError("angle and raw must both be set or both be null")
        return self


class EncoderJointsRequest(BaseModel):
    joints: Annotated[list[EncoderJoint], Field(min_length=1, max_length=16)]

    @model_validator(mode="after")
    def unique_names(self):
        names = [joint.name for joint in self.joints]
        if len(set(names)) != len(names):
            raise ValueError("joint names must be unique")
        return self


@router.post("/arm_encoder_joints")
async def publish_arm_encoder_joints(req: EncoderJointsRequest):
    """
    Publish the arm controller's encoder readings to ROS as sensor_msgs/JointState.

    - /arm_encoder/joint_angles: position holds degrees
    - /arm_encoder/joint_values: position holds raw counts, 0-4095

    Joints without a valid reading are left out of both messages. These are
    readings, not motor commands: the arm firmware listens to arm/target.
    """
    if not ros_manager.is_connected:
        raise HTTPException(
            status_code=503,
            detail="Not connected to ROS. Ensure rosbridge_server is running.",
        )

    valid = [joint for joint in req.joints if joint.raw is not None]
    success = ros_manager.publish_arm_encoder_joints(
        names=[joint.name for joint in valid],
        angles=[joint.angle for joint in valid],
        values=[joint.raw for joint in valid],
    )
    if not success:
        raise HTTPException(
            status_code=500, detail="Failed to publish arm encoder joints"
        )
    return {"success": True, "published": len(valid)}

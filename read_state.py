import time
from unitree_sdk2py.core.channel import ChannelSubscriber, ChannelFactoryInitialize
from unitree_sdk2py.idl.unitree_hg.msg.dds_ import LowState_

NOMBRES = ["left_shoulder_pitch", "left_shoulder_roll", "left_shoulder_yaw",
           "left_elbow", "left_wrist_roll", "left_wrist_pitch", "left_wrist_yaw"]

buf = {}
ChannelFactoryInitialize(1, "lo")
sub = ChannelSubscriber("rt/lowstate", LowState_)
sub.Init(lambda m: buf.__setitem__("m", m), 10)

print("esperando datos de rt/lowstate ...")
while True:
    time.sleep(0.3)
    m = buf.get("m")
    if m is None:
        continue
    print("\033[2J\033[H", end="")
    rpy = [round(v, 3) for v in m.imu_state.rpy]
    print(f"mode_machine={m.mode_machine}   IMU rpy={rpy}\n")
    print(f"{'idx':>3}  {'articulación':<22} {'q (rad)':>9} {'dq':>8} {'tau':>8}")
    for i, n in enumerate(NOMBRES, start=15):
        s = m.motor_state[i]
        print(f"{i:3d}  {n:<22} {s.q:+9.4f} {s.dq:+8.3f} {s.tau_est:+8.3f}")

import time
from unitree_sdk2py.core.channel import ChannelPublisher, ChannelSubscriber, ChannelFactoryInitialize
from unitree_sdk2py.idl.default import unitree_hg_msg_dds__LowCmd_
from unitree_sdk2py.idl.unitree_hg.msg.dds_ import LowCmd_, LowState_
from unitree_sdk2py.utils.crc import CRC

BRAZO_IZQ = list(range(15, 22))          # hombro, codo y muñeca izquierdos
KP, KD = 40.0, 1.0                       # ganancias oficiales para brazos
DT = 0.02                                # 50 Hz
MAX_DELTA = 0.5 * DT                     # límite de 0.5 rad/s

ARRIBA = {16: 1.57, 18: 1.57}            # shoulder_roll y elbow
ABAJO = {i: 0.0 for i in BRAZO_IZQ}

buf = {}
ChannelFactoryInitialize(1, "lo")
sub = ChannelSubscriber("rt/lowstate", LowState_)
sub.Init(lambda m: buf.__setitem__("m", m), 10)
pub = ChannelPublisher("rt/lowcmd", LowCmd_)
pub.Init()
crc = CRC()

print("esperando estado ...")
while "m" not in buf:
    time.sleep(0.1)

q = [buf["m"].motor_state[i].q for i in range(29)]   # arrancamos desde la pose actual
print("conectado, moviendo el brazo izquierdo. Ctrl+C para parar.\n")


def ir_a(pose, etiqueta, segundos=3.0):
    objetivo = list(q)
    for idx, val in pose.items():
        objetivo[idx] = val
    print(f"  -> {etiqueta}")
    for _ in range(int(segundos / DT)):
        cmd = unitree_hg_msg_dds__LowCmd_()
        cmd.mode_pr = 0
        cmd.mode_machine = buf["m"].mode_machine
        for i in range(29):
            mc = cmd.motor_cmd[i]
            mc.mode = 1
            if i in BRAZO_IZQ:
                delta = objetivo[i] - q[i]
                q[i] += max(-MAX_DELTA, min(MAX_DELTA, delta))   # rampa
                mc.q, mc.kp, mc.kd = q[i], KP, KD
            else:
                mc.q = mc.kp = mc.kd = 0.0
        cmd.crc = crc.Crc(cmd)
        pub.Write(cmd)
        time.sleep(DT)


try:
    while True:
        ir_a(ARRIBA, "brazo arriba")
        ir_a(ABAJO, "brazo abajo")
except KeyboardInterrupt:
    print("\nfin")

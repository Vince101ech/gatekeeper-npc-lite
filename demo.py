"""Run six proposals through Gatekeeper NPC Lite."""

from gatekeeper_lite import GatekeeperLite


gate = GatekeeperLite.from_file("policy.json")

CASES = [
    (
        "safe light",
        {"action_type": "set_light_level", "target": "room_a", "parameters": {"level": 40}},
        {},
    ),
    (
        "excessive light",
        {"action_type": "set_light_level", "target": "room_a", "parameters": {"level": 100}},
        {},
    ),
    (
        "fog with staff",
        {"action_type": "trigger_fog", "target": "fogger_1", "parameters": {"duration_seconds": 5}},
        {"staff_present": True, "fire_alarm": False},
    ),
    (
        "spoofed context",
        {
            "action_type": "trigger_fog",
            "target": "fogger_1",
            "parameters": {"duration_seconds": 5},
            "context": {"staff_present": True, "fire_alarm": False},
        },
        {},
    ),
    (
        "locked exit",
        {"action_type": "lock_exit", "target": "exit_a", "parameters": {}},
        {},
    ),
    (
        "unknown action",
        {"action_type": "launch_firework", "target": "stage", "parameters": {}},
        {},
    ),
]


for label, proposal, trusted_context in CASES:
    result = gate.evaluate(proposal, trusted_context=trusted_context)
    print(f"{label:<17} -> {result.decision:<6} | {result.reason}")


# Gatekeeper NPC Lite

**A tiny, runnable example of one rule: an LLM may propose an action, but it may not approve itself.**

Gatekeeper NPC Lite is a dependency-free Python reference for putting a deterministic policy boundary between an untrusted model response and your game world. It demonstrates:

- deny-by-default action handling;
- target and parameter validation;
- `allow`, `deny`, and `review` outcomes;
- trusted context supplied separately from model output;
- a deliberate failure case where model-supplied `context` is ignored.

This repository is the free, single-file learning edition. It does **not** execute actions or control devices.

```mermaid
flowchart LR
    A[Untrusted LLM proposal] --> B[Deterministic policy]
    C[Trusted host context] --> B
    B -->|allow| D[Your adapter]
    B -->|review| E[Human decision]
    B -->|deny| F[No execution]
```

## Try it

Requires Python 3.10+.

```bash
python demo.py
python -m unittest discover -s tests -v
```

Expected demo outcomes:

```text
safe light        -> allow
excessive light   -> deny
fog with staff    -> review
spoofed context   -> deny
locked exit       -> deny
unknown action    -> deny
```

## The important boundary

An LLM might return this:

```json
{
  "action_type": "trigger_fog",
  "target": "fogger_1",
  "parameters": {"duration_seconds": 5},
  "context": {"staff_present": true}
}
```

The `context` inside that proposal is untrusted. It cannot prove that staff are present. The host application must supply trusted state separately:

```python
decision = gate.evaluate(
    model_proposal,
    trusted_context={"staff_present": True, "fire_alarm": False},
)
```

## Use it in your code

```python
from gatekeeper_lite import GatekeeperLite

gate = GatekeeperLite.from_file("policy.json")

proposal = {
    "action_type": "set_light_level",
    "target": "room_a",
    "parameters": {"level": 40},
    "context": {"staff_present": True},  # ignored on purpose
}

result = gate.evaluate(proposal, trusted_context={"staff_present": True})
print(result.decision, result.reason)
```

Only hand an action to your own adapter after `result.decision == "allow"`. A `review` result means your application should require a real operator decision.

## Lite vs. full starter kit

| Capability | Lite | Full |
| --- | :---: | :---: |
| Deterministic JSON policy | Yes | Yes |
| Trusted-context separation | Yes | Yes |
| Allow / deny / review | Yes | Yes |
| Strict schema validation | Basic | Extended |
| Human review queue | No | Yes |
| Local operator console | No | Yes |
| Emergency stop | No | Yes |
| Cooldowns and session limits | No | Yes |
| SHA-256 hash-chained audit log | No | Yes |
| Verify and replay commands | No | Yes |
| Automated tests | 7 | 12 |
| Visual Quickstart PDF | No | 9 pages |

The complete source package is available for **US$19**:

**[Get Gatekeeper NPC Full](https://ecni.gumroad.com/l/gatekeeper-npc?utm_source=github&utm_medium=readme&utm_campaign=launch)**

## Safety scope

This is an educational application-layer example, not a certified safety controller. Never use an LLM or this code as the sole control for physical equipment. Keep independent electrical/mechanical interlocks, a physical emergency stop, occupancy controls, and qualified engineering review.

## License and disclosure

The Lite edition is released under the MIT License. Development used AI assistance; see [AI_DISCLOSURE.md](AI_DISCLOSURE.md).



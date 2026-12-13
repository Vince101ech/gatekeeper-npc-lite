# Security and safety scope

Gatekeeper NPC Lite is a teaching example. It does not provide authentication, durable state, operator authorization, hardware interlocks, or certified safety controls.

Do not connect this Lite edition directly to physical equipment. For any real-world installation:

- keep the model, authorization service, and controller in separate trust zones;
- derive trusted context from authenticated host state, sensors, or operator input;
- retain independent electrical and mechanical interlocks;
- provide a physical emergency stop;
- perform a hazard analysis and qualified engineering review;
- record decisions in durable append-only storage.

The paid full starter kit adds an application-layer review queue, emergency stop, cooldowns, limits, and tamper-evident audit logging, but it is still not a certified physical safety controller.


# Design

## Goal
Give any MCP client multimodal vision as a small set of well-scoped tools, without
coupling the tool contract to a specific model or provider.

## Layers
```
MCP client ─▶ server.py (FastMCP)  ─▶ tools.py  ─▶ VisionBackend (protocol)
                                                     ├─ MockVisionBackend  (offline)
                                                     └─ OpenRouterVisionBackend (any model)
```

- **`server.py`** — the only module that imports the `mcp` SDK. Registers each
  tool and picks a backend from the environment. Keeps the transport concern
  (stdio) separate from the logic.
- **`tools.py`** — pure functions over a `VisionBackend`. No SDK, no network.
  This is where the *behavior* lives, so it can be unit-tested in isolation.
- **`backends.py`** — the provider seam. `OpenRouterVisionBackend` speaks the
  OpenAI-compatible chat API with an `image_url` part, using only `urllib`
  (no `requests`/SDK). `MockVisionBackend` makes the whole thing runnable offline.

## Design principles
1. **Provider-agnostic by contract.** Tools depend on a `Protocol`, not a vendor.
   Swapping OpenRouter for a local model is a one-file change.
2. **Governed by default.** Every tool prompt carries an *abstain* instruction:
   the model must say "cannot determine from image" rather than fabricate. Vision
   models hallucinate confidently; the tool layer refuses to launder a guess into
   a fact.
3. **Offline-verifiable.** The mock backend + stdlib-only tools mean the logic
   runs and tests pass with zero installs — cheap to inspect, cheap to trust.
4. **Thin transport.** `server.py` is deliberately small; all real behavior is in
   `tools.py`, which is portable to any other interface (HTTP, CLI, a job).

## Extending
- **New capability:** add a function to `tools.py` and a matching `@mcp.tool()` in
  `server.py`.
- **New provider:** implement `VisionBackend.analyze(image_ref, instruction)`.
- **Structured output:** wrap a tool to parse the model reply into JSON and
  validate it before returning — the natural place to add evals/guardrails.

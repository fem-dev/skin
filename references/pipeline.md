# Pipeline and adapter contract

## Stages
brief → script → voice → alignment → shot plan → asset preparation → scene build → acting → preview → QA → final render → report.

Each stage consumes versioned inputs and writes outputs to a dedicated directory. A stage must be safe to rerun without corrupting source files.

## Adapters
- VoiceAdapter: generate/import speech and return audio path plus metadata.
- AlignmentAdapter: return word or phrase timestamps and confidence.
- AvatarAdapter: validate and convert supported avatar/skin formats.
- SceneAdapter: create/load environments, props, lighting and actors.
- AnimationAdapter: map performance cues to rig controls.
- RenderAdapter: render preview and final frames.
- MediaValidator: check streams, dimensions, duration, frame rate and decode errors.

Adapters report capabilities explicitly. A format is supported only when a real implementation and test exist.

## Timing
Use supplied voice as master. Convert absolute seconds to frames with Math.round(seconds * fps). Keep seconds as source-of-truth and derive each frame from absolute time, not accumulated rounded durations.

## Preview
Preview representative dialogue, facial changes, captions and transitions before final rendering. Preview and final must consume the same timeline and scene data.

## Failure reporting
Report stage, affected asset or ID, concise cause and actionable remediation. Never silently skip missing assets or replace a requested skin without approval.

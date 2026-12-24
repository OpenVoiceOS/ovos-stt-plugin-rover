# ovos-stt-plugin-rover documentation

<!-- agent-hint
covers: the reading order of the documentation pages
source: ovos_stt_plugin_rover/__init__.py, ovos_stt_plugin_rover/rover.py
generated: no
verify: python3 docs/check_examples.py
see: ../README.md
-->

Several STT plugins transcribe the same audio, and a vote on each word gives one transcript.

```mermaid
flowchart LR
    A[audio] --> B1[backend 1]
    A --> B2[backend 2]
    A --> B3[backend 3]
    B1 --> V[align and vote]
    B2 --> V
    B3 --> V
    V --> T[one transcript]
```

To install and configure the plugin, read the [README](../README.md#install).

| Page | What you get there |
| :--- | :--- |
| [Backends](backends.md) | What a backend receives, what happens when it fails, and the languages. |
| [How the transcripts combine](combination.md) | The alignment, the vote, the three algorithms and their limits. |
| [Use from Python](python.md) | The plugin class, and the vote on text without audio. |

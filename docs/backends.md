# Backends

<!-- agent-hint
covers: what a backend receives, failures, the time limit, start errors and languages
source: ovos_stt_plugin_rover/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: combination.md, ../README.md#configuration
-->

A backend is an STT plugin that this plugin loads and runs. This page tells you what a backend must do, and what you get when one fails.

## Which plugins work

`module` is the entry point name of an installed STT plugin. The plugin calls `execute(audio, language)` on each backend and uses the text that it returns.

A plugin with the `StreamingSTT` base class of ovos-plugin-manager gives no text here, unless it has its own `execute` method. The base method returns the text of an open stream, and this plugin opens no stream. For example, use `ovos-stt-plugin-vosk`, not `ovos-stt-plugin-vosk-streaming`.

You can use one module in two or more entries, each with its own `config`. Each entry makes its own instance.

## What a backend receives

A backend receives the `config` object of its entry, and nothing from the rest of the `stt` section. An entry without `config` gives the backend an empty object.

A backend also receives the language that the caller gives to `execute`. When the caller gives no language, the backend selects one. The `STT` base class takes it from the `lang` key of `config`, then from the session.

## Failures

The plugin runs the backends in threads, at most `workers` at the same time. It removes the spaces at the two ends of each transcript.

| Situation | Result |
| :--- | :--- |
| A backend is not installed, or does not load | The plugin logs an error and runs without it. |
| A backend raises an error for this audio | The plugin logs a warning and ignores it. |
| A backend returns empty text, or a value that is not text | The plugin ignores it. |
| No backend returns text | `execute` returns an empty string. |
| One backend returns text | `execute` returns that text, without a vote. |
| Two or more backends return text | `execute` returns the result of the [vote](combination.md). |

## Time limit

`timeout` is one limit in seconds for all backends together. A backend that waits for a free thread uses the same time.

When a backend does not end before the limit, `execute` raises `TimeoutError`. You get no transcript, although other backends gave one.

The limit does not make the call shorter. The error reaches the caller only after all backends end.

## Errors at start

The plugin raises `RuntimeError` at start for these problems in the `backends` list.

| Message | Cause |
| :--- | :--- |
| `ROVER STT requires at least one backend` | `backends` is missing or empty. |
| `Backend entry missing 'module' key` | An entry has no `module`. |
| `All backends failed to load` | No backend in the list loads. |

## Languages

The plugin has no language list of its own. `available_languages` is the set of language codes that all the backends declare.

- It reads the `stt.ovos-stt-plugin-rover.backends` list from the OVOS configuration. It does not read the `config` argument of the constructor.
- It compares the codes as text, so `en` and `en-US` do not match.
- It skips a backend that is not installed.
- When a backend declares `available_languages` as an instance `@property`, the call raises `TypeError`.

---
[← Prev](index.md) · [Home](index.md) · [Next →](combination.md)

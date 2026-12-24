# Use from Python

<!-- agent-hint
covers: the plugin class and the three vote classes
source: ovos_stt_plugin_rover/__init__.py, ovos_stt_plugin_rover/rover.py
generated: no
verify: python3 docs/check_examples.py
see: combination.md, ../README.md#example
-->

You can run the vote on text that you have, without audio or backends. You can also use the plugin class in your own program.

## Vote on text

```python
from ovos_stt_plugin_rover.rover import ROVER, WeightedROVER, IterativeROVER

hyps = ["turn on the light", "turn on the lights", "turn of the lights"]
print(ROVER().fit(hyps))
print(IterativeROVER().fit(hyps))
print(WeightedROVER(weights=[2.0, 1.0, 1.0]).fit(hyps))
```

`fit` takes a list of one or more strings and returns one string.

| Class | Constructor arguments |
| :--- | :--- |
| `ROVER` | `tokenizer`, `detokenizer`, `silent` |
| `WeightedROVER` | `weights`, and the arguments of `ROVER` as keyword arguments |
| `IterativeROVER` | the arguments of `ROVER` |

- `tokenizer` turns a string into a list of words. The default splits at white space.
- `detokenizer` turns the list of words into a string. The default joins with spaces.
- `silent` has no effect.

Here the order of `weights` and of `hyps` is yours, so each weight stays with its string. A string without a weight gets 1.0. The other [limits of wROVER](combination.md#limits-of-wrover) apply.

## Ignore letter case

The plugin configuration cannot change the tokenizer. In your own code, you can.

```python
from ovos_stt_plugin_rover.rover import ROVER

rover = ROVER(tokenizer=lambda text: text.lower().split())
print(rover.fit(["Turn on the light", "turn on the light", "turn on the lights"]))
```

## The plugin class

`ROVERSTT(config)` takes the content of the `stt.ovos-stt-plugin-rover` section as a dictionary. It loads all the backends at start.

`execute(audio, language=None)` takes an `AudioData` object and returns a string. The [README](../README.md#example) has a full example, and [Backends](backends.md) tells you about errors.

---
[← Prev](combination.md) · [Home](index.md)

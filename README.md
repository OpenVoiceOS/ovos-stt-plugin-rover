# ovos-stt-plugin-rover

<!-- agent-hint
covers: what the plugin does, how to install it, its mycroft.conf block and keys
source: ovos_stt_plugin_rover/__init__.py, ovos_stt_plugin_rover/rover.py, setup.py, requirements.txt
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) speech-to-text (STT) plugin runs several STT plugins on the same audio. It aligns their transcripts and takes a vote on each word. This method is ROVER (Fiscus 1997, section 2). Each utterance runs all the backend plugins, so it needs more compute and memory than one plugin.

## Install

```bash
uv pip install --prerelease=allow ovos-stt-plugin-rover numpy
```

Use `--prerelease=allow`, because the `algo` and `weight` keys exist only in prereleases. The plugin imports NumPy, but its package metadata does not require it ([issue #14](https://github.com/OpenVoiceOS/ovos-stt-plugin-rover/issues/14)). The command installs NumPy too.

Run the command in the environment that runs OpenVoiceOS. Install each backend plugin in the same environment. Then restart OpenVoiceOS.

## Configuration

The example below uses three backend plugins. Install them first.

```bash
uv pip install --prerelease=allow ovos-stt-plugin-vosk ovos-stt-plugin-fasterwhisper ovos-stt-plugin-wav2vec
```

Use `--prerelease=allow`, because the stable `ovos-stt-plugin-wav2vec` makes `available_languages` [raise an error](docs/backends.md#languages).

Then add this block to `mycroft.conf`:

```json
{
  "stt": {
    "module": "ovos-stt-plugin-rover",
    "ovos-stt-plugin-rover": {
      "algo": "ROVER",
      "timeout": 60,
      "backends": [
        {"module": "ovos-stt-plugin-vosk", "config": {}},
        {"module": "ovos-stt-plugin-fasterwhisper", "config": {}},
        {"module": "ovos-stt-plugin-wav2vec", "config": {}}
      ]
    }
  }
}
```

The keys go in the `stt.ovos-stt-plugin-rover` section.

| Key | Default | Effect |
| :--- | :--- | :--- |
| `backends` | required | The list of STT plugins to run. |
| `backends[].module` | required | The entry point name of an STT plugin. |
| `backends[].config` | `{}` | The configuration that this backend receives. |
| `backends[].weight` | `1.0` | The vote weight, for `wROVER` only. Read [its limits](docs/combination.md#limits-of-wrover) first. |
| `algo` | `ROVER` | `ROVER`, `wROVER` or `itROVER`. Letter case has no effect. Another value selects `ROVER`. |
| `timeout` | `10.0` | The time limit in seconds for all backends together. |
| `workers` | number of entries in `backends` | The maximum number of backends that run at the same time. |

Obey these rules:

- Put the settings of a backend in its `config` object. The plugin does not give a backend its own `stt.<module>` block.
- Set `timeout` above the time of your slowest backend. A backend that passes the limit makes the [whole call fail](docs/backends.md#time-limit). The example uses 60 seconds.
- Use three or more backends. With two backends and `ROVER`, each difference is a tie, and the longer word wins.

## Example

This code runs the plugin on an audio file. `speech.wav` is a recording of your own.

```python
from ovos_plugin_manager.utils.audio import AudioData
from ovos_stt_plugin_rover import ROVERSTT

stt = ROVERSTT(config={
    "timeout": 60,
    "backends": [
        {"module": "ovos-stt-plugin-vosk"},
        {"module": "ovos-stt-plugin-fasterwhisper"},
        {"module": "ovos-stt-plugin-wav2vec"},
    ],
})

audio = AudioData.from_file("speech.wav")
print(stt.execute(audio, language="en"))
```

The printed text is the transcript that the vote selects.

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Backends](docs/backends.md) | What a backend receives, what happens when it fails, and the languages. |
| [How the transcripts combine](docs/combination.md) | The alignment, the vote, the three algorithms and their limits. |
| [Use from Python](docs/python.md) | The plugin class, and the vote on text without audio. |
| [STT plugins, OVOS technical manual](https://openvoiceos.github.io/beta-technical-manual/stt-plugins/) | The other STT plugins and how to select one. |

## Credits

The vote method is ROVER. Reference: Fiscus, J. G. (1997). "A post-processing system to yield reduced word error rates: Recognizer Output Voting Error Reduction (ROVER)". Proc. IEEE ASRU Workshop, pp. 347-354. [doi:10.1109/ASRU.1997.659110](https://doi.org/10.1109/ASRU.1997.659110). The author's text is in the [NIST SCTK documentation](https://people.csail.mit.edu/joe/sctk-1.2/doc/rover/rover.htm).

## License

Apache-2.0. See [LICENSE](LICENSE).

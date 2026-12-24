# How the transcripts combine

<!-- agent-hint
covers: the alignment, the vote, the algo values and their limits
source: ovos_stt_plugin_rover/rover.py, ovos_stt_plugin_rover/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: backends.md, python.md
-->

The plugin combines two or more transcripts into one. This page tells you how it selects each word, and where the result can surprise you.

## ROVER

ROVER aligns the transcripts into one network of word positions, then takes a vote at each position (Fiscus 1997, section 2).

1. The plugin splits each transcript at white space. Two words match only when their text is the same, so letter case and punctuation count.
2. The first transcript is the base. The plugin adds each other transcript with a dynamic programming alignment, one at a time. A substitution or an inserted word costs 1, and a match costs 0.
3. A position holds each word that a transcript has there. It holds an empty entry for a transcript that has no word there. A missing word costs 1 at a position without an empty entry, and 0 at a position with one. Before the first word of the added transcript, it always costs 1.
4. At each position, the entry with the most votes wins. In a tie, the longer word wins. When the words have the same length, the word that sorts last by code point wins.
5. The plugin joins the winners with spaces.

The transcripts come in the order in which the backends end, not in the order of the `backends` list. The order of the alignment can change the result (Fiscus 1997, section 2.1).

The vote counts how often a word occurs (section 2.2.1). The plugin does not use word confidence, which the paper also describes (sections 2.2.2 and 2.2.3).

## Algorithms

The `algo` key selects one of three.

| `algo` | Class | Vote |
| :--- | :--- | :--- |
| `ROVER` | `ROVER` | Each transcript gives one vote for each of its words. |
| `wROVER` | `WeightedROVER` | Uses the `weight` of the backends. Read the limits below. |
| `itROVER` | `IterativeROVER` | Runs `ROVER`, then runs it again with the first result as an extra transcript in front. |

At start, the plugin writes `algorithm:` and the class name to the log.

## Limits of wROVER

The weights do not act as a trust level for each backend.

- The plugin keeps the weights in the order of the `backends` list, and the transcripts in the order in which the backends end. It pairs them by position, so a weight does not stay with its backend.
- A word gets the weight of the first transcript that puts it at a position. Each later transcript with the same word adds 1 vote, not its weight.
- A transcript with no word at a position adds 1 vote to the empty entry, not its weight. When a later transcript adds a position, the empty entry there starts with the sum of the earlier weights.

Do not use `weight` to prefer one backend in the plugin.

## Limits of all three

- `Lights` and `lights.` are different words from `lights`. A backend that writes capital letters or punctuation disagrees with a backend that does not.
- With two transcripts, each difference is a tie for `ROVER`. A word wins over an empty entry, and the longer of two words wins.
- When an empty entry wins, the result keeps an extra space at that position.
- The same audio can give a different result when the backends end in a different order.

## References

- Fiscus, J. G. (1997). "A post-processing system to yield reduced word error rates: Recognizer Output Voting Error Reduction (ROVER)". Proc. IEEE ASRU Workshop, pp. 347-354. [doi:10.1109/ASRU.1997.659110](https://doi.org/10.1109/ASRU.1997.659110).

---
[← Prev](backends.md) · [Home](index.md) · [Next →](python.md)

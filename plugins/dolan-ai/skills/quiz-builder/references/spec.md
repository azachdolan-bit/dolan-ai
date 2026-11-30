# The quiz spec

One JSON file per set of decks. `example-spec.json` is a complete fictional example on home bicycle tire care. Copy its shape, never its content.

| Key | Required | What it holds |
|---|---|---|
| `title` | yes | The set's title, for the host key |
| `seed` | yes | Any integer. Makes the placement reproducible. |
| `time_by_difficulty` | no | Seconds per level. Default easy 20, medium 20, hard 30. |
| `decks` | yes | `[{"name": "...", "questions": [...]}]`. The name becomes the file name. |

A question: `{"q": "stem", "o": ["two to four options"], "a": 0, "e": "why, in the source's words", "d": "easy|medium|hard", "src": "optional exact source phrase", "ref": "section heading and page", "time": optional seconds}`. Author the correct answer anywhere. The builder moves it.

A study-guide spec's multiple choice questions can be copied into a quiz spec as they are. Add `ref` and `d` where missing. Leave out its recall questions (`"type": "recall"`, no `o` or `a`). The builder refuses them.

When `src` is given, every word of the correct answer (less articles and joining words) appears in it. A numeric answer always carries `src`.

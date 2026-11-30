# The screen map

The screen map is the only authority for the simulator. It is a JSON file the user supplies or confirms, written from their own photos of the device's screens or from the device's manual. Every screen, line, key, and move in the simulator comes from it.

## Fields

| Field | Required | What it holds |
|---|---|---|
| `device` | yes | The device's name as the user calls it. It names the file: `<device> - simulator.html` |
| `source` | yes | The manual, guide, or photo set the map came from |
| `start` | yes | The id of the screen the device shows when idle |
| `keypad` | yes | Rows of keys, top to bottom, each `{"id": "...", "label": "..."}`. The label is printed on the key. Optional `"kbd"`: a computer key that presses it, such as `"Enter"`. Digit ids answer the digit keys by themselves |
| `screens` | yes | Screen id to screen. See below |
| `paths` | yes | The documented tasks guided mode walks. See below |
| `notes` | no | Lines for the page's fidelity notes: every place the map and the source differ, and every gap the user chose to leave |

A screen:

| Field | Required | What it holds |
|---|---|---|
| `display` | yes | The lines the screen shows, verbatim from the photo or the manual |
| `source` | yes | Where it came from: page and step, or photo number |
| `keys` | yes | Key id to the screen it leads to. Only moves the source documents. A key not listed does nothing |
| `events` | no | Something that happens without a key, as the source words it, to the screen it leads to: `{"cooking ends": "end"}`. The page shows it as a button, "When cooking ends" |
| `entry` | no | A screen that takes typed keys: `{"keys": ["0", "1"], "max": 4}`. Entry keys stay on the screen until `max` is reached. Add `"hint"` only when the source prints one, verbatim |

A path:

| Field | Required | What it holds |
|---|---|---|
| `id`, `name`, `source` | yes | A short id, the task name the user knows, and its page |
| `steps` | yes | In source order. Each `{"keys": [...], "say": "...", "expect": "<screen id>"}`. `say` is the source's step text verbatim. `keys` are the presses that step takes. A step that waits for an event uses `"event:<the event's words>"` as its key. `expect` is the screen the step ends on |

## Rules the gate enforces

- Every screen is reachable from `start`, and `start` is reachable from every screen. A screen with no documented way back is a dead end, and the user supplies the way back or the screen comes out.
- Every key a screen lists is on the keypad. Every target is a screen in the map.
- Every path replays from `start`, each step on a documented key, ending on its `expect` screen.
- With `--source`: every display line, entry hint, event, key label, and step text is found in the source as whole words, ignoring case and spacing. LOCK is not found inside CLOCK. The source is never the map itself, and never an image.

## Template

```json
{
  "device": "<device name>",
  "source": "<manual or photo set>",
  "start": "home",
  "keypad": [[{"id": "menu", "label": "<printed label>"}, {"id": "ok", "label": "<printed label>"}]],
  "screens": {
    "home": {"display": ["<line from the photo>"], "source": "<page or photo>", "keys": {"menu": "menu"}},
    "menu": {"display": ["<line>"], "source": "<page or photo>", "keys": {"ok": "home"}}
  },
  "paths": [
    {"id": "<task-id>", "name": "<task name>", "source": "<page>", "steps": [
      {"keys": ["menu"], "say": "<step text verbatim>", "expect": "menu"},
      {"keys": ["ok"], "say": "<step text verbatim>", "expect": "home"}
    ]}
  ],
  "notes": []
}
```

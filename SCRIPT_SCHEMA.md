# Ape With WiFi — Episode Script JSON Schema

Each chapter JSON file (`data/chapters/chapter_01.json` .. `chapter_10.json`) must be valid JSON with this structure:

```json
{
  "chapter_id": 1,
  "chapter_title": "Everyday Scams You Legally Fall For",
  "full_episode": {
    "ep_id": "EP01",
    "youtube_title": "9 Everyday Scams We All Pretend Are Normal (Animated)",
    "thumbnail_headline": "LEGAL ROBBERY?!",
    "thumbnail_sub": "9 SCAMS YOU PAY DAILY",
    "thumbnail_pose": "panic",
    "intro_beats": [
      {
        "speaker": "milo",
        "pose": "coffee_stare",
        "expression": "deadpan",
        "sfx": "pop",
        "visual": "title_card",
        "visual_data": {"headline": "LEGAL SCAMS 101", "sub": "Why your wallet cries daily"},
        "line": "Welcome to Ape With WiFi, where we ask why your three-hundred-thousand-year-old brain keeps losing arguments to a checkout iPad."
      },
      {
        "speaker": "grug",
        "pose": "caveman_buttons",
        "expression": "manic",
        "sfx": "buzz",
        "visual": "brain_meter",
        "visual_data": {"title": "CAVEMAN DEFENSE", "value": "2%", "label": "SHINY BUTTONS WIN"},
        "line": "Me see big green button on glowing rectangle, me press button! Why money gone?!"
      }
    ],
    "outro_beats": [
      {
        "speaker": "milo",
        "pose": "pointer",
        "expression": "smirk",
        "sfx": "ding",
        "visual": "vs_card",
        "visual_data": {"left": "YOUR WALLET", "right": "SUBSCRIBE FREE", "winner": "right"},
        "line": "If you survived all nine scams without checking your bank app in terror, hit subscribe. It is literally the only button left on the internet without a convenience fee."
      }
    ],
    "description": "Full SEO YouTube description...",
    "tags": ["animation", "comedy", "psychology", "scams", "ape with wifi"]
  },
  "shorts": [
    {
      "id": "S001",
      "chapter_id": 1,
      "day": 1,
      "slot": "09:00 EST",
      "title": "Why The iPad Tip Screen Feels Like A Hostage Situation #shorts",
      "hook_badge": "LEGAL ROBBERY #1",
      "palette": "crimson_alert",
      "description": "2-sentence punchy YouTube Shorts description + hashtags",
      "pinned_comment": "Engagement question that triggers 100+ comments",
      "tags": ["shorts", "animation", "funny", "psychology"],
      "beats": [
        {
          "speaker": "milo",
          "pose": "panic",
          "expression": "wide_shock",
          "sfx": "scratch",
          "visual": "ipad_tip",
          "visual_data": {"title": "ADD A TIP?", "opt1": "25%", "opt2": "40%", "opt3": "FIRSTBORN"},
          "line": "Because the moment a cashier spins that white iPad around and says 'it's just gonna ask you a quick question,' you are no longer buying a muffin—you are in a psychological hostage situation."
        }
      ]
    }
  ]
}
```

## Supported Enums (MUST ONLY USE THESE EXACT VALUES)

- **`speaker`**: `"milo"` | `"grug"` | `"chadwick"` | `"chloe"`
- **`palette`**: `"slate_teal"` | `"crimson_alert"` | `"amber_gold"` | `"emerald_money"` | `"violet_brain"` | `"cobalt_tech"`
- **`pose`**:
  - `"pointer"` (holding wooden pointer stick toward the board)
  - `"facepalm"` (hand slapped over face)
  - `"shrug"` (both palms up, confused/sarcastic)
  - `"panic"` (arms flailing up, sweat drops)
  - `"smug_glasses"` (wearing indoor sunglasses, finger guns)
  - `"caveman_buttons"` (standing behind control console with PANIC / DOPAMINE buttons)
  - `"coffee_stare"` (holding '#1 VICTIM' mug, thousand-yard stare)
  - `"mind_blown"` (hands on sides of head, sparks around skull)
  - `"skeptic_arms"` (arms crossed, leaning back)
- **`expression`**: `"deadpan"` | `"wide_shock"` | `"squint"` | `"manic"` | `"smirk"` | `"exhausted"` | `"angry"`
- **`sfx`**: `"pop"` | `"whoosh"` | `"thud"` | `"kaching"` | `"scratch"` | `"ding"` | `"slap"` | `"buzz"` | `"rimshot"`
- **`visual`** (and required `visual_data` keys):
  1. `"bar_chart"`: `{"title": "STR", "bars": [["LABEL1", 15], ["LABEL2", 95]]}` (2 to 3 bars, values 0-100)
  2. `"pie_chart"`: `{"title": "STR", "slices": [["LABEL1", 85], ["LABEL2", 15]]}` (2 to 3 slices summing to 100)
  3. `"receipt"`: `{"title": "RECEIPT", "items": [["Coffee", "$4"], ["Air Fee", "$9"], ["Guilt Tax", "$6"]], "total": "$19"}`
  4. `"ipad_tip"`: `{"title": "ADD A TIP?", "opt1": "25%", "opt2": "45%", "opt3": "75%"}`
  5. `"brain_meter"`: `{"title": "STR", "value": "94%", "label": "SUBTITLE"}`
  6. `"vs_card"`: `{"left": "THING A", "right": "THING B", "winner": "right"}` (`winner` is `"left"` or `"right"`)
  7. `"funnel"`: `{"title": "THE TRAP", "steps": ["STEP 1", "STEP 2", "BROKE"]}` (3 steps)
  8. `"timeline"`: `{"title": "EXPECTATION", "points": [["0m", "Hype"], ["5m", "Regret"], ["2h", "Panic"]]}`
  9. `"phone_alert"`: `{"app": "BANK APP", "header": "ALERT!", "body": "You spent $14 on water"}`
  10. `"price_tag"`: `{"old": "$20", "new": "$19.99", "caption": "BRAIN: IT'S FREE!"}`
  11. `"equation"`: `{"left": "TIRED", "op": "+", "right": "WIFI", "result": "3AM WIKIPEDIA"}`
  12. `"red_flag"`: `{"title": "RED FLAG #4", "quote": "\"We're like a family here\""}`
  13. `"title_card"`: `{"headline": "BIG TEXT", "sub": "Subtitle text"}`
  14. `"radar"`: `{"title": "SCAM RADAR", "blip": "99% DANGER"}`

## Critical Writing Rules for Every Short
1. **5 or 6 beats per Short**, total spoken word count **85 to 115 words** (~32 to 42 seconds at brisk comedic pacing).
2. **Multi-character banter**: Every Short MUST feature `milo` as the main host PLUS at least 1 or 2 cutaways to `grug` (his dumb caveman brain), `chadwick` (the sleazy marketer/boss/scammer), or `chloe` (the brutal realist/algorithm).
3. **Infinite-Loop Seam**: Beat 5/6 (the final beat) MUST end with a cliffhanger phrase like `"...which is the exact reason why..."` or `"...and before you know it, you're wondering why..."` that flows grammatically right back into Beat 1's opening sentence!
4. **Comedian-grade specificity**: NO generic filler ("Have you ever noticed..."). Use absurdly specific relatable details (e.g., "paying a $4.99 'digital processing convenience fee' so a computer can email a PDF to itself without pulling a hamstring").

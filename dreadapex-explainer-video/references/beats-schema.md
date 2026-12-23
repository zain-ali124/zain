# beats.json schema

```json
{
  "script": "full narration text (exact)",
  "settings": {"watermark": ""},
  "shapes": {
    "custom_item": {
      "body": [[1,0],[0.4,-0.4],[-0.8,0],[0.4,0.4]],
      "lines": [], "dots": [], "anchors": {"body": [0,0,0.6,0.4]}, "smooth": 2
    }
  },
  "beats": [
    {"id":"b1","scene":"STORY","from":"first words of beat","bg":"studio","params":{...}}
  ]
}
```
- `from`: first spoken words of the beat (omit on beat 1). Beat runs until the next beat's `from`.
- `bg`: `studio` (default) | `daylight` | `paper` | `city` | `lab` | `sunset` | `deep` | `midnight` | `river` | `data`.
- Cues (`*_cue`, `cue`, `talk_cue`): word/phrase in that beat's narration (`"fresh water"`, `"the#2"` = 2nd occurrence), or seconds after beat start.
- **Low-text discipline**: keep every text string 1–4 words; aim for ≤ 2 text labels per scene (≤ 10 words total per beat).

## Character spec (usable in `STORY`, `PROCESS`, `KEYWORD`, `SPLIT`, `ANATOMY`, `SCALE`, `STAT`)
```json
{
  "role": "scientist", "pose": "talk", "expr": "curious", "facing": "right",
  "x": 0.28, "y": 0.775, "height": 460, "cue": 0.1,
  "skin": "warm", "hair_style": "parted", "hair_color": "dark",
  "glasses": true, "beard": false, "move_to": [0.42, 0.775], "move_dur": 2.0,
  "talk_cue": "actually", "label": ""
}
```
- `role`: `casual|business|suit|scientist|doctor|tech|explorer|creator`
- `pose`: `idle|talk|walk|run|point|present|think|celebrate|work|worry`
- `expr`: `neutral|happy|focused|serious|surprised|worried|curious`

## Scenes and params
- **STORY** *(primary narrative scene)*: `title` (optional), `characters[{...}]`, `objects[{shape, x, y, size, color, accent, cue, anim:"float|bob|pulse|pop|enter", flip, label}]`, `connectors[{from:[x,y], to:[x,y], color, cue, kind:"arrow|dashed"}]`, `caption`, `caption_cue`, `caption_color`.
- **PROCESS** *(mechanisms / cause-effect)*: `title`, `steps[{shape, color, accent, cue, anim, label, character}]` (2–4 steps), `arrow_color`, `character` (optional guide).
- **KEYWORD** *(hero visual + concise headline)*: `icon{shape,x,y,size,color,cue}` and/or `character{...}`, `word`, `word_cue`, `size`, `color`, `pill`/`amber`, `strike`+`strike_cue`.
- **SPLIT** *(visual contrast)*: `title`, `left{title,icon,character,count,color,label,cue}`, `right{title,icon,character,color,label,cue}`, `barrier{label,cue,label_cue}`, `target{icon,label,cue}`.
- **SWARM** *(standout in a crowd)*: `icon`, `hero_icon`, `hero_color`, `count`, `word`, `word_cue`, `label`, `label_cue`, `swarm_cue`, `hero_cue`, `ring_cue`.
- **ANATOMY** *(diagram / callouts)*: `title`, `subject` (object/shape or `"character"` with `character` spec), `color`, `callouts[{text, anchor|at:[ux,uy,hw,hh], color, cue, side:"up|down"}]`, `inset{label, cue, kind:"teeth|zoom", anchor, count, serrated_cue, serrated_label, zoom}`.
- **SCALE** *(size / comparison)*: `character` (optional human scale), `tag`, `icon`, `value`, `unit`, `caps`, `value_cue`, `ruler_cue`, `count_from`, `scale_max`, `blocks[{label,from,to,color,cue,kind:"door|bar"}]`, `weight{value,unit,caps,cue,count_from,icon,icon_label,icon_cue}`.
- **STAT** *(count-up + visual proof)*: `icon` / `character`, `icon_color`, `icon_size`, `kicker`, `value`, `unit`, `prefix`, `suffix`, `value_cue`, `count_from`, `pill`, `pill_cue`, `pill_color`.
- **GRID** *(illustrated cards)*: `title`, `items[{label, shape, color, accent, cue}]` (≤ 8).

## Built-in Black-Outlined Animated Objects (`dx_objects.py`)
`shark`, `bull_shark`, `whale`, `fish`, `earth`/`globe`, `rocket`, `brain`, `dna`, `atom`, `gear`, `lightbulb`/`idea`, `heart`, `car`, `motorcycle`, `ship`/`boat`, `airplane`/`plane`, `laptop`, `phone`, `house`, `city`/`building`, `tree`, `clock`, `coin`/`money`, `chart`/`growth`, `book`, `shield`, `lock`, `magnifier`, `trophy`, `sun`, `cloud`, `mountain`, `microscope`, `megaphone`, `scale_balance`, `fire`.

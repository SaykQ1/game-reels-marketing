# The in-engine recorder: contract, design and pitfalls

`make.py` only needs frames: `raw/<shot>/f_00000.jpg …` at 1080x1920 and 30 fps. An optional `f_#####_ui.png`
(a transparent HUD layer) can sit beside each frame. How you produce them depends on the engine.

The Unity version that shipped Tidy Botanical's 30 reels is at
`Assets/_Game/Scripts/Trailer/` in that project (TrailerDirector, TrailerActs, TrailerCoop,
TrailerPartner, TrailerExtras) plus `Assets\_Game\Editor\Trailer\TrailerBridge.cs`. Read it as a worked example. Its
game-specific commands won't transfer, but the architecture will.

## Architecture that worked (Unity)

- **A file bridge.**
  - An editor script polls `Library/<X>/cmd.txt` every 0.5 s and writes a heartbeat to `status.txt` plus
    errors and `[Trailer]` lines to `log.txt`.
  - Its commands are `refresh` (compile), `play <args>`, `stop` and `build-partner`.
  - Claude drives the editor by writing that file, so no MCP is needed.
  - Back up the user's save before play and restore it after.
- **A director in Play mode** (editor-only, `#if UNITY_EDITOR`).
  - It starts a session: `fresh` (new mess), `save` or `complete`, optionally with a `coop` prefix.
  - Then it plays named shots from `shots.json`.
  - Each shot takes over the game camera, renders into a RenderTexture (so the HUD never shows), steps time with
    `Time.captureFramerate` and writes JPEGs on a worker thread.
- **Shot JSON fields.**
  - `keys` (pos/look/fov/roll, Catmull-Rom), or `fp` + `aim` for first-person takes.
  - `setup` commands, then `settle` seconds unrecorded, then timed `acts`.
  - `showPlayer` and `ui`.
  - `follow`: local, partner, both or visitor.
- **State commands.** Set a bed or structure's state instantly, or animate it step by step (planks, then nails, then
  soil, then plant, then grow). Also: finish an area, complete the whole game state, sweep the junk, teleport, walk,
  pick up, use, and choose a tool slot.
- **Co-op without a second human.**
  - A small dev build of the game joins the editor's host (`-autojoin 127.0.0.1 -trailerctl <file>
    -trailerrole builder|gardener`).
  - Commands reach it by appending to a control file (`p <cmd>`).
  - Use it whenever a shot needs a second player, or a character animating properly.
- **Survey.** A `survey` shot dumps the layout to JSON (beds, structures, stations and their positions) plus
  overview stills.

## Pitfalls we hit (check for each one in a new game)

1. **Portrait framing is narrow.** At 9:16 a vertical fov of 50° is only about 30° horizontal, so two characters
   2 m apart fall out of frame at 4 m away. Use `follow` (camera keys relative to the character's position at
   record time) instead of absolute coordinates, and keep subjects within about ±1 m of the frame centre at 3–4 m.
2. **The local player's body may not animate.** First-person games often show the local player as a headless or
   shadow copy. Put actions on the **partner** (a real remote body with full animation) and switch roles between
   runs (`role=gardener` makes the partner the Builder).
3. **Some actions have no animation** (e.g. sowing seeds). Pick a visible equivalent (watering with a can) for the
   shot and keep the voice line true.
4. **Stale layout data.** A survey from weeks ago placed a shelf 1.75 m from where it now stands. Re-run `survey`
   at the start of every campaign, and again after layout changes.
5. **Clip names lie.** A shot called "birdhouse" showed a greenhouse climber, and "greenhouse_in" showed junk
   clearing. Always look at a contact sheet.
6. **Enclosed spaces.** A bed "in the Kitchen Garden" was actually under the greenhouse plastic, so every frame was
   foggy. Check the top-down map.
7. **Random game events.** Neighbours stop at the fence and take photos at random. Add a recorder command to force
   the event through the game's own code (`visitor <x> photo`), then frame it with `follow: visitor`.
8. **Effects gated by global state.** The bins only pop when *all* clutter is gone, including junk inside beds, and
   tree leaves follow the garden's life value as it eases in. Set the whole state, then give it settle time.
9. **The HUD.**
   - A RenderTexture capture skips overlay UI. For a UI shot, switch the overlay canvases to Screen Space Camera
     on a separate camera with no post-processing.
   - URP drops clear-colour alpha, so **render the HUD twice, over black and over white, and compute alpha = 1 −
     (white − black)**.
   - The HUD contains player names. Composite only the needed region (`ui_keep` in make.py) and enlarge it so it
     reads on a phone.
10. **Helpers and ghosts.** Task bubbles, floating texts and see-through "where it goes" boards are hidden by
    default. Floating texts like "All tidy!" need `helpers on`; ghost boards need a separate `ghosts on`.
11. **Language.** Record with the game in English (the director sets it without saving the preference), so signs
    and toasts match the reel.
12. **File-sharing races** between the editor and the partner on control and status files cause IOExceptions that
    kill the run and leave the editor stuck in Play. Wrap all reads and writes in try/retry.
13. **A stuck editor** ("already playing"). Send `stop`, kill leftover partner processes and retry. Detect it in the
    wait loop rather than sitting through a long timeout.
14. **Fog and lighting.** A fresh game state looks dusty and the complete state looks warm. Choose the state for
    the story beat.
15. **Crowds spread out.** The game's own cheering crowd takes random spots along 20 m of fence, and a 9:16 frame
    holds about 2.5 m of it. Add a recorder command that stages the group for the frame (`party <x> <n> [spacing]`:
    two staggered rows, shoulder to shoulder), then shoot it from several angles in one run (wide, low, close,
    side) so the reel can cut between them.
16. **Record for the idea, never the other way round.** A reel cut from leftover clips was rejected ("fikirler çok
    kötü… stokta olan kliple yaptın"). Decide the idea first, let the user pick it, then open the engine and record
    it. If the engine is closed, open it; don't fall back on old footage.

## Workflow per reel

1. Write its shots into `shots.json`. Group them by run type: fresh solo, co-op with roles A/B, co-op with roles B/A,
   complete, lobby.
2. Record the runs. Make a contact sheet (7 frames per shot) and look at it.
3. Re-shoot anything weak: a character cropped or out of frame, an action not visible, the wrong place, onions only,
   or an empty frame.
4. Write `days/day_NN.json`, render, check a 1 fps strip, then open the mp4 for the user.

# TEX MASCOT ANIMATION SYSTEM — MASTER IMPROVEMENT SPECIFICATION

**Project:** Tex 2D Mascot Animation & Video Production System  
**Goal:** Upgrade the existing animation/video project into a professional, scalable 2D cartoon production pipeline.  
**Target video duration:** 5–10 minutes  
**Production frequency:** Regular / repeatable production  
**Primary priority:** Character consistency, animation quality, visual storytelling, production efficiency  
**Quality target:** Professional YouTube cartoon / explainer / storytelling quality  
**Instruction for AI coding agent:** Inspect the existing project, implement the improvements directly, test them, and provide working results. Do not stop at writing a plan.

---

# 1. PROJECT GOAL

We already have an existing mascot character named **Tex** and an existing video output.

The current result is a good starting point:

- Tex has a recognizable character design.
- The character has a cowboy hat, red scarf, sheriff badge, brown outfit, and recognizable facial features.
- The character has multiple poses.
- The video already includes storytelling, dialogue, action scenes, reactions, and transitions between character states.
- The current visual style is cute, cartoon-like, and suitable for entertaining or educational storytelling.

However, the animation currently feels closer to a collection of character poses with limited movement than a fully animated cartoon.

The task is to significantly improve the current system while preserving the existing Tex character identity.

## Primary objective

Transform the existing project from a pose-based animation workflow into a reusable, high-quality 2D animation production system.

The new system should support:

- Smooth character animation.
- Consistent character appearance across all scenes.
- Character rigging and reusable animation actions.
- Natural idle animations.
- Walking, running, jumping, falling, sitting, pointing, reacting, and other actions.
- Facial expressions and eye animations.
- Dialogue lip-sync.
- Body movement and secondary animation.
- Camera movement.
- Cinematic composition.
- Visual effects.
- Animated typography.
- Backgrounds and props.
- Reusable scene templates.
- Automated or semi-automated video production.
- Efficient production of videos between 5 and 10 minutes.

Do not simply make the character move more frequently.

The goal is to create animation that feels intentional, expressive, polished, entertaining, and professionally directed.

---

# 2. FIRST STEP — ANALYZE THE EXISTING PROJECT

Before modifying files, inspect the entire existing project.

Identify:

- Project architecture.
- Frameworks and libraries.
- Rendering engine.
- Animation engine.
- Video editing/rendering pipeline.
- Character asset structure.
- Existing character illustrations.
- Existing animation sequences.
- Existing scene definitions.
- Existing scripts.
- Existing transitions.
- Existing audio workflow.
- Existing subtitle/dialogue workflow.
- Existing rendering settings.
- Existing asset generation workflow.
- Existing technical limitations.

Analyze the current video output and compare it against professional 2D cartoon animation standards.

Create an internal assessment of:

1. What currently works.
2. What should be preserved.
3. What is visually weak.
4. What is technically limiting the animation.
5. What can be improved without recreating assets.
6. What requires asset reconstruction or rigging.
7. What can be automated.
8. What should remain manually art-directed.

## Important

Do not destroy or unnecessarily rewrite existing functionality.

Preserve the current working project as much as possible.

Before making major changes:

- Create a backup or use version control.
- Document the current architecture.
- Identify dependencies.
- Identify existing reusable components.
- Determine the safest upgrade path.

Do not blindly replace the entire project with a new implementation.

---

# 3. CURRENT VIDEO QUALITY ASSESSMENT

Use the provided existing video as a reference for the current state of the project.

The current result has several strengths:

- Character identity is recognizable.
- Character design is visually appealing.
- Color palette is cohesive.
- Expressions communicate basic emotions.
- Storytelling is understandable.
- Different poses create a sense of narrative progression.
- The character works well as a mascot for dialogue-driven videos.

However, the following weaknesses should be addressed.

## 3.1 Animation feels pose-based

The character changes between poses, but the transition between poses sometimes feels abrupt.

Improve:

- Motion continuity.
- Intermediate animation frames.
- Transition timing.
- Acceleration and deceleration.
- Anticipation.
- Follow-through.
- Weight.
- Momentum.
- Recovery.

## 3.2 Limited secondary animation

Parts of the character should not remain completely static while the main body moves.

Add secondary motion to:

- Hat.
- Scarf.
- Ears, if applicable.
- Hair.
- Arms.
- Hands.
- Clothing.
- Accessories.
- Tail, if present in the character design.
- Objects held by the character.

Secondary motion should be subtle and consistent with the character's physical movement.

## 3.3 Dialogue scenes feel static

When Tex is speaking, the character should not remain frozen.

Add:

- Mouth animation.
- Eye movement.
- Blinking.
- Head movement.
- Body breathing.
- Gesture animation.
- Emotion changes.
- Small hand movements.
- Facial reactions during pauses.

## 3.4 Action scenes need stronger impact

Actions such as shooting, falling, jumping, reacting, or getting surprised should have more visual impact.

Add:

- Anticipation.
- Fast action.
- Follow-through.
- Impact frames.
- Camera shake.
- Motion trails when appropriate.
- Dust.
- Particles.
- Sound effect synchronization.
- Recovery animation.

---

# 4. TEX CHARACTER CONSISTENCY — CRITICAL REQUIREMENT

Tex is the primary character.

The system must preserve Tex's identity across:

- Every frame.
- Every scene.
- Every animation.
- Every expression.
- Every camera angle.
- Every video.
- Every future production.

## Do not redesign Tex unnecessarily.

Preserve the original:

- Head shape.
- Facial proportions.
- Eye style.
- Eye spacing.
- Hat.
- Scarf.
- Badge.
- Outfit.
- Main colors.
- Body proportions.
- Character silhouette.
- Recognizable design features.

Avoid character drift.

Tex must not randomly change:

- Hat shape.
- Hat size.
- Eye color.
- Facial structure.
- Badge design.
- Outfit.
- Body proportions.
- Color palette.
- Line thickness.
- Overall art style.

## Establish a Character Master

Create a centralized Tex character definition.

It should contain:

- Character reference assets.
- Color palette.
- Proportions.
- Facial geometry.
- Eye geometry.
- Mouth system.
- Outfit components.
- Accessories.
- Default pose.
- Expression definitions.
- Animation rig.
- Rig constraints.
- Animation presets.
- Rendering rules.

If the existing assets are suitable, reuse them.

If the existing character is currently composed of flattened images, determine the best method to separate it into animation-ready layers while preserving its original appearance.

Do not generate a completely different Tex as a replacement.

---

# 5. CHARACTER RIGGING SYSTEM

Build or improve a reusable 2D character rig.

The exact implementation must be based on the existing project technology.

The rig should ideally support independent control of the following components.

## 5.1 Head rig

- Head rotation.
- Head tilt.
- Head translation.
- Head squash/stretch.
- Facial expression.
- Eye direction.
- Eyebrow movement.
- Mouth movement.
- Blink.
- Hat movement.

## 5.2 Body rig

- Torso rotation.
- Torso lean.
- Body bounce.
- Body squash/stretch.
- Breathing.
- Body sway.
- Weight shifting.

## 5.3 Arm rig

Each arm should support:

- Shoulder rotation.
- Upper arm movement.
- Elbow movement.
- Forearm movement.
- Wrist movement.
- Hand pose.
- Gesture animation.
- Reach.
- Pointing.
- Holding props.
- Swinging.
- Recoil.

## 5.4 Leg rig

Each leg should support:

- Hip movement.
- Knee bending.
- Foot movement.
- Foot rotation.
- Walking.
- Running.
- Jumping.
- Landing.
- Sitting.
- Falling.
- Recovery.

## 5.5 Accessories

Support independent animation for:

- Hat.
- Scarf.
- Badge.
- Belt.
- Props.
- Weapons or other story objects, when applicable.

Accessories should move with the character but may also have independent secondary animation.

## 5.6 Rig hierarchy

Recommended conceptual structure:

```text
Tex
├── Root
│   ├── Body
│   │   ├── Torso
│   │   ├── Chest
│   │   ├── Belt
│   │   └── Badge
│   │
│   ├── HeadPivot
│   │   ├── Head
│   │   ├── Hat
│   │   ├── Eyes
│   │   │   ├── EyeLeft
│   │   │   └── EyeRight
│   │   ├── Eyebrows
│   │   ├── Mouth
│   │   └── FacialExpressions
│   │
│   ├── ArmLeft
│   │   ├── UpperArm
│   │   ├── Elbow
│   │   ├── Forearm
│   │   └── Hand
│   │
│   ├── ArmRight
│   │   ├── UpperArm
│   │   ├── Elbow
│   │   ├── Forearm
│   │   └── Hand
│   │
│   ├── LegLeft
│   │   ├── Thigh
│   │   ├── Knee
│   │   └── Foot
│   │
│   ├── LegRight
│   │   ├── Thigh
│   │   ├── Knee
│   │   └── Foot
│   │
│   └── Props
```

This is a conceptual hierarchy.

Adapt it to the existing project instead of blindly copying it.

## Rig quality requirements

- Smooth rotations.
- No unnatural joint deformation.
- No disconnected body parts.
- No visible gaps between body segments.
- No unexpected overlapping.
- No clipping.
- No sudden changes in scale.
- Correct pivot points.
- Correct movement direction.
- Proper attachment of accessories.
- Stable character silhouette.

---

# 6. FACIAL ANIMATION SYSTEM

The face is one of the most important parts of Tex's animation.

Implement a reusable facial animation system.

## 6.1 Expression library

Create reusable expressions such as:

```text
NORMAL
HAPPY
SMILE
LAUGH
ANGRY
SHOCKED
SCARED
SAD
CONFUSED
SUSPICIOUS
DETERMINED
TIRED
EMBARRASSED
EXCITED
DISAPPOINTED
PAIN
RELIEF
```

Each expression should ideally control a combination of:

- Eyebrows.
- Eyes.
- Eye direction.
- Eyelids.
- Mouth.
- Head angle.
- Optional body pose.

Expressions should transition smoothly where appropriate.

Avoid instantly switching between unrelated facial expressions unless the scene intentionally uses a comedic snap reaction.

## 6.2 Eye animation

Implement:

- Natural blinking.
- Random blinking with configurable timing.
- Forced blinking.
- Double blink.
- Slow blink.
- Eye direction.
- Look left.
- Look right.
- Look up.
- Look down.
- Eye widening.
- Squinting.
- Sleepy eyes.
- Focused eyes.

Eye movement should be coordinated with dialogue and storytelling.

## 6.3 Eyebrows

Support:

- Neutral.
- Raised.
- Lowered.
- Angry.
- Worried.
- Curious.
- Asymmetrical.
- Surprise.

## 6.4 Mouth animation

Build a reusable mouth system.

At minimum:

```text
REST
CLOSED
OPEN_SMALL
OPEN_MEDIUM
OPEN_LARGE
SMILE
GRIN
FROWN
LAUGH
SHOCK
```

For lip-sync, add phoneme or viseme-based shapes if the current audio workflow allows.

Recommended mouth shapes:

```text
REST
A
E
I
O
U
M
F_V
L
W
```

Do not make the mouth simply open and close at a constant frequency.

Mouth animation should follow the speech audio or speech timing.

---

# 7. LIP-SYNC SYSTEM

Implement dialogue-driven mouth animation.

The ideal workflow:

```text
Dialogue Script
      ↓
Voice Audio
      ↓
Audio Analysis / Phoneme Timing
      ↓
Lip-Sync Timeline
      ↓
Mouth Animation
      ↓
Character Animation
      ↓
Final Video
```

## Requirements

- Synchronize mouth movement with dialogue.
- Support voice pauses.
- Avoid mouth movement during silence.
- Support multiple mouth shapes.
- Support emotional dialogue.
- Support different speaking speeds.
- Support short and long sentences.
- Avoid excessive mouth movement.
- Keep facial expressions active during speech.

## If automatic phoneme recognition is available

Use it to generate initial lip-sync data.

Allow manual corrections.

## If phoneme recognition is not available

Implement a practical alternative using:

- Audio amplitude.
- Speech activity detection.
- Word timing.
- Basic mouth shape mapping.
- Manual timing overrides.

Audio amplitude alone should not be considered a full phoneme lip-sync solution.

## Lip-sync configuration

Make the system configurable:

```json
{
  "enabled": true,
  "mode": "phoneme",
  "fallbackMode": "audioAmplitude",
  "idleMouth": "rest",
  "mouthTransition": "smooth",
  "silenceThreshold": 0.03,
  "manualOverride": true
}
```

Adapt this configuration to the existing technology.

---

# 8. IDLE ANIMATION SYSTEM

Tex should never look completely lifeless during scenes where he is not performing a major action.

Create reusable idle animations.

## Standard idle

Possible components:

- Breathing.
- Small torso movement.
- Head sway.
- Eye blink.
- Eye tracking.
- Small arm movement.
- Scarf movement.
- Slight weight shift.

## Idle variants

```text
IDLE_NORMAL
IDLE_HAPPY
IDLE_CURIOUS
IDLE_NERVOUS
IDLE_TIRED
IDLE_ANGRY
IDLE_CONFIDENT
IDLE_WAITING
IDLE_LISTENING
IDLE_THINKING
```

Each idle should be subtle.

Avoid continuous exaggerated motion.

## Idle animation quality

The animation should:

- Loop smoothly.
- Avoid visible reset points.
- Have a natural rhythm.
- Avoid mechanical movement.
- Use different phases for different body parts.
- Include occasional variation.
- Avoid excessive movement during dialogue.
- Adapt to character emotion.

---

# 9. ACTION ANIMATION LIBRARY

Create reusable animation actions.

The system should support actions that can be triggered by scene data.

## Basic actions

```text
IDLE
WALK
RUN
TURN
LOOK
POINT
WAVE
TALK
LISTEN
THINK
NOD
SHAKE_HEAD
SHRUG
RAISE_HAND
LOWER_HAND
```

## Advanced actions

```text
JUMP
LAND
FALL
SIT
STAND_UP
SLIDE
DODGE
REACT
SURPRISE
CELEBRATE
LAUGH
CRY
PANIC
FIGHT
PUNCH
KICK
SHOOT
RECOIL
```

Only implement actions appropriate to Tex's existing character and video content.

## Action quality

Every action should be divided into animation phases.

Example:

### Jump

```text
1. Preparation
2. Compression
3. Takeoff
4. Ascending
5. Apex
6. Descending
7. Landing
8. Recovery
```

### Fall

```text
1. Loss of balance
2. Reaction
3. Falling
4. Impact
5. Compression
6. Secondary motion
7. Recovery or final pose
```

### Shooting

```text
1. Aim
2. Anticipation
3. Trigger action
4. Recoil
5. Follow-through
6. Recovery
```

### Surprise

```text
1. Normal pose
2. Recognition
3. Eyes widen
4. Brows raise
5. Body reacts
6. Optional recoil
7. Hold reaction
```

---

# 10. ANIMATION PRINCIPLES

Apply professional animation principles.

## 10.1 Timing

Different actions should have different timing.

Do not use the same speed for every movement.

Use:

- Fast reaction.
- Slow anticipation.
- Quick impact.
- Smooth recovery.
- Slow emotional movement.
- Snappy comedic movement.

## 10.2 Spacing

Movement should not have constant linear spacing unless intentionally required.

Use easing functions.

Recommended:

- Ease in.
- Ease out.
- Ease in/out.
- Smoothstep.
- Cubic Bézier.
- Custom animation curves.

## 10.3 Anticipation

Before major actions, prepare the movement.

Examples:

- Before jumping, compress the body.
- Before running, lean forward.
- Before pointing, move the shoulder first.
- Before falling, shift balance.
- Before shooting, establish aim.

## 10.4 Follow-through

Body parts should not stop at the same time.

Examples:

- Scarf continues moving.
- Hat slightly shifts.
- Arm settles.
- Head moves after body.
- Hand follows arm movement.
- Props follow momentum.

## 10.5 Overlapping action

Different body parts should have different animation timing.

Avoid moving the entire character as a single rigid object.

## 10.6 Squash and stretch

Use carefully.

Apply to:

- Jumping.
- Landing.
- Impact.
- Reaction.
- Comedic actions.

Preserve Tex's character proportions and identity.

## 10.7 Weight

Character movement should communicate weight.

Examples:

- Landing should feel heavy.
- Running should feel energetic.
- Sitting should compress the body.
- Falling should have momentum.
- Turning should involve body rotation.

---

# 11. WALK AND RUN CYCLES

Create high-quality reusable walk and run cycles.

## Walk cycle

Support:

- Contact.
- Down.
- Passing.
- Up.
- Opposite contact.
- Opposite down.
- Opposite passing.
- Opposite up.

Include:

- Arm swing.
- Head movement.
- Body bounce.
- Foot movement.
- Leg movement.
- Scarf secondary motion.
- Eye and facial expression.

## Run cycle

Running should be different from walking.

Include:

- Larger stride.
- Stronger lean.
- Increased body bounce.
- Faster arm movement.
- Greater secondary motion.
- More dynamic spacing.

## Requirements

- Seamless loop.
- No visible foot sliding where possible.
- Correct contact timing.
- Consistent character proportions.
- Multiple speeds.
- Direction changes.

---

# 12. CAMERA AND CINEMATIC SYSTEM

Improve the camera system.

Support:

- Static camera.
- Zoom in.
- Zoom out.
- Pan.
- Tracking.
- Follow character.
- Camera shake.
- Focus on character.
- Focus on prop.
- Reframing.
- Scene transitions.

## Camera movement presets

```text
STATIC
SLOW_PUSH_IN
SLOW_PULL_OUT
PAN_LEFT
PAN_RIGHT
FOLLOW
QUICK_ZOOM
REACTION_ZOOM
IMPACT_SHAKE
COMEDIC_SHAKE
```

## Camera requirements

- Avoid excessive movement.
- Keep dialogue readable.
- Do not crop important character features.
- Avoid accidental clipping.
- Maintain composition.
- Use camera movement to emphasize storytelling.
- Use small zooms for reactions.
- Use camera shake only for impacts or strong actions.

---

# 13. VISUAL EFFECTS SYSTEM

Create reusable visual effects.

## Recommended effects

```text
DUST
SMOKE
SPARKS
STARS
SPEED_LINES
IMPACT
MUZZLE_FLASH
EXPLOSION
HEARTS
SWEAT
QUESTION_MARK
EXCLAMATION_MARK
SHOCK_LINES
CONFUSION_SPIRAL
```

## Effect requirements

- Reusable.
- Configurable.
- Lightweight.
- Proper timing.
- Appropriate scale.
- Appropriate colors.
- Scene-aware.
- Easy to trigger from action events.

Effects should enhance the story.

Do not add effects merely to make the scene visually noisy.

## Impact example

```text
Action
    ↓
Impact Frame
    ↓
Camera Shake
    ↓
Particles
    ↓
Visual Effect
    ↓
Recovery
```

---

# 14. BACKGROUND AND ENVIRONMENT SYSTEM

The current video relies heavily on simple backgrounds.

Develop a reusable background system.

Support:

- Solid color.
- Gradient.
- Illustrated background.
- Environment.
- Indoor scene.
- Outdoor scene.
- Western town.
- Office.
- Road.
- Classroom.
- Landscape.
- Abstract background.
- Scene-specific backgrounds.

## Background requirements

- Maintain Tex's art style.
- Use consistent color palette.
- Avoid visual clutter.
- Avoid distracting from the character.
- Support foreground and background layers.
- Support depth where appropriate.
- Support parallax.
- Support lighting variations.

## Layered background concept

```text
Scene
├── Background
├── Far Layer
├── Mid Layer
├── Foreground
├── Character
├── Props
├── Effects
├── Text
└── Camera
```

Do not force complex backgrounds into scenes where a simple background works better.

---

# 15. PROP SYSTEM

Create reusable props.

Examples:

- Gun.
- Badge.
- Hat.
- Phone.
- Notebook.
- Magnifying glass.
- Sign.
- Box.
- Bottle.
- Tool.
- Chair.
- Table.
- Vehicle.
- Door.

Props should:

- Have consistent design.
- Be reusable.
- Support movement.
- Support attachment to character.
- Support independent animation.
- Support scene interaction.

## Interaction examples

```text
Tex picks up prop.
Tex holds prop.
Tex points at prop.
Tex drops prop.
Tex throws prop.
Tex reacts to prop.
Prop moves independently.
Prop falls.
Prop impacts.
```

Props should not float or detach unnaturally.

---

# 16. DIALOGUE AND STORYTELLING SYSTEM

Create a structured scene and dialogue workflow.

The animation system should understand:

- Who is speaking.
- What is being said.
- Emotional tone.
- Character action.
- Character expression.
- Camera movement.
- Scene context.
- Timing.
- Audio.
- Effects.

## Example scene structure

```json
{
  "sceneId": "scene_001",
  "duration": 6.5,
  "background": "western_town",
  "camera": {
    "preset": "slow_push_in"
  },
  "character": {
    "id": "tex",
    "position": "left",
    "animation": "idle_confident",
    "expression": "confident"
  },
  "dialogue": {
    "speaker": "tex",
    "text": "Stop right there!",
    "emotion": "angry",
    "audio": "dialogue_001.wav",
    "lipSync": true
  },
  "effects": [
    {
      "type": "exclamation",
      "trigger": "dialogue_start"
    }
  ]
}
```

Adapt the schema to the existing project.

## Scene sequencing

Support:

- Scene duration.
- Dialogue timing.
- Action timing.
- Transition timing.
- Character state.
- Expression.
- Camera.
- Background.
- Props.
- Effects.
- Audio.
- Subtitle.
- Lip-sync data.

The scene system should make it possible to modify a scene without rewriting the entire animation.

---

# 17. SCENE TEMPLATES

Create reusable templates.

## Template A — Dialogue

```text
Character on one side
Dialogue on opposite side
Subtle idle animation
Lip-sync
Small camera movement
```

## Template B — Full character

```text
Character centered
Full body visible
Action-focused
Background supports scene
```

## Template C — Reaction

```text
Close-up
Expression emphasis
Quick zoom
Reaction text
Optional camera shake
```

## Template D — Action

```text
Dynamic pose
Camera movement
Visual effects
Impact
Follow-through
```

## Template E — Explainer

```text
Character
Diagram
Object
Labels
Animated highlights
```

## Template F — Story scene

```text
Background
Character interaction
Props
Camera
Dialogue
Character actions
```

## Template G — Comedic scene

```text
Anticipation
Unexpected action
Reaction
Visual gag
Pause
Follow-up
```

## Template H — Emotional scene

```text
Slower animation
Camera push
Facial expression
Reduced visual clutter
Longer hold
```

---

# 18. TYPOGRAPHY AND TEXT ANIMATION

Improve dialogue text and on-screen typography.

Support different text styles:

```text
DIALOGUE
NARRATION
IMPORTANT
SHOUT
WHISPER
REACTION
SFX
TITLE
SUBTITLE
```

## Text animation presets

```text
FADE_IN
POP_IN
BOUNCE
SLIDE_IN
TYPEWRITER
SHAKE
SCALE
WORD_HIGHLIGHT
CHARACTER_HIGHLIGHT
```

## Requirements

- Readable.
- Consistent.
- Responsive to video resolution.
- Appropriate font sizes.
- Proper contrast.
- Proper safe margins.
- Avoid overlapping character.
- Avoid covering important action.
- Support multilingual text.
- Support Vietnamese text correctly.

## Vietnamese typography

Ensure:

- Vietnamese Unicode support.
- Correct diacritics.
- No missing characters.
- No incorrect font substitutions.
- No text clipping.
- Proper line breaks.
- Correct word spacing.

---

# 19. AUDIO SYSTEM

Improve the audio workflow.

Support:

- Dialogue.
- Narration.
- Background music.
- Sound effects.
- Scene ambience.
- Action sounds.
- Transition sounds.

## Audio synchronization

The audio and animation should be synchronized.

Examples:

```text
Dialogue starts
    → Mouth begins lip-sync

Impact sound
    → Impact animation

Footstep
    → Foot contacts ground

Gunshot sound
    → Recoil + muzzle flash

Scene transition
    → Transition sound
```

## Audio requirements

- Avoid clipping.
- Avoid excessive volume changes.
- Balance dialogue and music.
- Dialogue must remain understandable.
- Effects must not overpower dialogue.
- Support fades.
- Support audio timing.

---

# 20. ANIMATION STATE MACHINE

Implement a reusable character state system.

Example:

```text
IDLE
  ├── TALK
  ├── WALK
  ├── RUN
  ├── THINK
  ├── REACT
  └── ACTION

TALK
  ├── IDLE
  ├── GESTURE
  ├── REACT
  └── ACTION

WALK
  ├── IDLE
  ├── RUN
  ├── TURN
  └── ACTION

ACTION
  ├── RECOVERY
  ├── REACT
  └── IDLE
```

State transitions should:

- Be predictable.
- Be smooth where appropriate.
- Support interruption.
- Support action priority.
- Support emotion.
- Support timing.

Avoid conflicting animations.

For example, the system should not simultaneously:

- Run a walk cycle.
- Perform a falling animation.
- Perform a speaking gesture.
- Apply a full-body reaction.

Unless those animations are intentionally layered.

---

# 21. ANIMATION LAYERING

Where supported, implement animation layers.

Recommended layers:

```text
Layer 1: Base Body
Layer 2: Locomotion
Layer 3: Action
Layer 4: Upper Body Gesture
Layer 5: Facial Expression
Layer 6: Lip-Sync
Layer 7: Secondary Motion
Layer 8: Effects
```

Layer priority should be configurable.

Examples:

- Walk animation + dialogue.
- Idle + blink.
- Run + facial expression.
- Action + camera.
- Body animation + lip-sync.
- Gesture + dialogue.

Do not let animation layers cause:

- Unnatural body deformation.
- Conflicting joint movements.
- Animation jitter.
- Incorrect proportions.

---

# 22. MOTION QUALITY AND FRAME RATE

Use the existing rendering technology and optimize it appropriately.

Recommended output:

- 1920 × 1080.
- 16:9.
- 24 FPS or 30 FPS output.
- Smooth animation.
- High-quality antialiasing.
- Consistent rendering.
- Clean edges.
- No flickering.
- No inconsistent frame timing.

The internal animation frame rate may be different if the current engine uses interpolation.

Do not automatically increase FPS if the underlying animation remains poor.

Animation quality is more important than merely rendering more frames.

---

# 23. CHARACTER ART QUALITY

Improve the quality of Tex's existing artwork only where necessary.

Potential improvements:

- Cleaner contours.
- Better line consistency.
- Better color separation.
- More natural proportions.
- Better facial readability.
- Improved hands.
- Improved joints.
- Better accessory placement.
- Better shading.
- Improved silhouette.
- Better separation of character parts.

Do not add unnecessary photorealistic shading.

Maintain the original cartoon style.

## Style consistency

All new assets must match:

- Existing line weight.
- Color palette.
- Character proportions.
- Facial style.
- Rendering style.
- Overall art direction.

Avoid mixing:

- Vector style with inconsistent raster style.
- Different illustration styles.
- Different outline thicknesses.
- Different facial designs.
- Random AI-generated character variations.

---

# 24. AUTOMATION AND PRODUCTION WORKFLOW

The system should be easy to use for repeated video production.

The ideal workflow:

```text
1. Prepare Story / Script
        ↓
2. Generate or Prepare Dialogue
        ↓
3. Prepare Audio
        ↓
4. Create Scene Structure
        ↓
5. Assign Tex Animation
        ↓
6. Assign Expressions
        ↓
7. Generate Lip-Sync
        ↓
8. Assign Backgrounds / Props
        ↓
9. Assign Camera
        ↓
10. Add Effects
        ↓
11. Preview
        ↓
12. Render
        ↓
13. Review
        ↓
14. Final Export
```

Automate repetitive tasks where possible.

Do not automate art direction so aggressively that the output becomes generic.

The system should allow manual overrides.

---

# 25. PREVIEW AND RENDERING WORKFLOW

Create an efficient preview workflow.

The user should be able to:

- Preview a single scene.
- Preview a selected animation.
- Preview the entire timeline.
- Render a low-resolution preview.
- Render the final video.
- Preview lip-sync.
- Preview character expressions.
- Preview transitions.
- Preview camera movement.

## Rendering modes

```text
PREVIEW
DRAFT
FINAL
```

### Preview

- Fast.
- Lower resolution.
- Minimal effects.
- Useful for timing.

### Draft

- Medium quality.
- Good for animation review.

### Final

- Full resolution.
- High-quality rendering.
- Full effects.
- Correct audio.
- Correct frame rate.

---

# 26. ASSET MANAGEMENT

Create a structured asset system.

Recommended organization:

```text
assets/
├── characters/
│   └── tex/
│       ├── master/
│       ├── rig/
│       ├── faces/
│       ├── expressions/
│       ├── mouth/
│       ├── poses/
│       ├── animations/
│       └── props/
│
├── backgrounds/
│   ├── western/
│   ├── indoor/
│   ├── outdoor/
│   └── abstract/
│
├── effects/
│   ├── particles/
│   ├── impact/
│   ├── smoke/
│   └── motion/
│
├── audio/
│   ├── dialogue/
│   ├── music/
│   ├── sfx/
│   └── ambience/
│
├── fonts/
│
└── scenes/
```

Adapt the structure to the current repository.

Avoid duplicating assets unnecessarily.

Maintain a centralized asset registry where appropriate.

---

# 27. PERFORMANCE OPTIMIZATION

The system must remain usable during regular production.

Optimize:

- Asset loading.
- Rendering.
- Animation calculations.
- Memory usage.
- Timeline preview.
- Audio synchronization.
- Video encoding.
- Effect rendering.
- Scene transitions.

Avoid:

- Recreating assets every frame.
- Unnecessary image generation.
- Excessive full-resolution rendering during preview.
- Memory leaks.
- Unnecessary CPU/GPU usage.
- Unoptimized large images.
- Redundant rendering.
- Excessive animation complexity.

Implement caching where appropriate.

---

# 28. QUALITY CONTROL

Create a review checklist.

Every completed scene should be checked for:

## Character

- [ ] Tex identity preserved.
- [ ] Character proportions consistent.
- [ ] Character colors consistent.
- [ ] No unexpected redesign.
- [ ] No broken joints.
- [ ] No disconnected body parts.
- [ ] No clipping.
- [ ] No overlapping errors.

## Animation

- [ ] Smooth transitions.
- [ ] Appropriate timing.
- [ ] Natural easing.
- [ ] Anticipation.
- [ ] Follow-through.
- [ ] Secondary motion.
- [ ] No jitter.
- [ ] No flicker.
- [ ] No unwanted motion.
- [ ] No abrupt animation reset.

## Facial animation

- [ ] Expression readable.
- [ ] Eyes move naturally.
- [ ] Blinking is natural.
- [ ] Lip-sync is synchronized.
- [ ] Mouth does not move during inappropriate silence.
- [ ] Emotion matches dialogue.

## Camera

- [ ] Composition correct.
- [ ] Character not unintentionally cropped.
- [ ] Text remains readable.
- [ ] Camera movement is intentional.
- [ ] No unnecessary shake.

## Visual effects

- [ ] Effects support the action.
- [ ] Effects are properly timed.
- [ ] Effects are not excessive.
- [ ] Effects do not obscure important information.

## Audio

- [ ] Dialogue understandable.
- [ ] Audio synchronized.
- [ ] Music balanced.
- [ ] SFX appropriate.
- [ ] No clipping.

## Final render

- [ ] Correct resolution.
- [ ] Correct aspect ratio.
- [ ] Correct frame rate.
- [ ] Correct duration.
- [ ] Correct audio.
- [ ] No corrupted frames.
- [ ] No rendering errors.

---

# 29. IMPLEMENTATION PHASES

Implement the project in phases.

Do not spend the entire task producing a report.

## Phase 1 — Audit and stabilization

- Inspect existing project.
- Identify the current animation architecture.
- Identify major problems.
- Preserve existing functionality.
- Fix existing rendering issues.
- Establish baseline quality.

Deliverable:

A working project with a documented upgrade path.

## Phase 2 — Character consistency and rig

- Create Tex character master.
- Separate reusable character components if required.
- Implement or improve rig.
- Fix pivots.
- Fix deformation.
- Preserve character design.

Deliverable:

A reusable Tex rig.

## Phase 3 — Facial animation

- Expressions.
- Eye animation.
- Blinking.
- Eyebrows.
- Mouth shapes.
- Head movement.
- Emotion transitions.

Deliverable:

A complete facial animation system.

## Phase 4 — Idle animation

- Breathing.
- Body sway.
- Eye movement.
- Blinking.
- Head motion.
- Secondary motion.

Deliverable:

Multiple seamless idle animations.

## Phase 5 — Action library

Implement and test:

- Walk.
- Run.
- Turn.
- Jump.
- Land.
- Point.
- Wave.
- Think.
- Nod.
- Shake head.
- Fall.
- Sit.
- Stand up.
- React.
- Laugh.
- Cry.
- Surprise.
- Recoil.
- Other actions appropriate to Tex.

Deliverable:

Reusable animation presets.

## Phase 6 — Lip-sync

- Audio integration.
- Speech timing.
- Mouth shapes.
- Automatic lip-sync.
- Manual correction.
- Emotion-aware dialogue.

Deliverable:

Working lip-sync pipeline.

## Phase 7 — Camera and effects

- Camera presets.
- Zoom.
- Pan.
- Tracking.
- Shake.
- Particles.
- Impact effects.
- Reaction effects.

Deliverable:

Cinematic animation tools.

## Phase 8 — Scene templates

Create reusable:

- Dialogue scenes.
- Action scenes.
- Reaction scenes.
- Explainer scenes.
- Story scenes.
- Comedic scenes.
- Emotional scenes.

Deliverable:

Reusable production templates.

## Phase 9 — Production automation

- Scene data workflow.
- Asset management.
- Dialogue workflow.
- Preview.
- Render.
- Quality checks.
- Automation.

Deliverable:

Efficient repeatable production pipeline.

## Phase 10 — Final quality upgrade

Review the output.

Compare:

- Before.
- After.
- Animation smoothness.
- Character consistency.
- Lip-sync.
- Scene quality.
- Visual storytelling.
- Production speed.

Fix remaining issues.

Deliverable:

Production-ready animation system.

---

# 30. TEST SCENES REQUIRED

Do not consider the project complete until the system has been tested using several scenes.

## Test 1 — Idle

Tex stands and waits.

Required:

- Breathing.
- Blink.
- Eye movement.
- Small head motion.
- Secondary animation.

## Test 2 — Dialogue

Tex speaks for several seconds.

Required:

- Lip-sync.
- Eye movement.
- Expression.
- Small gestures.
- Body movement.

## Test 3 — Walking

Tex walks across the screen.

Required:

- Walk cycle.
- Arm movement.
- Leg movement.
- Body bounce.
- Foot contact.
- Secondary animation.

## Test 4 — Reaction

Tex reacts to an unexpected event.

Required:

- Anticipation.
- Eyes widen.
- Expression changes.
- Body reaction.
- Optional camera zoom.

## Test 5 — Action

Tex performs an action.

Required:

- Preparation.
- Action.
- Impact.
- Follow-through.
- Recovery.

## Test 6 — Fall

Tex loses balance and falls.

Required:

- Balance shift.
- Falling movement.
- Impact.
- Compression.
- Secondary movement.
- Final pose.

## Test 7 — Scene transition

Transition between two scenes.

Required:

- No character identity changes.
- Smooth camera or transition.
- No frame flickering.
- No audio discontinuity.

---

# 31. ACCEPTANCE CRITERIA

The project is considered successfully upgraded only if the following conditions are met.

## Character

- Tex remains visually consistent.
- Existing identity is preserved.
- Reusable rig exists.
- Character parts animate correctly.

## Animation

- Movement is smoother than the current version.
- Animation does not rely exclusively on static pose changes.
- Transitions contain meaningful intermediate movement.
- Actions have anticipation and follow-through.
- Idle animation exists.
- Secondary motion exists.
- Walking and running are reusable.
- Action animations can be reused across scenes.

## Facial animation

- Expression library exists.
- Blink system works.
- Eye direction works.
- Mouth animation works.
- Lip-sync works or has a documented practical fallback.
- Facial expressions correspond to dialogue.

## Scene system

- Scene templates exist.
- Character animation can be controlled by scene data.
- Camera movement is configurable.
- Backgrounds can be reused.
- Props can be reused.
- Effects can be reused.

## Production

- Preview workflow works.
- Rendering works.
- Existing production workflow is not broken.
- Performance is acceptable.
- Project is maintainable.
- New scenes can be produced efficiently.

---

# 32. TECHNICAL IMPLEMENTATION RULES

1. Use the existing project architecture wherever reasonable.
2. Do not introduce unnecessary dependencies.
3. Do not rewrite the entire project without a clear technical reason.
4. Maintain modular code.
5. Use reusable components.
6. Avoid hardcoded animation values scattered across files.
7. Centralize character configuration.
8. Centralize animation presets.
9. Centralize expressions.
10. Centralize scene configuration.
11. Use meaningful naming.
12. Add documentation for new systems.
13. Add error handling.
14. Test critical functionality.
15. Avoid fake implementations.
16. Avoid placeholders presented as completed features.
17. Do not claim a feature works unless it has been tested.
18. Fix errors discovered during implementation.
19. Keep existing features working.
20. Prefer production-ready solutions over quick visual hacks.

---

# 33. WHAT NOT TO DO

Do not:

- Redesign Tex randomly.
- Change Tex's identity.
- Replace the existing character with a different AI-generated character.
- Create random character variants.
- Use a different art style in every scene.
- Add excessive effects.
- Add unnecessary camera shake.
- Make all animations fast.
- Make all animations slow.
- Use linear movement everywhere.
- Use constant body bounce.
- Use random movements without storytelling purpose.
- Use lip-sync that is unrelated to audio.
- Use static poses for entire dialogue scenes.
- Create fake functionality.
- Build a complicated architecture without practical benefits.
- Add dependencies without justification.
- Rewrite working components unnecessarily.
- Stop after creating a proposal.
- Stop after creating documentation.
- Stop after creating mockups.

The goal is to implement improvements and verify them.

---

# 34. FINAL DELIVERABLES

At the end of implementation, provide:

## A. Project audit

- Current architecture.
- Existing limitations.
- Improvements implemented.

## B. Tex character system

- Character master.
- Rig.
- Expressions.
- Facial animation.
- Accessories.

## C. Animation library

- Idle.
- Walk.
- Run.
- Dialogue.
- Reactions.
- Actions.
- Other implemented animation presets.

## D. Lip-sync system

- How it works.
- Supported workflow.
- Automatic functionality.
- Manual correction workflow.

## E. Camera system

- Available presets.
- How to control them.

## F. Visual effects

- Available effects.
- How to trigger them.

## G. Scene templates

- Available templates.
- How to create a scene.
- How to reuse a scene.

## H. Production workflow

A practical step-by-step guide for producing the next video.

## I. Testing

- What was tested.
- Test results.
- Remaining bugs.
- Remaining limitations.

## J. Before-and-after comparison

Compare the original video with the improved version.

Explain improvements in:

- Character consistency.
- Motion.
- Facial expressions.
- Lip-sync.
- Camera.
- Visual storytelling.
- Overall quality.

---

# 35. AGENT EXECUTION INSTRUCTIONS

You are not only an advisor.

You are the implementation agent responsible for improving the existing project.

Your task:

1. Inspect the existing repository.
2. Inspect the current video output.
3. Understand the current workflow.
4. Identify the most important weaknesses.
5. Prioritize the upgrades.
6. Implement improvements directly.
7. Test the implementation.
8. Render sample scenes.
9. Inspect rendered results.
10. Fix visible problems.
11. Continue iterating until the acceptance criteria are met as much as reasonably possible.

Do not stop after the initial audit.

Do not stop after producing a roadmap.

Do not stop after implementing the first feature.

Do not consider code written to be code successfully working.

Render and inspect actual output wherever the project permits.

If a feature cannot be implemented due to a technical limitation:

- Explain the exact limitation.
- Implement the best practical alternative.
- Avoid pretending that the feature is complete.

## Prioritization

If the project is large, prioritize the following:

**Priority 1**

- Preserve Tex's identity.
- Improve animation continuity.
- Build reusable character rig.
- Improve facial expressions.
- Implement natural idle animation.

**Priority 2**

- Implement lip-sync.
- Improve action animation.
- Improve dialogue animation.
- Add secondary motion.

**Priority 3**

- Camera system.
- Effects.
- Backgrounds.
- Props.
- Typography.
- Scene templates.

**Priority 4**

- Production automation.
- Rendering optimization.
- Quality control.
- Advanced workflow tools.

However, do not simply implement Priority 1 and stop. Continue through the remaining priorities as far as the existing project and available resources allow.

---

# 36. FINAL QUALITY TARGET

The final Tex animation should feel like a real cartoon character, not a static illustration moving between poses.

Tex should:

- Feel alive when standing.
- Feel natural when speaking.
- Express emotions clearly.
- Move with weight.
- React convincingly.
- Perform actions smoothly.
- Maintain consistent identity.
- Interact with props.
- Interact with the environment.
- Have secondary motion.
- Have meaningful facial animation.
- Have synchronized mouth movement.
- Work in different scenes.
- Be reusable across future videos.

The video should have:

- Strong visual storytelling.
- Professional pacing.
- Smooth animation.
- Clear character acting.
- Consistent art direction.
- Good composition.
- Readable text.
- Appropriate effects.
- Proper audio synchronization.
- Efficient production workflow.

The most important objective is not to add more effects or more movement.

The most important objective is to make **Tex feel like a living, expressive, consistent, professionally animated character**, while making the production process faster, more reusable, and scalable for regular 5–10 minute videos.

**Start by auditing the existing project and current video. Then implement the improvements directly, test them, render samples, inspect the results, and iterate.**

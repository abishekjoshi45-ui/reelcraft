# Editing and visual recipes

Adapted from the creator-supplied Resellmandu Reel skill.

## 1. Build the edit from the new recording

1. Inspect orientation, duration, sound, frame rate, hard cuts and framing. Listen through once and transcribe internally in the spoken language. Recheck names, currency, amounts and negations against visible evidence. Ask only when an essential ambiguity cannot be resolved. Leave uncertain details out of the graphics.
2. Mark phrase starts, emphasis, demonstrations, pauses, pointing gestures and the final action. If silent, use visible actions and source text. Avoid invented narration. Preserve the language and script, including natural English product names in Nepali or Hindi speech. Keep vowel marks and conjuncts together.
3. Write a short, faithful on-screen phrase per idea. Prefer two to six words, at most two main lines. Reveal the answer when the speaker says it. Replace the previous thought cleanly. Allow quiet gaps for reactions. Use one strong animation per beat, usually every 1.2–2.7 seconds. Avoid forcing an ad structure on a story.
4. Open with a recognizable visual in the first 0.15 seconds. Set up a problem, show the change and end on the actual payoff. Use a button only if the speaker requests an action. Never carry the example’s seller, offer, product, price or scarcity into unrelated footage. Keep dates, numbers, promises and payment names faithful to the source.
5. Place graphics over clear space below the chin. Check each shot. Lift or lower the group as the presenter moves. Preserve meaningful hand gestures and existing captions. For landscape footage, use a clean portrait crop only when all key subjects fit. Otherwise keep the whole picture with padding. The bundled renderer supports 9:16 only; for alternate ratios use a suitable host renderer or explain the limit.

## 2. Motion graphics skill

Work on a 1080 × 1920 canvas. Keep the face and upper 42% clear. Center the first graphic around y=1150 and the supporting line around y=1380. Keep important content inside x=95–965 and above y=1555. Reserve extra space on the right for platform controls. Use crisp vector shapes, consistent rounded geometry and subtle shadows. Redraw icons from primitives. Only use a logo or branded design when relevant to the source.

| Element | Treatment |
| --- | --- |
| Type | Mukta ExtraBold for Devanagari, Inter Display ExtraBold for Latin, Barlow Condensed Bold for short product titles. Use Noto Sans Devanagari Bold, Inter Bold or DejaVu Sans Bold as local alternatives. Shape complete words. |
| Color | White #FFFFFF for context, gold #FFE161 for the key idea, red #FF2444 for interruption or action, mint #6FF5B3 for confirmation. Fade the lower frame toward #060712. |
| Entrance | Rise 45–105 px in 0.33 s. Use quartic ease-out for position. Scale from 82% through a small overshoot to 100% in 0.36 s. Fade in over 0.09 s. |
| Exit | Fade over 0.12–0.16 s and lift 36 px. Keep the last payoff visible to the final frame. Avoid crossfading two lines through one another. |
| Camera | Use a 2–5% push on emphasis, anchored near eye level. Ease back before the next shot. Skip it if the camera already moves or a face is near the edge. |
| Details | Draw an underline left to right in 0.34 s. Sweep a reflection across a badge in 0.6 s. Rotate a card about 7°, reveal it edge-on and stamp the cross on the objection. Keep accent motion subordinate to speech. |
| Action | Point toward the button. At contact shrink it by 6.6% in 0.10 s and release over 0.19 s. Expand a small ring. Hold the outcome for at least 0.5 s. |

### Choose graphics by meaning

Make an internal UTF-8 file named `cues.json`. Use a JSON list of rows. Each row has **seven** entries in order.

`[start, end, kind, first, second, third, beat]`

Times are absolute seconds in the source. Use a period for fractional seconds. Set `beat` to the spoken keyword or gesture inside that row. An empty string hides unused text. Keep rows ordered, at least 0.5 s long and separate. Merge rapid words into a readable thought. An optional eighth number shifts that group vertically in design pixels. Leave at least 0.45 s after the beat for reading and 0.9 s after it for a three-part offer. Keep action rows at least 1.6 s long. Use nonempty first and second fields for the play, check and button designs. The editor creates these rows. The creator only supplies the footage.

| kind | first / second / third | What happens at the beat |
| --- | --- | --- |
| play | video service / hook / empty | Playback dot advances and a phrase rises. Use only for playback topics. |
| interrupt | setup / interruption / empty | The bar resets to gold and the interruption pops in. |
| lock | before / after / empty | The lock closes, the waveform flattens and play becomes pause. |
| card | short symbol / objection / empty | The card turns and receives a red cross. |
| title | subject / emphasis / empty | Reveal a key phrase below the subject. |
| underline | setup / payoff / empty | Reveal the answer and draw its underline. |
| offer | name / key value / product | Pop the value in gold, then reveal the product. |
| choices | left option / right option / explanation | The second badge arrives after the first. |
| check | result / qualification / empty | Draw a mint check beside the result. |
| timer | time or limit / explanation / empty | Flip an hourglass and tick. Only use a genuine deadline or limit. |
| cta | short prompt / button words / helper | Cursor presses the button. Adapt words to the actual action. |

For a new topic, choose different graphics where appropriate. For example, replace a payment card with a ticket on a travel story. Draw a rounded rectangle with semicircular notches, a dotted perforation and the spoken destination. Preserve the same entrance, accent color and timing. For unsupported motifs, extend the drawing section or use the title and underline pair. Never reuse irrelevant symbols to fill time.


# Speak Up

Free English speaking practice for Thai secondary and university students.
Pick a level (M1 to M6 or University), choose a topic, listen to a short conversation, repeat it, and answer questions out loud.

Open the app: https://kirdjakree.github.io/speak-up/

---

## Handover guide for developers

This section is for a programmer taking over the project. Everything needed to run, change and publish the site is in this repository. There is no server, no database and no build step for the page itself.

### What the app does

1. The student picks a level: M1 to M6 (Mathayom 1 to 6, Thai lower and upper secondary) or University.
2. They pick one of 20 themes, then a conversation (300 per school level, 1,000 at University, 2,776 in total).
3. Each conversation has three steps:
   - **Listen**: a 4-line dialogue read aloud, with a Thai translation toggle and a slow mode.
   - **Repeat**: the student says each line; the app checks it word by word with the browser's speech recognition, colours the words, gives pronunciation tips aimed at Thai speakers, and lets them replay their own voice next to the model.
   - **Talk**: two role-play questions; the student answers out loud and gets suggested wording.
4. Progress (XP, rank, streak, scores per topic, saved settings) is kept on the phone in `localStorage` under the key `speakup-v1`. Nothing is sent anywhere.

Target users are on phones (Android Chrome is the main case). The UI is English with Thai support text.

### Files

| Path | What it is |
| --- | --- |
| `index.html` | The whole app: HTML, CSS and JavaScript in one file. Includes 4 starter conversations per level inline, then loads the rest from `content/`. |
| `test.html` | A copy of the app that plays pre-recorded natural voices from `audio/` instead of the phone's voice. Used to try the voices before changing the live page. |
| `content/m1.json` ... `m7.json` | The conversations, one file per level (`m7` = University). **Generated** from `content-src/`; do not edit by hand. |
| `content-src/*.txt` | The conversation sources, written in a simple text format (below). This is where content is edited. |
| `content-src/build.py` | Turns `content-src/*.txt` into `content/*.json`. |
| `audio/` | Pre-recorded MP3 clips (Google Cloud Text-to-Speech, Chirp 3 HD voices). See "Voices". |
| `tools/` | Scripts for recording the voices. See "Voices". |
| `.nojekyll` | Tells GitHub Pages to serve the files as they are. |

### How the page works (code tour)

- **Content loading**: near the end of `index.html`, `DATA` holds each level with its inline starter topics; a `Promise.all` then fetches `content/m{level}.json` and appends any topics whose `id` isn't already there.
- **Speaking voice**: the phone's built-in voices (`speechSynthesis`). The first speaker in a dialogue uses a female voice and the second a male one. The home screen has a "Voices" panel where the student can pick the woman/man voice; choices are saved in `localStorage`.
- **Listening to the student**: `SpeechRecognition` / `webkitSpeechRecognition` (works in Chrome on Android and desktop; needs the internet on most phones). The student's own voice is recorded with `MediaRecorder` for replay. Some phones can't recognise and record at the same time; the app detects an empty result and switches to "Record and hear myself" for that phone (`recOK=false`).
- **Feedback on answers**: on the public website, feedback is rule-based (`fallbackFb`): it compares the answer to the model answer. The code also contains hooks for `window.claude` (`tts`, `sample`, `dictation`). These only exist when the page runs inside a Claude artifact viewer, where the prototype was first built. On the normal website they are skipped, so you can ignore or remove them. If you want AI feedback for real students, you would need your own small backend; don't put an API key in the page.
- **Sound effects**: made in code with Web Audio (`sfx()`), no audio files. There's a "Sound on/off" switch.
- **Look**: one column, max 640px wide, "sticker" style. Fonts come from Google Fonts (Lilita One, Plus Jakarta Sans, Mitr for Thai). Light and dark mode follow the phone.

### Adding or changing conversations

1. Edit or add a file in `content-src/`. Files for a level are read in order: `m{level}.txt`, then `m{level}-b*.txt` sorted by name. Add new conversations in a **new file at the end** (for example `m3-b13.txt`), because each conversation's id comes from its position, and the recorded audio is named by id. Inserting in the middle shifts every later id and breaks the audio match.
2. Format, one conversation per block:

   ```
   # theme | English title | Thai title
   Ben: First line in English | Thai translation
   Mai: Second line | Thai translation
   Ben: Third line | Thai translation
   Mai: Fourth line | Thai translation
   = key word | Thai ; key word | Thai ; key word | Thai
   ? Role-play question | Thai question | Model answer
   ? Second question | Thai question | Model answer
   ```

   - `theme` must be one of: life, people, school, food, fun, shop, travel, health, nature, tech, future, culture, talk, phone, sos, fix, feel, news, service, sport.
   - At least 4 dialogue lines, exactly 2 `?` questions. No stage directions, no "..." lines.
   - Don't repeat a title within a level.
3. Rebuild: `python3 content-src/build.py` (Python 3, no extra packages). It prints how many conversations each level has and warns about repeated titles.
4. Open `index.html` locally to check (see "Run it locally"), then commit both the `.txt` and the `.json` changes.
5. New lines won't have recorded audio until you record them (see "Voices"). The app falls back to the phone's voice for any missing clip.

### Run it locally

The page loads JSON with `fetch`, so open it through a local web server, not by double-clicking:

```
python3 -m http.server 8000
```

Then open http://localhost:8000/ (or `/test.html`). The microphone needs `localhost` or `https`; to test on a phone, use the live site or a tunnel.

### Voices

The live page (`index.html`) currently speaks with the phone's own voices. `test.html` plays natural pre-recorded Google voices instead, falling back to the phone's voice when a clip is missing (and when the student turns natural voices off).

**How clips are named** (see `clipFor()` in `test.html`):

- `audio/m{level}/{topic-id}-l{n}.mp3`: dialogue line `n` (0-3).
- `audio/m{level}/{topic-id}-q{n}.mp3` and `-a{n}.mp3`: role-play question and model answer `n` (0-1).
- `audio/w/{slug}.mp3`: key words and short phrases, where the slug is the text in lower case with anything that isn't a letter or number replaced by `-`.

Voices used: `en-US-Chirp3-HD-Aoede` (woman, first speaker) and `en-US-Chirp3-HD-Charon` (man, second speaker).

**Re-recording or adding voices** (you need your own Google Cloud key):

1. In Google Cloud, create a project, enable **Cloud Text-to-Speech API**, then go to APIs & Services > Credentials > Create credentials > API key. Restrict the key to the Text-to-Speech API.
2. From the repository root:

   ```
   node tools/extract_inline.js     # reads the starter conversations inside index.html
   python3 tools/plan.py            # writes tools/work/jobs_all.json: every clip and its text
   export GOOGLE_TTS_API_KEY=...    # your key; keep it out of git
   python3 tools/record.py          # records only clips that don't exist yet in audio/
   ```

3. `record.py` skips files that already exist, so it's safe to stop and re-run. To re-record a line whose text changed, delete its MP3 first. `W=4` sets parallel workers (Google's default quota allowed about 200 requests a minute; more workers just get rate-limited, which the script handles by waiting). `LIMIT` caps the characters sent per run (default 940,000).
4. Who gets which voice is decided in `tools/plan.py` from lists of male and female speaker names. Unknown names (Teacher, Staff...) get the opposite voice to the other speaker; questions use the first speaker's voice, model answers the other, key words the woman's voice.
5. Commit the new files in `audio/`. `tools/work/` is temporary and ignored by git.

The full library is about 26,500 clips and 918,000 characters.

**Cost**: Google gives 1 million Chirp 3 HD characters free per month; after that it's about US$30 per million. The whole library is roughly 920,000 characters, so a full re-record fits in one free month, but check your own account's usage before a big run.

**To make the natural voices live**, copy the voice parts of `test.html` (the `clipFor` / `playClip` block and the changes in `say()` and `goHome()`) into `index.html`, or diff the two files to see exactly what changed.

### Publishing

The site is hosted free on GitHub Pages from the `main` branch, root folder. Any commit pushed to `main` goes live at https://kirdjakree.github.io/speak-up/ about a minute later. You can follow each deploy in the repository's **Actions** tab ("pages build and deployment").

- Test changes on a branch, or in `test.html`, before pushing to `main`, because students use the live site.
- GitHub Pages sites have a soft limit of 1 GB; the audio is around 220 MB when complete.
- Students' progress is stored on their phones, so changing the page doesn't reset it. If you change the shape of the saved data, keep reading the old `speakup-v1` format.

### Keys and secrets

No API key or password is stored in this repository, and none should be. The voice scripts read the Google key from an environment variable. If a key is ever committed by mistake, delete it in Google Cloud right away (removing it from git isn't enough, because the history keeps it).

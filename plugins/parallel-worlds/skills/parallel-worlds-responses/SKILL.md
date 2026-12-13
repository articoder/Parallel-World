---
name: parallel-worlds-responses
description: Import participant responses into Parallel Worlds and organise all of them into themes, showing which responses belong to each theme. Use for this project's response workflow, not clinical or wellbeing assessment.
---

# Import responses and organise themes

The workflow has two steps: import every response, then organise all of them into themes in one pass.

**Import.** In the workspace, **Import responses** takes several files or a whole folder of mixed files. Each `.txt`, `.md`, Word `.docx` or PDF file with selectable text becomes one response named after the file, each row of a `.csv` spreadsheet becomes one response, and each recording of up to five minutes (MP3, WAV, M4A, AAC, OGG, Opus or WebM) becomes one response that the workspace transcribes straight away with the recogniser on this computer. Responses already in the project are skipped. When the user pastes or attaches written responses in chat, confirm permission and save them with `import_text_responses` (up to 50 per call), keeping each person's exact words. Set `synthetic: true` for invented demonstration text. For a folder of files, point the user to **Import responses** in the workspace, or **Open browser workspace** when the embedded panel cannot open a file window.

**Organise.** After an import, organise the themes without waiting to be asked; the embedded panel sends this request automatically. Read every response with `get_response_sources`, in batches of at most 20. Then call `save_themes` once with the complete set: usually three to eight distinct themes, fewer for a handful of short responses. Give each theme a short title, a one or two sentence summary and every response that belongs to it, each with a short verbatim quote from that response. A response may belong to several themes; leave out responses that fit none, and the workspace lists them as not in any theme. Keep disagreements and minority views as their own themes. `save_themes` replaces earlier themes, so a later run after more imports must cover all responses again.

The server stores each quote from the response's own text. A quote it cannot find links the whole response instead, and the result's `notes` say so. When saved, call `open_workspace` with `view: "responses"` so the themes are shown, then reply with one line per theme giving its title and number of responses. Themes are interpretations, not evidence of improved wellbeing.

Recordings attached in chat follow the same path by hand: save each with `import_media_file` and `import_audio_response`, using its measured duration (at most five minutes and 64 MiB each). A recording needs a transcript before it can be organised. For transcription, call `get_capabilities`, explain the processor and any charge, and obtain approval before `transcribe_response` with a new UUID task ID; reuse the same task ID to recover an interrupted request. Only save a transcription produced by a real transcription tool or actual listening, never inferred from a filename or description. When the panel's request arrives, organise every response that has text; recordings still waiting for a transcript are left out until they have one.

Obtain explicit confirmation before calling `remove_response`, explaining that it is also taken out of every theme.

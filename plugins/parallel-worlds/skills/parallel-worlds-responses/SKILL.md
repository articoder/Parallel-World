---
name: parallel-worlds-responses
description: Import and organise participant responses in Parallel Worlds, then save or update themes and everyday-life connections with exact source quotations. Use for this project's response workflow, not clinical or wellbeing assessment.
---

# Organise participant responses and themes

Start with the participant's written words. Use **Add responses** in the workspace (one text box that handles either a single entry or up to 50 pasted responses, with `.txt`/`.csv` upload under **More options**), or save pasted words in chat with `import_text_response` (one response) or `import_text_responses` (up to 50 responses in one atomic call). Confirm permission, preserve exact wording and use an anonymous participant label where required. Use `rename_response` if a label needs to be anonymised or corrected without losing recordings, transcript versions or quotations. Set `synthetic: true` for invented demonstration text.

Recordings are optional. Import audio with `import_media_file` and `import_audio_response`, using its measured duration. Each recording can be up to five minutes and 64 MiB. The configured transcription provider accepts files up to 25 MB. The browser import can batch up to 20 recordings.

For transcription, call `get_capabilities` first. Explain the configured processor and estimated charge, and obtain applicable approval for the selected recording and spending. Call `transcribe_response` with a new UUID task ID for a new request. If the connection is interrupted, inspect `list_transcription_tasks` and reuse the same task ID to recover a completed result. Never issue another paid request merely because a response was slow. Cancellation prevents attaching the result but cannot guarantee that an already-started provider request is uncharged.

Only save a transcription after a real transcription tool or actual audio listening has produced it. Never infer speech from a filename, participant description or expected theme. Preserve the original language and unknown passages. `save_transcript` appends a human correction against the latest transcript; older text and its quotations remain intact. Do not invent timed segments when the provider supplies only plain text.

Use `get_response_sources` to read the saved versions, in batches of at most 20 when there are more than 20 responses. Check existing saved themes first so you do not duplicate them. Preserve disagreements, hesitations and unusual responses rather than smoothing them into consensus. Copy each quotation verbatim, including its spelling, punctuation and spacing. Supply its response ID and transcript ID. The server finds the offsets. For repeated wording, use a longer passage or give the occurrence counting from one.

Save new suggestions with `add_theme`, `origin=ai`, exact transcript IDs, quotations, a concise interpretation and an everyday-life connection only when genuinely supported by the quoted words (leave `lifeConnection` empty otherwise). When asked to refine wording or add another verbatim quotation to an existing theme, use `update_theme`. Themes and sentiment are interpretations, not evidence of improved wellbeing.

Open `open_workspace` with `view: "responses"` and the chosen `responseId`. **Show in text** highlights the exact passage persistently in the reading view even after a correction. Obtain explicit confirmation before calling `remove_response` (explaining that its versions and quotations will be removed, and any theme losing its last quotation will be removed) or `remove_theme` (explaining that responses remain intact).

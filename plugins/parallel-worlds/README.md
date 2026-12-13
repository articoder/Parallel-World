# Parallel Worlds for ChatGPT Desktop

Parallel Worlds compares survey imagery, saves source-linked observations, develops artwork with version history, and organises participant responses into themes. The plugin starts its MCP server on your computer. Your projects, imported media and transcripts are saved in your operating-system user's data folder.

## Install

1. Install [ChatGPT Desktop](https://chatgpt.com/download/) and sign in with your own ChatGPT account. Use a local Work or Codex session in the desktop app.
2. Install [Node.js 22.13 or later](https://nodejs.org/en/download), [Git](https://git-scm.com/install) and the [Codex CLI](https://developers.openai.com/codex/cli). Check that `node --version`, `git --version` and `codex --version` work in a terminal. Restart the desktop app after adding Node to your PATH.
3. Add the repository's marketplace and install Parallel Worlds:

```sh
codex plugin marketplace add https://github.com/articoder/Parallel-World.git --ref main --sparse .agents/plugins --sparse plugins/parallel-worlds
codex plugin add parallel-worlds@parallel-worlds-team
```

For an extracted copy of the marketplace ZIP, use `codex plugin marketplace add /absolute/path/to/extracted-folder` in place of the first command. Keep its `.agents` and `plugins` folders together.

Restart ChatGPT Desktop, open a local session and choose **Parallel Worlds** from the plugin picker. Ask **Open my Parallel Worlds workspace**. For local files, GeoTIFF folders, exports and archive restores, ask **Open the Parallel Worlds local browser workspace**. Open the resulting loopback link on the same computer. If the embedded panel is unavailable, the browser workspace supports those operations while the local MCP session is open. The tools can still be called from that session.

## Use and move your projects

- The starter uses a historical photo, imagined artwork and synthetic practice responses. Start a blank project for your own material.
- **Projects → Export project** keeps a portable copy, including original saved media, artwork versions and exact quotations. **Projects → Restore archive** imports an existing `.pwproject.zip`, including a previously exported Parallel Worlds archive. Keep your original GeoTIFFs alongside the archive.
- The data folder is `~/Library/Application Support/Parallel Worlds` on macOS, `%LOCALAPPDATA%\Parallel Worlds` on Windows and `${XDG_DATA_HOME:-$HOME/.local/share}/Parallel Worlds` on Linux. The MCP process reads `PARALLEL_WORLDS_DATA_DIR` if you supply a different absolute path. People using the same operating-system login share its default data folder.
- File pickers in the local browser workspace save directly on this computer. Chat attachments and AI requests use ChatGPT services. Only send material to ChatGPT that you have permission to process there. Use ChatGPT for AI image interpretation, artwork generation and theme suggestions when these capabilities are available in your session.

## Set up transcription on this computer

Download the [CrispASR executable](https://github.com/CrispStrobe/CrispASR/releases) for your system and a local speech model, such as [multilingual Whisper Base Q5](https://huggingface.co/ggerganov/whisper.cpp/blob/main/ggml-base-q5_1.bin). In the data folder above, create `transcription.json` with the absolute paths to your two files. Use forward slashes or escaped backslashes in Windows paths.

```json
{
  "executable": "/absolute/path/to/crispasr",
  "model": "/absolute/path/to/ggml-base-q5_1.bin",
  "backend": "whisper"
}
```

Open **Responses** and choose **Transcribe** in the notice about recordings, or open a recording and choose **Transcribe**. The recording and transcript stay on your computer and transcription uses no API credit. The other workflows are available before installing the recogniser.

## Official references and credits

- [Local plugin installation](https://developers.openai.com/plugins/build/plugins#install-a-local-plugin-manually)
- [Desktop requirements for plugins that run on your computer](https://developers.openai.com/plugins/deploy/desktop-only)
- [Whitehawk historical photograph and its licensing record](https://commons.wikimedia.org/wiki/File:Whitehawk_camp_aerial_view_1930_Williamson.jpg#Licensing)
- The bundled [browser dependencies](server/THIRD-PARTY-CLIENT.md), [server dependencies](server/THIRD-PARTY-SERVER.md) and [OSTN15 grid](server/grids/LICENSE-OSTN15.txt) carry their respective licences. The repository's reuse notice applies to the project material.

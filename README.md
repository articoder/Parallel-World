# Parallel Worlds

This repository holds outputs of Parallel Worlds, a knowledge transfer project about Whitehawk Camp in Brighton. It has three parts: Reading Bench, a test of how well AI tools read drone images of the site; a user guide and film for the Parallel Worlds workspace, where workshop members explore the survey images, create artwork and organise responses with ChatGPT; and the two files workshop members need to start.

## Reading Bench

[Reading Bench](reading-bench/README.md) tests how well current AI tools find and describe known archaeological features on drone images of Whitehawk Camp. Each tool sees the same images, points to and describes what it finds, and is scored against features that archaeologists have already mapped.

**Open the website: [articoder.github.io/Parallel-World](https://articoder.github.io/Parallel-World/)**. It shows each tool's picks image by image, the score charts and both reports, and opens in any modern browser without installation.

The [reading-bench](reading-bench/) folder holds the code, the scoring protocol, every saved reply from every tool, the scores and charts, the follow-up checks, and the reports:

| Report | File |
|---|---|
| Technical report, draft awaiting team review | [technical-results-draft.md](reading-bench/report/technical-results-draft.md) |
| Project progress | [progress-v2.md](reading-bench/report/progress-v2.md) |

## Parallel Worlds user guide and film

**Read the user guide: [articoder.github.io/Parallel-World/tutorial](https://articoder.github.io/Parallel-World/tutorial/)**. It walks workshop members through the workspace in English and Chinese: download the two files, add the plugin in ChatGPT, restore the Whitehawk demonstration project on the website and open it in a ChatGPT conversation, then explore the survey images, create artwork, analyse responses and export the report.

**Watch the film on YouTube: [youtu.be/aElN7OGxPzY](https://youtu.be/aElN7OGxPzY)**. It follows the same steps as the guide. Some scenes use an earlier example project, and the response scenes were recorded in a local test build with invented feedback and themes written by hand; where the film and the guide differ, follow the guide. English and Chinese captions are under the CC button, and the user guide also plays the film on its own page.

## Files for workshop members

Anyone can open the [Parallel Worlds website](https://parallel-worlds-workspace.bigearth7.chatgpt.site) by signing in with their own ChatGPT account; no invitation is needed. Use the same account for the plugin in ChatGPT. Download both files below and keep them zipped.

| File | What it is | How to use it |
|---|---|---|
| [parallel-worlds-plugin.zip](https://github.com/articoder/Parallel-World/raw/main/downloads/parallel-worlds-plugin.zip) | The Parallel Worlds plugin for ChatGPT. It connects ChatGPT to the hosted workspace. Select Connect if ChatGPT prompts you after import. | In ChatGPT, choose **Plugins → Add → Upload plugin archive** and select this file without unzipping it, as the user guide shows in **Get started**. |
| [whitehawk-survey-tutorial.pwproject.zip](https://github.com/articoder/Parallel-World/raw/main/downloads/whitehawk-survey-tutorial.pwproject.zip) | The workshop copy of the Whitehawk Camp project: the April 2024 drone survey of the site, winter and spring views of the same hillside, two saved observations, one artwork in two versions, and three practice responses grouped into one theme. The winter and spring comparison opens automatically after restore. | On the Parallel Worlds website, choose **Projects → Restore archive**, pick this file without unzipping it, and name your copy. |

The artwork and the practice responses are invented examples for learning the workflow. Start a blank project for your own material.

To run Parallel Worlds on your own computer with projects stored there, follow [Install Parallel Worlds for ChatGPT Desktop](plugins/parallel-worlds/README.md). The same workshop copy restores in that version too.

## Sources and reuse

The drone surveys, the report plates and the mapped feature outlines come from Archaeology South-East. The survey images in Reading Bench are shared here for the project team's review. No licence is granted for reuse of anything in this repository; ask the project team first.

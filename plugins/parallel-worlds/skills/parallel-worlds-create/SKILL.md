---
name: parallel-worlds-create
description: Develop or refine an imaginative artwork in Parallel Worlds using the participant's idea, a source image or an earlier artwork version, and preserve versions and descriptions. Use for creative generation or artwork import, not factual archaeological reconstruction.
---

# Develop an imaginative artwork

Read the selected project and call `get_artwork` for the full idea, participant description and version lineage. If the user is starting a fresh idea, either create the record with `create_artwork` or create the artwork and attach its first version in one call through `import_media_file` using `addAsArtworkVersion`. Save updates to the participant's idea, title or description with `update_artwork`. Ask only for a missing preference that materially affects the requested result. Keep the participant's description distinct from the assistant's visual interpretation.

Use the selected source photograph or earlier artwork version as the actual reference. Resolve its media ID and inspect it with `read_image`; a title is not an image reference. When refining an existing version (`parentVersionId`), keep visual continuity with that earlier version while applying the requested change, and retain the original `referenceImageId` alongside `parentVersionId` when known. For an edit, supply that image to the host's image-generation capability according to that tool's rules. Do not silently substitute a newly imagined source photograph.

Generate through an image-generation tool actually available in this conversation. Follow the user's requested changes and label the result as imaginative work. Never assert that an artwork reconstructs the site's past. If generation is unavailable, explain that and preserve the idea; the user can import a completed image.

After generation, save the actual returned image in one step via `import_media_file` with `addAsArtworkVersion` (supplying `artworkId` to append to an existing artwork, or `title` and `idea` to create a new artwork), preserving the exact prompt, `referenceImageId`, `parentVersionId`, `origin: "generated"` and known `model` (keep an unavailable model `null`). You may also use `import_media_file` followed by `add_artwork_version` if needed. If the host returns an image without an importable file reference, say that generation completed but project saving did not; ask the user to use **Import a new version** with that image. Do not fabricate a file ID, download URL or saved version.

For a participant's artwork or an externally supplied work, import its original via `import_media_file` with `addAsArtworkVersion` (`origin: "imported"`) or `add_artwork_version`, preserving earlier versions. Obtain explicit confirmation before calling `remove_artwork` and explain that all versions of that artwork will be removed while source photographs stay in Explore images. Open `open_workspace` with `view: "create"` and the saved `artworkId` so the maker can compare versions, refine them or edit their description.

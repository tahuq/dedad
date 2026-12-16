# dedad design notes

These design notes explain why dedad keeps its copyright tag report sorted, small and free of runtime dependencies.

Goal: copyright tag for image metadata. Non-goals: anything beyond that.

- Results sorted before printing.
- Works offline; nothing to install.
- EXIF date-times have no time zone unless the offset tags are present, so this case is handled explicitly.

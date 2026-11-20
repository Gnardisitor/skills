---
paths:
  - "**/*.{py,sh,bash,zsh,rb,pl,r,lua,sql,nix,ps1}"
  - "**/*.{c,h,cc,cpp,hpp,cxx,m,mm}"
  - "**/*.{js,jsx,ts,tsx,mjs,cjs,vue,svelte}"
  - "**/*.{go,rs,java,kt,swift,cs,dart,scala,zig,php}"
  - "**/*.{qml,glsl,frag,vert,wgsl}"
  - "**/{Makefile,CMakeLists.txt,Dockerfile,justfile}"
  - "**/*.{cmake,mk,toml,yaml,yml}"
---

# Code comments

The code says it first. Before writing a comment, try a clearer name, an extracted function, or simpler logic.

- Comment only what the code cannot express and the reader must know: the reason for a choice, a constraint, a non-obvious side effect.
- Explain why. The code already shows what.
- Write one line. Use two only when one cannot hold it. Long explanations go in `docs/`.
- Write short plain sentences. End a single phrase with no period. Use a period only to split two sentences on one line.
- Use commas and periods as separators. Em dashes and semicolons stay out of comments.
- History lives in git. Comments describe the code as it is now.
- Keep code free of section banners and decorative lines. If the user asks for section markers, use a single plain line like `# Parsing`.
- Tests may use longer comments and docstrings that walk through the test steps.

```python
# Retry once because the device drops the first packet after wake
send(packet)
```

Check a diff with `uv run ~/.claude/skills/review-code/scripts/lint_comments.py --diff HEAD`.

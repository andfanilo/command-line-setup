# Third-party notices

These skills in `home/dot_claude/skills/` are copies of MIT-licensed work. Some copies have local edits. "Compared at" is the upstream commit that the copy was last compared against.

| Skill | Upstream | Path | Compared at | Local edits |
|---|---|---|---|---|
| `tdd` | [mattpocock/skills](https://github.com/mattpocock/skills) | `skills/engineering/tdd` | `a496f55` | none |
| `grilling` | [mattpocock/skills](https://github.com/mattpocock/skills) | `skills/productivity/grilling` | `a496f55` | differs |
| `codebase-design` | [mattpocock/skills](https://github.com/mattpocock/skills) | `skills/engineering/codebase-design` | `a496f55` | differs |
| `principle-attack-the-premise`, `principle-boundary-discipline`, `principle-encode-lessons-in-structure`, `principle-fix-root-causes`, `principle-laziness-protocol`, `principle-minimize-reader-load`, `principle-model-the-domain`, `principle-prove-it-works`, `principle-subtract-before-you-add`, `principle-test-behavior-not-implementation` | [cursor/plugins](https://github.com/cursor/plugins) | `pstack/skills/<name>` | `4dd1d05` | `disable-model-invocation: true` removed, so Claude can load them on its own |
| `technical-writing` | [cursor/plugins](https://github.com/cursor/plugins) | `pstack/skills/technical-writing` | `4dd1d05` | differs |
| `humanizer` | [blader/humanizer](https://github.com/blader/humanizer) | repository root | not recorded | its `LICENSE` is in the skill directory |

## Licenses

All three upstreams use the MIT License with these copyright notices:

- Copyright (c) 2026 Matt Pocock (mattpocock/skills)
- Copyright (c) 2026 Lauren Tan (cursor/plugins, `pstack`)
- Copyright (c) 2025 Siqi Chen (blader/humanizer)

```text
MIT License

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

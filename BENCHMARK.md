# htmlxify Benchmark

Source-size comparison: characters an author must write for each page,
htmlxify vs equivalent hand-written HTML. Tokens estimated at ~4 chars/token.
Compiler output size is NOT counted — only what the author generates.

Agent instruction cost (SKILL.md, read once per session): **1500 chars (~375 tokens)**

| Page | htmlxify src | HTML src | Savings | Free CSS+JS output |
|------|-------------:|---------:|--------:|-------------------:|
| article | 783 | 947 | 17% smaller | 6852 chars (~1713 tok) |
| form | 612 | 939 | 35% smaller | 6852 chars (~1713 tok) |
| invoice | 579 | 832 | 30% smaller | 10965 chars (~2741 tok) |
| landing | 780 | 1121 | 30% smaller | 6852 chars (~1713 tok) |

**Source: 2754 vs 3839 chars — 28% less** (~271 tokens).
**Plus 31521 chars (~7880 tokens) of CSS+JS** the author never had to write.

## Methodology & caveats

- HTML baselines are typical agent-style output (indented, full
  boilerplate). Against *hand-minified* HTML the gap nearly
  disappears — htmlxify wins on convenience and auto-CSS/JS,
  not on raw character count for tiny pages.
- The "free CSS+JS" column counts generated boilerplate per page;
  most of it is identical across pages (default theme + runtime).
  An agent building HTML would not necessarily write equivalent
  CSS/JS unless asked — so treat this as an upper bound.
- Prose-heavy pages (article.htmlxify) show the smallest gains; markup-
  heavy pages (landing, form) gain the most.
- SKILL.md (~1.4 KB) is a one-time per-session cost for agents.
- Char counts are a proxy for tokens; measure with a real tokenizer
  before quoting precise token numbers.

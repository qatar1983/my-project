# AGENTS.md

## Project Location
- All projects live in `C:\Users\admin\projects\`
- Default project: `C:\Users\admin\projects\my-project\`
- Always save files directly to the current project folder

## Higgsfield AI
- CLI: `higgsfield` (installed globally via `npm install -g @higgsfield/cli`)
- Account: `qatar1983@gmail.com` (Plus plan, 855 credits)
- Auth: `higgsfield auth login` (interactive)
- Output directory: `C:\Users\admin\higgsfield-output\` (images/ and videos/)
- Use `--wait` for one-shot generation to block until completion
- Models: `seedance_2_0` (video), `gpt_image_2` (images), `soul_cinematic` (character video), `text2image_soul_v2` (character images)
- Soul IDs: use `--soul-id <ref_id>` in generate commands
- Product photoshoot: always use `higgsfield product-photoshoot create --mode <mode> --prompt "..."` — never call `higgsfield generate create gpt_image_2` directly (bypasses prompt enhancer)
- Photoshoot modes: `product_shot`, `lifestyle_scene`, `closeup_product_with_person`, `moodboard_pin`, `hero_banner`, `social_carousel`, `ad_creative_pack`, `virtual_model_tryout`, `conceptual_product`, `restyle`
- Always use `--resolution 2k` for product photoshoots
- Ask at most 4 short labeled-option questions before submitting a photoshoot job

## Installed Skills
- `carousel` — Instagram/social carousel creation (kostja94/marketing-skills, 852 installs)
- `threads-carousel` — cloned from itchernetski/threads-carousel-claude-skill
- `find-skills` — discover/install skills via `npx skills find [query]`

## Python Posters
- Pillow scripts use fonts from `C:\Users\admin\.claude\skills\canvas-design\canvas-fonts`
- Output images saved to current project folder at 300 DPI

## Node.js
- Minimal projects — check `package.json` for actual dependencies before assuming frameworks

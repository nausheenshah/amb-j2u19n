# AI Morning Briefing (automated, $0)

A spoken-style AI news briefing, written every day at **07:15 Asia/Dubai** by a Claude cloud scheduled task and published to GitHub Pages.

- Today's briefing (bookmark this): https://nausheenshah.github.io/amb-j2u19n/latest.html
- RSS feed (full text): https://nausheenshah.github.io/amb-j2u19n/feed.xml
- Archive: https://nausheenshah.github.io/amb-j2u19n/archive.html

## How it works
1. **Generate:** a Claude Code cloud scheduled task ("AI Morning Briefing", runs on the Claude Pro plan) starts every day at 07:15 Dubai. It clones this repo, follows [`PROMPT.md`](PROMPT.md), researches the news, writes `briefings/YYYY-MM-DD.md`, updates `covered.json`, and pushes.
2. **Publish:** the GitHub Action [`.github/workflows/publish.yml`](.github/workflows/publish.yml) runs `scripts/build.py` and deploys `latest.html`, `YYYY-MM-DD.html`, `archive.html` and `feed.xml` to GitHub Pages. If the agent pushed to a `claude/…` branch, the Action merges that branch into `main` first.
3. **Safety net:** at 08:00 Dubai the Action checks for today's briefing. If there isn't one, `latest.html` shows "Today's briefing failed…".

## Cost: $0
Claude Pro (existing plan) runs the cloud task. GitHub Pages and GitHub Actions are free for public repos. There are no API keys and no billing.

## Change things
- **Topics, sections, length, tone:** edit `PROMPT.md` (on github.com, click the file, then the pencil icon). The next run uses it.
- **Time or days:** edit the scheduled task at https://claude.ai/code/routines (schedule `CRON_TZ=Asia/Dubai 15 7 * * *` = daily 07:15).
- **Pause:** turn the scheduled task off at https://claude.ai/code/routines. To stop the 08:00 safety-net check too, go to this repo's Actions tab → publish → "…" → Disable workflow.

## Local preview
```
python3 scripts/build.py && open site/latest.html
```

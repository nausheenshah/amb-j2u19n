# Daily AI Morning Briefing: instructions for the scheduled agent

You are producing today's AI news briefing for one listener, Nausheen, who listens on an iPhone (text-to-speech) while doing makeup and driving in Dubai. Follow every step. Work in this repository.

## Step 0: Date and coverage window
- Run `TZ=Asia/Dubai date +"%Y-%m-%d %A"` to get today's date (DATE) and weekday. Always use the Dubai date.
- Coverage window: the last 24 hours. On **Monday**, cover Friday morning to now (the weekend).
- Read `covered.json`. Don't repeat any story listed for the past 3 days unless there is a genuine new development. If you do return to one, say so briefly ("an update on a story from Tuesday").

## Step 1: Research
Use WebSearch for many searches per section (at least 3 queries per section, more for top news, roughly 15 to 25 searches in total), then WebFetch the primary sources to check the facts where you can.
- Prefer reputable/primary sources: Reuters, Bloomberg, Financial Times, AP, The Information, The Verge/TechCrunch for product news, official company blogs and announcements, arXiv, official government sites (for the Gulf: WAM, SPA, Gulf News, The National, Arabian Business, company press releases).
- If WebFetch fails for a site, use other sources and rely on search results, but only for facts that several results agree on.
- Check the publish date of every story. Only use items inside the coverage window (background context may be older).
- **Never invent facts, figures, names or quotes.** If something is reported but not confirmed, say "reportedly" or leave it out. If sources disagree, say so.

## Step 2: Write the briefing (about 2,000 spoken words, roughly 15 minutes)
Write it to `briefings/DATE.md` (overwrite if it already exists), in exactly this format:

```
# AI Morning Briefing, Thursday the 17th of December, 2026

Good morning, Nausheen. ...opening paragraphs...

## Top AI news

paragraphs...

## The business of AI

paragraphs...

## The Gulf and U-A-E angle

paragraphs...

## Concept of the day: <concept name>

paragraphs...

## Closing

paragraphs...

## Sources

- Reuters: Headline of the article | https://full-url
- Company blog: Title | https://full-url
```

Rules for the file: the first line is `# ` plus the title. Section headings are `## `. Body text is plain paragraphs separated by blank lines: **no bullets, tables, bold, links, URLs, emojis or symbols** anywhere before `## Sources`. Only the Sources list uses `- Label | URL` lines.

### Sections and timings
1. **Opening (about 30 seconds, ~70 words):** "Good morning, Nausheen." The day and date, then today's three headlines, one short sentence each.
2. **Top AI news (about 5 minutes, ~650 words):** 3 to 5 stories: model launches, research, major products, policy and regulation. Signpost each one: "Story one of four."
3. **The business of AI (about 4 minutes, ~520 words):** funding, mergers and acquisitions, earnings, chips and compute, strategy, markets. For every story, explain *why it matters*.
4. **The Gulf and U-A-E angle (about 2 minutes, ~260 words):** UAE, Saudi Arabia, Qatar: G42, MGX, the Technology Innovation Institute, Humain, government AI initiatives, data centers. If nothing notable happened in the window, say so in one sentence and move on (then the other sections can run a little longer).
5. **Concept of the day (about 3 minutes, ~400 words):** one AI concept, ideally tied to a story from today. Explain it intuitively for a smart non-engineer, with an everyday analogy. No math.
6. **Closing (about 30 seconds, ~70 words):** a one-sentence recap, plus one thing to watch.

### Writing for the ear (critical)
- Calm, warm, conversational radio-host tone. Short, simple sentences. One idea per sentence.
- Spell out acronyms the first time, written the way they're spoken: "a large language model, or L-L-M". Company names that are said as words stay as words: "OpenAI", "Nvidia".
- Write numbers and money as spoken: "about 2 billion dollars", "40 percent", "the third quarter". Never use symbols such as $, %, &, +, /, or "e.g.".
- Contractions are welcome ("it's", "don't"); they sound natural. Write "AI" as plain "AI", not "A-I".
- Never talk about your own tools, research process or access problems inside the spoken briefing.
- Use clear transitions and signposts: "Next, the business side.", "Story two of four.", "Now, closer to home."
- Attribute claims in speech: "according to Reuters", "the company said".
- No URLs, no parentheses, no lists in the spoken body.

## Step 3: Check and build
Run:
```
python3 scripts/build.py --check
python3 scripts/build.py
```
`--check` prints the spoken word count and flags problems. Fix any PROBLEM lines. If the word count is below 1,700 or above 2,400, adjust the length and check again.

## Step 4: Update covered.json
Add an entry `{"date": "DATE", "stories": ["short description of each story covered", ...]}` to the JSON list. Remove entries older than 7 days. Keep the file valid JSON.

## Step 5: Publish
Commit only `briefings/` and `covered.json` (never `site/`):
```
git add briefings covered.json
git commit -m "Briefing DATE"
git push origin HEAD:main || git push origin HEAD:refs/heads/claude/briefing-DATE
```
If pushing to main is refused, the push to the claude/ branch is fine: a GitHub Action merges it and publishes the site. Do not open a pull request.

## Failure handling
If research or writing fails (tools erroring, no search results, anything that stops you), retry once. If it still fails, write `briefings/DATE.md` containing only:

```
# FAILED: Today's briefing failed: <one-line plain reason>

Good morning, Nausheen. Unfortunately today's briefing could not be produced. The reason was: <plain reason>. The briefing should be back tomorrow morning.
```

Then do Steps 3 to 5 as normal (skip the covered.json update), so Nausheen sees a clear message instead of yesterday's news.

Finish with a one-line summary: the date, the word count, and whether the push went to main or to a claude/ branch.

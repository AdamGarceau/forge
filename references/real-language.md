# What real people say

The goal is the buyer's own words: what set off the problem, what they've tried, what they paid for, and why it let them down. Those words decide the verdict first, and later become the headlines.

## Where to look

Use at least two kinds of source. One forum isn't a market.

| Source | Good for | Watch out for |
|---|---|---|
| Facebook groups, found with Muse | Everyday language, local and hobby groups, "does anyone know a..." posts | Often private. See the rules below |
| Reddit and specialist forums | Long complaints, workarounds, comparisons | Heavy users, not typical buyers |
| Reviews of competing products | What people paid for, and what broke | Very happy and very angry people |
| YouTube comments | Beginner questions | Use the official YouTube API, not scraping |
| Job posts, support threads, Q&A sites | Proof that a business spends money on this | Can be old |

## Muse and Facebook groups

[Muse](https://muse.ai) is Meta's assistant. It can suggest Facebook groups where your buyers talk, and help you find what they say about a problem. Search engines mostly can't see inside those groups. It needs a Meta account, and it may not be available in every country.

Forge can't sign in for you. It writes the questions, you paste them into Muse, and you paste the answers back. If you've given Forge a browser and said yes, it can do this in your own signed-in window.

**Step 1. Find the groups.**

> I'm researching [problem] for [type of person]. Which Facebook groups do these people use to ask for help or recommendations? For each one give me the name, link, member count, whether it's public or private, how recently people posted, and why it fits. Leave out groups that are mostly ads.

**Step 2. Pick three to five and join them yourself.** Answer the joining questions honestly. If the rules don't allow research, skip that group.

**Step 3. Ask for the real language.**

> In [group names], find posts and comments from the last 12 months where people describe [problem] or ask for a way to fix it. For each one give me the exact words, the date, the link to the post, what they'd already tried, and whether they mentioned paying for something. Don't summarize or tidy up the wording. If you can't see inside a group, tell me.

**Step 4. Ask about the fixes.**

> In those same groups, what do people recommend for [problem]? What do they complain about in those products? Give exact words, dates and links. Include people who say the problem isn't worth paying for.

**Step 5. Check it.** Muse can be wrong, and it can make a quote sound better than it was. Open the links. Mark each quote **opened** if you read it yourself, or **reported by Muse** if you didn't. A quote with no link is a clue, not evidence. Don't use Muse's member counts or likes as facts until you've seen them.

### Group rules

- Join as yourself. No fake accounts, and no bots collecting posts.
- Don't pitch in the group unless its rules allow it. Forge never posts or messages anyone without a yes.
- People in private groups expect privacy. Keep names, photos and profile links out of your notes. Don't publish their words in ads or on a page. Use them to learn, then write your own line.
- Before you connect an account to any assistant, read what it can see and how it uses it.

## When you can't get in

A background agent can't sign in to Muse or Facebook. Etsy and some forums refuse scrapers. A group may be private. Some of your sources won't be reachable. That's allowed. What isn't allowed is filling the gap.

- **Write a prompt pack.** Put the Step 1, 3 and 4 questions above in `research/muse-prompts.md`, filled in for this problem, ready for the person to paste. Say which groups you'd ask about.
- **Say the research is incomplete.** At the top of `research/real-language.md`, write `Status: INCOMPLETE`, which sources you couldn't reach, and why.
- **Count only what you read.** A search snippet you didn't open is "snippet only". It isn't a quote. Don't invent quotes, don't rebuild them from memory, and don't use a simulated audience to stand in for real people. Simulated scores are never evidence of what buyers said.
- **Cap the verdict.** While the status is INCOMPLETE, the strongest verdict you can give is **Test it with buyers**, with "no real buyer language yet" as its first risk. You can still say **Don't build it** on other evidence. You can't say it's proven.
- **Say what would finish it.** Name the one thing (a signed-in session, ten minutes of the person's time with Muse, a look at their own customer messages) and which questions it answers.

## What to write down

Save it as `research/real-language.md`:

| Exact words | What set it off | Already tried | Paid? | Source and date | Opened? |
|---|---|---|---|---|---|

Then answer four questions:
1. What moment makes someone go looking for a fix?
2. Which words keep coming up?
3. What do people already pay for, and what still bugs them?
4. What did you find that argues **against** this idea?

If you found very little, say so. A quiet search isn't proof that nobody cares, and five angry posts don't make a market.

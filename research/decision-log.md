# Decision Log: Monday.com FlowSync vs. Discord FocusBot

**Date:** 2026-01-19
**Context:** Solo indie dev with existing projects (Time Left, WhatPay, etc.). FocusBot is already in early dev for Discord.

---

## Option A: Discord FocusBot (current)
- **What it is:** A Discord bot for personal/productivity focus (pomodoro, task tracking, status sync).
- **Market:** Discord server owners, indie teams, study communities. Large TAM in users, low willingness to pay per user.
- **Revenue model:** Freemium (likely $2–$5/mo for premium). Typical solo-bot MRR ceiling without viral loop or enterprise Discord: $500–$3,000/mo.
- **Dev effort:** Low (bot framework already chosen; Discord API is forgiving). MVP in 2–4 weeks solo.
- **Pros:** Ship fast, iterate with users, almost no compliance burden, direct community feedback.
- **Cons:** Low ARPU. Discord monetization is immature. Hard to convert casual users to paid. Risk of becoming a “fun project” with no revenue.

## Option B: Monday.com FlowSync (new)
- **What it is:** Marketplace app that auto-syncs GitHub/GitLab/Slack signals into Monday.com task status, time tracking, and blocker detection.
- **Market:** Monday.com has 225,000+ paying customers (2024 figures) and a fast-growing Dev vertical. Marketplace apps can reach teams already spending $8–$24/user/mo on core Monday seats.
- **Revenue model:** $5–$15/user/mo via Monday.com marketplace billing. At $10/user and just 100 active users: $1,000 MRR. At 500 users: $5,000 MRR. Marketplace apps with strong PMF have hit $20k–$50k MRR solo.
- **Dev effort:** Medium-High. Requires: Monday OAuth + GraphQL API, GitHub/GitLab webhook handling, Slack event subscriptions, sentiment analysis integration (OpenAI/local model), marketplace app hosting (AWS/Vercel). Solo estimate: **8–14 weeks** for robust MVP.
- **Pros:** Higher ARPU, built-in billing via Monday, B2B customers actually pay for time savings, can become a real standalone business.
- **Cons:** Slower to ship. API surface area is large. Must handle OAuth securely and comply with marketplace policies. Needs real GitHub/Slack test environments.

## Market Size Comparison
- **Discord productivity bots:** Hundreds of thousands of free bots exist. Monetized ones are rare. Top paid bots maybe reach $10k–$30k MRR.
- **Monday.com marketplace:** Smaller user base than Slack/Discord, but every install is from a company already spending money. Average paid-seat environment is 10–100 users. A niche dev-tool app can capture significant spend in a smaller audience.

## Dev Effort Estimate (Solo)
- FocusBot MVP: **2–4 weeks**
- FlowSync MVP: **8–14 weeks**
- Maintenance ratio after launch: FocusBot wins (Discord API rarely breaks; Monday/GitHub apps need regular compliance updates).

## Revenue Potential Comparison
| Metric | FocusBot (Discord) | FlowSync (Monday) |
|--------|--------------------|-------------------|
| Price/user | $2–$5/mo | $5–$15/mo |
| Realistic user base (Year 1) | 500 free / 50 paid | 50 teams × 8 users = 400 paid seats |
| Year 1 MRR ceiling | ~$250/mo | ~$4,000/mo |
| Year 2 ceiling (if sticky) | ~$1,000/mo | ~$15,000/mo |

## Risk Assessment
- FocusBot risk: No one pays. Becomes a free community tool.
- FlowSync risk: Build takes 3 months, first users churn because Monday native integrations are “good enough,” or Unito drops prices.

## Recommendation

**Pursue FlowSync as the primary bet, keep FocusBot as a fast side/experiment.**

**Reasoning:**
- FocusBot is a great validator for “can I ship and get user feedback,” but its revenue ceiling is low for solo sustainability.
- FlowSync targets a problem that every dev team on Monday feels: manual status updates between GitHub and board. The competitive analysis shows clear whitespace (no app offers semantic PR automation + Slack capture + passive time tracking at $5–$15/user).
- Solo dev runway matters: a 3-month build for a B2B tool with $5–$15 ARPU is a better use of time than a consumer bot with $2 ARPU.
- Practical next steps:
  1. Run the r/agile interview script (interview-template.md) and post the reddit validation thread.
  2. If 5+ dev teams express concrete interest, start the Monday marketplace developer account setup.
  3. Build a minimal webhook bridge (GitHub PR → Monday status) in a weekend spike before committing to full MVP.
  4. Keep FocusBot in maintenance mode — don’t sunset it, but don’t let it absorb FlowSync build weeks.

---

**Decision:** Greenlight FlowSync validation research now. If validation confirms demand, allocate 10–12 weeks for solo MVP build. Maintain FocusBot on weekends.

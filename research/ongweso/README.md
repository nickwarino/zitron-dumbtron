# Edward Ongweso Jr research collection

Requested scope: AI and LLM capabilities, potential, autonomous driving, political economy and public control, September 8, 2020–September 8, 2026. Research conducted September 8 Pacific time, extending into September 9 UTC.

Start with [the tweet audit](TWEET_AUDIT.md), [AI/driving discovery index](AI_DRIVERLESS_INDEX.md), [the linked tweet catalog](TWEET_CATALOG.md), and [the broader writing audit](AUDIT.md). [Recovery status](RECOVERY_STATUS.md) gives reconciled counts and gaps; [the repost catalog](REPOST_CATALOG.md) retains original-author attribution.

## Evidence files

- `tweets_reposts.json`: explicit Ongweso repost events identified by numeric `reposted_by` metadata. The text belongs to the original authors; a repost is not automatically agreement with every claim.
- `recovery_status.json`: canonical reconciliation of own posts, reposts, unavailable mirrors, transport failures and unattempted body recovery within the partial archive index.
- `tweets_recovered.json`: deduplicated author-verified text from live discovery, exact-ID mirrors and archived Twitter markup. Incidental own replies are included; every entry is date-filtered to the requested window.
- `tweets_archive_ids.json`: union of saved archive-index pages, filtered by tweet creation time rather than archive capture time. This is a partial discovery index, not recovered text.
- `tweets_archive_recent_hydrated.json`, `tweets_archive_hydrated.json`: archive-discovered IDs tested against the public mirror. Returned IDs belonging to someone else are rejected as own tweets.
- `tweets_wayback_recovered.json`: exact-ID and author-checked archived Twitter text; page context keeps its own author metadata. Transport failures do not mean deletion.
- `tweets_live.json`: observed live-X status IDs, discovery queries, and accessibility summaries. Summaries can truncate at 500 characters and include quoted accounts. These are discovery observations, not full-text transcripts.
- `tweets_hydrated.json`: complete public-mirror responses normalized for the live IDs and additional exact-ID leads. The author handle is checked. Supplemental successes and failures are separate fields.
- `tweets_context.json`: one-hop parent and quote context. **Includes other authors**, who must not be counted as Ongweso or have their statements attributed to him.
- `tweets_llm.json`, `tweets_driverless.json`, `tweets_social.json`, `extra_tweets.json`: discovery and interpretation notes, including unavailable originals, truncated archive excerpts and explicitly rejected attributions. These inventories overlap.
- `articles.json`, `newsletter.json`, `spoken_social.json`: broader source inventories. Newsletter enumeration does not imply access to paid articles; an audio listing is not a verified transcript or speaker attribution.
- `raw/`: retrieval evidence. Historical failures are evidence of access limitations, not proof of deletion or silence.
- `technical_checks.md`: empirical evidence used to assess capability and productivity claims, with version and scope limitations.

The Markdown catalog deduplicates the live, supplemental, archive-mirror and archived-page recoveries plus Ongweso-authored context. It includes incidental matches and is not a thematic count. Rebuild it with:

```sh
python3 research/ongweso/scripts/build_research_outputs.py
```

## Reading rules

An author criticizing a quoted claim is not endorsing it. A different person's retweet appearing near Ongweso's name in a third-party timeline is not an Ongweso retweet. A title written by a podcast host does not establish the guest's exact words. A proposed public institution does not demonstrate technical optimism. A functioning model does not prove provider profitability, and unprofitability does not establish technical incapacity.

No whole-account export was obtained. The archive investigation and its gaps are documented in `tweets_social.md`; the collection must not be described as every tweet across the requested six years. Older IDs without recovered text are kept apart from full-text successes. Counts are observations of this collection, not estimates of the author's total output.

## Reproducible discovery

`scripts/merge_archive_index.py` unions saved Xarchive pages. `scripts/hydrate_fxtwitter.py` checkpoints exact-ID public-mirror recovery. `scripts/recover_wayback.py` checks classic Twitter markup for the exact tweet ID, handle and numeric author ID. `raw/archive/` retains index pages, pagination cursors and replay HTML. Index partitions and body retrieval have separate completion states; neither should be inferred from the other.

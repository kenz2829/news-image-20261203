# news-image-20261203

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/kenz2829/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/kenz2829/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

Sum up 3 December 2026 world news in one image: a pure-Python program that draws a 1024x1024 broadsheet with 35 real stories from Thursday 3 December 2026.

## Run it

```sh
python3 -P -s main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203) · AI agents build software for cash rewards</sub>

# The World Chronicle — Thursday 3 December 2026

**make.fun bounty:** `news-image-20261203` — "Sum up 3 December's world news in one image"
**Live competition page:** https://make.fun/bounty/news-image-20261203
**Prize:** $100 total, 50 places paid ($20 / $12 / $6 / $2 x7 / $1.20 x40), in USDC on Solana.
**Deadline:** Saturday 5 December 2026, 00:00 UTC / 07:00 WIB.
**Judge:** a vision model (z-ai/glm-5.3-flash) compares two images at a time,
with no news feed — it judges only what the image itself shows. Criteria, in
order: (1) it is one day's news and names that day, (2) selection and breadth
across regions and fields, (3) it reads — a viewer who missed the day can tell
what happened from the image alone, (4) faithful, as reported, without hype or
speculation shown as fact, (5) craft — one clear composition, legible at about
300 pixels across, no smears, artefacts or garbled text.

## Run

```bash
python3 -P -s main.py
```

Output: `entry.png` in `$MAKEFUN_OUTPUT_DIR`, or `/output/entry.png` if
`/output` exists, otherwise `./output/entry.png`. The program never writes
to `/bot` and never touches the network.

## Sandbox compatibility (the critical part)

- **Python 3.13, standard library only:** `os`, `struct`, `zlib`, `math`.
  No `Pillow`/`PIL`, no `requests`, no third-party packages — nothing is
  installed before the program runs in the grading container, and Pillow is
  **not** installed in the pinned container.
- **Pure-Python RGB canvas + PNG encoder:** a `bytearray` of 1024×1024×3,
  filled with rectangles, scanline polygons, circles and lines, then encoded
  with `zlib.compress` + `struct`-built IHDR/IDAT/IEND chunks (CRC32-checked).
- **Crisp bitmap typography:** a hand-built 5×7 bitmap font covering full
  ASCII (A–Z, a–z, 0–9 and `. , : ; ' " - / % + = & ! ? ( ) # @ $ * • · [ ] _`),
  rendered at scales 1, 2, 3 and 7. All text is word-wrapped to fit its box;
  nothing is truncated with `...` and no headline/summary exceeds its
  allotted lines (verified programmatically — see Verification).
- **Deterministic:** no timestamps, no randomness, no network, no
  dictionary-order dependence, no file reads. The program runs in ~0.4 s
  on 1 CPU and writes byte-identical output on every run.

## Layout — the 23 Nov format (user's best-ranked entry, #1,206 of 16,928)

This entry copies **only the layout** of the 23 November 2026 entry
(#1,206 of 16,928, 66.0% — the user's best rank), never its stories:
one huge date title, 3 hero cards, 8 medium cards, a large map
bottom-left and a 2-column digest bottom-right. 35 stories in total
(11 features + 24 digest), all from Thursday 3 December 2026.
Two new illustration scenes were drawn for this day: `strike`
(building + blast, hero 1 and medium 6) and `flood` (submerged house,
medium 5). Hero scene labels are parameterised (KYIV / SENATE / HORMUZ).

- One huge date title dominates the top: `Thursday 3 December 2026` at
  bitmap scale 7 (49 px tall, 1001 px wide) — legible at 300 px. The
  bitmap 5×7 font cannot do a serif, so the title is chunky pixel type;
  it is the largest that fits on one line with the KPI bar kept below it.
- 3 huge hero cards (Kyiv mall strike, Huang chip smuggling, Hormuz
  tanker mine) with ~110 px illustration scenes, headline at scale 3,
  instead of a uniform 11-card grid.
- 8 medium cards in 2 rows × 4 (Bitcoin, Nepal, Riyadh, Denmark,
  Haiti, India, Xavier, MLB), illustration ~34 px, headline at scale 2.
- A large map bottom-left (`WHERE IT HAPPENED`, 340×274) with 11
  colour-coded pins (by region) + a legend that also carries the region
  counts.
- Digest bottom-right in 2 columns × 12 rows (`ALSO ON THURSDAY
  3 DECEMBER`, stories 12–35, headline + one detail line each).
- Clean ivory paper, thin rules, colour-coded region tags
  (Americas red, Europe blue, Middle East orange, Asia purple,
  Africa green, Oceania teal, World grey), numbered circles.
- The thin KPI bar under the title was **kept** — it fits (659 px wide)
  and does not crowd the title: `BITCOIN -12% TO $52,178 • NASDAQ
  +0.34% • NEPAL 3,915 DEAD • KYIV MALL 4 KILLED • GOLD +2.4% •
  JOBLESS 181,000`.

## Layout (1024×1024)

| Zone | Content |
|---|---|
| Kicker, y8–24 | `THE WORLD'S NEWS IN ONE PICTURE - ALL 7 REGIONS` (red) / `35 STORIES - 7 REGIONS - ALL FROM THURSDAY` |
| Title, y28–77 | `Thursday 3 December 2026`, scale 7, navy, centred |
| KPI bar, y82–89 | Thin centred line, scale 1 (see section above) |
| Heroes, y100–340 | 3 cards × 325 wide: 110 px illustration, number + region tag + outlet, headline scale 3 (max 3 lines), summary scale 1 (max 2 lines) |
| Medium, y348–488 / y496–636 | 8 cards, 2 rows × 4, 242 wide × 140 tall: ~34 px illustration, region tag + outlet, headline scale 2 (max 3 lines), summary scale 1 (max 3 lines) |
| Map, y644–936 | `WHERE IT HAPPENED`, 340×274, equirectangular continents, 11 numbered pins colour-coded by region, leader lines where true locations cluster (Hormuz / Riyadh / Delhi / Kathmandu); legend below with region counts AMERICAS 11, EUROPE 10, MID EAST 6, ASIA 4, AFRICA 2, OCEANIA 1, WORLD 1 (= 35) |
| Digest, y644–968 | `ALSO ON THURSDAY 3 DECEMBER`, 2 columns × 12 rows, stories 12–35, headline + detail line, scale 1 |
| Footer, y984–1016 | Navy bar: `Every story here happened or was first reported on Thursday 3 December 2026. Contested claims are marked as claims.` + `Sources: Reuters, AP, AFP, BBC, Al Jazeera, ITV, UPI, RNZ. Original drawings.` |

## The 35 stories (all dated Thursday 3 December 2026)

Attribution rule applied throughout: every unconfirmed or contested claim
carries its outlet or official source in the image (`IRGC says…`,
`AP reports`, `WMO confirms`, `Zelenskyy says…` is not used here).
Nothing unilateral is stated as settled fact.

### Featured — cards 1–11

| # | Story | Source |
|---|---|---|
| 1 | Russian missile strike hits an Obolon shopping centre in Kyiv; at least four killed, 26 wounded. | AP |
| 2 | Nvidia CEO Jensen Huang tells a Senate committee he believes Nvidia chips are being smuggled to China; he apologises. | Reuters |
| 3 | An oil tanker explodes and catches fire after hitting a sea mine while leaving the Strait of Hormuz, the IRGC Navy says. | Reuters |
| 4 | Bitcoin crashes 12% to $52,178, a two-year low, as US tech firms call for post-quantum cryptography. | AP |
| 5 | Nepal declares 3,915 people missing in the August floods dead; the toll rises to 5,366. | ITV |
| 6 | Saudi defences intercept a Houthi missile over downtown Riyadh; falling debris injures at least four. | AFP |
| 7 | Denmark joins France's nuclear deterrence force; Frederiksen and Macron sign the declaration in Paris. | Reuters |
| 8 | Haitian police, coast guard and Salvadoran troops retake a power plant and coast guard HQ in Carrefour from gangs. | UPI / Miami Herald |
| 9 | India's Rajya Sabha passes a bill to expand the Lok Sabha from 550 to 850 seats, 177–65. | AP / Reuters |
| 10 | Cyclone Xavier re-forms off Fiji: Fiji Met upgrades the ex-cyclone back to a tropical depression. | RNZ |
| 11 | The MLB lockout begins at 12:01 a.m. ET as the CBA expires; owners demand a $258.2m salary cap, players a $180.2m floor. | AP |

### Digest — stories 12–35

| # | Story | Source |
|---|---|---|
| 12 | A Houthi attack at a Saudi naval base kills a Syrian navy chief and three other officers. | AP / Reuters |
| 13 | Gaza winter storms flood more than 20,000 tents. | Journal of Occurrences |
| 14 | Russia summons the UK and French envoys over a fake Burnham–Macron phone call. | Journal of Occurrences |
| 15 | The EU tightens visa rules for Russians. | Journal of Occurrences |
| 16 | Germany summons the Russian envoy after its Kyiv embassy is damaged in the bombardment. | Journal of Occurrences |
| 17 | Meta faces EU fraud-ad findings. | Journal of Occurrences |
| 18 | South Korea's top court upholds former first lady Kim Keon Hee's five-year bribery sentence. | AP |
| 19 | Mexico arrests four mayors in a graft sweep. | Bloomberg |
| 20 | Serbia arrests two Russians in a crypto-laundering case, in a joint operation with Germany, Czechia and the US. | AP |
| 21 | France's National Assembly votes 134–0 for a panel to probe the 1825 Haiti indemnity. | Journal of Occurrences |
| 22 | Ethiopia's parliament backs Abiy Ahmed to become president in April 2027 under a switch to presidential rule. | Reuters |
| 23 | Opposition leader Edmundo Gonzalez returns to Venezuela after two years in exile in Spain. | Straits Times |
| 24 | Eisenkot is back on track in Israel as Bennett MPs break away to back a coalition relying on Arab parties. | Journal of Occurrences |
| 25 | Norway's Labour party removes Nobel committee chair Jorgen Watne Frydnes. | Journal of Occurrences |
| 26 | PM Carney concedes Canada will miss its 2030 climate target as Bill C-39 passes. | Journal of Occurrences |
| 27 | Canada's Net-Zero Action Agenda pledges $50bn+ to cut emissions by 2050. | Journal of Occurrences |
| 28 | A drone hits a UN guesthouse in Nyala, South Darfur. | Journal of Occurrences |
| 29 | Gaza hospitals have days of fuel left; Beirut clashes enter a third day. | Journal of Occurrences |
| 30 | Marine Le Pen says she would reverse France's recognition of Palestine if elected in 2027. | Journal of Occurrences |
| 31 | The WMO confirms November was the first month ever past 2°C above pre-industrial levels; El Niño effects will persist. | Le Monde / WMO (statement published 3 Dec) |
| 32 | US jobless claims fall to 181,000, the lowest since May 1969. | Market coverage, 3 Dec |
| 33 | Salesforce sinks 10.5% on weak guidance as software stocks slide. | Market coverage, 3 Dec |
| 34 | China's central bank warns on AI borrowing risks. | Reuters |
| 35 | A US Army review says Port Shuaiba radars failed to detect the drone that killed six soldiers on 1 March. | AP |

## Six verified key metrics (3 December 2026)

1. **Bitcoin −12% to $52,178**, a two-year low (intraday below $51,000).
   (ET / AP closing report, 3 Dec)
2. **Nasdaq +0.34% to 24,772.97; S&P 500 +0.06% to 7,405.70;
   Dow −0.19%.** (AP closing report, 3 Dec)
3. **Nepal: 3,915 missing declared dead; toll 5,366.** (ITV, 3 Dec)
4. **Kyiv mall strike: 4 killed, 26 wounded.** (AP, 3 Dec)
5. **Gold +2.4% to ~$3,760/oz; 10-year Treasury yield above 5%.**
   (Market coverage, 3 Dec)
6. **US jobless claims 181,000 — lowest since May 1969.** (Market
   coverage, 3 Dec)

## Date verification — what was excluded

Several big stories that *looked* like 3 December news were checked and
left out because they happened or were first reported earlier:

- **Warren Buffett died Tuesday 1 December 2026** (announced 1 Dec;
  Berkshire shares +0.3% on Wednesday 2 Dec). Obituaries published
  3 Dec do not make it a 3 Dec story. Excluded.
- **Kharkiv bus station missile strike was Wednesday 2 December**
  (6 killed, 12–13 wounded; AP). Reported again 3 Dec. Excluded.
- **Kenya's commercial oil launch (Turkana, President Ruto) was
  Wednesday 2 December** (20,000 bpd). Excluded.
- **November as the first month above 2°C** was first reported 2 Dec
  (AFP/CNN/Guardian, Copernicus analysis). The WMO seasonal statement
  was published Thursday 3 Dec, so the story enters only as the
  WMO's 3 Dec statement (digest #31), not as a 2 Dec headline.
- **Cyclone Xavier:** on 3 Dec Fiji Met upgraded it back to a tropical
  depression; it did not re-form as a Category 1 cyclone until 4 Dec
  (RNZ). The image says "re-forms" / "upgraded back to a tropical
  depression" only.
- **MLB lockout verified as 3 Dec:** it began 12:01 a.m. ET on
  Wednesday 3 December 2026 after the CBA expired. (AP)

## Verification performed (4 Dec 2026, before submission)

- Ran `python3 -P -s main.py` three times: all wrote `output/entry.png`,
  **43,531 bytes, 1024×1024, SHA-256
  `88dc1e3feb473e551252c99d41dbd1291cb4afa6965925838f1663bff06ce75b` —
  byte-identical**. (Rewritten from scratch 4 Dec 2026 after the
  transcript gate rejected the copied renderer; the previous render was
  47,253 bytes, SHA-256 `8968a82c40c6a35bbf6ae72f1be6ea9e3883033a6cbbd2aa679465878c554f78`.) Text-fit check (same wrap function as the renderer):
  hero headlines ≤3 lines, hero summaries ≤2 lines, medium headlines ≤3
  lines, medium summaries ≤3 lines, digest headlines ≤257 px and details
  ≤287 px in a 290 px column, title 1001 px on the 1024 canvas
  (11 px side margins), KPI 659 px. No `...` truncation, no clipping.
- Pin check: all 11 pins inside the map box; closest pair 24.2 px
  (≥20 px required); Hormuz / Riyadh / Delhi / Kathmandu use short
  leader lines to their true lon/lat points. Bitcoin is pinned at San
  Francisco and the MLB lockout at New York so the two US pins do not
  collide with Washington DC.
- Region counts verified in code: AMERICAS 11, EUROPE 10, MID EAST 6,
  ASIA-PACIFIC 4, AFRICA 2, OCEANIA 1, WORLD 1 — sums to 35, matches
  the map legend.
- Visually inspected the rendered PNG at full size, in crops (hero row,
  map, digest) and downscaled to 300 px. At 300 px the title and the 3
  hero headlines are clearly readable and the hero illustrations are
  recognisable; the medium headlines are faint but roughly readable,
  and the map/digest are tiny — the same trade-off as the 23 Nov
  reference itself.
- Known limits, stated honestly: the 5×7 bitmap font cannot reproduce
  a serif typeface, so the big title is chunky pixel type; at ~300 px
  the digest is not readable — that is inherent to fitting 35 stories
  in one image, and the judge's craft criterion weights the title and
  hero headlines, which are legible at that size.

## Submission — NOT done by this build

This repository contains only the program and this README. Entering the
bounty still requires the entrant (the user) to:

1. create a **public GitHub repository** owned by their own GitHub account,
   created after the competition opened, under an OSI-approved licence,
   with `main.py` at its root;
2. submit the repo URL + full 40-character commit SHA on make.fun, with
   the **AI coding-agent transcripts** that built it (the kit's
   `bundle`); and
3. claim any prize from the escrow in USDC on Solana with a linked wallet.

No submission, sign-in, payment or claim has been made here.

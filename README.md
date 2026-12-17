# ScamSanket — स्कैम संकेत

**Recognise the warning signs, in your own language.**

ScamSanket helps people in India find an official warning related to a suspicious call or message. It matches a description to one of eight English advisory summaries and displays a short, prewritten action in English, Hindi or Marathi.

[Run locally](#running-the-application) · [Screenshots](#application-screenshots) · [Model calls](#all-model-calls) · [Results](#results) · [Sources](#official-advisory-sources-and-credits)

## Problem and intended users

A caller offers a family rent for a mobile tower but asks for a registration fee first. A family member remembers the offer in Marathi. Searching an English advisory by exact words may miss it entirely. ScamSanket lets the recipient or a relative describe the situation in familiar language, review a relevant warning and check its source.

The app cannot verify a caller, determine whether fraud occurred, recover funds or file a complaint. A missing match offers no assurance of safety.

## Key features

- **Check** masks common identifiers and asks for confirmation before a live search.
- **Why Param 2?** compares recorded semantic scores with keyword overlap across eight guides. Each ranking expands to show its English summary and source.
- **Guides** offers localized actions, a button to copy advice without the original message and a separate tip on recruitment fees.
- **Evidence** shows accuracy by language, correct rejections and the two missed decisions.
- **Reporting** provides separate routes for suspicious contact, financial loss and other cybercrime, independently of search results.

## Application screenshots

![Offline Keyword check with a fictional UPI payment request](screenshots/check.png)

<details>
<summary>Recorded Demonstration — Marathi tower offer and eight advisory scores</summary>

![Saved keyword and Param 2 rankings for a fictional Marathi mobile tower offer](screenshots/comparison.png)

</details>

<details>
<summary>Evidence — cross-language results and held-out retrieval accuracy</summary>

![Evidence dashboard showing 16 of 16 zero-overlap matches and 42 of 44 correct retrieval decisions](screenshots/evidence.png)

</details>

## How it works

The browser previews the masked input. The local server masks it again. For live checks, Param 2 embeds the description in the same vector space as the English summaries. ScamSanket normalizes vectors and computes cosine similarity as the dot product of each unit guide vector and the unit query vector.

The leading guide must meet a minimum score and lead over the runner-up. Ties and weak matches return **No clear match**. The interface displays the selected guide's authored action in the chosen language. No translation or text generation model runs.

## System architecture

| Component | Responsibility |
|---|---|
| HTML, CSS and JavaScript | Input review, guidance, comparison charts and language selection |
| Python loopback server | Serves local assets, exposes public evidence through `/info` and accepts reviewed text at `/check` |
| Retrieval engine | Ranks the eight summaries, applies decision rules and caches guide vectors in memory |
| Evaluation and evidence modules | Select thresholds on development cases, score held-out cases and validate saved reports |

## BharatGen Param 2 Embedding integration

[Param 2 Embedding](https://huggingface.co/bharatgenai/Param2-Embedding-1.4B) is the only AI model used at runtime. [The adapter](src/brain.py) sends HTTPS POST requests to `https://api-3cf4b59f.bharatgen.com/v1/embeddings` with Bearer authentication. Documents and queries use the same JSON structure.

```json
{"model":"param2-embedding","input":["example text"]}
```

The adapter reads `data[].embedding`, uses response indices when supplied and validates counts, dimensions and vector norms. The measured vectors had **2,048 dimensions**.

## All model calls

| Trigger | Input | Requests at batch size 8 |
|---|---|---:|
| First index build in a process | Eight public English summaries | 1 |
| Development evaluation | 16 masked synthetic queries | 2 |
| Held-out evaluation | 44 masked synthetic queries | 6 |
| Confirmed live search | One reviewed, masked description | 1 per search |
| Standalone demonstration capture | Eight public summaries and eight fictional queries | 2 total |

A full evaluation uses nine batches before retries, including the index. It saves public rankings from the same responses. In `present` mode, startup uses saved metrics and thresholds without an API request. The first confirmed check builds the index and embeds the query. Later checks reuse the index until shutdown.

One retry is possible for HTTP 429 and selected 5xx responses. Offline checks, recorded playback, browsing, copying and language changes make no model calls. A failed live request reports an error and withholds the semantic decision.

## Installation and setup

Python 3.10 or later is required. The app uses the standard library and needs no package installation, database or frontend build. On Windows, `Start ScamSanket.cmd` opens the menu. The commands below run from the project root. On macOS or Linux, substitute `python3` for `py -3`.

Live operation requires an authorized BharatGen key. The launcher accepts hidden terminal input or an existing `BHARATGEN_API_KEY` environment variable. It does not read a `.env` file. [The template](.env.example) contains blank settings only.

Optional settings include `SCAMSANKET_BATCH_SIZE` (1–8, default 8), `SCAMSANKET_TIMEOUT` (5–120 seconds, default 60) and `SCAMSANKET_PROGRESS=1` for batch timing without message content.

## Running the application

| Mode | Command or screen | Behavior |
|---|---|---|
| Offline Keyword | `py -3 main.py offline` | Local keyword checks and saved evidence, no key required |
| Recorded Demonstration | **Why Param 2?** in either session | Replays saved scores for fictional examples without new requests |
| Live Param 2 | `py -3 main.py present` | Fresh searches after confirmation, using saved thresholds |
| Live with fresh evaluation | `py -3 main.py live` | Runs a new benchmark before opening the app |

The default address is `http://127.0.0.1:8765/`. Options include `--port 8766` and `--no-browser`. Ctrl+C stops the local server.

## Example usage

In **Why Param 2?**, selecting **Mobile tower advance fee** and **मराठी** displays this fictional description.

> गच्चीवर मोबाइल मनोरा बसवून भाडे देऊ म्हणतात पण आधी नोंदणीचे पैसे मागितले.

The recorded comparison shows zero word overlap with every English guide. Param 2 ranked the mobile tower warning first. The interface language can change independently of the example language.

## Evaluation methodology

The [60 labelled synthetic cases](evaluation/cases.tsv) include 16 development and 44 held-out examples. Both methods use identical masking, splits and English summaries. The keyword baseline uses Jaccard similarity, the number of shared unique tokens divided by the number of distinct tokens across both texts.

[Threshold selection](src/measure.py) maximizes development accuracy, breaking ties by fewer incorrect guide selections, then smaller lead and score requirements. The selected minimum score and lead were 0.01 and 0.05 for keywords, and 0.70 and 0 for Param 2. Exact ties are rejected.

A correct decision selects the labelled guide for a covered scenario or declines an unrelated request. The held-out set contains 32 covered and 12 unrelated cases. The [recorded demonstration](evaluation/rankings.json) reuses test descriptions and adds no independent test cases.

## Results

<!-- RESULTS -->
| Retrieval | Correct decisions | Right guide on known | Rejected outside set | Wrong guides | All abstentions |
|---|---:|---:|---:|---:|---:|
| Keyword | 21/44 (47.7%) | 11/32 | 10/12 | 2 | 31 |
| Param 2 | 42/44 (95.5%) | 31/32 | 11/12 | 1 | 12 |

Param 2 returned 2048-dimensional vectors in 9 batches (excluding retries). Run time in UTC was 2026-12-17T12:02:47.401148+00:00.

**95.5%** represents 42 correct decisions on **44 held-out synthetic retrieval cases**. It measures advisory selection and rejection of unrelated queries. Real-world fraud detection accuracy has not been established.

### Languages tested

| Input | Keyword | Param 2 |
|---|---:|---:|
| English | 8/11 (72.7%) | 10/11 (90.9%) |
| Hindi | 3/11 (27.3%) | 11/11 (100.0%) |
| Marathi | 3/11 (27.3%) | 11/11 (100.0%) |
| Hinglish | 7/11 (63.6%) | 10/11 (90.9%) |

**16/16 with zero keyword overlap.** All eight covered Hindi and eight covered Marathi cases shared zero tokens with every English summary. Param 2 selected the correct guide in all sixteen. The keyword method abstained on all sixteen.

Each input group has four development and eleven held-out cases. Hinglish is mixed Roman-script input. Guidance is available in English, Hindi and Marathi. The Evidence dashboard and some technical explanations remain in English.

### Failure analysis

- **Routine QR payment.** A shopper paying for groceries received the UPI warning about receiving money. The guide scored 0.724, above the 0.70 threshold. The match missed the direction of payment.
- **Hinglish custody threat.** A caller demanded payment to release a son. The parcel warning scored 0.6403 and the family custody warning 0.6396. Both were below threshold, so the app returned no clear match.

[Keyword outputs](evaluation/keyword.csv) · [Param 2 outputs](evaluation/param2.csv) · [Metrics and thresholds](evaluation/metrics.json)
<!-- END -->

## Limitations

The small, authored dataset covers familiar topics and shares its themes with the development set. The English-only index disadvantages literal matching across scripts. Close scores can still produce ambiguous recommendations. Recruitment fraud has a manual tip but is outside the evaluated index. Live searches require API access. Official websites require connectivity.

## Privacy and security

**Use fictional descriptions only.** Masking can miss names, addresses, unusual handles and codes written as words. Remove private details before confirming. BharatGen’s external API processes confirmed live text under its own policies.

The app keeps the key on the backend, disables access logs and does not persist private search history. Public evaluation files contain fictional descriptions and results. The interface requests no microphone, camera, contacts or SMS access.

The server binds to loopback and checks request origin, host, mode and size. HTTPS redirects are refused. On Windows, the client uses trusted roots authorized for server authentication and server-supplied intermediates to avoid stale cached certificates. Other platforms use [Python’s default SSL context](https://docs.python.org/3.12/library/ssl.html#ssl.create_default_context). Certificate and hostname verification remain enabled. The local server is unsuitable for public hosting.

## Testing instructions

| Command | Effect |
|---|---|
| `py -3 main.py test` | Offline regression, privacy and loopback tests with simulated API responses |
| `py -3 main.py baseline` | Local keyword benchmark |
| `py -3 main.py evaluate` | Fresh API evaluation without opening the app |
| `py -3 main.py capture` | Refreshes the recorded examples using the API |
| `py -3 diagnose.py` | Compares verified TLS handshakes and sends one unauthenticated sample POST. HTTP 401 is expected when authentication is required. |

The launcher runs the offline tests first. Fresh evaluation and capture use API quota and replace their respective saved reports or rankings.

## Project structure

| Path | Contents |
|---|---|
| `main.py`, `Start ScamSanket.cmd`, `diagnose.py` | Launcher, Windows menu and connection diagnostics |
| [src/](src/) | Local server, interface, guide catalogue, embedding client, retrieval and scoring |
| [evaluation/](evaluation/) | Test cases, outputs, metrics, captured rankings and regression tests |
| [screenshots/](screenshots/) | Application views with fictional examples |

## Future improvements

Independent testing with regional speakers, more routine payment examples and a broader reviewed catalogue would help measure how well the system handles unfamiliar situations. Any hosted version would need authenticated access, server-side secret management, rate limits and a privacy review.

## Official advisory sources and credits

Built with AI coding assistance. The scenario labels, English summaries and localized actions were authored for this project. They paraphrase public guidance and imply no official endorsement. No external dataset was scraped or telephone number blacklisted.

| IDs or use | Authority and source | What informed the prototype |
|---|---|---|
| sim, tower | [TRAI press release 71/2025](https://www.trai.gov.in/sites/default/files/2025-08/PR_No.71of2025.pdf) | Disconnection threats, tower registration fees and impersonation |
| parcel, relative | [MHA warning through PIB](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2020570&lang=2&reg=48) | False allegations about parcels, relatives in custody and video coercion |
| receive, remote, invest | [NPCI fraud awareness](https://www.npci.org.in/fraud-awareness) | QR and UPI PIN misuse, untrusted apps and fake investments |
| power, reporting | [DoT launch note via PIB](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2011383&lang=2&reg=48) | Threats involving electricity connections and suspected telecom fraud reporting |
| Job offer tip | [Delhi Police on recruitment fraud](https://cyber.delhipolice.gov.in/Jobfraudcallcentre.html) | Manual advice in Guides, excluded from the eight indexed topics and benchmark |
| Suspicious contact | [Chakshu](https://sancharsaathi.gov.in/sfc/) and [TRAI guidance](https://www.trai.gov.in/sites/default/files/rti/RTI_June_18072025.pdf#page=116) and [DoT reporting guidance via PIB](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2021676&lang=2&reg=48) | Choose Chakshu for suspected fraudulent calls, SMS and WhatsApp messages within the indicated reporting window |
| Financial loss | [National portal](https://cybercrime.gov.in/), [MHA on 1930](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2287674&lang=1&reg=1) and [RBI](https://rbi.org.in/Scripts/BS_PressReleaseDisplay.aspx?prid=53185) | Prompt contact with the bank and financial cyber fraud reporting |

# ScamSanket · स्कैम संकेत

**Recognise the warning signs, in your own language.** A multilingual guide to suspicious calls and messages in India.

**16/16 correct with zero keyword overlap.** Eight Hindi and eight Marathi descriptions of covered situations shared no keywords with any of the eight English guides. Param 2 retrieved the correct guide for every one.

**95.5% retrieval accuracy** means 42 correct decisions across **44 held-out synthetic retrieval cases**. Param 2 found 31 of 32 relevant guides and declined 11 of 12 unrelated requests. This benchmark does not measure real-world fraud detection accuracy.

## Start here

1. Extract the ZIP and open the **ScamSanket** folder. Install Python 3.10 or newer if needed. Python 3.12.3 was tested on Windows 11. No packages are required.
2. Double-click **Start ScamSanket.cmd**. Choose **2** for the offline demo. No key is needed.
3. Open **Why Param 2?**. Choose the mobile tower example and switch from English to Marathi. Select a bar for its source summary. Open **Evidence** to inspect the measured results and mistakes.
4. For new live searches, stop the app with **Ctrl+C**, reopen it and choose **4**. Check the displayed URL against your organiser email. Enter your key only at the hidden terminal prompt.
5. In **Check**, use a fictional description. Select **Review text**, remove anything private and confirm only when ready. **Guides** and the reporting panel work without model access.

Keep the terminal open during the demo. Press **Ctrl+C** to stop. Menu option **3** runs tests. Option **1** spends API quota on a fresh evaluation and creates an export. The included demo already has measured results.

[Run commands](#install-and-run-locally) · [Project files](#project-files) · [Results](#results) · [Architecture](#architecture) · [API calls](#all-model-calls) · [Privacy](#privacy-and-security) · [Demo](#one-minute-demo) · [Presentation](#three-minute-presentation) · [Judge questions](#ten-questions-judges-may-ask) · [Sources](#source-register)

## Three ways to use ScamSanket

| Mode | Where to find it | What happens |
|---|---|---|
| **Offline Keyword** | Check, option 2 | Compares words on this computer. No API request. |
| **Recorded Demonstration** | Why Param 2? | Replays saved scores for fictional examples. Switching languages makes no API request. |
| **Live Param 2** | Check, option 4 or after option 1 | Sends a confirmed description to BharatGen for a fresh embedding. Option 1 also reruns the full evaluation. |

**Privacy warning.** Automatic masking can miss personal information. Use fictional examples only. Remove names, addresses, account details and codes before confirming. BharatGen’s external API processes confirmed live text.

![Offline Keyword check with a fictional UPI payment request](screenshots/check.png)

<details>
<summary>Recorded Demonstration — Marathi tower offer and eight advisory scores</summary>

![Saved keyword and Param 2 rankings for a fictional Marathi mobile tower offer](screenshots/comparison.png)

</details>

<details>
<summary>Evidence — cross-language results and held-out retrieval accuracy</summary>

![Evidence dashboard showing 16 of 16 zero-overlap matches and 42 of 44 correct retrieval decisions](screenshots/evidence.png)

</details>

## Project files

| File or folder | Purpose |
|---|---|
| `Start ScamSanket.cmd` | Windows menu and Python version check |
| `main.py` | Command-line launcher, tests, evaluation and export |
| `diagnose.py` | Key-free HTTPS diagnostics |
| `screenshots/` | Offline application views with fictional data |
| `src/` | Web interface, local server, guidance catalogue, API adapter, search and scoring |
| `evaluation/cases.tsv` | 60 labelled fictional descriptions and their development or test split |
| `evaluation/keyword.csv` and `evaluation/param2.csv` | Both methods’ predictions and expected outputs |
| `evaluation/metrics.json` | Counts, thresholds, input fingerprint and model metadata |
| `evaluation/rankings.json` | Saved public examples for the interactive bars |
| `evaluation/test_*.py` | Regression, privacy and integration checks |
| `.gitignore`, `.env.example` and `requirements.txt` | Exclusions, blank settings and dependency information |

## Preparing a submission

Use the contents of this folder with **README.md** at the repository root. Include both `src` and `evaluation`. Exclude private settings, virtual environments, caches and generated exports. A fresh full evaluation writes the latest metrics and report into this guide and creates a new numbered copy under `dist`. Review the copy before sharing. The launcher never publishes anything.

## Problem and intended users

A parent hears a demand for money on a call. They remember the situation in Marathi or Hinglish. The relevant advisory is written in English. ScamSanket retrieves a related, source-linked warning and shows a short action in the family's chosen language. The user can copy that action without forwarding the original message. The reporting route is chosen by the user and remains available if retrieval fails.

This independent prototype uses fictional examples. It cannot verify an identity, diagnose fraud, recover funds or file a report. Check information independently. A weak result is never clearance to pay.

ScamSanket is for people in India and family members helping them understand a suspicious demand. The service matches eight topics to English summaries. Hinglish is a supported input style. The guidance controls offer English, Hindi and Marathi. The Evidence screen and technical diagnostics use English. A [Delhi Police job offer tip](https://cyber.delhipolice.gov.in/Jobfraudcallcentre.html) is available manually in Guides and is outside the search index.

## Try the comparison

Open **Why Param 2?** in offline mode. Select a tower offer or UPI request, then switch between English, Hindi, Marathi and Hinglish. Select any score bar for the underlying source. The language menu changes the guidance independently. Expand the seven-step pipeline for a walkthrough.

The bundled [rankings](evaluation/rankings.json) contain separate, genuine Param 2 captures of eight public test descriptions against all eight summaries. Both Hindi and Marathi examples in each topic have zero Jaccard overlap with every guide. Param 2 selected the relevant guide in all four. The replay uses the recorded cosine scores and the original decision rule. It never submits a private search or looks up a user message in the test set. Minor numeric differences between batches are possible. The [benchmark](#results) and its error analysis use the original CSV predictions.

**Evidence** shows overall and per-language decisions, differences in percentage points, how often unrelated requests were rejected and both missed decisions. The routine QR purchase resembles the receiving-money warning. The Hinglish custody threat scored below the floor with two close police impersonation topics.

## Install and run locally

Use Python 3.10 or newer, with no pip packages, database or build step. Offline use needs no account. Live use requires an authorised BharatGen key. On Windows, extract everything, then double-click **Start ScamSanket.cmd**. Choose 2 for the offline demo, 4 for live searches with saved evidence or 1 to rerun the full evaluation. On macOS or Linux use the same commands below with python3 if needed. Open the loopback address printed by the server on that computer. Press Ctrl+C to stop.

| Command | What happens |
|---|---|
| py -3 diagnose.py | Check HTTPS and the authentication challenge without your key |
| py -3 main.py test | Run isolated offline tests including a temporary HTTP server |
| py -3 main.py offline | Run tests, calculate keyword results for this session, open the local app |
| py -3 main.py baseline | Run tests and the keyword benchmark only |
| py -3 main.py present | Load validated scores and thresholds. Only a confirmed search starts embedding |
| py -3 main.py capture | Optional refresh of demo scores for two topics across four languages. Restart the app to load the file |
| py -3 main.py live | Run tests, request your key privately, evaluate, prepare a fresh export and open the app |
| py -3 main.py evaluate | Same live evaluation and export without serving the app |

On Windows, `py -3 main.py live` works from the extracted project directory. In a fresh folder with Python installed, start with `py -3 main.py test`. A virtual environment is optional.

Default URL is http://127.0.0.1:8765/ . If busy, append `--port 8766`. Add `--no-browser` to launch manually. Keep the terminal open. The server is for local use only.

**Key handling.** Compare the exact endpoint, model ID, authentication header and request format below with your own official event instructions before using a key. If the URL differs, stop and confirm with the organisers. Supply only your team's key at the hidden terminal prompt. Alternatively the launcher reads an existing BHARATGEN_API_KEY environment variable. It does not parse .env files or store the key. The blank .env.example lists supported variables. Avoid command-line secrets, screenshots of secrets and public key entry. Never request another team's key.

The adapter targets POST https://api-3cf4b59f.bharatgen.com/v1/embeddings using JSON with model `param2-embedding` and input as a string array. It expects data rows with embedding vectors and optional zero-based indices, otherwise response order is assumed. The app sends the key only in the Authorization header using Bearer authentication. The body contains exactly two fields, for example `{"model":"param2-embedding","input":["example text"]}`. Documents and queries use the same payload format. Redirects are refused. `SCAMSANKET_BATCH_SIZE` sets 1–8 texts per request. `SCAMSANKET_TIMEOUT` sets a socket timeout of 5–120 seconds, default 60. `SCAMSANKET_PROGRESS=1` prints batch type, size and time without text or credentials. A 401/403 means check event access. For 400/422 check the payload and documented batch size. For 429 wait and respect event limits. A timeout or bad response stops evaluation and produces no new live export.

### TLS troubleshooting

Run `py -3 diagnose.py` from the project directory. It compares two verified TLS handshakes and sends a single key-free POST with the literal sample above. HTTP 401 is the expected authentication challenge. This diagnostic does not evaluate a model or test a key.

On the Windows 11 machine tested on 17 December 2026, Python 3.12.3 with OpenSSL 3.0.13 selected an expired ISRG Root X2 cross-certificate from the Windows intermediate cache. The server supplied a valid replacement. ScamSanket uses the Windows ROOT store filtered for server authentication, allowing the peer to supply intermediates. Other platforms use Python defaults. Hostname and chain verification remain required. This changes only the application. See [Python SSL context documentation](https://docs.python.org/3.12/library/ssl.html#ssl.create_default_context). If verification fails, check time sync and trusted roots, then compare the diagnostic on a second network. Never turn verification off.

## Results

<!-- RESULTS -->
| Retrieval | Correct decisions | Right guide on known | Rejected outside set | Wrong guides | All abstentions |
|---|---:|---:|---:|---:|---:|
| Keyword | 21/44 (47.7%) | 11/32 | 10/12 | 2 | 31 |
| Param 2 | 42/44 (95.5%) | 31/32 | 11/12 | 1 | 12 |

Param 2 returned 2048-dimensional vectors in 9 batches (excluding retries). Run time in UTC was 2026-12-17T12:02:47.401148+00:00.

Synthetic examples only. These counts evaluate guide selection, not whether a sender committed fraud. The same eight English summaries serve both methods. Decisions include correct abstentions. A correct refusal on an unrelated example is different from finding the right guide.

### Keyword baseline

Development-selected minimum score and lead over second place are 0.01 and 0.05.

| Input | Correct decisions | Right guide on known | Rejected outside set | Wrong guides | All abstentions |
|---|---:|---:|---:|---:|---:|
| en | 8/11 (72.7%) | 6/8 | 2/3 | 1 | 4 |
| hi | 3/11 (27.3%) | 0/8 | 3/3 | 0 | 11 |
| mr | 3/11 (27.3%) | 0/8 | 3/3 | 0 | 11 |
| hinglish | 7/11 (63.6%) | 5/8 | 2/3 | 1 | 5 |

[All inputs and actual outputs](evaluation/keyword.csv)

#### Held-out errors

- Missed a covered guide (21)
  - दूरसंचार विभाग के नाम पर मेरी सभी सिम बंद करने की धमकी दी और तुरंत पहचान जाँचने को कहा। Expected **sim**, returned **none**. First was invest (0.000), ahead of parcel by 0.000.
- Matched an unrelated query (2)
  - The shopkeeper displayed a QR code for me to pay for groceries at the counter. Expected **none**, returned **receive**. First was receive (0.194), ahead of invest by 0.072.
- Selected the wrong topic (0)

A low score or narrow lead can hide a relevant guide. Shared vocabulary or subject matter can trigger a false match even on a routine request. Read the per-language guide hits separately from correct rejections.

English-only indexing gives the word baseline no overlap on many Devanagari queries. Rejections alone can create the appearance of success on these languages.

### Param 2

Development-selected minimum score and lead over second place are 0.7 and 0.

| Input | Correct decisions | Right guide on known | Rejected outside set | Wrong guides | All abstentions |
|---|---:|---:|---:|---:|---:|
| en | 10/11 (90.9%) | 8/8 | 2/3 | 1 | 2 |
| hi | 11/11 (100.0%) | 8/8 | 3/3 | 0 | 3 |
| mr | 11/11 (100.0%) | 8/8 | 3/3 | 0 | 3 |
| hinglish | 10/11 (90.9%) | 7/8 | 3/3 | 0 | 4 |

[All inputs and actual outputs](evaluation/param2.csv)

#### Held-out errors

- Missed a covered guide (1)
  - Fake lag raha hai, inspector bola mera beta thane mein hai aur use chhodne ke liye paise mangta hai. Expected **relative**, returned **none**. First was parcel (0.640), ahead of relative by 0.001.
- Matched an unrelated query (1)
  - The shopkeeper displayed a QR code for me to pay for groceries at the counter. Expected **none**, returned **receive**. First was receive (0.724), ahead of remote by 0.089.
- Selected the wrong topic (0)

A low score or narrow lead can hide a relevant guide. Shared vocabulary or subject matter can trigger a false match even on a routine request. Read the per-language guide hits separately from correct rejections.

See [machine-readable counts](evaluation/metrics.json).
<!-- END -->

See [labels](evaluation/cases.tsv), [keyword predictions](evaluation/keyword.csv) and [Param 2 predictions](evaluation/param2.csv). A successful live run writes evaluation/param2.csv and metrics.json, updates this table, and places only the selected project files in a fresh dist/ScamSanket-NN directory. Review its contents before publishing. The latest successful live results persist on disk if someone later uses offline mode. The Evidence screen reads validated benchmark files in either mode. Offline checks use only keyword overlap. Do not attribute a prior run to different code or data.

## Architecture

A vanilla JS interface (`src/index.html`, `app.js`, `insights.js`, `styles.css`) calls the Python loopback server (`src/server.py`) at `/info` and `/check`. The server restricts browser origins, host, request length and content type. A mode check prevents an offline tab from silently submitting to a new live session. Both the server and `src/measure.py` share the catalogue, retrieval logic and thresholds from `src/catalogue.py` and `src/search.py`. Only `src/brain.py` handles model traffic.

### How it works

1. Eight authored English summaries, each linked to an advisory, form the index. Localized titles and guidance in English, Hindi and Marathi are fixed UI content. No translation model is involved.
2. The user describes a fictional situation. A browser preview masks many numbers, handles and links. Names and other private details can remain. Review before sending. The server also masks the input and makes one embedding request for a confirmed live query.
3. For query q and guide d, cosine similarity is `sum(qᵢ × dᵢ) / (‖q‖₂ × ‖d‖₂)`. Normalize each vector once, then compute its dot product with each guide using `math.fsum`. Zero, nonfinite and inconsistent vectors are rejected. The leading document must meet both the score floor and the minimum gap above second place. Ties are rejected. There is no reranker. The source summary and link explain the suggested guide. A separate keyword baseline never changes the semantic ranking.
4. The reporting panel is manual. People who have lost money should act immediately without waiting for a score. The app never calls, files or automatically sends messages. The family button copies only the selected prewritten warning, action and organisation.

## All model calls

All runtime inference uses BharatGen Param 2 Embedding via `src/brain.py → embed()`. There is no other model, LLM, translation API, vision, voice, external ranking or tracking service. All product and evaluation calls go to the same endpoint above.

| Trigger and code | Exact inputs | Use and lifetime |
|---|---|---|
| First live retrieval, src/search.py Engine.semantic | Eight public English summaries, document mode | In-memory index, reused until shutdown |
| Live development evaluation, src/measure.py run_method | 16 masked synthetic descriptions in query mode | Select score floor and gap. Save rows, decisions and metrics only |
| Live held-out evaluation, same function | 44 masked synthetic descriptions in query mode | Measure the frozen gates. Save cases, results and counts |
| Optional capture, src/evidence.py | Eight public guides, then eight public test descriptions | Saves only public rankings and capture metadata. No change to the benchmark |
| Confirmed live user search, src/server.py do_POST → Engine.check | One reviewed, masked description in query mode | Rank guides for this request, no saved user history |

At batch size eight, a full evaluation needs nine batches before retries. Its rankings are saved from the same responses. A separate capture needs two batches. Presentation mode reuses the validated benchmark and makes zero calls at startup. Its first confirmed check embeds the eight guides once and the description once. Subsequent checks reuse the in-memory index and embed only the new description. One retry is allowed after a short pause for 429 and selected 5xx responses. Counted batches exclude retries. A live query error explicitly withholds the semantic result. Offline keyword mode, browsing, copying, changing language and the reporting panel make zero inference calls. Unit-test fixtures never supply product or benchmark results.

## Evaluation design and limitations

60 synthetic descriptions cover English, Hindi, Marathi and mixed Roman-script Hinglish. The latter is a writing style. For each language group, the held-out split contains one scenario for each of eight topics and three out-of-scope examples. The 16 development examples are disjoint from the 44 held-out examples but share the same source set and themes. Some negatives deliberately contain words such as QR, bill, screen or parcel.

Both methods use the same text, corpus and split. Keyword search measures Unicode-aware token Jaccard similarity. Param 2 uses normalized cosine. Each chooses a separate score and lead on a fixed grid using only the development labels, maximizing decision accuracy, breaking ties by fewer wrong guides then smaller gap and floor. See src/measure.py. The held-out labels do not select gates. A correct non-match counts as a correct decision. We also give the separate numbers for relevant and unrelated queries. These are small, hand-labelled retrieval checks. They do not establish real-world fraud sensitivity, financial protection or model performance across India. Close topics, code switching, omissions and ordinary messages containing financial terminology can all confuse the system. A match is a candidate to review. No match is never a guarantee of safety.

### Privacy and security

No microphone, camera, contacts, SMS access, analytics or background monitoring are used. No browser storage, local database or query log is used for private messages. The current text stays on screen until cleared or the page is left. The browser and server masking rules are incomplete. Use synthetic examples only. The UI does not save searches, and local access logging is disabled. Live text reaches the event API and is subject to its policies. External sources open only after a click. This prototype is not hardened for internet hosting.

### Deployment

For judging, use one laptop with the loopback server and enter the key before screen sharing. A public repository can contain the source and synthetic results. Static hosting alone cannot protect an API credential. Before any hosted pilot, use an authenticated HTTPS backend, managed secret storage, quotas, rate limits, redacted logging and documented data retention. Replace the development HTTP server and review consent, access controls and incident response. Never bundle the key into browser code.

## Credits and next steps

Built with AI coding assistance. Runtime inference uses only [BharatGen Param 2 Embedding](https://huggingface.co/bharatgenai/Param2-Embedding-1.4B). Scenario labels and localized text were created for this project. Validate localized wording with native speakers, expand the reviewed index, and run a larger blind evaluation with consent and privacy review before considering deployment.

## One-minute demo

Start with `py -3 main.py offline`. All examples in **Why Param 2?** replay genuine saved scores. For a new confirmed live search, use `py -3 main.py present` and enter your key privately.

1. **0–15 s** · Choose the mobile tower scenario. Select English and switch to Marathi. Ask how a family can find an English warning when describing a call in Marathi.
2. **15–30 s** · Compare the two decisions. The Marathi description shares zero words with the guides. Expand the highest cosine bar and show the English source.
3. **30–40 s** · Change the interface language to Marathi to reveal the authored action. Expand the retrieval pipeline and select the embedding step.
4. **40–50 s** · Open Evidence. Show 42/44 versus 21/44 held-out decisions and discuss the ordinary QR purchase and missed custody threat.
5. **50–60 s** · Open Check. Point out the masked preview and the independent reporting options. Never send real personal details or make an actual report during the demonstration.

## Short project description

ScamSanket helps Indian families find a relevant official warning when a suspicious caller pressures them to act. BharatGen Param 2 Embedding compares descriptions in English, Hindi, Marathi and Hinglish with eight English summaries. Users can read a short action in their preferred interface language, check the source and copy advice without forwarding the original message.

## Problem statement for the form

A caller threatens to cut off a SIM or claims that a relative is in police custody. The person under pressure may remember the demand in Marathi or Hindi, while the relevant advisory uses formal English. Searching for the exact words can miss the warning. Families need a quick way to describe what happened, find relevant guidance across languages, and see where to report an incident even if the search fails. ScamSanket addresses that gap with multilingual retrieval, human-written actions and reporting options that remain visible independently of the model.

## Before presenting

Run `py -3 main.py present` privately to reuse the evaluation. Check the URL against the organiser email and use the hidden prompt. Wait for the results and open the printed local address. Confirm **Live Param 2** before sharing the browser. Close private tabs. Never demonstrate with real banking details or place a call. If connectivity fails, use the local Guides and reporting panel. Use `py -3 main.py offline` for a fresh keyword rehearsal and identify saved live results by their date.

## Interactive comparison

Open **Why Param 2?** and select the mobile tower example. Move from English to Marathi. Point out the zero word overlap, the eight cosine bars and the selected guide. Expand a bar, then the pipeline. Switch the guidance language. The screen replays separately captured scores, so it works without a network. Use **Check** with the Live Param 2 badge for a fresh inference.

## Five live examples

The following were checked through the running local app on 17 December 2026. The first four are example buttons. These extra checks are outside the 44 held-out decisions. A score measures topic similarity.

| Input | Fictional description | Param 2 result and cosine | Keyword result |
|---|---|---|---|
| English | A buyer wants me to scan their QR code and type my UPI PIN to receive money. | receive · 0.921 | receive |
| Hindi | मोबाइल कंपनी के नाम पर फ़ोन आया कि अभी पहचान नहीं बताई तो सिम काट देंगे। | sim · 0.811 | none |
| Marathi | छतावर टॉवर बसवण्यासाठी कंपनी आधी शुल्क मागते आणि दर महिन्याला भाडे देण्याचे सांगते. | tower · 0.784 | none |
| Hinglish | Courier ke naam pe police ka video call aaya. Keh rahe hain parcel me drugs hai aur case hatane ke paise chahiye. | parcel · 0.834 | parcel |
| Hindi | बिजली वाले बनकर बोल रहे हैं कि अभी इस लिंक पर बिल भरो वरना रात में कनेक्शन काट देंगे। | power · 0.782 | none |

For a control, try “I am looking for a bus timetable.” The live app returned no clear match. It also abstained on “Someone called me and asked me to do something.” A request to pay an interview registration fee fell outside the index. Open Guides to show the separate job offer tip.

## Two-minute demonstration

**0–15 seconds** · Open Check. “Imagine a caller offering your family rent for a mobile tower. They want money first. You remember the conversation in Marathi. Which official warning would you search for?”

**15–40 seconds** · Select the Marathi example and choose Review text. “This is fictional. ScamSanket masks common identifiers and lets me inspect the exact wording. Names can slip through, so I must remove private information.” Choose Send to Param 2.

**40–65 seconds** · Expand How did it match? “The English index mentions a tower and registration fees. Word overlap missed this Marathi description in our rehearsal. Here are today's two closest guides and the decision.” Point to the actual output. If it misses, open Guides and show the tower entry manually.

**65–85 seconds** · Switch the interface to Marathi. “The action is written in advance. I can inspect the English source summary, follow TRAI's link, or copy the advice for family without forwarding the caller’s demand.”

**85–100 seconds** · Select Money lost to fraud. “This route works even during a service outage. You can see 1930, the bank reminder and the national portal immediately.” Leave the links unopened.

**100–120 seconds** · Open Evidence and point out the two errors. “On 17 December, Param 2 got 42 of 44 held-out decisions right. Keywords got 21. A routine payment fooled both. The tool offers a warning to check. Only an independent check can settle what happened.”

## Three-minute presentation

**0–40 seconds · The problem**

“Suppose your mother calls you because someone says her SIM will stop working tonight. She remembers the threat in Hindi. You find a long English advisory and have to work out which part applies while the caller is still pushing for action. We built ScamSanket to shorten that search. The intended user can be the person receiving the call or a relative helping them. Our starting point is a very simple question. What did they ask you to do?”

**40–90 seconds · How it works**

“We wrote eight short English summaries linked to official sources. We also wrote actions in three languages. When we build the index, BharatGen Param 2 Embedding converts the summaries into vectors. We normalize and keep those vectors in memory. A person reviews a masked description before sending it to the same model. We compare the query vector to each guide using cosine similarity. When the best match falls below our chosen threshold or the top scores tie, ScamSanket can decline to choose. It generates no advice. You can look at the source, copy a reviewed action or select a reporting route even if the model is unavailable.”

**90–140 seconds · What we measured**

“We wrote sixty fictional descriptions in English, Hindi, Marathi and Hinglish. Sixteen examples helped us choose the decision rules. We kept forty-four separate for scoring. Each group had eight covered topics and three unrelated situations. Word overlap correctly handled twenty-one decisions. Param 2 handled forty-two. It found thirty-one of the thirty-two relevant guides and rejected eleven of twelve unrelated queries. On this small sample the strongest difference was in Hindi and Marathi. Param 2 found all sixteen relevant guides there. The English word baseline missed all sixteen.”

**140–180 seconds · What failed and what comes next**

“A normal shop payment mentioned a QR code and triggered a receiving-money warning. A Hinglish threat about a son in custody was too close to another police impersonation scenario and fell below the threshold. Those errors are why we keep the source visible and never tell someone a transaction is safe. Our next step is to test new descriptions with regional speakers, add routine lookalikes, and evaluate additional topics on fresh cases before expanding the index.”

## Ten questions judges may ask

1. **Why use embeddings here?** A Marathi tower request can have zero shared tokens with the English summary. In the rehearsal its cosine was 0.784 and the keyword method abstained.
2. **Which models run?** Only `param2-embedding`. Text masking, scoring, language switching and reporting are deterministic. All actions are authored.
3. **What did the API actually return?** The live run produced 2,048-dimensional vectors across nine logical batches. Eight guides are cached in memory. Each confirmed search embeds one description.
4. **Why report 44 when there are 60 cases?** Sixteen select the score floor and lead separately for each method. Using them again for the headline would mix calibration and evaluation.
5. **What is the baseline?** Unicode token Jaccard overlap on the same English summaries, with the same masking and splits. It is a deliberately simple comparator and has a script disadvantage.
6. **Is a similarity of 0.8 an 80% fraud probability?** No. Similar wording occurs in both genuine and fraudulent requests. The score ranks a warning by topic.
7. **Where did the model fail?** The shop QR example crossed the 0.70 floor at 0.724. The custody threat ranked parcel around 0.640, just ahead of relative. We kept both failures and did not tune on them.
8. **What happens to sensitive data?** Use fictional inputs only. The person reviews the masked text. Confirmed live text reaches BharatGen. The local app keeps no search history. The provider's policy governs external processing.
9. **Can it handle every scam or language?** No. The search covers eight topics and four tested input groups. Job offers have a separate manual tip. Guidance is in English, Hindi and Marathi. Independent language review and larger blind tests are needed.
10. **How would you deploy it?** For the event, keep it on one laptop. For a hosted pilot, use an authenticated backend, secret manager, usage limits and privacy review. A public frontend must never receive the competition key.


## Source register

All guide descriptions are short authored examples. English, Hindi and Marathi actions are paraphrases for a prototype. They are not statements of official endorsement or literal translations by the authorities. The card IDs below are used by the evaluation. Review guidance against the linked pages if policies change.

| IDs or use | Authority and source | What informed the prototype |
|---|---|---|
| sim, tower | [TRAI press release 71/2025](https://www.trai.gov.in/sites/default/files/2025-08/PR_No.71of2025.pdf) | Disconnection threats, tower registration fees and impersonation |
| parcel, relative | [MHA warning through PIB](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2020570&lang=2&reg=48) | False allegations about parcels, relatives in custody and video coercion |
| receive, remote, invest | [NPCI fraud awareness](https://www.npci.org.in/fraud-awareness) | QR and UPI PIN misuse, untrusted apps and fake investments |
| power, reporting | [DoT launch note](https://sancharsaathi.gov.in/SancharSaathiDocuments/ImportantDocuments/DoT%20Press%20Release-%20Hon%27ble%20Union%20Minister%20of%20Communications%20Shri%20Ashwini%20Vaishnaw%20launches%20Digital%20Intelligence%20Platform%20%26%20Chakshu%20Module%20on%20Sanchar%20Saathi%20-%2004.03.2024.pdf) | Threats involving electricity connections and suspected telecom fraud reporting |
| Job offer tip | [Delhi Police on recruitment fraud](https://cyber.delhipolice.gov.in/Jobfraudcallcentre.html) | Manual advice in Guides, excluded from the eight indexed topics and benchmark |
| Suspicious contact | [Chakshu](https://sancharsaathi.gov.in/sfc/) and [TRAI guidance](https://www.trai.gov.in/sites/default/files/rti/RTI_June_18072025.pdf#page=116) and [DoT reporting example](https://www.sancharsaathi.gov.in/SancharSaathiDocuments/ImportantDocuments/DoT%20combats%20Cyber-frauds%3A%20Central%20system%20to%20stop%20spoofed%20calls%20to%20be%20commissioned%20shortly.pdf) | Choose Chakshu for suspected fraudulent calls, SMS and WhatsApp messages within the indicated reporting window |
| Financial loss | [National portal](https://cybercrime.gov.in/), [MHA on 1930](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2287674&lang=1&reg=1) and [RBI](https://rbi.org.in/Scripts/BS_PressReleaseDisplay.aspx?prid=53185) | Prompt contact with the bank and financial cyber fraud reporting |

No external dataset was scraped. No telephone number is scored or blacklisted. The synthetic labels refer to a relevant warning category only.

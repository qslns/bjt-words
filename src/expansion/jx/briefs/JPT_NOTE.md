# JPT 창 카드 — 덧붙임 (12/1 · 다른 지시문보다 이게 우선)

Read in this order: `WRITER_BRIEF.md` → `/home/claude/work/expansion/CARD_SPEC.md` → `LV_NOTE.md` → `LV_NOTE2.md` → `LV_NOTE3.md` → this note. Where they differ, THIS NOTE WINS.

## What these cards are
The app gets a new section "JPT 단어": words and expressions the learner must know for the **JPT** (YBM's Japanese Proficiency Test — listening PART 1 photo description, PART 2 question–response, PART 3 short conversations, PART 4 short talks; reading PART 5 kanji reading/writing and same-meaning/same-usage, PART 6 error correction, PART 7 fill-in-the-blank, PART 8 passages).
The learner is Korean, roughly N4, reads Japanese readings only in hiragana (katakana is hard for him). He takes the JPT on Dec 20 aiming at 600 and will study ONLY these cards plus the basic deck, so every card must stand on its own and be right.

## Sheet (`sheet.json` in your folder)
Per card: `id` (30000+), `jn`/`no` (rank in the JPT section), `w`, `r`, `cat` (→ your `c`), `kind` (list group: 1자 한자 · 2자 한자 · 동사 · 부사 · 가타카나어 · い형용사 · な형용사 · 복합동사 · 의성어·의태어 · 문법표현 · 관용표현 · 속담), `hint` (short Korean hint of the INTENDED SENSE), `kanji` (훈음 `h` — use verbatim), `homophones`, `note`.
- `hint` only tells you which sense is meant. Write `m` yourself (short dictionary-style Korean; for common words it will naturally be the usual equivalent). If the word has several senses, the hinted one comes first.
- Keep `w` and `r` exactly. If one looks wrong (typo, non-standard reading or spelling), do NOT silently fix it: keep it and report it in your final message.

## Fields that differ from the other briefs
- `t`: always `"B"`. `c`: the sheet's `cat` (j1 j2 jv jc ja jd jo jg ji jp kata).
- Scenes `s` — JPT part style. Use ONLY these six:
  - `p1` 사진 묘사: one sentence describing what can be SEEN in a photo — a person's posture, action or clothes (〜ています), where things are or what state they are in (〜てあります, 〜が並んでいます, 〜に置かれています). Third person. No dialogue, no feelings, no reasons, no names.
  - `p2` 질의응답: one natural spoken line — a question, a request, an invitation, or a reply to one.
  - `p3` 회화: one line out of a short conversation between two people (home, shop, station, school, hospital, office, phone).
  - `p4` 설명문: one line out of a short talk — station/store announcement, guidance, weather or news item, speech, recorded message.
  - `p7` 독해 문장: one self-contained written sentence (the kind used in kanji-reading or fill-in questions).
  - `p8` 독해 지문: one sentence out of a letter, e-mail, essay, notice or article.
  Each card has 2 sentences with two DIFFERENT scenes, at least one of them a listening scene (p1–p4). Use `p1` whenever the word is something visible (things, places, postures, movements, appearance, weather). Spoken scenes are です・ます; `p3` may be casual between friends or family when that is where the word lives (then the whole line is casual). `p4` is polite. `p7`/`p8` are written style (plain or polite, consistently).
- Sentences are ordinary JPT material: daily life, shopping, transport, travel, school, hobbies, health, weather, neighbours and ordinary office life — not business negotiation. 12–35 characters (max 45).
- Context readings in THESE cards follow ordinary speech, not the business deck: 私 = わたし (わたくし only inside a formal speech or announcement), 明日 = あした in conversation (あす in announcements and written style), 今日 = きょう. All other reading rules stay as in the briefs.
- `p` (≤70 Korean chars) is the card's point. Write the typical collocations or set phrases in 「」, the reading trap (long vowel, small っ, voiced sound, on-yomi vs kun-yomi, a look-alike kanji), same-sound or look-alike words to tell apart (use `homophones`), and how it differs from a near synonym. You may say in which kind of sentence it typically appears (묘사문 · 회화 · 안내문 …). Do NOT claim it "was on the exam", do not cite test items, do not invent frequency statements.
- `y`: give a synonym or an easy paraphrase whenever one exists — the exam asks for same-meaning choices. Especially for adverbs, 의성어·의태어, idioms and grammar patterns.
- Katakana words (`c` = kata): `r` = the katakana itself, `o` = `english(뜻)`, and START `p` with the hiragana spelling in parentheses so he can read it: `(すけじゅーる) …`. Never write readings in Hangul.

## By kind
- **1자 한자 (j1)**: usually a kun-reading word. `st`: the kanji's picture → meaning, with the sheet 훈음. In `p`, a common compound where the same kanji is read differently helps him tell the readings apart.
- **2자 한자 (j2)**: `st` = `漢(훈 음)+字(훈 음): how the meanings combine → the word`. Add `한국어 '○○'와 같은 말.` when true. In `p`, warn about 장음·촉음·탁음 and same-sound words.
- **동사 (jv) · 복합동사 (jc)**: `{}` holds the conjugated form. 복합동사 `st` = part + part → meaning. Name the transitive/intransitive partner in `p` (and `pr` if it is in the app or the sheets).
- **형용사 (ja)**: give the opposite or a near synonym in `p` or `y`.
- **부사 (jd) · 의성어·의태어 (jo)**: `p` = what it typically goes with (which verbs, a negative ending, etc.) and how it differs from near synonyms. `st` for 의성어·의태어 = the concrete scene or sound it paints (no invented etymology).
- **문법표현 (jg)**: `w` keeps `〜`. `m` = meaning with `~`. `p` MUST start with the connection form in this compact style: `[접속] 명사·동사 보통형 + にもかかわらず.` then the nuance and one near pattern to tell apart. `y` = an easier pattern with nearly the same meaning. `st` = how the pattern is built (parts → meaning). The two sentences show two different connection forms or uses. `{}` wraps the pattern part only, not the word it attaches to: `[雨|あめ]{にもかかわらず}`; when the pattern has two separated parts (〜ば〜ほど), wrap from the first part through the last.
- **관용표현 (ji)**: `st` = literal meaning of the parts → figurative meaning. `{}` wraps the whole idiom (conjugated as needed). `y` = a plain paraphrase.
- **속담 (jp)**: `st` = literal meaning → what it teaches; add the Korean proverb with the same sense only if you are sure one exists. One sentence may quote it in conversation (「…」と言いますから、〜), the other shows it another natural way. `{}` wraps the whole proverb.

## Still true — the rules people break most
- Your own sentences only. Never copy or imitate sentences from any test-prep book or exam.
- No near-copies of frames that already exist: grep the deck (`/home/claude/work/build/data_app.json`) and the other JPT writers' files (`/home/claude/agents/jw*/part_*.jsonl`) for your sentence's predicate and situation.
- Ruby: every kanji run `[漢字|よみ]`, okurigana outside; counters right after digits have no ruby; the headword exactly once inside `{}`.
- `g`: every content word a N4 learner may not know, in dictionary form, with gloss_dict spelling and meaning first.
- `ko`, `kr` as in the briefs; `st` 훈음 = the sheet's `h` verbatim. No Hangul transcription of Japanese, no 「」 around Korean words, no sound puns, no invented etymology.
- Checker after every part and on `out.jsonl`:
  `python3 /home/claude/work/expansion/tools/check_cards.py /home/claude/agents/<you>/part_*.jsonl --sheet /home/claude/agents/<you>/sheet.json --others '/home/claude/agents/jw*/part_*.jsonl'` → 0 errors.
- Write only inside your own folder. Never run git. Do not read or use any memory files. Do not start other agents.

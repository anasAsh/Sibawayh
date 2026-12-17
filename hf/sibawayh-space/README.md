---
title: Sibawayh Arabic writing
emoji: ✍️
colorFrom: green
colorTo: yellow
sdk: static
app_file: index.html
hf_oauth: true
hf_oauth_scopes:
- inference-api
pinned: false
license: other
license_name: mit-commons-clause
license_link: LICENSE
short_description: Write and check Modern Standard Arabic with Sibawayh
tags:
- arabic
- modern-standard-arabic
- grammar-checker
- spell-checker
---

# Sibawayh Arabic writing

A page for trying the [Sibawayh](https://github.com/anasAsh/Sibawayh) Arabic writing skill. It has two parts.

## Write with the skill

Sign in with Hugging Face, ask for a text in Arabic, and an open model writes it by the skill's method:

1. The model drafts the answer with the skill's rules as its instructions.
2. The skill's checker runs on the draft in your browser.
3. The model gets the findings, reviews its draft against the skill's checklist and returns the final text.

You can also see the same model's plain answer, without the skill, next to it.

- **It uses your Hugging Face account, and needs credits.** The requests go to [Inference Providers](https://huggingface.co/docs/inference-providers/index) in your name. You need a PRO subscription or pre-paid inference credits; a free account has none and the request is refused. One run makes two or three requests of a few thousand words each.
- **These models are not the tested one.** The skill was measured with Claude ([evaluation dataset](https://huggingface.co/datasets/anasmee/sibawayh-arabic-writing-eval)). How much it helps an open model has not been measured, and weaker models follow the rules less well.

## Check a text

Paste Modern Standard Arabic and see what the rule-based checker finds: spelling (hamza, ة/ه, ى/ي, the alif after plural و), some grammar patterns, punctuation and spacing, fixed pairings, and style. It is plain Python with word lists, not a language model, and runs in your browser, so the text is not sent anywhere.

- **It stays quiet when unsure.** The rules are tuned to leave correct text alone, so the checker misses errors rather than flag good writing. A clean result does not mean the text has no errors.
- **Only safe fixes are applied.** Punctuation and spacing fixes are applied in the "safe fixes" box. Errors and warnings come with a suggestion and are left for you to decide.
- **It is one half of the skill.** It was built as a safety net behind a model that already writes well, not as a corrector on its own.

## Licence

MIT with the Commons Clause: free to use, change and share, but not to sell. See `LICENSE`.

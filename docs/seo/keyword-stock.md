# SEO keyword research stock — Kokeniwa japanese

Updated: 2026-12-14. Canonical research stock for this repository. Not a publication or deployment instruction.

## Article ownership and duplication gate (2026-12-14)

Every keyword row has a coverage status and a single existing page when applicable. URLs are verified against the repository's generated `dist` routes; this is not a claim of production deployment or Google indexation.

- **covered**: an existing page addresses the core search intent. Do not create a competing page; improve the linked page if needed.
- **review**: an existing page is related, but coverage of the precise intent is not established. Read its source and compare search intent before deciding whether to extend it or create a distinct page. Do not treat this as an approved new article.
- **unassigned**: no suitable existing page is assigned yet. Search the complete article inventory and source, including synonyms and other clusters, before reserving a new URL. Absence of a link does not establish a content gap.
- Before writing, check this stock across **all** groups (including baseline and edge variants), normalize synonyms, and inspect `content/blog/`, other indexable pages, and the generated sitemap. Choose one canonical URL per search intent; a new page requires a distinct intent and a short justification. Never create one article per keyword variant.
- When creating or substantially retargeting a page, update the affected rows **in the same commit/PR** to covered and the canonical URL after verifying the actual content. Do not mark merely planned or drafted pages covered. If a group spans multiple intents, update individual rows, not the entire group indiscriminately. Keep research metrics intact. Existing unrelated articles may remain outside the stock, but must still be checked for overlap.
- Preserve intentional noindex and Kindle-exclusive content. For renamed/deleted pages, update every linked row and redirects in the same change. Review actual page content rather than relying only on the URL or title.


## Evidence and selection rules

- Market: US / English searches (not worldwide; other English-speaking countries not measured)
- Demand: Google Ads historical average monthly searches, Dec 2025–Nov 2026; close variants may overlap. Competition index 0–100 measures paid-advertiser competition, not organic ranking difficulty.
- Organic competition below is qualitative, cluster-level unless explicitly marked. Public search observations are not a complete localized Google SERP, and no content gap is assumed merely from absence in excerpts. Unchecked queries remain unchecked.
- Do not expose Kindle-exclusive examples, bonus pages, or intentional noindex flashcards. Map synonyms to one existing or proposed page; no thin-page mass production. Verify actual page content and query intent before selecting work.
- Priority A is a research/test priority, not a rank forecast. B is secondary. Keep existing broad terms as baseline, not as default production queue.
- Read-only demand/competitor research used Keywords Operator; this repository is the requested durable source. No new keyword DB writes this round.

## Edge keyword hypotheses

Exact demand check at 2026-12-14; all listed edge terms have nonzero reported volume. Competitor observations from public search on the same date and/or autocomplete. Angles are proposed, not proven gaps.

### 推し活の取引言語

**A: 既存fans資産活用** — 意味解説でなく、海外ファンが日本の物販ページ・交換投稿・イベント案内を読める入口。架空の販売ラベルを使い、ランダム/全種/特典/現地受取/同担などを読解。サイズ表と既存fans記事へ内部リンク。実際の販売条件は公式情報を確認。

- Target: /fans/ + 既存 /fans/can-badge-sizes/ /fans/cheki-photo-sizes/ /fans/ita-bag-sizes/
- Organic competition: 高（意味検索）。Nippon.com、Crunchyroll、OtakuOshi、Ita Bag専門サイトまで解説あり。取引ラベル演習は差別化仮説で未実証。個別語の上位順位未確認。
- Next gate: compare exact query top pages and existing content; only test if the task and differentiator are distinct.
- Competitor references: https://www.nippon.com/en/articles/-/14038 ; https://www.crunchyroll.com/th/news/guides/2026/1/30/tamons-b-side-japanese-idol-culture-101 ; https://otakuoshi.com/us/dictionary/oshikatsu/ ; https://youritbag.com/ita-bag-guide/ita-bag-glossary/

| Keyword | Monthly searches | Ads competition | Coverage status | Existing page |
|---|---:|---:|---|---|
| oshikatsu meaning | 2400 | 0 | review | [/fans/](https://ja.kokeniwa.net/fans/) |
| oshi meaning japanese | 880 | 0 | review | [/fans/](https://ja.kokeniwa.net/fans/) |
| ita bag meaning | 480 | 8 | review | [/fans/ita-bag-sizes/](https://ja.kokeniwa.net/fans/ita-bag-sizes/) |
| cheki meaning | 210 | 0 | review | [/fans/cheki-photo-sizes/](https://ja.kokeniwa.net/fans/cheki-photo-sizes/) |
| can badge size | 10 | 29 | covered | [/fans/can-badge-sizes/](https://ja.kokeniwa.net/fans/can-badge-sizes/) |

### 無音の効果音・漫画翻訳

**A: 書籍直結** — 同じ無音コマにシーン・ジー・しーん等の表現を変えて意味がどう違うか、独自漫画コマで説明。泣き声・食感・笑いを英語で同じ訳にされる語の対照として学ぶ。検索辞書は既にあり、丸写しや既存漫画の無断転載はしない。

- Target: /blog/japanese-onomatopoeia/ → /books/japanese-onomatopoeia-250/
- Organic competition: 高（辞書・専門翻訳）。検索可能なJ-Ono、学術glossary、漫画SFX翻訳ガイドを確認。個別感情語での競合は未精査。
- Next gate: compare exact query top pages and existing content; only test if the task and differentiator are distinct.
- Competitor references: https://j-ono.com/ ; https://mangastudies.com/sfx.html ; https://bublate.com/guides/japanese-sound-effects-manga ; https://gootaku.com/blog/japanese-manga-sfx-onomatopoeia-guide

| Keyword | Monthly searches | Ads competition | Coverage status | Existing page |
|---|---:|---:|---|---|
| japanese manga sound effects | 40 | 1 | review | [/blog/japanese-onomatopoeia/](https://ja.kokeniwa.net/blog/japanese-onomatopoeia/) |
| manga sound effects translation | 10 | 0 | review | [/blog/japanese-onomatopoeia/](https://ja.kokeniwa.net/blog/japanese-onomatopoeia/) |
| manga sound effects dictionary | 10 | 0 | review | [/blog/japanese-onomatopoeia/](https://ja.kokeniwa.net/blog/japanese-onomatopoeia/) |
| japanese onomatopoeia for silence | 10 | 0 | review | [/blog/japanese-onomatopoeia/](https://ja.kokeniwa.net/blog/japanese-onomatopoeia/) |
| japanese onomatopoeia for crying | 20 | 0 | review | [/blog/japanese-onomatopoeia/](https://ja.kokeniwa.net/blog/japanese-onomatopoeia/) |
| japanese onomatopoeia for laughing | 20 | 0 | review | [/blog/japanese-onomatopoeia/](https://ja.kokeniwa.net/blog/japanese-onomatopoeia/) |
| japanese onomatopoeia for eating | 20 | 0 | review | [/blog/japanese-onomatopoeia/](https://ja.kokeniwa.net/blog/japanese-onomatopoeia/) |
| japanese onomatopoeia for rain | 20 | 0 | review | [/blog/japanese-onomatopoeia/](https://ja.kokeniwa.net/blog/japanese-onomatopoeia/) |
| japanese onomatopoeia for dog barking | 10 | 0 | review | [/blog/japanese-onomatopoeia/](https://ja.kokeniwa.net/blog/japanese-onomatopoeia/) |

### 訳が正反対になる日本語

**A: 意味検索→学習** — 一語で賛否が反転するyabai、量でなく拒否を示すchotto、騒音と対人拒絶のurusai。同一の言葉を会話相手・前後文・音調で選び分ける自作ミニ会話。返答は複数の可能性を示し文化や心理を断定しない。

- Target: /blog/japanese-slang-for-learners/ + /books/anime-manga-japanese-250/
- Organic competition: 高。Animekotobaが場面によるyabaiの意味反転、animeiがchottoの婉曲拒否、LangLibraが反応/丁寧度まで解説。例文だけでなく選択→反証→別解の体験を比較する必要。各語順位未確認。
- Next gate: compare exact query top pages and existing content; only test if the task and differentiator are distinct.
- Competitor references: https://animekotoba.com/words/yabai/ ; https://animei.space/en/words/chotto/ ; https://langlibra.com/grammar-guide/japanese/japanese-common-phrases-daily-conversation-reference ; https://www.tofugu.com/japanese/japanese-slang/

| Keyword | Monthly searches | Ads competition | Coverage status | Existing page |
|---|---:|---:|---|---|
| yabai meaning | 2400 | 0 | covered | [/blog/japanese-slang-for-learners/](https://ja.kokeniwa.net/blog/japanese-slang-for-learners/) |
| urusai meaning | 720 | 0 | covered | [/blog/japanese-slang-for-learners/](https://ja.kokeniwa.net/blog/japanese-slang-for-learners/) |
| chotto meaning japanese | 260 | 0 | review | [/blog/honne-tatemae/](https://ja.kokeniwa.net/blog/honne-tatemae/) |
| kimochi warui meaning | 320 | 0 | review | [/blog/japanese-slang-for-learners/](https://ja.kokeniwa.net/blog/japanese-slang-for-learners/) |
| maji de meaning | 110 | 0 | covered | [/blog/japanese-slang-for-learners/](https://ja.kokeniwa.net/blog/japanese-slang-for-learners/) |
| giri giri meaning | 140 | 0 | review | [/blog/japanese-slang-for-learners/](https://ja.kokeniwa.net/blog/japanese-slang-for-learners/) |
| moya moya meaning | 40 | 1 | review | [/blog/japanese-slang-for-learners/](https://ja.kokeniwa.net/blog/japanese-slang-for-learners/) |
| why do japanese say hai | 10 | 0 | review | [/blog/japanese-slang-for-learners/](https://ja.kokeniwa.net/blog/japanese-slang-for-learners/) |
| kuuki wo yomu meaning | 10 | 0 | review | [/blog/honne-tatemae/](https://ja.kokeniwa.net/blog/honne-tatemae/) |

### 暗い美学・言葉の選択

**B: 集客と書籍転換を分ける** — 暗闇・闇・暗黒・陰・影など英訳が同じでも世界観と語域が変わる選択辞典。名前/創作/プロフィール向けに自然さ・誤用・漢字の意味を示す。死の語は文学・言語の用法として扱う。一般名言リストや刺青の保証はしない。

- Target: /blog/ (新規テーマ候補)
- Organic competition: 中〜高の仮説。既存のdarkness比較7語記事はニュアンス解説済み。語を選ぶ用途・創作文脈に焦点を当てる。deep meaning等の個別SERP未精査。
- Next gate: compare exact query top pages and existing content; only test if the task and differentiator are distinct.
- Competitor references: https://www.alexrockinjapanese.com/how-to-say-darkness-in-japanese/ ; https://kanji.jepang.org/en/vocabulary/%E9%97%87

| Keyword | Monthly searches | Ads competition | Coverage status | Existing page |
|---|---:|---:|---|---|
| japanese words with deep meaning | 590 | 0 | unassigned | — |
| japanese words for darkness | 480 | 0 | unassigned | — |
| japanese phrases with deep meaning | 210 | 1 | unassigned | — |
| japanese words for death | 90 | 0 | unassigned | — |
| badass japanese phrases | 30 | 0 | unassigned | — |
| aesthetic japanese words for bio | 40 | 0 | unassigned | — |

## Baseline keyword stock (prior research, 2026-12-14)

The baseline is transferred from the previous Treasury batch; legacy competition/angles are retained with explicit cluster-level caveats. The edge section takes precedence in planning.

### reading

- Priority: P1狭い意図/P3広域
- Target: /reading/
- Organic competition: 高（競合実物あり）、個別語のGoogle順位は未確定
- Angle: 既存読解を誤訳の選択肢とその根拠に集中させ、読解ミス別の短い診断→弱点別練習→書籍という導線を検証。長文語は既存短文との意図違いで優先を落とす。
- Evidence (prior research): Google head queryにReadNihongo/Bunpro。ReadNihongo本文で50無料kana stories、N5-N3、ふりがな・英訳を確認。N4関連競合には選択肢ごとの解説、原作問題、過去問等がある。 追加の公開検索で英文構文100項目・類題・無料プリント、633枚の教材一覧、600問の構文演習を発見。単なる構文分類・類題・問題数は差別化にならない。
- Next check: 級別問題数・形式・英訳の現状と競合を比較。
- Competitor references (prior research, recheck before production): https://www.readnihongo.com/ ; https://bunpro.jp/reading_passages ; https://jlptpass.jp/en/reading/n4/ ; https://www.nihongochallenge.com/n4/reading ; https://sukyojuku.com/eibun-seidoku/ ; https://www.haradaeigo.com/eigopdf-download/worksheets/ ; https://e-hunter.jp/

| Keyword | Monthly searches | Ads competition | Coverage status | Existing page |
|---|---:|---:|---|---|
| japanese reading practice | 5400 | 1 | covered | [/reading/](https://ja.kokeniwa.net/reading/) |
| jlpt n4 reading | 880 | 0 | review | [/reading/](https://ja.kokeniwa.net/reading/) |
| japanese reading practice for beginners | 480 | 3 | review | [/reading/](https://ja.kokeniwa.net/reading/) |
| japanese reading exercises | 320 | 0 | covered | [/reading/](https://ja.kokeniwa.net/reading/) |
| jlpt n5 reading practice | 210 | 1 | review | [/reading/](https://ja.kokeniwa.net/reading/) |
| jlpt n3 reading | 90 | 7 | review | [/reading/](https://ja.kokeniwa.net/reading/) |
| jlpt n2 reading | 50 | 0 | review | [/reading/](https://ja.kokeniwa.net/reading/) |
| jlpt n4 reading practice | 40 | 1 | review | [/reading/](https://ja.kokeniwa.net/reading/) |
| jlpt n1 reading | 40 | 1 | review | [/reading/](https://ja.kokeniwa.net/reading/) |
| jlpt n3 reading practice | 20 | 5 | review | [/reading/](https://ja.kokeniwa.net/reading/) |
| japanese reading practice with english translation | 10 | 0 | covered | [/reading/](https://ja.kokeniwa.net/reading/) |

### particles

- Priority: P1調査
- Target: /reading/category/particles/
- Organic competition: 高（実用クイズ競合あり）
- Angle: 新規汎用クイズを作らず、既存150問の誤答を英語訳が同じでも助詞が変わる場面別に再編集し、ni/deの混同理由→該当問題→次の変形問題の導線を試す。既存クイズとの重複を避け、競合の入替ラボより意味差の説明が明瞭かを検証。
- Evidence (prior research): 既存particlesカテゴリとwa-gaブログあり。個別検索の十分な競合本文証拠未確定。 競合に助詞入替ラボ・文脈問題・誤答のみ再練習・ni/deの即時解説が存在。公開検索でKokeniwaのJapanese Grammar Quizページ自体も発見（150問、即時判定・英語解説の記載）。これは外部検索取得例でありGSC登録数ではない。
- Next check: 無料クイズ既存機能と最小対説明の深さを比較。
- Competitor references (prior research, recheck before production): https://www.amikoapp.com/japanese/labs/particles ; https://nexaprova.com/tools/japanese/particles-quiz ; https://testnihongo.com/ni-vs-de-jlpt-n5 ; https://ja.kokeniwa.net/quiz/

| Keyword | Monthly searches | Ads competition | Coverage status | Existing page |
|---|---:|---:|---|---|
| japanese particles practice | 140 | 10 | covered | [/quiz/category/particles/](https://ja.kokeniwa.net/quiz/category/particles/) |
| ni vs de japanese | 110 | 2 | review | [/quiz/category/particles/](https://ja.kokeniwa.net/quiz/category/particles/) |
| japanese transitive and intransitive verbs | 110 | 1 | review | [/quiz/category/verb-forms/](https://ja.kokeniwa.net/quiz/category/verb-forms/) |
| japanese particle quiz | 70 | 1 | covered | [/quiz/category/particles/](https://ja.kokeniwa.net/quiz/category/particles/) |
| japanese grammar quiz | 20 | 4 | covered | [/quiz/](https://ja.kokeniwa.net/quiz/) |

### culture

- Priority: P1場面意図/P2意味
- Target: /blog/
- Organic competition: 中〜高（意味検索）、個別未確定
- Angle: 意味だけでなく、職場の朝・退勤・チャット等で実際にどう返すか、関係性に応じて別解を示す。既存記事改稿を優先。会話・連語教材との関連が自然な場合だけ書籍導線。
- Evidence (prior research): otsukaresama meaning Google上位5件は労い・挨拶・別れ等の意味説明。本文確認が不十分。既存ブログにgaman、honne-tatemae、yoroshiku-onegaishimasuあり。
- Next check: 各意味・返信クエリの上位本文比較。単純翻訳だけの需要を区別。
- Competitor references (prior research, recheck before production): not confirmed

| Keyword | Monthly searches | Ads competition | Coverage status | Existing page |
|---|---:|---:|---|---|
| otsukaresama meaning | 1300 | 0 | covered | [/blog/japanese-business-manners/](https://ja.kokeniwa.net/blog/japanese-business-manners/) |
| yoroshiku onegaishimasu meaning | 590 | 0 | covered | [/blog/yoroshiku-onegaishimasu/](https://ja.kokeniwa.net/blog/yoroshiku-onegaishimasu/) |
| tatemae meaning | 210 | 0 | covered | [/blog/honne-tatemae/](https://ja.kokeniwa.net/blog/honne-tatemae/) |
| gaman meaning japanese | 140 | 0 | covered | [/blog/gaman/](https://ja.kokeniwa.net/blog/gaman/) |
| honne meaning | 110 | 0 | covered | [/blog/honne-tatemae/](https://ja.kokeniwa.net/blog/honne-tatemae/) |
| japanese collocations | 20 | 0 | covered | [/collocations/](https://ja.kokeniwa.net/collocations/) |
| yoroshiku onegaishimasu response | 10 | 0 | covered | [/blog/yoroshiku-onegaishimasu/](https://ja.kokeniwa.net/blog/yoroshiku-onegaishimasu/) |
| otsukaresama reply | 10 | 0 | covered | [/blog/japanese-business-manners/](https://ja.kokeniwa.net/blog/japanese-business-manners/) |
| honne and tatemae examples | 10 | 0 | covered | [/blog/honne-tatemae/](https://ja.kokeniwa.net/blog/honne-tatemae/) |

### anime

- Priority: P2
- Target: /books/anime-manga-japanese-250/
- Organic competition: 高
- Angle: 自作の短い会話で相手との関係・場面によって意味が変わる語を選択診断。強さの段階や安全な言い換えを提示し書籍250語へ。既存のブログ・書籍LPとカニバリを避ける。
- Evidence (prior research): 100+語の無料PDF・丁寧度/失礼さのタグ・日常の代替表現・練習が既に存在。アニメ対日常の二分だけでは差別化不可。
- Next check: キャラ口調・特定フレーズのロングテールを実測。著作物の台詞転載なし。
- Competitor references (prior research, recheck before production): https://www.yuki.academy/guides/anime-japanese-phrases ; https://kitsumi.org/anime-phrases ; https://jpyokoso.com/japanese-anime-phrases/

| Keyword | Monthly searches | Ads competition | Coverage status | Existing page |
|---|---:|---:|---|---|
| japanese anime phrases | 720 | 0 | review | [/books/anime-manga-japanese-250/](https://ja.kokeniwa.net/books/anime-manga-japanese-250/) |
| japanese anime words | 590 | 0 | review | [/books/anime-manga-japanese-250/](https://ja.kokeniwa.net/books/anime-manga-japanese-250/) |
| japanese words for anime fans | 10 | 0 | review | [/books/anime-manga-japanese-250/](https://ja.kokeniwa.net/books/anime-manga-japanese-250/) |
| japanese anime slang | 10 | 0 | review | [/books/anime-manga-japanese-250/](https://ja.kokeniwa.net/books/anime-manga-japanese-250/) |
| japanese anime vocabulary | 10 | 0 | review | [/books/anime-manga-japanese-250/](https://ja.kokeniwa.net/books/anime-manga-japanese-250/) |

### onomatopoeia

- Priority: P1狭い用途/P3一覧
- Target: /blog/japanese-onomatopoeia/
- Organic competition: 高
- Angle: 英語で同じ訳になりやすい語の微差（食感・痛み・感情）を対照し、場面からどれが自然か選ぶ体験。既存ブログ→250語書籍、サンプル限定。音声/独自図解は追加候補。
- Evidence (prior research): 競合には40語の場面別解説と8問クイズ、53語の例文一覧、検索辞書あり。カテゴリ・意味・例文だけでは不足。
- Next check: 場面語・類似語の検索需要と既存書籍との差を検証。
- Competitor references (prior research, recheck before production): https://penguinlanguage.com/en/posts/japanese-onomatopoeia/ ; https://www.shiritai.app/resources/onomatopoeia ; https://ono.jepang.org/en

| Keyword | Monthly searches | Ads competition | Coverage status | Existing page |
|---|---:|---:|---|---|
| japanese onomatopoeia | 2400 | 0 | covered | [/blog/japanese-onomatopoeia/](https://ja.kokeniwa.net/blog/japanese-onomatopoeia/) |
| japanese onomatopoeia list | 480 | 0 | covered | [/blog/japanese-onomatopoeia/](https://ja.kokeniwa.net/blog/japanese-onomatopoeia/) |
| japanese sound effects words | 50 | 0 | review | [/blog/japanese-onomatopoeia/](https://ja.kokeniwa.net/blog/japanese-onomatopoeia/) |
| japanese mimetic words | 20 | 0 | covered | [/blog/japanese-onomatopoeia/](https://ja.kokeniwa.net/blog/japanese-onomatopoeia/) |

## Grouped edge expansion — 2026-12-14

Scope: follow-up research for the previous five edge themes. All rows below have nonzero Google Ads historical volume (Dec 2025–Nov 2026; Japan/ja or US/en as above). Priority A/B is research priority, not predicted SEO ease. Organic competition is a qualitative cluster assessment, not paid competition or a complete localized Google ranking check. Sources are observed public search results, not evidence of absent features. Treat related variants as overlapping; do not sum volumes. Zero/missing-volume ideas omitted.

Use group IDs as the planning units. Each group maps to an existing or proposed hub; individual rows are query opportunities, not a mandate for individual pages. Preserve intentional noindex and Kindle paid material. Broad/high-volume meaning queries must satisfy basic translation intent before the distinctive exercise. No pages published in this research pass.

### J-01 | 推しの距離感：ガチ恋・夢女子・神推し

- Priority: A
- Destination: /fans/ → fandom vocabulary hub（候補）
- Edge: 架空のファンプロフィール/交換投稿を読んで推し・ガチ恋・夢・同担拒否の区別を学ぶ。語の使われ方にはコミュニティ差がある。人の心理・属性は断定しない。
- Organic competition: 高。専門のOshi Labはガチ恋と夢女子等の比較、Yumejoは専用用語辞典を提供。定義だけでは勝てない。
- Competitor/own-site evidence (2026-12-14): https://oshifuturelab.com/en/articles/gachikoi/ ; https://yumejo.com/en/guide/glossary/yume-joshi ; https://www.japandict.com/%E3%82%AC%E3%83%81%E6%81%8B
- Next gate: 公開投稿の個人情報を転用せず、自作の読解例で場面選択を検証。oshikatsu meaning既存候補と接続。

| Keyword | Monthly searches | Ads competition | Coverage status | Existing page |
|---|---:|---:|---|---|
| gachikoi meaning | 1000 | 0 | review | [/fans/](https://ja.kokeniwa.net/fans/) |
| yumejoshi meaning | 480 | 0 | review | [/fans/](https://ja.kokeniwa.net/fans/) |
| kamioshi meaning | 480 | 0 | review | [/fans/](https://ja.kokeniwa.net/fans/) |
| oshi mark meaning | 170 | 0 | review | [/fans/](https://ja.kokeniwa.net/fans/) |
| hako oshi meaning | 30 | 0 | review | [/fans/](https://ja.kokeniwa.net/fans/) |
| otaku slang | 30 | 0 | review | [/fans/](https://ja.kokeniwa.net/fans/) |
| oshi vs bias | 20 | 0 | review | [/fans/](https://ja.kokeniwa.net/fans/) |
| oshimen meaning | 10 | 0 | review | [/fans/](https://ja.kokeniwa.net/fans/) |
| 同担拒否 meaning | 10 | 0 | review | [/fans/](https://ja.kokeniwa.net/fans/) |
| doutan kyohi meaning | 10 | 0 | review | [/fans/](https://ja.kokeniwa.net/fans/) |
| fujoshi meaning | 14800 | 0 | review | [/fans/](https://ja.kokeniwa.net/fans/) |
| doujin meaning | 14800 | 0 | review | [/fans/](https://ja.kokeniwa.net/fans/) |

### J-02 | 推し活実用品：痛バ・チェキ・特典ラベル

- Priority: A
- Destination: /fans/ita-bag-sizes/ + /fans/ita-bag-inserts/ + /fans/cheki-photo-sizes/ + /fans/japanese-preorder-labels/
- Edge: 既存の計算器と実寸比較を使い、海外ファンが日本語の商品仕様から購入判断できるようにする。収納・缶バッジ配置・特典の読み方は意図別にまとめる。
- Organic competition: 高（物販・専門店）。ita bag insertは購入意図が強い。Kokeniwa既存の実寸計算器・インサート案内が検索で観測されたため改稿優先。
- Competitor/own-site evidence (2026-12-14): https://ja.kokeniwa.net/fans/ita-bag-sizes/ ; https://ja.kokeniwa.net/fans/ita-bag-inserts/ ; https://www.itabag.co/blogs/learn/ita-bag-display-guide ; https://myitabag.com/blogs/ideas/what-size-insert-for-your-ita-bag
- Next gate: 実寸・メーカー仕様・計算結果を確認。商品ページ意図を奪えると断定しない。

| Keyword | Monthly searches | Ads competition | Coverage status | Existing page |
|---|---:|---:|---|---|
| ita bag insert | 1000 | 87 | covered | [/fans/ita-bag-inserts/](https://ja.kokeniwa.net/fans/ita-bag-inserts/) |
| ita bag ideas | 590 | 24 | review | [/fans/ita-bag-sizes/](https://ja.kokeniwa.net/fans/ita-bag-sizes/) |
| ita bag layout | 140 | 3 | covered | [/fans/ita-bag-sizes/](https://ja.kokeniwa.net/fans/ita-bag-sizes/) |
| oshikatsu crafts | 390 | 1 | review | [/fans/ita-bag-sizes/](https://ja.kokeniwa.net/fans/ita-bag-sizes/) |
| oshikatsu ideas | 170 | 0 | review | [/fans/ita-bag-sizes/](https://ja.kokeniwa.net/fans/ita-bag-sizes/) |
| oshikatsu bag | 390 | 86 | review | [/fans/ita-bag-sizes/](https://ja.kokeniwa.net/fans/ita-bag-sizes/) |
| cheki photo | 90 | 0 | review | [/fans/cheki-photo-sizes/](https://ja.kokeniwa.net/fans/cheki-photo-sizes/) |
| tokuten meaning | 30 | 0 | review | [/fans/japanese-preorder-labels/](https://ja.kokeniwa.net/fans/japanese-preorder-labels/) |
| can badge meaning | 10 | 0 | review | [/fans/can-badge-sizes/](https://ja.kokeniwa.net/fans/can-badge-sizes/) |

### J-03 | 暗闇・影・虚無の選択辞典

- Priority: A
- Destination: /blog/ → dark Japanese vocabulary hub（候補）
- Edge: 影/陰/闇/虚無/空虚/奈落などを創作場面と語域で選ぶ。単語の訳・読み・自然な複合語、非自然な造語を分け、作例で語感を比較。
- Organic competition: 中〜高、辞書・比較記事が存在。個別語のSERPは未精査。
- Competitor/own-site evidence (2026-12-14): https://tangorin.com/kanji/shadow ; https://www.alexrockinjapanese.com/how-to-say-darkness-in-japanese/
- Next gate: 創作用と単純翻訳意図を分ける。近義語を同一ハブの節にまとめる。

| Keyword | Monthly searches | Ads competition | Coverage status | Existing page |
|---|---:|---:|---|---|
| japanese word for shadow | 2900 | 0 | unassigned | — |
| japanese word for void | 720 | 0 | unassigned | — |
| japanese word for abyss | 30 | 0 | unassigned | — |
| japanese word for black | 880 | 0 | unassigned | — |
| japanese word for emptiness | 10 | 0 | unassigned | — |
| japanese word for dark shadow | 10 | 0 | unassigned | — |
| japanese word for dark soul | 10 | 0 | unassigned | — |

### J-04 | 妖怪・悪魔・呪い・幻想世界の語彙

- Priority: A
- Destination: /blog/ → supernatural vocabulary hub（候補）
- Edge: 鬼/悪魔/魔王/妖怪/幽霊/怨霊などを同じ英訳に潰さず、伝承・宗教・現代フィクションの用例を分離。架空名・台詞の語を選ぶ。
- Organic competition: 高。専門学習サイトにも鬼・悪魔・魔王の比較あり。単純な類義語解説では不十分。
- Competitor/own-site evidence (2026-12-14): https://www.yuki.academy/learn/demon-in-japanese
- Next gate: 民俗・宗教的説明は一次資料等で裏付ける。創作の用語と実際の信仰を混同しない。

| Keyword | Monthly searches | Ads competition | Coverage status | Existing page |
|---|---:|---:|---|---|
| japanese word for demon | 9900 | 0 | unassigned | — |
| japanese word for ghost | 480 | 0 | unassigned | — |
| japanese word for nightmare | 480 | 0 | unassigned | — |
| japanese word for cursed | 90 | 0 | unassigned | — |
| japanese word for curse | 90 | 0 | unassigned | — |
| japanese word for dark angel | 40 | 0 | unassigned | — |
| japanese word for fallen angel | 140 | 0 | unassigned | — |
| japanese word for chaos | 590 | 0 | unassigned | — |
| japanese word for destruction | 50 | 0 | unassigned | — |
| japanese word for illusion | 40 | 0 | unassigned | — |
| japanese word for reincarnation | 20 | 0 | unassigned | — |

### J-05 | 黄昏・沈黙・喪失の文学語彙

- Priority: B
- Destination: /blog/ → literary vocabulary hub（候補）
- Edge: 黄昏/夕暮れ/薄暮・月明かり/月光・静寂/沈黙、憂鬱/切なさ等を日常・文学・命名用途の違いとして扱う。短いオリジナル例文から選ぶ。
- Organic competition: 未確定。広いdark vocabularyの関連調査のみ。個別SERPが必要。
- Competitor/own-site evidence (2026-12-14): https://www.alexrockinjapanese.com/how-to-say-darkness-in-japanese/
- Next gate: 単なる美しい言葉リストにしない。書籍への転換は別途測る。

| Keyword | Monthly searches | Ads competition | Coverage status | Existing page |
|---|---:|---:|---|---|
| japanese word for silence | 590 | 0 | unassigned | — |
| japanese word for dusk | 210 | 0 | unassigned | — |
| japanese word for twilight | 40 | 0 | unassigned | — |
| japanese word for moonlight | 140 | 0 | unassigned | — |
| japanese word for dark moon | 110 | 0 | unassigned | — |
| japanese word for eclipse | 70 | 0 | unassigned | — |
| japanese word for despair | 30 | 0 | unassigned | — |
| japanese word for solitude | 10 | 0 | unassigned | — |
| japanese word for melancholy | 10 | 0 | unassigned | — |
| japanese word for longing | 10 | 0 | unassigned | — |
| japanese word for forgotten | 20 | 0 | unassigned | — |
| japanese word for bittersweet | 20 | 0 | unassigned | — |
| japanese word for decay | 20 | 0 | unassigned | — |
| japanese word for fate | 90 | 0 | unassigned | — |
| japanese word for eternal | 50 | 0 | unassigned | — |
| japanese word for revenge | 40 | 0 | unassigned | — |

### J-06 | 漫画SFX：音のないコマを読む

- Priority: A
- Destination: /blog/japanese-onomatopoeia/ → /books/japanese-onomatopoeia-250/
- Edge: 原作のコマではなく独自の1コマを作り、同じ絵で効果音を差し替え、読者の解釈を選ばせる。辞書用途と翻訳用途を先に満たす。
- Organic competition: 高。Magavisの30語翻訳一覧、BasicCATの翻訳方法、学習サイトの音声付き解説あり。
- Competitor/own-site evidence (2026-12-14): https://magavis.com/guides/translate-manga-sound-effects/ ; https://www.basiccat.org/how-to-translate-japanese-manga-sound-effects/ ; https://ikuzojapanese.com/guides/japanese-onomatopoeia
- Next gate: 漫画の無断転載なし。既存書籍の全語・例文を公開しない。

| Keyword | Monthly searches | Ads competition | Coverage status | Existing page |
|---|---:|---:|---|---|
| manga sound effects list | 70 | 0 | review | [/blog/japanese-onomatopoeia/](https://ja.kokeniwa.net/blog/japanese-onomatopoeia/) |
| manga sound effects english | 20 | 0 | review | [/blog/japanese-onomatopoeia/](https://ja.kokeniwa.net/blog/japanese-onomatopoeia/) |
| manga sound effects words | 30 | 0 | review | [/blog/japanese-onomatopoeia/](https://ja.kokeniwa.net/blog/japanese-onomatopoeia/) |
| manga sfx translation | 40 | 0 | review | [/blog/japanese-onomatopoeia/](https://ja.kokeniwa.net/blog/japanese-onomatopoeia/) |
| manga sfx dictionary | 10 | 0 | review | [/blog/japanese-onomatopoeia/](https://ja.kokeniwa.net/blog/japanese-onomatopoeia/) |
| japanese onomatopoeia for explosion | 20 | 0 | review | [/blog/japanese-onomatopoeia/](https://ja.kokeniwa.net/blog/japanese-onomatopoeia/) |
| japanese onomatopoeia for sleeping | 10 | 0 | review | [/blog/japanese-onomatopoeia/](https://ja.kokeniwa.net/blog/japanese-onomatopoeia/) |
| japanese onomatopoeia for wind | 10 | 0 | review | [/blog/japanese-onomatopoeia/](https://ja.kokeniwa.net/blog/japanese-onomatopoeia/) |
| japanese onomatopoeia for smiling | 10 | 0 | review | [/blog/japanese-onomatopoeia/](https://ja.kokeniwa.net/blog/japanese-onomatopoeia/) |

### J-07 | 感情・質感オノマトペの最小対

- 2026-12-27 実施　既存記事にドキドキ/ワクワク、キラキラ/ピカピカ、フワフワ/サラサラの対照例と解答付き演習を追加。競合にも意味比較があるため、独自の場面選択と別解の説明を検証する。

- Priority: A
- Destination: /blog/japanese-onomatopoeia/ → feeling/texture 比較ページ候補
- Edge: ドキドキ（緊張も興奮も）・ワクワク（期待）を場面で使い分け、キラキラ/ピカピカ、さらさら/ふわふわを質感・対象で比較。音声や独自イラストは必要に応じる。
- Organic competition: 高。Ikuzo/Yuki等の音声・意味解説とdoki/waku/hara比較が既に存在。
- Competitor/own-site evidence (2026-12-14): https://ikuzojapanese.com/guides/japanese-onomatopoeia ; https://www.yuki.academy/learn/japanese-onomatopoeia ; https://blog.kano.ac/2018/02/07/doki-doki-dokidoki-waku-waku-wakuwaku-hara-hara-harahara/
- Next gate: 一語の意味ページを乱造せず比較意図・既存内容で分ける。購入特典を保護。

| Keyword | Monthly searches | Ads competition | Coverage status | Existing page |
|---|---:|---:|---|---|
| doki doki meaning | 4400 | 0 | covered | [/blog/japanese-onomatopoeia/](https://ja.kokeniwa.net/blog/japanese-onomatopoeia/) |
| waku waku meaning | 590 | 0 | covered | [/blog/japanese-onomatopoeia/](https://ja.kokeniwa.net/blog/japanese-onomatopoeia/) |
| kira kira meaning | 210 | 0 | covered | [/blog/japanese-onomatopoeia/](https://ja.kokeniwa.net/blog/japanese-onomatopoeia/) |
| pika pika meaning | 110 | 0 | covered | [/blog/japanese-onomatopoeia/](https://ja.kokeniwa.net/blog/japanese-onomatopoeia/) |
| fuwafuwa meaning | 110 | 0 | covered | [/blog/japanese-onomatopoeia/](https://ja.kokeniwa.net/blog/japanese-onomatopoeia/) |
| sara sara meaning | 30 | 0 | covered | [/blog/japanese-onomatopoeia/](https://ja.kokeniwa.net/blog/japanese-onomatopoeia/) |
| goro goro meaning | 30 | 0 | review | [/blog/japanese-onomatopoeia/](https://ja.kokeniwa.net/blog/japanese-onomatopoeia/) |
| paku paku meaning | 50 | 0 | review | [/blog/japanese-onomatopoeia/](https://ja.kokeniwa.net/blog/japanese-onomatopoeia/) |
| niko niko meaning | 40 | 0 | review | [/blog/japanese-onomatopoeia/](https://ja.kokeniwa.net/blog/japanese-onomatopoeia/) |
| ira ira meaning | 10 | 0 | review | [/blog/japanese-onomatopoeia/](https://ja.kokeniwa.net/blog/japanese-onomatopoeia/) |
| gacha gacha meaning | 10 | 0 | review | [/blog/japanese-onomatopoeia/](https://ja.kokeniwa.net/blog/japanese-onomatopoeia/) |
| zaa zaa meaning | 20 | 0 | review | [/blog/japanese-onomatopoeia/](https://ja.kokeniwa.net/blog/japanese-onomatopoeia/) |

### J-08 | Yes/Noが逆転する返事

- 2026-12-27 実施　既存の /blog/honne-tatemae/ に大丈夫の意味と申し出・安否確認・依頼の比較、曖昧な場合の確認演習を追加。ARC の用例を参照し、独立した薄い意味ページは作らない。

- Priority: A
- Destination: /blog/honne-tatemae/ → 既存記事を優先
- Edge: 大丈夫です・いいです・結構ですを申し出/依頼/安否確認で差し替える。判断できない会話には聞き返しの選択肢を示す。
- Organic competition: 高。ARC日本語学校、HiKana、Japan Nowなどは曖昧さ・返答・例文を既に説明し、一部に英訳開示機能もある。
- Competitor/own-site evidence (2026-12-14): https://arc.ac.jp/Tokyo/en/mimi-bunpou007/ ; https://hikana.chat/learn/daijoubu/ ; https://thejapannow.com/articles/daijoubu-meaning/
- Next gate: 正解が文脈で一意に決まらない例を含む比較演習。単純な意味解説より有用か比較。

| Keyword | Monthly searches | Ads competition | Coverage status | Existing page |
|---|---:|---:|---|---|
| daijoubu meaning | 6600 | 0 | covered | [/blog/honne-tatemae/](https://ja.kokeniwa.net/blog/honne-tatemae/) |
| daijoubu desu meaning | 880 | 0 | covered | [/blog/honne-tatemae/](https://ja.kokeniwa.net/blog/honne-tatemae/) |
| ii desu meaning | 30 | 0 | review | [/blog/honne-tatemae/](https://ja.kokeniwa.net/blog/honne-tatemae/) |
| kekkou desu meaning | 50 | 0 | review | [/blog/honne-tatemae/](https://ja.kokeniwa.net/blog/honne-tatemae/) |
| hai meaning japanese | 1000 | 0 | review | [/blog/honne-tatemae/](https://ja.kokeniwa.net/blog/honne-tatemae/) |
| un meaning japanese | 50 | 0 | review | [/blog/honne-tatemae/](https://ja.kokeniwa.net/blog/honne-tatemae/) |
| sou desu ne meaning | 140 | 0 | review | [/blog/honne-tatemae/](https://ja.kokeniwa.net/blog/honne-tatemae/) |
| sou ka meaning | 70 | 0 | review | [/blog/honne-tatemae/](https://ja.kokeniwa.net/blog/honne-tatemae/) |
| maa maa meaning | 10 | 0 | review | [/blog/honne-tatemae/](https://ja.kokeniwa.net/blog/honne-tatemae/) |
| enryo meaning | 10 | 0 | review | [/blog/honne-tatemae/](https://ja.kokeniwa.net/blog/honne-tatemae/) |

### J-09 | 温度差のある反応・断り・本音

- 2026-12-27 実施　既存の /blog/japanese-slang-for-learners/ にすごい/さすが/ちょっと待っての意味、場面別例、解答付き演習を追加。Human Academy と会話研究を参照。検索流入の増加は未測定。

- Priority: A
- Destination: /blog/japanese-slang-for-learners/ + /reading/category/discourse-and-implication/
- Edge: すごい/さすが/嘘/なんで/別に/めんどくさい/難しい等の反応が褒め・驚き・不満・保留などどれに近いか会話で判断。人の本心は決めつけず別解を示す。
- Organic competition: 高と仮定、返答系の競合は既にある。各語は個別未精査。
- Competitor/own-site evidence (2026-12-14): https://blog.gokigen.jp/daijoubu-meaning/ ; https://hikana.chat/learn/daijoubu/
- Next gate: 読みと一般的意味を先に提供。書籍導線は関連性がある場合だけ。

| Keyword | Monthly searches | Ads competition | Coverage status | Existing page |
|---|---:|---:|---|---|
| sugoi meaning | 14800 | 0 | covered | [/blog/japanese-slang-for-learners/](https://ja.kokeniwa.net/blog/japanese-slang-for-learners/) |
| sasuga meaning | 590 | 0 | covered | [/blog/japanese-slang-for-learners/](https://ja.kokeniwa.net/blog/japanese-slang-for-learners/) |
| hontou ni meaning | 90 | 0 | review | [/blog/japanese-slang-for-learners/](https://ja.kokeniwa.net/blog/japanese-slang-for-learners/) |
| uso meaning japanese | 170 | 0 | review | [/blog/japanese-slang-for-learners/](https://ja.kokeniwa.net/blog/japanese-slang-for-learners/) |
| nande meaning | 880 | 0 | review | [/blog/japanese-slang-for-learners/](https://ja.kokeniwa.net/blog/japanese-slang-for-learners/) |
| nan de mo nai meaning | 30 | 0 | review | [/blog/japanese-slang-for-learners/](https://ja.kokeniwa.net/blog/japanese-slang-for-learners/) |
| betsu ni meaning | 90 | 0 | review | [/blog/japanese-slang-for-learners/](https://ja.kokeniwa.net/blog/japanese-slang-for-learners/) |
| mendokusai meaning | 320 | 0 | review | [/blog/japanese-slang-for-learners/](https://ja.kokeniwa.net/blog/japanese-slang-for-learners/) |
| muzukashii meaning | 390 | 0 | review | [/blog/japanese-slang-for-learners/](https://ja.kokeniwa.net/blog/japanese-slang-for-learners/) |
| shiranai meaning | 260 | 0 | review | [/blog/japanese-slang-for-learners/](https://ja.kokeniwa.net/blog/japanese-slang-for-learners/) |
| wakaranai meaning | 480 | 0 | review | [/blog/japanese-slang-for-learners/](https://ja.kokeniwa.net/blog/japanese-slang-for-learners/) |
| shouganai meaning | 210 | 0 | covered | [/blog/shoganai/](https://ja.kokeniwa.net/blog/shoganai/) |
| shikata ga nai meaning | 320 | 0 | covered | [/blog/shoganai/](https://ja.kokeniwa.net/blog/shoganai/) |
| chotto matte meaning | 2400 | 0 | covered | [/blog/japanese-slang-for-learners/](https://ja.kokeniwa.net/blog/japanese-slang-for-learners/) |
| yabai japanese meaning | 480 | 0 | covered | [/blog/japanese-slang-for-learners/](https://ja.kokeniwa.net/blog/japanese-slang-for-learners/) |
| yabai slang | 10 | 0 | covered | [/blog/japanese-slang-for-learners/](https://ja.kokeniwa.net/blog/japanese-slang-for-learners/) |
| yabai meaning anime | 10 | 0 | review | [/blog/japanese-slang-for-learners/](https://ja.kokeniwa.net/blog/japanese-slang-for-learners/) |
| ki wo tsukete meaning | 20 | 0 | review | [/blog/japanese-slang-for-learners/](https://ja.kokeniwa.net/blog/japanese-slang-for-learners/) |

### J-10 | 一人称・二人称が人物像を変える

- Priority: A
- Destination: /books/anime-manga-japanese-250/ + /blog/japanese-slang-for-learners/
- Edge: 同一の発話を俺/僕/私、お前/君/あなたで差し替え、場面・親密度・話者の演出を比較。性別や人格を一義的に推定しない。罵倒表現は理解中心。
- Organic competition: 未確定。anime語彙競合は日常代替まで扱うため、個別の人称比較が必要。
- Competitor/own-site evidence (2026-12-14): https://animei.space/en/words/chotto/
- Next gate: 創作会話と日常の用法を分ける。既存書籍へ接続。

| Keyword | Monthly searches | Ads competition | Coverage status | Existing page |
|---|---:|---:|---|---|
| omae meaning | 480 | 0 | review | [/blog/japanese-slang-for-learners/](https://ja.kokeniwa.net/blog/japanese-slang-for-learners/) |
| anta meaning | 320 | 0 | review | [/blog/japanese-slang-for-learners/](https://ja.kokeniwa.net/blog/japanese-slang-for-learners/) |
| kimi vs anata | 170 | 0 | review | [/blog/japanese-slang-for-learners/](https://ja.kokeniwa.net/blog/japanese-slang-for-learners/) |
| ore vs boku | 170 | 0 | review | [/blog/japanese-slang-for-learners/](https://ja.kokeniwa.net/blog/japanese-slang-for-learners/) |
| atashi vs watashi | 170 | 0 | review | [/blog/japanese-slang-for-learners/](https://ja.kokeniwa.net/blog/japanese-slang-for-learners/) |
| senpai vs sensei | 1000 | 0 | review | [/blog/japanese-slang-for-learners/](https://ja.kokeniwa.net/blog/japanese-slang-for-learners/) |
| urusai vs damare | 20 | 0 | review | [/blog/japanese-slang-for-learners/](https://ja.kokeniwa.net/blog/japanese-slang-for-learners/) |
| baka vs aho | 20 | 0 | review | [/blog/japanese-slang-for-learners/](https://ja.kokeniwa.net/blog/japanese-slang-for-learners/) |

### Planning cautions

- Fan terms fujoshi/doujin and sugoi/demon/daijoubu/whereas have large demand but broad intent, strong incumbents, and unproven conversion; do not automatically prioritize them over specific tasks.
- Commercial ita bag variants with strong retail intent are not default article targets; target fit/layout queries using existing tools.
- Avoid copying competitor article structure, copyrighted manga panels or paid Kindle examples. Use original examples and evidence-backed definitions.
- No new keyword database write; this repository is the canonical stock.

## Evidence-first keyword stock — 2026-12-14

Purpose: prioritize queries for which original, inspectable learning resources or real-world evidence deliver material value beyond generated prose. This is an editorial quality hypothesis, not a measured AI-classification or Google-ranking probability. Google guidance: https://developers.google.com/search/docs/fundamentals/using-gen-ai-content/ . Demand: Google Ads historical proxy, Dec 2025–Nov 2026, US/en. Ads competition is not SEO difficulty. Organic competition labels below are cluster-level observations or explicitly unverified. Do not add volumes of close variants. No page creation is authorized by this list alone.

Audience hypotheses: japan-context-consumer v0.1 r1; otaku-consumer v0.5 r5; search demand measured independently. Production gate: identify actual sources/rights, inspect existing page, specify original artifact, verify factual/educational correctness and usability; if these cannot be delivered, do not produce an article. Never claim first-hand experience or tests not actually performed. Prefer substantive upgrades of existing canonical pages. For an unassigned group, related rows are not individual page mandates.

### Q-J01 | Printable reading and grammar practice

- Organic competition: High: interactive practice and printables already exist: https://www.readnihongo.com/ ; https://tokidoki.meertens.dev/ . Exact SERPs not checked.
- Required original deliverable / release gate: Original level-labelled passages, answer keys on separate pages, actual print layout checks, explanations with transfer questions. Do not copy paid Kindle material or imply official JLPT questions.

| Keyword | Monthly searches | Ads competition | Coverage status | Existing page |
|---|---:|---:|---|---|
| japanese reading practice pdf | 590 | 0 | review | [/reading/](https://ja.kokeniwa.net/reading/) |
| jlpt n5 reading practice pdf | 10 | 0 | review | [/reading/](https://ja.kokeniwa.net/reading/) |
| jlpt n4 reading practice pdf | 10 | 0 | review | [/reading/](https://ja.kokeniwa.net/reading/) |
| jlpt n3 reading practice pdf | 10 | 0 | review | [/reading/](https://ja.kokeniwa.net/reading/) |
| japanese particles worksheet | 10 | 2 | review | [/quiz/category/particles/](https://ja.kokeniwa.net/quiz/category/particles/) |
| japanese particles practice pdf | 10 | 0 | review | [/quiz/category/particles/](https://ja.kokeniwa.net/quiz/category/particles/) |
| japanese grammar worksheets | 20 | 0 | review | [/quiz/](https://ja.kokeniwa.net/quiz/) |
| japanese worksheets pdf | 30 | 3 | review | [/quiz/](https://ja.kokeniwa.net/quiz/) |
| japanese hiragana worksheet | 70 | 33 | unassigned | — |

### Q-J02 | Verb forms and counters: testable practice

- Organic competition: High: competitors already provide printable worksheets, answer keys and online quizzes https://nexaprova.com/tools/japanese/verb-conjugation-quiz ; https://nihoner.com/japanese-verb-conjugation-practice/ .
- Required original deliverable / release gate: Check current quizzes, then add original minimal pairs with verb class, actual sentence context, and error-specific feedback; print a matching chart only if usable. Do not duplicate existing practice routes.

| Keyword | Monthly searches | Ads competition | Coverage status | Existing page |
|---|---:|---:|---|---|
| japanese verb conjugation practice | 480 | 3 | review | [/quiz/category/verb-forms/](https://ja.kokeniwa.net/quiz/category/verb-forms/) |
| japanese verb conjugation chart | 1000 | 13 | review | [/quiz/category/verb-forms/](https://ja.kokeniwa.net/quiz/category/verb-forms/) |
| japanese verb conjugation worksheet | 10 | 0 | review | [/quiz/category/verb-forms/](https://ja.kokeniwa.net/quiz/category/verb-forms/) |
| japanese verb conjugation quiz | 30 | 0 | review | [/quiz/category/verb-forms/](https://ja.kokeniwa.net/quiz/category/verb-forms/) |
| japanese counters chart | 110 | 8 | review | [/blog/japanese-counters/](https://ja.kokeniwa.net/blog/japanese-counters/) |
| japanese counters quiz | 10 | 0 | review | [/quiz/category/counters/](https://ja.kokeniwa.net/quiz/category/counters/) |
| japanese particles chart | 90 | 10 | review | [/quiz/category/particles/](https://ja.kokeniwa.net/quiz/category/particles/) |

### Q-J03 | Read Japanese food packaging, dates and receipts

- Organic competition: High: official English guides exist https://www.caa.go.jp/en/policy/food_labeling/ ; competitor uses examples https://japanlifenotes.com/expiry-dates-japan/ . No gap claimed.
- Required original deliverable / release gate: Use actual original photographs or clearly labelled reconstructed labels with CAA source and field-by-field glosses. Distinguish date type, storage and nutrition units; never promise food safety from a photo. Receipts are a separate task; redact all personal details.

| Keyword | Monthly searches | Ads competition | Coverage status | Existing page |
|---|---:|---:|---|---|
| japanese food labels | 1900 | 0 | unassigned | — |
| japanese food label translation | 10 | 0 | unassigned | — |
| japanese nutrition label | 140 | 0 | unassigned | — |
| japanese expiration date format | 590 | 0 | unassigned | — |
| japanese best before date | 10 | 0 | unassigned | — |
| japanese receipt | 1300 | 0 | unassigned | — |
| japanese receipt translation | 10 | 0 | unassigned | — |
| japanese date format | 1000 | 0 | unassigned | — |

### Q-J04 | Laundry care and household controls

- Organic competition: High for laundry: official current/legacy tables https://www.caa.go.jp/policies/policy/representation/household_goods/guide/wash_02.html ; https://www.caa.go.jp/policies/policy/representation/household_goods/guide/wash.html ; competitor https://guide.ikuracart.org/en/read-japanese-clothing-care-labels/ . Appliance exact SERPs unverified.
- Required original deliverable / release gate: Show dated genuine labels or original diagrams tied to current/legacy standards. For appliances use identified model and verified manufacturer manual; no universal assumptions. Add Japanese reading/glosses and model-specific examples, not generic travel advice.

| Keyword | Monthly searches | Ads competition | Coverage status | Existing page |
|---|---:|---:|---|---|
| japanese laundry symbols | 720 | 29 | unassigned | — |
| japanese washing machine translation | 10 | 0 | unassigned | — |
| japanese washing machine symbols | 10 | 0 | unassigned | — |
| japanese washing machine buttons | 10 | 0 | unassigned | — |
| japanese air conditioner remote translation | 10 | 0 | unassigned | — |
| japanese air conditioner remote | 20 | 0 | unassigned | — |
| japanese toilet buttons | 110 | 6 | unassigned | — |

### Q-J05 | Read real-world Japanese signs and formats

- Organic competition: Unverified: individual SERPs not sampled; transport and address official sources must be checked before production.
- Required original deliverable / release gate: Label real signs or original example diagrams, with reading, literal meaning and what action the user takes. Verify actual operator guidance and date; do not invent ticket examples as real. Use existing travel/menu articles for overlapping intent.

| Keyword | Monthly searches | Ads competition | Coverage status | Existing page |
|---|---:|---:|---|---|
| japanese address example | 260 | 0 | unassigned | — |
| japanese address order | 10 | 0 | unassigned | — |
| japanese address format example | 10 | 0 | unassigned | — |
| japanese menu translation | 20 | 0 | review | [/blog/japanese-menu-words/](https://ja.kokeniwa.net/blog/japanese-menu-words/) |
| japanese train signs | 260 | 26 | review | [/blog/japanese-travel-words/](https://ja.kokeniwa.net/blog/japanese-travel-words/) |
| japanese train ticket machine | 10 | 0 | review | [/blog/japanese-travel-words/](https://ja.kokeniwa.net/blog/japanese-travel-words/) |
| japanese convenience store phrases | 20 | 4 | review | [/blog/konbini/](https://ja.kokeniwa.net/blog/konbini/) |
| japanese hotel phrases | 10 | 1 | review | [/blog/japanese-travel-words/](https://ja.kokeniwa.net/blog/japanese-travel-words/) |

### Q-J06 | Shrine fortunes and fandom physical items

- Organic competition: Unverified: exact SERPs not sampled. Manufacturer and shrine sources required.
- Required original deliverable / release gate: For omikuji use a permission-cleared sample or own labelled reconstruction and distinguish shrine-specific rankings; for acrylic stands use manufacturer dimensions or actual measurement, never invent physical tests. Do not repeat existing fan guides.

| Keyword | Monthly searches | Ads competition | Coverage status | Existing page |
|---|---:|---:|---|---|
| japanese omikuji | 50 | 3 | review | [/blog/japanese-shrine-etiquette/](https://ja.kokeniwa.net/blog/japanese-shrine-etiquette/) |
| omikuji translation | 720 | 0 | review | [/blog/japanese-shrine-etiquette/](https://ja.kokeniwa.net/blog/japanese-shrine-etiquette/) |
| acrylic stand size | 20 | 57 | review | [/fans/acrylic-stand-vs-keychain/](https://ja.kokeniwa.net/fans/acrylic-stand-vs-keychain/) |


## Existing articles without covered stock keywords

The following legacy articles already existed on 2026-12-14. Their target queries may be outside this research stock, or precise coverage still needs review. They are **not** new article candidates. Check them before choosing any keyword. When a covered keyword is assigned, remove the corresponding exception. New non-SEO articles require an explicit per-file explanation here; new SEO articles must instead be linked to a covered keyword in this stock.

- `content/blog/hanami.md` — legacy article; no confirmed covered stock keyword yet.
- `content/blog/hikikomori.md` — legacy article; no confirmed covered stock keyword yet.
- `content/blog/ikigai-venn-diagram.md` — legacy article; no confirmed covered stock keyword yet.
- `content/blog/itadakimasu.md` — legacy article; no confirmed covered stock keyword yet.
- `content/blog/izakaya.md` — legacy article; no confirmed covered stock keyword yet.
- `content/blog/japanese-bathhouse-phrases.md` — legacy article; no confirmed covered stock keyword yet.
- `content/blog/japanese-counters.md` — legacy article; no confirmed covered stock keyword yet.
- `content/blog/japanese-english-words.md` — legacy article; no confirmed covered stock keyword yet.
- `content/blog/japanese-family-words.md` — legacy article; no confirmed covered stock keyword yet.
- `content/blog/japanese-greetings.md` — legacy article; no confirmed covered stock keyword yet.
- `content/blog/japanese-menu-words.md` — legacy article; no confirmed covered stock keyword yet.
- `content/blog/japanese-particles-wa-ga.md` — legacy article; no confirmed covered stock keyword yet.
- `content/blog/japanese-restaurant-phrases.md` — legacy article; no confirmed covered stock keyword yet.
- `content/blog/japanese-seasonal-words.md` — legacy article; no confirmed covered stock keyword yet.
- `content/blog/japanese-shrine-etiquette.md` — legacy article; no confirmed covered stock keyword yet.
- `content/blog/japanese-table-manners.md` — legacy article; no confirmed covered stock keyword yet.
- `content/blog/japanese-train-etiquette.md` — legacy article; no confirmed covered stock keyword yet.
- `content/blog/japanese-travel-words.md` — legacy article; no confirmed covered stock keyword yet.
- `content/blog/japanese-weather-words.md` — legacy article; no confirmed covered stock keyword yet.
- `content/blog/kintsugi.md` — legacy article; no confirmed covered stock keyword yet.
- `content/blog/kissaten.md` — legacy article; no confirmed covered stock keyword yet.
- `content/blog/konbini.md` — legacy article; no confirmed covered stock keyword yet.
- `content/blog/mottainai.md` — legacy article; no confirmed covered stock keyword yet.
- `content/blog/omiyage-japanese-gift-giving.md` — legacy article; no confirmed covered stock keyword yet.
- `content/blog/omotenashi.md` — legacy article; no confirmed covered stock keyword yet.
- `content/blog/onsen-with-tattoos.md` — legacy article; no confirmed covered stock keyword yet.
- `content/blog/sumimasen.md` — legacy article; no confirmed covered stock keyword yet.
- `content/blog/things-to-do-in-tokyo-like-a-local.md` — legacy article; no confirmed covered stock keyword yet.
- `content/blog/wabi-sabi.md` — legacy article; no confirmed covered stock keyword yet.

# Reference index and research limits

Research date: 2026-11-17. This index records primary sources consulted during the project discussion. External projects and documents can change; verify selected versions during implementation.

No listed product was installed or benchmarked. Feature descriptions are documentation observations, not comparative quality claims. User screenshots and pasted source files are not redistributed.

## Product comparisons

| Source | Evidence used |
| --- | --- |
| [Immersive Translate usage](https://immersivetranslate.com/docs/usage/) | Image translation and manga interactions on supported sites |
| [Comic Translate](https://github.com/ogkalu2/comic-translate) | Desktop/extension, language-specific OCR, page text/image context and manual correction |
| [Comic Translate dependencies](https://github.com/ogkalu2/comic-translate/blob/main/requirements.txt) | Python/PySide6 stack evidence |
| [BallonsTranslator English README, dev](https://github.com/dmMaze/BallonsTranslator/blob/dev/README_EN.md) | Context/glossary, page/project summaries, visual context and typography estimation; some behavior is backend-specific |
| [BallonsTranslator releases](https://github.com/dmMaze/BallonsTranslator/releases) | Release descriptions for visual context and summaries |
| [manga-image-translator](https://github.com/zyddnys/manga-image-translator) | Separate processing stages, context options, bubble-aware rendering and render settings |
| [manga-translator-ui settings](https://github.com/hgmzhn/manga-translator-ui/blob/main/doc/en/SETTINGS.md) | Balloon-mask layout and typography settings as technical reference |
| [Readest releases](https://github.com/readest/readest/releases) | Reader translation-provider/prompt/context-dictionary features |

Do not infer undocumented internal RAG architecture or absence of a feature from README omissions. No claim that MangaT outperforms these tools is established.

## Desktop and browser platform

| Source | Evidence used |
| --- | --- |
| [Electron WebContentsView](https://www.electronjs.org/docs/latest/api/web-contents-view) | Embedded web-content surface |
| [Why Electron](https://www.electronjs.org/docs/latest/why-electron) | Bundled browser/runtime tradeoffs |
| [Electron security](https://www.electronjs.org/docs/latest/tutorial/security) | Remote content isolation and privileged interface boundaries |
| [Tauri WebView versions](https://v2.tauri.app/reference/webview-versions/) | Platform-specific WebViews |
| [Electron React Boilerplate](https://github.com/electron-react-boilerplate/electron-react-boilerplate) | Candidate starter, React/TypeScript tooling and MIT repository license |
| [Min Browser](https://github.com/minbrowser/min) | Candidate Electron browser, Apache-2.0 repository license |
| [Wexond browser-base](https://github.com/wexond/browser-base) | Archived repository status; not the default candidate |

No upstream was forked or copied into this repository. Exact package versions and production packaging remain implementation choices.

## Extension platform

- [Service worker lifecycle](https://developer.chrome.com/docs/extensions/develop/concepts/service-workers/lifecycle): persist job state rather than relying on indefinite worker lifetime.
- [activeTab](https://developer.chrome.com/docs/extensions/develop/concepts/activeTab): user-action-scoped page access, not blanket permission to every CDN.
- [Cross-origin requests](https://developer.chrome.com/docs/extensions/develop/concepts/network-requests): origin and host permission constraints.
- [Native Messaging](https://developer.chrome.com/docs/extensions/develop/concepts/native-messaging): desktop communication, host installation and message constraints.

## Content, metadata and language evidence

- [MangaDex official docs repository](https://gitlab.com/mangadex-pub/mangadex-api-docs): public API existence and official docs link. Detailed/live API pages could not be retrieved by research tooling; exact current integration policy/endpoints were not validated.
- [AniList docs](https://github.com/AniList/docs): metadata API documentation source.
- [JMdict project](https://www.edrdg.org/jmdict/j_jmdict.html): lexical database scope.
- [EDRDG license](https://www.edrdg.org/edrdg/licence.html): external dictionary conditions, not the app's original-code license.
- [OPUS](https://opus.nlpl.eu/): corpus discovery; individual corpus suitability/terms still need assessment.
- [JESC on OPUS](https://opus.nlpl.eu/datasets/JESC): Japanese–English language pair.
- [AJKF iaido concept](https://www.kendo.or.jp/en/knowledge/iaido-concept/): specialist cultural evidence, not a prescription for translating fictional names.
- [Nichibunken folklore/yokai database](https://sekiei.nichibun.ac.jp/YoukaiDB3/search.html): specialist lookup candidate.

## Extraction, reading and retrieval

- [manga-ocr](https://github.com/kha-white/manga-ocr): Japanese manga-oriented recognition; does not alone solve scene layout/speakers.
- [PP-OCRv5 multilingual](https://paddlepaddle.github.io/PaddleOCR/v3.1.0/en/version3.x/algorithm/PP-OCRv5/PP-OCRv5_multi_languages.html): multilingual OCR configurations; target fixtures still need testing.
- [Mozilla Readability](https://github.com/mozilla/readability): HTML content extraction candidate, not universal Novel discovery.
- [foliate-js](https://github.com/johnfactotum/foliate-js): EPUB/reader candidate with upstream stability cautions.
- [Qdrant Python local mode](https://github.com/qdrant/qdrant-client#local-mode): local persistent prototype without a separate server.
- [Qwen3-Embedding-0.6B](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B): multilingual/instruction-aware embedding candidate.
- [BGE-M3](https://huggingface.co/BAAI/bge-m3): multilingual retrieval candidate.
- [pgvector](https://github.com/pgvector/pgvector): future hosted relational/vector option, not initial local infrastructure.
- [HarfBuzz shaping](https://harfbuzz.github.io/shaping-and-shape-plans.html): real glyph positions/metrics matter; shaping alone is not full balloon layout or rasterization.
- [LangGraph overview](https://docs.langchain.com/oss/python/langgraph/overview): optional workflow/checkpoint capabilities; LangChain is not a prerequisite for the proposed architecture.

## Research papers

| Paper | Relevant observation and limit |
| --- | --- |
| [Document-level literary translation, WMT 2023](https://aclanthology.org/2023.wmt-1.41/) | Context helped in the studied setting; critical errors/omissions remained |
| [In-context example selection, ACL 2023](https://aclanthology.org/2023.findings-acl.564/) | Example quality/domain affect translation; unrelated noise can hurt |
| [LitEval, NAACL 2025](https://aclanthology.org/2025.naacl-long.548/) | Literary evaluation and human expertise matter; surveyed LLMs and automatic metrics have limits |
| [Literary refinement, ACL 2026](https://aclanthology.org/2026.acl-long.268/) | Reported gains primarily in fluency with limited adequacy improvements in the study |

These studies are not direct benchmarks of MangaT, every current model, or all Japanese/Chinese/Korean-to-Vietnamese manga. Use them to design experiments, not to guarantee product outcomes.

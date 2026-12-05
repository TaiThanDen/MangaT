# Starter embedding index

The seed file contains original Vietnamese dialogue written for this project and is distributed under GPL-3.0 with the runtime. The source includes 12 examples for trying Reader style retrieval.

From the `runtime/` directory, after installing the app, build the SQLite index using the same Qwen3-Embedding-0.6B provider you use for Reader requests. For example, with a local Ollama server and the required model available:

```bash
export MANGAT_EMBEDDING_PROVIDER=ollama
ollama pull qwen3-embedding:0.6b-fp16
.venv/bin/python -m embedding.build_starter embedding/vi-starter.sqlite3
export MANGAT_RAG_DB="$PWD/embedding/vi-starter.sqlite3"
.venv/bin/python -m desktop_qt_ui.main
```

Other providers can be selected using the environment settings documented in the [MangaT Linux guide](../../docs/INSTALL.md#5-thư-viện-sqlite-và-kho-embedding). Keep tokens in your local environment. The build sends the seed dialogue to the selected provider and writes a local index that Reader opens read-only.

The starter is suitable for verifying the retrieval path. The research corpus requires separate rights to redistribute and is kept independently.

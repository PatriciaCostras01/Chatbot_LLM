# Chatbot LLM

A conversational AI assistant for book summaries, search, and multimedia, powered by OpenAI and local RAG (Retrieval-Augmented Generation) indexing.

## Features

- **Book Summaries**: Query concise summaries for hundreds of books in Romanian.
- **Semantic Search**: Find books by theme, keywords, or similarity using local embeddings and ChromaDB.
- **Cover Generation**: Create AI-generated book covers with OpenAI's image models.
- **Text-to-Speech (TTS)**: Listen to summaries as audio.
- **Speech-to-Text (STT)**: Ask questions via voice.
- **CLI & Chat**: Interact via command line or chat interface.
- **Extensible Tools**: Easily add new tools/functions.

## Project Structure

```
.env
.gitignore
cover.png
intrebare.wav
raspuns.mp3
README.md
requirements.txt
.chroma/                # ChromaDB persistent storage
src/
    __init__.py
    config.py
    app/
        chat.py         # Chat interface and OpenAI integration
        cli.py          # Command-line interface
        filters.py      # Text filters/utilities
        images.py       # AI cover generation
        stt.py          # Speech-to-text
        tts.py          # Text-to-speech
    data/
        book_summaries.json  # Book summaries database
    rag/
        embedder.py     # Embedding generation
        indexer.py      # Index building for semantic search
        retriever.py    # Search and retrieval logic
    tools/
        summaries.py    # Summary lookup and normalization
```

## Quickstart

1. **Install dependencies**  
   ```sh
   pip install -r requirements.txt
   ```

2. **Set up API keys**  
   Add your OpenAI API key to `.env`

3. **Build the semantic index**  
   ```sh
   python src/rag/indexer.py
   ```

4. **Run the CLI**  
   ```sh
   python src/app/cli.py
   ```

5. **Chat with the bot**  
   ```sh
   python src/app/chat.py
   ```

## Usage Examples

- **Get a summary by title**
  ```sh
  python src/tools/summaries.py "The Hobbit"
  ```

- **Generate a book cover**
  ```python
  from src.app.images import generate_cover
  generate_cover("The Hobbit", themes="fantasy, adventure")
  ```

- **Semantic search**
  ```python
  from src.rag.retriever import search_books
  results = search_books("magie, universitate")
  ```

## Extending

- Add new summaries to `src/data/book_summaries.json`.
- Add new tools/functions in `src/tools`.
- Update embedding/index logic in `src/rag`.

## Requirements

See `requirements.txt` for Python dependencies.
# Variation

Variation is a local-first chess review app. It uses Stockfish on your device to evaluate each position in a game, grade each move, and explain what changed. It opens with a sample review of the Opera Game.

## Run the app

- **Desktop.** Extract the ZIP and double-click `Variation Desktop.pyw`. The launcher requires Python 3 and opens the app at [http://127.0.0.1:18743/](http://127.0.0.1:18743/). Keep the launcher and `Variation.html` in the same folder.
- **Standalone.** Open `Variation.html` in a browser that supports WebAssembly, web workers, and IndexedDB for local files. On mobile, open it in a browser that can run local HTML.

## Import and review a game

1. Choose **Import game** to open or drop a PGN file, paste PGN text, or look up public games by Chess.com or Lichess username. If a file contains multiple games, choose one from the list. Use **Older games** to page through a username's history.
2. Use **Find local PGNs** in the desktop launcher to scan Downloads, Documents, Desktop, and their first two levels of subfolders. Choose **Browse a folder** to search a folder you select.
3. Click a move or the evaluation chart to jump to a position. Use the left and right arrow keys to step through moves, **Home** or **End** to jump, and **F** to flip the board. The play button advances automatically.
4. Choose **Retry position** to replay the position before a move. Select a piece and its destination to see how Stockfish grades your attempt.

## Analysis and saved reviews

Variation runs Stockfish 17.1 Lite at depth 13. Positive evaluations favor White, negative evaluations favor Black, and **M** indicates a forced mate. The engine's top choice and the change in estimated winning chances determine the move grade.

Analysis saves automatically as it runs. Open a game from **Library** to resume where you left off and reuse completed evaluations. Saves are tied to your browser profile and launch method. Clearing the app's browser data removes them.

PGN review and practice work offline with no account or review quota. Username imports require an internet connection and are subject to the providers' rate limits. Use the desktop launcher if a provider blocks requests from the standalone file.

See [Third-party notices](Third-party%20notices.txt) for licenses and attribution.

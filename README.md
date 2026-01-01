---



\# Spotify Weighted Playlist Editor



\### Overview

The \*\*Spotify Weighted Playlist Editor\*\* is a Flask-based web application designed to solve a specific limitation in the Spotify user experience: the inability to easily manage track frequency within a playlist. This tool allows users to batch-edit playlists, facilitating "weighted" song occurrences without the manual labor of duplicating tracks one by one in the Spotify UI.



\### Technical Highlights

This project was refactored from a standalone script into a production-grade application architecture:



\*   \*\*OAuth 2.0 Robustness:\*\* Implemented a full OAuth 2.0 handshake with state verification. Refactored callback handling from manual string manipulation to `urllib.parse` for increased reliability.

\*   \*\*"Clean Slate" Synchronization Pattern:\*\* Designed a specific update logic that handles song removals by clearing existing occurrences and re-adding the target count, ensuring 100% synchronization accuracy.

\*   \*\*Observability:\*\* Integrated structured logging with Python’s `logging` module and `RotatingFileHandler`. All API transactions and sync decisions are recorded to `spotify\_app.log`.

\*   \*\*Automated Testing:\*\* Developed a suite of unit tests using `unittest` to verify core data models and URI generation logic independently of the API.

\*   \*\*Containerization:\*\* Fully dockerized the application environment to ensure consistent deployment across different operating systems.



\### Technology Stack

\*   \*\*Backend:\*\* Python 3.x, Flask

\*   \*\*API:\*\* Spotify Web API (REST)

\*   \*\*DevOps:\*\* Docker, Virtual Environments, Unit Testing, Logging



---



\### Installation \& Setup



\#### 1. Local Development (Virtual Env)

1\. \*\*Clone the Repo:\*\* `git clone https://github.com/anderson-ryan352/spotify-weighted-playlist-editor.git`

2\. \*\*Set up Virtual Env:\*\* `python -m venv venv` and activate it (`venv\\Scripts\\activate` on Windows).

3\. \*\*Install Dependencies:\*\* `pip install -r requirements.txt`

4\. \*\*Configure Secrets:\*\* Create a `.env` file with your `CLIENT\_ID` and `CLIENT\_SECRET`.

5\. \*\*Run:\*\* `python main.py`



\#### 2. Containerized Deployment (Docker)

This project is containerized to eliminate "it works on my machine" issues. 

1\. \*\*Build the Image:\*\*

&nbsp;  ```bash

&nbsp;  docker build -t spotify-editor .

&nbsp;  ```

2\. \*\*Run the Container:\*\*

&nbsp;  \*(Note: We pass the .env file at runtime to keep secrets out of the image)\*

&nbsp;  ```bash

&nbsp;  docker run -p 5000:5000 --env-file .env spotify-editor

&nbsp;  ```



\#### 3. Running Tests

To verify the application logic:

```bash

python test\_logic.py -v

```
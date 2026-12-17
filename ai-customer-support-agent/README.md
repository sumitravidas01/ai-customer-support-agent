# AI Customer Support Agent

An API that answers customer questions using their stored details, and manages support tickets.

## Features
- Answers questions using the customer name, email and plan
- Creates and lists support tickets
- Stores data in SQLite, with one sample customer (ID 1)

## Tech stack
Python, FastAPI, OpenAI API, SQLite

## Folder structure
```text
ai-customer-support-agent/
├── images/
│   └── code.png
├── .gitignore
├── .env.example
├── main.py
├── requirements.txt
└── README.md
```

## Code preview
![Code preview](images/code.png)

## Run it
```bash
git clone https://github.com/sumitravidas01/ai-customer-support-agent.git
cd ai-customer-support-agent
pip install -r requirements.txt
cp .env.example .env    # Windows: copy .env.example .env
uvicorn main:app --reload
```
Add your OpenAI API key to `.env`. `OPENAI_MODEL` sets the model; the code falls back to `gpt-5.5`.

Then open http://127.0.0.1:8000/docs to try the API.

## API endpoints
| Method | Path | What it does |
|---|---|---|
| POST | `/chat` | Ask a question |
| POST | `/tickets` | Create a ticket |
| GET | `/tickets/{customer_id}` | List tickets |

## Example request
`POST /chat`
```json
{"customer_id": 1, "message": "What plan am I on?"}
```

## Author
[Sumit Ravidas](https://github.com/sumitravidas01)

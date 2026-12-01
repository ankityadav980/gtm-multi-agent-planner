 # Market Research and GTM Planner (n8n + CrewAI)

## What this project does

When a company wants to launch a product, someone has to search the internet, study the competitors and then write a plan. This takes days.

In this project I made a small team of four AI helpers (agents) that does the same work in a few minutes. I gave it this idea: *"Launch an AI note-taking app for college students in India."* It searched the web, studied competitors and wrote a go-to-market (GTM) plan.

I built the same system two times, once in **n8n** and once in **CrewAI**, so I could compare them.

## The four agents

1. **Head Planner** reads the idea and writes the research questions.
2. **Research Agent** searches the web and saves every source it uses.
3. **Analyst Agent** compares competitors and writes a SWOT.
4. **Strategy Agent** writes the final plan: customers, message, channels and a 30-day launch plan.

Each agent passes its result to the next one, like a relay race.

## The tool server

The Research Agent needs tools, so I made a small server with FastAPI (in the `mcp-server` folder). Both n8n and CrewAI use this same server, so the comparison is fair.

It has three tools:

- **web_search** searches Google using SerpAPI.
- **fetch_page** opens a web page and returns its text.
- **save_citation** saves a source and gives it an ID like `E002`.

The IDs are important. Every fact in the plan can be traced back to a saved source, so the AI cannot just make things up.

## Folder layout

- `mcp-server/` the tool server
- `n8n-workflow/` the exported n8n workflow (JSON)
- `crewai-project/gtm_planner/` the CrewAI project
- `docs/` this README and the screenshots

## How to run it

**Before you start**

1. Use Ubuntu (I used WSL on Windows). Install Node.js 22, Python and `uv`.
2. Make a `.env` file with your `SERPAPI_API_KEY` and `GEMINI_API_KEY`. Never upload this file.

**Step 1: start the tool server**

```
cd mcp-server
source venv/bin/activate
uvicorn server:app --reload --port 8000
```

**Step 2a: n8n version**

Run `n8n start`, open http://localhost:5678, import `n8n-workflow/gtm_workflow_v2.json`, add your Gemini and Google Docs logins, and click Execute workflow. The plan appears in a Google Doc.

**Step 2b: CrewAI version**

```
cd crewai-project/gtm_planner
uv run crewai run
```

The plan is saved in `output/gtm_plan.md`.

**Chatbot (optional)**

```
uv run python -m gtm_planner.chat
```

You can ask questions about the plan. The bot only answers from the plan. When I asked "What is the date today?", it said the answer was not in the plan. That is what I wanted, because it does not guess.

## How I tested it

- I tested each tool of the server with `curl`.
- In n8n I ran each node alone, then the whole workflow. All nodes turned green.
- In CrewAI I first checked the imports, then ran the whole flow.
- I asked the chatbot a question that is not in the plan to check that it does not invent answers.
- Unit tests with fake tools: TODO
- Test with a fixed idea: TODO
- Quality score of the plan (1 to 5 for clear, realistic and different from others): TODO

## n8n vs CrewAI

| | n8n | CrewAI |
|---|---|---|
| AI model | TODO | gemini-3.5-flash |
| Time for one run | TODO | TODO |
| Cost for one run | TODO | TODO |
| Ease | Easy to see, but many settings to click | More code, but easier to change and test |
| Finding errors | Each node shows its own output | One long log in the terminal |
| Output | Google Doc | Markdown file |

My opinion: n8n is better for quick drawing and showing the flow to other people. CrewAI is better when you want clean code, tests and version control. (Change this if your opinion is different.)

## Problems I faced and how I fixed them

| Problem | Reason | Fix |
|---|---|---|
| Google Docs in n8n said "Unable to sign without access token" | I had not finished the Google login | Clicked "Sign in with Google" and completed it |
| Google login said "access denied" | My email was not added as a test user | Added my email in the Google Cloud Audience page |
| The search tool searched for the number 3 | The AI filled the wrong box | Typed the name by hand and let the AI fill only the value |
| No sources were saved | "Send Body" was off | Turned it on and made the instructions stricter |
| n8n showed "fetch failed" and "too many requests" | Unstable model and free limits | Used a stable model and turned on retries |
| CrewAI asked for an OpenAI key | I had not told the agents which model to use | Set the Gemini model on every agent |
| CrewAI gave error 401 | The key in the project folder was wrong | Copied the working key from the main `.env` file |
| Gemini 3.8 Flash gave error 503 | Google was too busy | Switched to Gemini 3.5 Flash |
| I could not find my exported file | It was saved with a hidden name starting with a dot | Used `ls -la` and copied it with the exact name |

## Things that are not perfect

- The Google Doc made by n8n still shows some Markdown symbols like `**` and `###`.
- I only tested with one project idea.
- Free API limits slowed me down, so I could not run many repeat tests.

## Safety note

My keys are only in `.env` files, which Git ignores. Some keys were visible in my screenshots, so I will create new keys after submitting.


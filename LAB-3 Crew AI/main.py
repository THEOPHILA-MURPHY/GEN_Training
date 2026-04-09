import os
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

from crewai import Agent, Task, Crew, LLM
# Not using langchain_groq based on new version pattern

load_dotenv()

app = FastAPI(title="Content Editor Agent API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure static directory exists
os.makedirs("static", exist_ok=True)

app.mount("/static", StaticFiles(directory="static"), name="static")

class EditRequest(BaseModel):
    blog_draft: str

@app.get("/", response_class=HTMLResponse)
async def read_root():
    with open("static/index.html", "r", encoding="utf-8") as f:
        return f.read()

@app.post("/api/edit")
async def edit_content(request: EditRequest):
    groq_api_key = os.environ.get("GROQ_API_KEY")
    if not groq_api_key:
        return {"error": "GROQ_API_KEY is not set in environment."}

    try:
        # Initialize the LLM using CrewAI LiteLLM pattern
        llm = LLM(
            model="groq/llama3-70b-8192",
            temperature=0.3,
            api_key=groq_api_key
        )
        
        # Define the Agent
        editor_agent = Agent(
            role="Senior Content Editor",
            goal="Refine and improve blog posts with expertise in SEO, clarity, and audience engagement.",
            backstory="You are a senior content editor with years of experience refining tech blogs. You excel in SEO, grammar, logical flow, and making content feel human and polished.",
            llm=llm,
            verbose=False,
            allow_delegation=False
        )
        
        # Define the Task
        editing_task = Task(
            description=(
                "Refine and improve the following blog post:\n"
                "Instructions:\n"
                "- Improve clarity, grammar, and readability\n"
                "- Ensure logical flow and coherence\n"
                "- Optimize for SEO (Add relevant keywords naturally, Improve headings)\n"
                "- Make tone consistent and professional\n"
                "- Remove redundancy\n"
                "- Ensure the content feels human and polished\n"
                "\n"
                "Blog Post Draft:\n"
                f"{request.blog_draft}"
            ),
            expected_output="Final edited blog post in clean Markdown format. No explanations, only final content.",
            agent=editor_agent
        )
        
        # Define the Crew
        crew = Crew(
            agents=[editor_agent],
            tasks=[editing_task],
            verbose=False
        )
        
        # Run
        result = crew.kickoff()
        
        return {"edited_content": str(result)}

    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)

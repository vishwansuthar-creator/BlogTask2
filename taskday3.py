import os
from typing import TypedDict, List
from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
from docx import Document

API_KEY = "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"

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)

class BlogState(TypedDict):
    topic: str
    bullet_points: List[str]
    draft_sections: str
    reviewed_content: str
    file_status: str

def agent_1_planner(state: BlogState) -> BlogState:
    print("--- Running Agent 1: Planning Topic & Points ---")
    prompt = f"""
    You are a content strategist. Given the blog topic: '{state['topic']}',
    generate exactly 5 key bullet points that the blog post must cover.
    Return ONLY the 5 points, one per line, without numbering or extra text.
    """
    response = llm.invoke(prompt)
    points = [line.strip("- ").strip() for line in response.content.strip().split("\n") if line.strip()]
    return {"bullet_points": points}

def agent_2_writer(state: BlogState) -> BlogState:
    print("--- Running Agent 2: Writing Equal-Weight Sections ---")
    points_formatted = "\n".join([f"- {p}" for p in state["bullet_points"]])
    prompt = f"""
    You are a blog writer. Write a structured blog post on '{state['topic']}' covering these exact points:
    {points_formatted}

    CRITICAL RULE: Give EQUAL WEIGHT to every point. Write exactly 3 to 4 sentences 
    (roughly 60-80 words) for each bullet point so every section is balanced in length.
    Use the bullet points as clear subheadings.
    """
    response = llm.invoke(prompt)
    return {"draft_sections": response.content}

def agent_3_reviewer(state: BlogState) -> BlogState:
    print("--- Running Agent 3: Reviewing & Polishing ---")
    prompt = f"""
    You are a senior editor. Review the following blog draft:
    
    {state['draft_sections']}

    Check for:
    1. Clarity, grammar, and engaging tone.
    2. Ensure all sections maintain equal length/weight as requested.
    3. Add a brief, catchy title at the top and a 2-sentence conclusion at the bottom.
    
    Return ONLY the final polished blog post.
    """
    response = llm.invoke(prompt)
    return {"reviewed_content": response.content}

def agent_4_exporter(state: BlogState) -> BlogState:
    print("--- Running Agent 4: Saving to .docx and .txt ---")
    content = state["reviewed_content"]
    

    txt_filename = "final_blog.txt"
    with open(txt_filename, "w", encoding="utf-8") as f:
        f.write(content)
        

    docx_filename = "final_blog.docx"
    doc = Document()
    for line in content.split("\n"):
        if line.strip():
            if line.startswith("# "):
                doc.add_heading(line.replace("# ", ""), level=1)
            elif line.startswith("## ") or line.startswith("### "):
                doc.add_heading(line.lstrip("# "), level=2)
            else:
                doc.add_paragraph(line)
    doc.save(docx_filename)
    
    return {"file_status": f"Successfully saved to '{txt_filename}' and '{docx_filename}'"}

workflow = StateGraph(BlogState)

workflow.add_node("planner", agent_1_planner)
workflow.add_node("writer", agent_2_writer)
workflow.add_node("reviewer", agent_3_reviewer)
workflow.add_node("exporter", agent_4_exporter)

workflow.set_entry_point("planner")
workflow.add_edge("planner", "writer")
workflow.add_edge("writer", "reviewer")
workflow.add_edge("reviewer", "exporter")
workflow.add_edge("exporter", END)


app = workflow.compile()

if __name__ == "__main__":
    initial_state = {
        "topic": "The Future of Agentic AI in Software Engineering",
        "bullet_points": [],
        "draft_sections": "",
        "reviewed_content": "",
        "file_status": ""
    }
    
    final_output = app.invoke(initial_state)
    
    print("\n=== GENERATED POINTS ===")
    for p in final_output["bullet_points"]:
        print(f"• {p}")
        
    print("\n=== EXPORT STATUS ===")
    print(final_output["file_status"])
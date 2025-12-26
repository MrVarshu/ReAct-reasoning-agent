import gradio as gr
from agent import answer_query
import re

def run_agent(user_query):
    """
    Runs the ReAct agent with tracing enabled.
    Returns both final answer and reasoning trace.
    """
    if not user_query.strip():
        return "⚠️ Please enter a query.", ""
    
    # The answer_query should return (answer, trace) when trace=True
    answer, trace = answer_query(user_query, trace=True)
    return answer, trace

# --- Gradio Interface ---
with gr.Blocks(title="🧠 ReAct Agent | Groq + DuckDuckGo + OpenWeather") as demo:
    gr.Markdown(
        """
        # 🧠 ReAct Agent Interface  
        Type your question below — the agent will decide whether to **search the web** or **fetch the weather** or to **directly answer**.
        """
    )

    with gr.Row():
        query = gr.Textbox(
            label="💬 Ask me anything...",
            placeholder="e.g., What's the latest news on AI chips?",
            lines=2,
            autofocus=True,
            scale=3
        )
        run_button = gr.Button("🚀 Run Agent", variant="primary")

    with gr.Row():
        with gr.Column(scale=1):
            answer_box = gr.Textbox(
                label="✅ Final Answer",
                placeholder="The agent's final response will appear here...",
                lines=20
            )
        with gr.Column(scale=1):
            trace_box = gr.Textbox(
                label="🔍 Reasoning Trace",
                placeholder="The agent's reasoning and tool usage will appear here...",
                lines=20
            )

    run_button.click(run_agent, inputs=query, outputs=[answer_box, trace_box])

demo.launch(debug=True)

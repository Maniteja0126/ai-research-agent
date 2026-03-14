from datetime import datetime

def format_report(topic : str , raw_report : str , sources: list[str]) -> str:
    """
    Takes the raw AI-generated report and wraps it in a clean format.
    
    Parameters:
      topic         : The research topic(string)
      raw_report    : The markdown report from the AI (string)
      sources       : List of URLs used as sources (list of strings)

    Returns:
        A formatted string ready to print or save
    """

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    sources_text = ""
    if sources:
        source_lines = []
        for i , url in enumerate(sources , start = 1):
            source_lines.append(f" [{i}] {url}")
        sources_text = "\n".join(source_lines)
    else:
        sources_text = " No sources available."
    
    report = f"""
╔══════════════════════════════════════════════════════════╗
║              🔬 RESEARCH REPORT                          ║
╚══════════════════════════════════════════════════════════╝

Topic     : {topic}
Generated : {timestamp}

──────────────────────────────────────────────────────────
FINDINGS
──────────────────────────────────────────────────────────

{raw_report}

──────────────────────────────────────────────────────────
SOURCES
──────────────────────────────────────────────────────────

{sources_text}
"""
    return report


def save_report(topic : str , report: str) -> str:
    """
    Saves the report to a .txt file in the output/ folder.
    Returns the filename so you can tell the user where it's saved.
    """
    import os

    os.makedirs("output", exist_ok=True)

    safe_topic = topic.lower().replace(" " , "_")[:40]
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"output/report_{safe_topic}_{timestamp}.txt"

    with open(filename , "w" , encoding="utf-8") as f:
        f.write(report)
    return filename
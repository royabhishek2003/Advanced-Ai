
from fastmcp import FastMCP
from rag import search
import logging

mcp = FastMCP("KnowledgeBase server")
logger = logging.getLogger(__name__)


@mcp.tool()
def search_knowledge_base(query: str):
    """Searches the Zorvex Technologies company knowledge base, including leave, medical, HR, reports, and travel expense policies. Use this tool whenever the user asks a question about company policies or internal company information. Returns the most relevant passages along with their source filenames."""
    result = search(query, top_k=2)

    logger.info(f"Knowledge Base Search: {query}")

    for r in result:
        logger.info(
            f"{r['score']:.2f} - {r['filename']} #{r['chunkid']}"
        )
    blocks = []

    for r in result:
        sourceFileName = r["filename"]
        chunk_id = r["chunkid"]
        chunk_text = r["text"]

        header = f"[{sourceFileName} #{chunk_id}]"
        block = f"{header}\n{chunk_text}"

        blocks.append(block)

    return "\n\n".join(blocks)


if __name__ == "__main__":
    mcp.run(show_banner=False)

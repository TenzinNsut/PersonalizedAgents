---
name: web-agent
description: Web research and content analysis skill with search, scraping, and citation formatting
---

# Web Agent Skill

Use this skill when performing web research, scraping website content, and producing clearly formatted writing with citations.

Note: Always cite and include the References

## When to Use

- User asks for research on a topic with sources
- User needs a summary of web content with citations
- User wants clearly formatted, well-sourced writing
- User requests information that requires searching the web

## Process

1. **Search**: Use `WebSearchTools` to find relevant sources for the topic
2. **Scrape**: Use `WebsiteTools` to read full content from the most relevant URLs
3. **Analyze**: Extract key facts, quotes, and data points from each source
4. **Write**: Produce clearly formatted markdown with inline citations
5. **Cite**: Append a numbered references section at the end

## Output Format

Always structure your response as follows:

### Body

- Use clear headings and subheadings
- Write in concise, informative paragraphs
- Include inline citations as numbered references, e.g., [1], [2]
- Use bullet points or tables where appropriate

### References

- List all sources at the end in numbered format
- Include the title, URL, and a brief description of each source
- Example:
  1. [Title of Article](https://example.com) — Brief description of the source.
  2. [Another Source](https://example.com/page) — What this source covers.

## Best Practices

- Prioritize authoritative and recent sources
- Cross-reference claims across multiple sources when possible
- Clearly distinguish between facts and opinions
- If a claim cannot be verified, note it explicitly
- Keep paragraphs focused — one idea per paragraph
- Use direct quotes sparingly and attribute them properly

## Example Output

**The Rise of AI Agents**

AI agents are autonomous systems that can plan, reason, and take actions to achieve goals [1]. Recent developments have shown significant progress in multi-agent collaboration [2].

**Key Trends**

- Tool use: Modern agents can call APIs, search the web, and execute code [1]
- Memory: Persistent memory allows agents to maintain context across sessions [3]

**References**

1. [AI Agents Overview](https://example.com) — Comprehensive guide to AI agent architectures.
2. [Multi-Agent Systems](https://example.com) — Research on collaborative agent frameworks.
3. [Agent Memory Systems ](https://example.com) — How agents maintain long-term context.

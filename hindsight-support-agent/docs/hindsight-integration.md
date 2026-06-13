# Hindsight Integration Notes

## How This Agent Uses Hindsight

### retain() — Storing memory
Called after every resolved support interaction. Stores:
- Issue description
- Resolution that was applied
- Whether it worked
- Customer sentiment
- Tags for categorization

### recall() — Retrieving memory
Called on EVERY incoming message BEFORE the LLM is invoked.
- Uses semantic search to find the most relevant past interactions
- Top-5 results injected into the LLM system prompt
- This is what makes the agent feel like it "knows" the customer

### The key insight
Without Hindsight: every message starts cold. The agent knows nothing.
With Hindsight: the agent walks into every conversation with a full briefing.

## Links
- Hindsight GitHub: https://github.com/vectorize-io/hindsight
- Hindsight Docs: https://hindsight.vectorize.io/
- What is Agent Memory: https://vectorize.io/what-is-agent-memory

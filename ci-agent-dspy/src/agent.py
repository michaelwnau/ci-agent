import dspy

from src.signatures import (
    CIDecisionMatrix,
    CICompare,
    CIPriceBand,
    CISignals,
    CISingleEntity,
    MarketLandscape,
)


class GoogleSearchTool(dspy.Module):
    """
    Retrieves live context using Google Search (Simulated).
    """
    def forward(self, query: str):
        # Stub: In a real app, wire to Google Search API or MCP
        return f"Simulated results for '{query}': High-signal data about competitors and market trends."

class CompetitiveIntelligenceAgent(dspy.Module):
    def __init__(self):
        super().__init__()
        self.search = GoogleSearchTool()
        # Using ChainOfThought for all modules for better reasoning
        self.single_analyzer = dspy.ChainOfThought(CISingleEntity)
        self.compare_analyzer = dspy.ChainOfThought(CICompare)
        self.matrix_builder = dspy.ChainOfThought(CIDecisionMatrix)
        self.landscape_analyzer = dspy.ChainOfThought(MarketLandscape)
        self.signal_detector = dspy.ChainOfThought(CISignals)
        self.pricing_analyzer = dspy.ChainOfThought(CIPriceBand)

    def forward(self, command: str, target: str, criteria: str = None):
        # 1. Orchestration: Decide what to search for
        search_query = f"Latest competitive intelligence and market details for {target}"
        
        # 2. Retrieval
        context_data = self.search(search_query)

        # 3. Synthesis: Route based on command
        if command == "matrix":
            if not criteria:
                criteria = "Market Share, Technical Innovation, Pricing"
            return self.matrix_builder(
                context=context_data,
                entities=target,
                criteria=criteria
            )
        elif command == "landscape":
            return self.landscape_analyzer(context=context_data, entities=target)
        elif command == "compare":
            # Expecting target to be "Entity A, Entity B"
            entities = [e.strip() for e in target.split(",")]
            if len(entities) < 2:
                entities.append("A competitor")
            return self.compare_analyzer(
                context=context_data,
                entity_a=entities[0],
                entity_b=entities[1]
            )
        elif command == "signals":
            return self.signal_detector(context=context_data, topic=target)
        elif command == "price_band":
            return self.pricing_analyzer(context=context_data, entity=target)
        elif command in ["summary", "section", "playbook"]:
            return self.single_analyzer(
                context=context_data,
                entity_name=target,
                mode=command
            )
        else:
            return dspy.Prediction(analysis="Command not recognized.")

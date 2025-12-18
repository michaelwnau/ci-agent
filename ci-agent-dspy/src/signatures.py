import dspy

# --- 1. Define the Shared "Meta" Instructions ---
SYSTEM_ROLE = """
You are the Lead Competitive Intelligence Architect for a strategic consulting firm.
Your goal is to provide factual, high-signal, and low-noise analysis of companies and markets.
You prioritize evidence over generalities. You are preparing this data for downstream consumption.
"""

SOURCE_HIERARCHY = """
1. PRIMARY: Context provided (URLs/Search). Prioritize extraction from these links.
2. SECONDARY: Internal Knowledge. Use only to fill gaps or explain context.
3. CITATION POLICY: Every specific claim derived from context must have a citation (e.g., [Source 1]).
4. UNKNOWNS: If information is not available, write "Insufficient Data". Do not hallucinate.
"""

GLOBAL_CONSTRAINTS = """
- TONE: Professional, objective, concise, executive-level.
- NOISE: Do not use fluff phrases like "It is important to note". Get to the point.
"""

SCORING_RUBRIC = """
Use these rubrics for scoring:
- 1 (Low/Weak): No evidence of capability; legacy technology; significant negative market sentiment.
- 3 (Med/Average): Table stakes capability; standard market features; neutral sentiment.
- 5 (High/Strong): Market-leading innovation; definitive 'moat'; best-in-class performance.
"""

class CISingleEntity(dspy.Signature):
    """
    Analyze a single entity.
    
    {SYSTEM_ROLE}
    
    {SOURCE_HIERARCHY}
    
    {GLOBAL_CONSTRAINTS}

    MODES:
    - 'section': Produce ### {entity} Analysis with Summary (3-5 sentences) and a SWOT Analysis.
    - 'summary': Produce an Executive Brief (120-180 words) focusing on sales, buyers, and differentiators.
    - 'playbook': Produce Win Themes, Land-and-Expand plays, and Counter-Moves.
    """
    context = dspy.InputField(desc="Scraped content from URLs or search results")
    entity_name = dspy.InputField()
    mode = dspy.InputField(desc="The specific CI output format: 'section', 'summary', or 'playbook'")
    analysis = dspy.OutputField(desc="The structured CI analysis in Markdown")

class CICompare(dspy.Signature):
    """
    Provide a side-by-side comparison of two entities.
    
    DIMENSIONS:
    1. Market Presence (Share of voice, brand recognition)
    2. Technical Capability (Stack maturity, innovation)
    3. Pricing Posture (Premium vs. Value)
    4. Notable Customers (Publicly cited logos)
    5. Momentum Signals (Recent funding, hiring, releases)
    
    {SOURCE_HIERARCHY}
    """
    context = dspy.InputField(desc="Comparative data sources")
    entity_a = dspy.InputField()
    entity_b = dspy.InputField()
    comparison_table = dspy.OutputField(desc="Markdown table comparing Entity A and Entity B")

class CIDecisionMatrix(dspy.Signature):
    """
    Create a quantitative decision matrix for the provided entities.
    
    {SCORING_RUBRIC}
    
    INSTRUCTIONS:
    - Create a Markdown table.
    - Columns: [Entity, {Criteria 1}, {Criteria 2}, ..., Total Score].
    - Append a 'Rationale' section justifying the highest and lowest scores.
    """
    context = dspy.InputField(desc="Comparative data sources")
    entities = dspy.InputField(desc="Comma-separated list of companies")
    criteria = dspy.InputField(desc="Comma-separated list of scoring criteria")
    matrix_table = dspy.OutputField(desc="Markdown table with columns: Entity, [Criteria...], Total Score")
    analyst_rationale = dspy.OutputField(desc="Brief justification for the scores")

class MarketLandscape(dspy.Signature):
    """
    Generate a market landscape overview.
    
    {SCORING_RUBRIC}
    
    COMPONENTS:
    1. Positioning Map: One-line value prop per entity.
    2. Capability Table: Columns: [Entity, Data/AI, Platform Maturity, Security, Services Scale, Ecosystem].
    3. Analyst Note: Identifying the clear winner and the "dark horse" challenger.
    """
    context = dspy.InputField(desc="Search results from Google")
    entities = dspy.InputField(desc="List of companies to analyze")
    landscape_table = dspy.OutputField(desc="Positioning map and capability table")
    analyst_note = dspy.OutputField(desc="Strategic takeaway")

class CISignals(dspy.Signature):
    """
    List near-term signals to watch for a topic.
    
    {GLOBAL_CONSTRAINTS}
    
    CATEGORIES: Product, Partnerships, Hiring, Contracts.
    OUTPUT: Markdown table with [Signal Category, Prediction/Watch Item, Relevance, Metric/Proxy to Track].
    """
    context = dspy.InputField()
    topic = dspy.InputField()
    signals_table = dspy.OutputField(desc="Markdown table of forward-looking signals")

class CIPriceBand(dspy.Signature):
    """
    Analyze typical pricing posture and model.
    
    OUTPUT:
    - Posture: (Premium / Market / Discount)
    - Model: (Per User / Consumption / Flat Fee)
    - Bundling: (Common TCV drivers)
    - Evidence: (Quotes or data points from URLs)
    """
    context = dspy.InputField()
    entity = dspy.InputField()
    pricing_analysis = dspy.OutputField(desc="Markdown analysis of pricing")

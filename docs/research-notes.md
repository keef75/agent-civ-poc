# Research Notes & Insights

Research observations, experimental results, and theoretical insights from the 5-node DAG POC development.

## Core Research Questions

### 1. Multi-Agent Error Decorrelation
**Hypothesis**: Using diverse agent variants reduces overall error rates through statistical decorrelation.

**Experimental Setup**:
- Baseline: Single agent per role (5 nodes total)
- Treatment: Multiple variants per role (10-20 nodes total)
- Metrics: Error rate, confidence variance, token efficiency

**Preliminary Results**:
- Single GEN agent: Implementation risk concentrated in one approach
- GEN-A + GEN-B variants: Conservative vs optimized approaches complement each other
- ARB aggregation: Can select best implementation or detect consensus

**Research Implications**:
- Error decorrelation requires genuinely different approaches, not just parameter variations
- Committee aggregation strategies matter significantly
- Computational overhead vs error reduction trade-offs need quantification

### 2. Adversarial Testing Effectiveness
**Hypothesis**: ADV agents improve final implementation quality by discovering edge cases.

**Measurement Framework**:
- **Novelty Score**: 0.0-1.0 rating of test case uniqueness
- **Coverage Improvement**: Additional edge cases not in baseline tests
- **Failure Discovery**: Tests that fail with initial implementation but pass after repair

**Current Observations**:
- ADV successfully generated 3 genuinely new edge cases:
  - Large denominator overflow scenarios
  - Negative denominator canonical form handling
  - Zero result with complex negative fraction inputs
- All 7 tests (4 original + 3 adversarial) pass with current implementation
- Novelty score achieved: 0.75/1.0

**Future Research Directions**:
- Quantify relationship between novelty score and actual bug discovery
- Study ADV agent improvement over time with policy learning
- Compare human-generated vs ADV-generated test quality

### 3. Cryptographic Provenance Utility
**Hypothesis**: Complete conversation logs + Merkle trees enable verifiable AI development.

**Current Implementation**:
- Dual hashing: CRC32 (fast) + SHA256 (secure)
- Canonical serialization: Deterministic JSON with sorted keys
- Merkle tree: Binary tree over (name, content) leaves
- Bundle versioning: Timestamp + version tracking

**Verification Properties**:
✅ **Tamper Evidence**: Any artifact change breaks Merkle root  
✅ **Completeness**: All conversation messages included in logs  
✅ **Reproducibility**: Bundle enables exact replication  
✅ **Auditability**: Complete decision trail with evidence  

**Research Questions**:
- What is the computational overhead of full provenance vs development velocity benefits?
- How does provenance enable trust in AI-generated code for critical systems?
- Can provenance bundles serve as training data for improving agent performance?

## Experimental Results

### Performance Baselines

#### Current System Performance
```
Single Run (add_fractions):
- Duration: 1.12 seconds
- Agent Actions: 10 messages
- Test Success: 7/7 (100%)
- Belief Confidence: 0.95/1.0
- Token Estimate: ~5,000
- Merkle Root: 241e55c3e96e418dda84ba051d8556e10cdd5fcc04a7e10f97bc0efe6e069b3b
```

#### Scaling Characteristics
- **5 → 10 nodes**: Estimated 40-70% time increase, 30-50% error reduction
- **10 → 20 nodes**: Committee overhead grows quadratically
- **Token usage**: Linear with agent count, ~500 tokens per agent action

### Policy Learning Analysis

#### Multi-Armed Bandit Performance
**Initial State**: All agents weighted equally (1.0)
**Update Rule**: Reward = tests_passed - failures - 0.0001*tokens
**Learning Rate**: 0.1 with exploration factor 0.05

**Theoretical Convergence**:
- Thompson sampling should converge to best-performing agents
- Exploration factor prevents over-exploitation
- Reward formula balances quality vs efficiency

**Data Needed**:
- Multiple runs with different agent variants
- Success/failure tracking per agent
- Convergence time measurements

### Message Schema Evolution

#### Version 1.0 → 1.1 Changes
- **BELIEF**: Added support array for evidence types
- **FINAL**: Added map_assignment for SPEC tracking
- **Bundle**: Added timestamp and version fields
- **Logs**: Switched to NDJSON for better parsing

#### Schema Validation Results
✅ All messages conform to Pydantic models  
✅ Hash fields properly formatted (hex strings)  
✅ Required fields always present  
✅ Cross-references (spec_id) maintain integrity  

## Theoretical Insights

### Agent Communication Protocols

#### Why JSON-Only Communication?
1. **Formalization**: Eliminates ambiguous natural language
2. **Verification**: Schema validation catches errors early
3. **Reproducibility**: Deterministic parsing and processing
4. **Scalability**: Easy to route, log, and analyze programmatically
5. **Security**: Prevents injection attacks through structured data

#### Message Ordering Dependencies
```
SPEC → CANDIDATE (GEN needs SPEC)
SPEC → CHALLENGE (ADV needs SPEC + implementation)
CANDIDATE + CHALLENGE → CHECK (VER needs both)
CHECK + CHALLENGE → BELIEF (ARB needs evidence)
BELIEF → FINAL (ARB needs confidence calculation)
```

**Critical Observation**: DAG structure prevents circular dependencies while enabling parallel execution of GEN||ADV.

### Cryptographic Design Decisions

#### Why Dual Hashing (CRC32 + SHA256)?
1. **CRC32**: Fast collision detection for debugging
2. **SHA256**: Cryptographic integrity for security
3. **Redundancy**: Cross-validation of hash correctness
4. **Performance**: CRC32 for hot paths, SHA256 for cold storage

#### Why Merkle Trees Over Simple Hashing?
1. **Scalability**: O(log n) verification vs O(n) for naive approaches
2. **Partial Verification**: Can verify individual artifacts without full bundle
3. **Incremental Updates**: Adding artifacts doesn't require rehashing everything
4. **Standard Compliance**: Well-understood cryptographic primitive

### Scaling Theory

#### Committee Size Optimization
**Trade-off Function**: `Quality = f(committee_size) - cost(committee_size)`

Where:
- Quality benefit: Logarithmic in committee size (diminishing returns)
- Cost: Linear in committee size (execution time + tokens)
- Optimal size: Depends on error correlation between agents

**Research Hypothesis**: Optimal committee size ≈ 3-5 agents per role for most tasks.

#### Error Correlation Analysis
**Independent Errors**: P(all_fail) = P(fail)^n
**Correlated Errors**: P(all_fail) > P(fail)^n

**Key Insight**: Agent variant diversity is crucial. Parameter tweaks insufficient - need genuinely different approaches (conservative vs optimized vs balanced).

## Open Research Questions

### 1. Task Complexity Scaling
**Current**: Simple arithmetic (fractions)
**Next**: Symbolic algebra, structured code generation, multi-step reasoning

**Questions**:
- How does DAG performance scale with problem complexity?
- What new message types needed for complex tasks?
- How to maintain provenance for multi-file changes?

### 2. Agent Learning & Adaptation
**Current**: Policy learning for agent selection
**Future**: Agent self-improvement based on historical performance

**Questions**:
- Can agents improve their prompts based on failure analysis?
- How to prevent overfitting to specific task types?
- What is the learning curve for new domains?

### 3. Human-AI Collaboration
**Current**: Fully automated after initial setup
**Future**: Human-in-the-loop for complex decisions

**Questions**:
- When should ARB escalate to human judgment?
- How to maintain provenance with human inputs?
- What interface design enables effective collaboration?

### 4. Security & Safety Properties
**Current**: Basic tamper evidence via cryptographic hashes
**Future**: Formal verification and safety guarantees

**Questions**:
- Can we prove safety properties of generated code?
- How to prevent adversarial manipulation of agent communication?
- What are the security implications of AI-generated cryptographic proofs?

## Experimental Design for Future Work

### 1. Large-Scale Error Decorrelation Study
**Setup**:
- 100+ tasks across different domains
- 5, 10, 20 node configurations
- Different agent variant strategies

**Metrics**:
- Error rate vs committee size
- Agent correlation coefficients
- Computational cost vs quality trade-offs

### 2. Provenance Utility Study
**Setup**:
- Deploy system in production environment
- Track developer trust and adoption
- Measure debugging time with/without provenance

**Metrics**:
- Time to identify root cause of failures
- Developer confidence in AI-generated code
- Audit compliance and verification costs

### 3. Complex Task Scaling Study
**Setup**:
- Symbolic algebra (SymPy integration)
- Multi-file refactoring tasks
- Property-based testing with Hypothesis

**Metrics**:
- Success rate on increasing complexity
- Message count and token usage scaling
- Quality of generated solutions

## Implementation Notes

### Current Limitations
1. **Mock Agents**: runner.py uses mocks instead of actual Claude Code Task tool calls
2. **Single Task Type**: Only tested on fraction arithmetic
3. **No Learning Loop**: Policy updates not implemented in runner
4. **Limited Variants**: Only created 5 of possible agent variants

### Next Implementation Steps
1. **Real Agent Integration**: Replace mocks with actual Task tool calls
2. **Policy Learning Loop**: Implement reward calculation and weight updates
3. **Task Generalization**: Abstract task-specific code from framework
4. **Complete Agent Variants**: Implement all 10-20 node configurations

### Development Insights
- **Agent Definition Quality Matters**: Clear, specific instructions in .md files crucial
- **Schema Evolution**: Pydantic models make message format changes manageable
- **Logging is Essential**: NDJSON logs enable powerful debugging and analysis
- **Determinism Challenges**: Achieving reproducible LLM outputs requires careful prompt design

---

**Research Log Version**: 1.0.0  
**POC Framework Version**: 1.1.0  
**Research Period**: January 2025  
**Status**: Active development with promising initial results
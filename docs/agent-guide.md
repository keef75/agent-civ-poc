# Agent Development Guide

Complete guide for creating, customizing, and scaling agents in the 5-node DAG system.

## Agent Architecture Overview

### Core Principles
- **Single Responsibility**: Each agent has one clear purpose in the DAG
- **JSON Communication**: Strict message schemas with no side-channels
- **Tool Constraints**: Only specified tools available per agent
- **Stateless Operation**: No persistent state between invocations
- **Error Resilience**: Graceful degradation and recovery mechanisms

### Agent Lifecycle
1. **Instantiation**: Claude Code Task tool invocation
2. **Input Processing**: Parse JSON messages or task descriptions
3. **Tool Execution**: Read files, run commands, generate content
4. **Output Generation**: Emit structured JSON messages
5. **Hash Attachment**: Add integrity hashes if possible
6. **Termination**: Return control to orchestrator

## Core Agent Specifications

### DCP (Decomposer)
**File**: `.claude/agents/dcp-decomposer.md`

**Purpose**: Break down complex tasks into 2-4 testable specifications.

**Input**:
- Task description (natural language)
- Optional context from previous rounds

**Output**:
```json
{"type":"SPEC","id":"v1","contract":{"target":"function_name","io":{"inputs":[["param","type"]],"output":"type"},"properties":["feature1","feature2"]},"tools":["tool_list"],"crc32":"","sha256":""}
```

**Key Responsibilities**:
- Identify core functionality requirements
- Define clear I/O contracts with type specifications
- Specify testable properties and behaviors
- Assign unique IDs (v1, v2, v3, v4)
- List minimal required tools

**Best Practices**:
- Keep specifications atomic and focused
- Ensure properties are verifiable
- Balance granularity (not too broad, not too narrow)
- Consider edge cases in property selection

### GEN (Generator)
**File**: `.claude/agents/gen-coder.md`

**Purpose**: Implement minimal code changes to satisfy SPEC contracts.

**Input**:
- SPEC messages with contracts
- Current implementation (via Read tool)

**Output**:
```json
{"type":"CANDIDATE","spec_id":"v1","value":"implementation_description","rationale":"reasoning","schema_ok":true,"crc32":"","sha256":""}
```

**Tool Access**: Read, Write, Edit

**Key Responsibilities**:
- Analyze SPEC requirements and existing code
- Implement minimal changes to satisfy contracts
- Preserve existing function signatures
- Add clear docstrings and comments
- Ensure schema compliance

**Implementation Strategy**:
1. Read current solution.py
2. Identify required changes for SPEC
3. Implement minimal diff
4. Validate against contract requirements
5. Emit CANDIDATE with rationale

### ADV (Challenger)
**File**: `.claude/agents/adv-challenger.md`

**Purpose**: Generate adversarial edge-case tests to stress-test implementations.

**Input**:
- SPEC messages (to understand requirements)
- Current test suite (via Read tool)
- Implementation code (via Read tool)

**Output**:
```json
{"type":"CHALLENGE","spec_id":"v1","evidence":{"new_tests":["test_names"]},"novelty":0.75}
```

**Tool Access**: Read, Write, Edit

**Key Responsibilities**:
- Identify potential implementation weaknesses
- Generate edge cases not covered by existing tests
- Append NEW tests to test file (don't duplicate)
- Calculate novelty score (0.0 to 1.0)
- Focus on boundary conditions and error cases

**Test Categories**:
- **Boundary**: Maximum/minimum input values
- **Pathological**: Special cases that might break logic
- **Performance**: Resource-intensive scenarios
- **Invariant**: Cases that test fundamental properties

### VER (Verifier)
**File**: `.claude/agents/ver-checker.md`

**Purpose**: Execute tests and provide structured verification results.

**Input**:
- Current implementation and test suite
- Optional specific test focus

**Output**:
```json
{"type":"CHECK","spec_id":"v1","test":"unit","result":"pass","score":1.0,"artifact_sha256":"hash"}
{"type":"CHECK_SUMMARY","status":"pass","total_tests":7,"passed":7,"failed":0}
```

**Tool Access**: Bash, Read, Grep

**Key Responsibilities**:
- Execute bash scripts/run_pytests.sh
- Parse test results and generate CHECK messages
- Calculate scores and provide detailed feedback
- Include artifact hashes for provenance
- Emit summary with overall pass/fail status

**Verification Types**:
- **unit**: Standard unit test execution
- **arith**: Mathematical correctness checks
- **schema**: Input/output type validation
- **retrieval**: Information retrieval accuracy

### ARB (Arbiter)
**File**: `.claude/agents/arb-arbiter.md`

**Purpose**: Make final decisions based on evidence and generate provenance.

**Input**:
- CHECK messages from verifier
- CHALLENGE messages from challenger
- Historical context from previous rounds

**Output**:
```json
{"type":"BELIEF","spec_id":"v1","p":0.95,"support":["unit","adv-novelty"],"notes":"assessment"}
{"type":"FINAL","status":"accept","map_assignment":{"v1":"accepted"},"root":"merkle_root"}
```

**Tool Access**: Bash, Read, Write

**Key Responsibilities**:
- Calculate belief scores using ARB policy
- Make accept/repair/escalate decisions
- Generate provenance bundle (run bundle.py)
- Provide final Merkle root for verification
- Document decision rationale

**Decision Algorithm**:
```
u = 1.0 if tests pass else 0.0
r = retrieval score (1.0 if not applicable)
n = novelty score from challenges
f = failure penalty (0→1.0, 1→0.5, ≥2→0.0)

p = clip(0.6*u + 0.25*r + 0.15*min(n,0.8) - 0.3*(f>0), 0, 1)

if p ≥ 0.90 and tests pass → accept
elif failures ≤ 2 → repair
else → escalate
```

## Agent Variant Development

### Creating Agent Variants

**Purpose**: Decorrelate errors through different approaches while maintaining core functionality.

**Naming Convention**: `{agent-type}-{variant-letter}.md`
- Example: `gen-coder-a.md`, `ver-checker-b.md`

**Variant Dimensions**:
- **Approach**: Conservative vs aggressive vs balanced
- **Speed**: Thorough vs fast vs adaptive
- **Risk**: Safe vs exploratory vs optimized
- **Style**: Verbose vs concise vs structured

### Generator Variants

#### GEN-A (Conservative)
**Philosophy**: Correctness over cleverness
- Extensive input validation
- Defensive programming patterns
- Detailed comments and documentation
- Lower temperature/randomness

#### GEN-B (Performance)
**Philosophy**: Efficiency and elegance
- Mathematical optimizations
- Algorithm improvements (LCM vs naive)
- Concise, optimized code
- Higher creativity/exploration

### Verifier Variants

#### VER-A (Strict)
**Philosophy**: Comprehensive validation
- Performance timing analysis
- Memory usage monitoring
- Stricter pass criteria (0.9+ vs 0.8+)
- Detailed failure analysis

#### VER-B (Fast)
**Philosophy**: Pragmatic efficiency
- Streamlined validation
- Faster execution focus
- Lenient scoring (0.7+ pass threshold)
- Essential checks only

### Challenger Variants

#### ADV-A (Extreme)
**Philosophy**: Maximum stress testing
- Boundary condition focus
- Mathematical limit cases
- Performance stress tests
- Higher novelty targets (0.8+ vs 0.7+)

## Scaling Strategies

### Committee Formation
**5 → 10 → 20 Node Scaling**

#### 10-Node Configuration
- **GEN**: 3 variants (base, conservative, performance)
- **VER**: 3 variants (base, strict, fast)
- **ADV**: 2 variants (base, extreme)
- **DCP**: 1 (singleton, no variants needed)
- **ARB**: 1 (singleton, aggregates committee results)

#### Routing Strategy
```python
def route_spec(spec_id: str, agents: List[str]) -> str:
    return agents[hash(spec_id) % len(agents)]
```

#### Committee Aggregation
- **Multiple CANDIDATEs**: ARB selects best or combines approaches
- **Multiple CHECKs**: Ensemble scoring with confidence intervals
- **Consensus Building**: Weight by historical performance

### Policy Learning Integration

#### Multi-Armed Bandit Setup
```json
{
  "generators": {
    "gen-coder": {"weight": 1.0, "successes": 5, "attempts": 8},
    "gen-coder-a": {"weight": 1.2, "successes": 7, "attempts": 9},
    "gen-coder-b": {"weight": 0.8, "successes": 3, "attempts": 6}
  }
}
```

#### Selection Algorithm
1. **Thompson Sampling**: Draw from beta distributions based on success/failure history
2. **Upper Confidence Bounds**: Balance exploitation with exploration
3. **Reward Function**: `tests_passed - failures - 0.0001*tokens`
4. **Weight Updates**: Bayesian inference with learning rate

## Development Workflow

### Creating New Agents

#### 1. Define Agent Specification
```markdown
---
name: agent-name-variant
description: Brief purpose and approach
tools: Tool1, Tool2, Tool3
---

Detailed instructions for the agent...
```

#### 2. Implement Agent Logic
- **Input parsing**: Handle expected message types
- **Core functionality**: Implement agent's primary purpose
- **Output formatting**: Generate correct JSON schema
- **Error handling**: Graceful degradation patterns

#### 3. Test Agent Behavior
```bash
# Test via Task tool
python runner.py task_name 1

# Check generated logs
cat logs/round-1.ndjson | grep '"type":"CANDIDATE"'

# Verify against baseline
python baseline.py compare
```

#### 4. Add to Policy System
```json
{
  "new_agent_category": {
    "agent-name-variant": {
      "weight": 1.0,
      "successes": 0,
      "attempts": 0,
      "avg_reward": 0.0
    }
  }
}
```

### Testing Agent Variants

#### Performance Comparison
```bash
# Run baseline
python baseline.py

# Test variant via runner
python runner.py add_fractions 1

# Compare results
python baseline.py compare
```

#### Quality Metrics
- **Error Rate**: Fraction of failed test runs
- **Agent Actions**: Number of messages in conversation
- **Token Efficiency**: Estimated token usage
- **Execution Time**: Wall-clock duration
- **Belief Confidence**: ARB confidence scores

### Debugging Agent Issues

#### Common Problems

**Schema Violations**:
- Check JSON format compliance
- Verify all required fields present
- Validate field types match Pydantic models

**Tool Access Errors**:
- Ensure only specified tools used
- Check file path accessibility
- Verify command execution permissions

**Communication Failures**:
- Review message ordering in logs
- Check reference integrity (spec_id matching)
- Validate hash consistency

#### Debugging Tools

**Log Analysis**:
```bash
# Extract agent messages by type
cat logs/round-1.ndjson | grep '"type":"SPEC"' | jq .

# Count message types
cat logs/round-1.ndjson | jq -r '.type' | sort | uniq -c

# Check hash integrity
cat logs/round-1.ndjson | jq 'select(.crc32 != "" or .sha256 != "")'
```

**Bundle Verification**:
```bash
# Check bundle contents
python -c "import json; print(json.dumps(json.load(open('bundle.json')), indent=2))"

# Verify Merkle root
python bundle.py
```

## Best Practices

### Agent Design Principles

#### Single Responsibility
- Each agent should have one clear, focused purpose
- Avoid combining multiple distinct operations
- Keep tool requirements minimal and necessary

#### Idempotency
- Agents should produce consistent outputs given identical inputs
- Minimize dependence on external state
- Use deterministic algorithms where possible

#### Error Resilience
- Handle tool failures gracefully
- Provide meaningful error messages in JSON output
- Continue operation despite partial failures

#### Performance Awareness
- Minimize token usage through efficient communication
- Use appropriate tool selection (Read vs Grep vs Bash)
- Batch operations when possible

### Message Design Guidelines

#### Schema Compliance
- Always match Pydantic model definitions exactly
- Include all required fields
- Use correct types for all values

#### Information Completeness
- Include sufficient context for downstream agents
- Provide clear rationale for decisions
- Reference related messages by ID

#### Hash Integration
- Include CRC32/SHA256 when computationally feasible
- Use empty strings if hashing not implemented
- Ensure consistent canonicalization

### Testing Strategies

#### Agent-Level Testing
- Test individual agents with mock inputs
- Verify JSON schema compliance
- Check error handling behavior

#### Integration Testing
- Run complete DAG workflows
- Verify message flow correctness
- Test cross-agent communication

#### Performance Testing
- Measure execution time and resource usage
- Compare variants against baselines
- Test scaling characteristics

#### Adversarial Testing
- Challenge agents with edge cases
- Test error recovery mechanisms
- Verify security and safety properties

---

**Guide Version**: 1.0.0  
**Framework Compatibility**: 5-node DAG POC v1.1.0  
**Last Updated**: 2025-01-19
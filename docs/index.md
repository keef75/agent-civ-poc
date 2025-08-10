# Agent Civilization — Five-Node DAG POC

**Documentation Index & Navigation**

## 📚 Core Documentation

### System Overview
- **[README.md](../README.md)** - Quick start guide and basic usage
- **[CLAUDE.md](../CLAUDE.md)** - Comprehensive guide for Claude Code integration
- **Architecture Overview** - [System Architecture](#system-architecture)
- **Agent Specifications** - [Agent Reference](#agent-reference)

### Getting Started
1. **[Quick Start](#quick-start)** - 5-minute setup and first run
2. **[Agent Workflow](#agent-workflow)** - Understanding the 5-node DAG
3. **[Message Schemas](#message-schemas)** - JSON communication protocol
4. **[Provenance System](#provenance-system)** - Cryptographic integrity

## 🔧 Technical References

### API Documentation
- **[schemas.py](../schemas.py)** - Pydantic message models and canonicalization
- **[provenance.py](../provenance.py)** - Merkle tree implementation
- **[bundle.py](../bundle.py)** - Artifact bundling and versioning
- **[runner.py](../runner.py)** - Automated orchestration engine
- **[baseline.py](../baseline.py)** - Performance measurement and comparison

### Agent System
- **[Agent Directory](.claude/agents/)** - All agent specifications
- **[Core Agents](#core-agents)** - DCP, GEN, ADV, VER, ARB
- **[Agent Variants](#agent-variants)** - Scaling strategies and specializations
- **[Policy Learning](#policy-learning)** - Multi-armed bandit optimization

## 📊 Data & Artifacts

### Generated Data
- **[logs/](../logs/)** - Conversation logs (NDJSON format)
- **[bundle.json](../bundle.json)** - Current provenance bundle
- **[policy.json](../policy.json)** - Agent selection learning state
- **[.pytest_results.json](../.pytest_results.json)** - Test execution results

### Test Suite
- **[tests/test_add_fractions.py](../tests/test_add_fractions.py)** - Core + adversarial tests
- **[scripts/run_pytests.sh](../scripts/run_pytests.sh)** - Test execution wrapper
- **[solution.py](../solution.py)** - Current implementation target

---

## Quick Start

### 1. Environment Setup
```bash
# Activate virtual environment
source venv/bin/activate

# Verify Python version
python --version  # Should be 3.13.2
```

### 2. Run Basic Tests
```bash
# Execute test suite
bash scripts/run_pytests.sh

# Generate provenance bundle
python bundle.py
```

### 3. Automated Orchestration
```bash
# Run complete 5-node DAG
python runner.py add_fractions 1

# Run baseline comparison
python baseline.py
python baseline.py compare
```

## System Architecture

### 5-Node DAG Flow
```
DCP (Decomposer) 
    ↓ [4x SPEC]
GEN (Generator) ∥ ADV (Challenger)
    ↓ [4x CANDIDATE] + [1x CHALLENGE]
VER (Verifier)
    ↓ [7x CHECK]
ARB (Arbiter)
    ↓ [BELIEF + FINAL]
```

### Message Flow
1. **SPEC** - Task decomposition with I/O contracts
2. **CANDIDATE** - Implementation proposals with rationale
3. **CHALLENGE** - Adversarial edge-case tests
4. **CHECK** - Verification results with pass/fail status
5. **BELIEF** - Confidence assessment (p ∈ [0,1])
6. **FINAL** - Accept/repair/escalate decision with Merkle root

### Cryptographic Integrity
- **Dual Hashing**: CRC32 (fast) + SHA256 (secure)
- **Canonical Serialization**: Deterministic JSON with sorted keys
- **Merkle Trees**: Binary tree over (name, content) leaves
- **Provenance Bundle**: Complete audit trail with root hash

## Agent Reference

### Core Agents

#### DCP (Decomposer)
- **File**: `.claude/agents/dcp-decomposer.md`
- **Purpose**: Break tasks into 2-4 SPEC JSONs with contracts
- **Input**: Task description
- **Output**: SPEC messages with I/O specifications and properties
- **Tools**: None (pure reasoning)

#### GEN (Generator)
- **File**: `.claude/agents/gen-coder.md`
- **Purpose**: Implement minimal code changes in solution.py
- **Input**: SPEC messages
- **Output**: CANDIDATE messages with implementation rationale
- **Tools**: Read, Write, Edit

#### ADV (Challenger)
- **File**: `.claude/agents/adv-challenger.md`
- **Purpose**: Generate adversarial edge-case tests
- **Input**: SPEC messages and current implementation
- **Output**: CHALLENGE messages with new test cases
- **Tools**: Read, Write, Edit

#### VER (Verifier)
- **File**: `.claude/agents/ver-checker.md`
- **Purpose**: Run tests and emit verification results
- **Input**: Current implementation and test suite
- **Output**: CHECK messages with pass/fail status
- **Tools**: Bash, Read, Grep

#### ARB (Arbiter)
- **File**: `.claude/agents/arb-arbiter.md`
- **Purpose**: Make final decisions based on evidence
- **Input**: CHECK and CHALLENGE messages
- **Output**: BELIEF and FINAL messages with Merkle root
- **Tools**: Bash, Read, Write

### Agent Variants

#### Generator Variants
- **GEN-A** (Conservative): Extensive validation, defensive programming
- **GEN-B** (Performance): Optimized algorithms, mathematical elegance
- **Approach**: Different code generation philosophies for error decorrelation

#### Verifier Variants
- **VER-A** (Strict): Comprehensive analysis, stricter pass criteria
- **VER-B** (Fast): Efficient validation, pragmatic acceptance
- **Approach**: Different validation thoroughness vs speed trade-offs

#### Challenger Variants
- **ADV-A** (Extreme): Maximum boundary conditions, stress testing
- **Approach**: Higher novelty targets, sophisticated edge cases

## Message Schemas

### SPEC Schema
```json
{
  "type": "SPEC",
  "id": "v1|v2|v3|v4",
  "contract": {
    "target": "function_name",
    "io": {
      "inputs": [["param", "type"]],
      "output": "return_type"
    },
    "properties": ["feature1", "feature2"]
  },
  "tools": ["tool_list"],
  "crc32": "hex_hash",
  "sha256": "hex_hash"
}
```

### CANDIDATE Schema
```json
{
  "type": "CANDIDATE",
  "spec_id": "v1",
  "value": "implementation_description",
  "rationale": "reasoning",
  "schema_ok": true,
  "crc32": "hex_hash",
  "sha256": "hex_hash"
}
```

### CHECK Schema
```json
{
  "type": "CHECK",
  "spec_id": "v1",
  "test": "unit|arith|schema|retrieval",
  "result": "pass|fail",
  "score": 1.0,
  "artifact_sha256": "test_result_hash"
}
```

### CHALLENGE Schema
```json
{
  "type": "CHALLENGE",
  "spec_id": "v1",
  "evidence": {"new_tests": ["test_names"]},
  "novelty": 0.75
}
```

### BELIEF Schema
```json
{
  "type": "BELIEF",
  "spec_id": "v1",
  "p": 0.95,
  "support": ["evidence_types"],
  "notes": "assessment"
}
```

### FINAL Schema
```json
{
  "type": "FINAL",
  "status": "accept|repair|escalate",
  "map_assignment": {"v1": "accepted"},
  "root": "merkle_root_hex"
}
```

## Provenance System

### Bundle Structure
```json
{
  "artifacts": ["solution.py", "pytest_results", "round-1.ndjson", "policy.json"],
  "merkle_root": "241e55c3e96e418dda84ba051d8556e10cdd5fcc04a7e10f97bc0efe6e069b3b",
  "timestamp": 1754806429.6356559,
  "version": "1.1.0"
}
```

### Merkle Tree Construction
1. **Leaf Generation**: `leaf_hash(name, content) = SHA256(name + "\0" + content)`
2. **Tree Building**: Binary tree with duplicate padding for odd node counts
3. **Root Calculation**: `root = SHA256(left_node + right_node)` recursively
4. **Verification**: Any artifact change breaks the root hash

### Audit Trail
- **Conversation Logs**: Complete NDJSON message sequences
- **Test Results**: Pytest execution output with timestamps
- **Implementation**: Versioned solution.py with change history
- **Policy State**: Agent selection weights and learning progress

## Policy Learning

### Multi-Armed Bandit System
```json
{
  "generators": {
    "gen-coder": {"weight": 1.0, "successes": 0, "attempts": 0, "avg_reward": 0.0},
    "gen-coder-a": {"weight": 1.0, "successes": 0, "attempts": 0, "avg_reward": 0.0},
    "gen-coder-b": {"weight": 1.0, "successes": 0, "attempts": 0, "avg_reward": 0.0}
  },
  "update_rules": {
    "learning_rate": 0.1,
    "reward_formula": "tests_passed - failures - 0.0001*tokens"
  }
}
```

### Learning Process
1. **Agent Selection**: Thompson sampling based on current weights
2. **Outcome Measurement**: Reward = tests_passed - failures - token_penalty
3. **Weight Updates**: Bayesian update with exploration factor
4. **Convergence**: Gradual optimization toward best-performing agents

## Performance Metrics

### Current Benchmarks
- **Execution Time**: ~1.12s per round
- **Agent Actions**: ~10 per round (measurable efficiency)
- **Test Coverage**: 7/7 tests pass (100% success rate)
- **Belief Confidence**: 0.95/1.0 (exceeds acceptance threshold)
- **Token Usage**: ~5K per round (with compression available)

### Scaling Characteristics
- **5 Nodes**: Single agent per role
- **10 Nodes**: 3×GEN + 3×VER + 2×ADV + 1×DCP + 1×ARB
- **20 Nodes**: 6×GEN + 6×VER + 4×ADV + committee voting

---

## Advanced Usage

### Custom Task Implementation
1. Update `solution.py` with new function signature
2. Create corresponding test file in `tests/`
3. Run `python runner.py new_task 1`
4. Analyze results in `logs/round-1.ndjson`

### Agent Customization
1. Copy existing agent to `.claude/agents/agent-name-variant.md`
2. Modify approach and temperature settings
3. Update `policy.json` with new agent entry
4. Test with `python baseline.py` for performance comparison

### Research Extensions
- **Symbolic Algebra**: Replace fractions with SymPy expressions
- **Property-Based Testing**: Use Hypothesis for automatic test generation
- **Grounded QA**: Add quote-span alignment and contradiction checking
- **Multi-Language**: Extend to other programming languages

---

**Last Updated**: 2025-01-19
**Version**: 1.1.0
**Merkle Root**: `241e55c3e96e418dda84ba051d8556e10cdd5fcc04a7e10f97bc0efe6e069b3b`
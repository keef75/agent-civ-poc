# Agent Civilization — Five‑Node DAG POC

This repo demonstrates a **5‑node DAG** of LLM agents (DCP, GEN, ADV, VER, ARB) with strictly structured JSON messages (SPEC, CANDIDATE, CHECK, CHALLENGE, BELIEF, FINAL), hashing (CRC32 + SHA‑256), and a simple provenance bundle with a Merkle root.

## 🚀 Quick Start (Claude Code)

### 1. Setup Project
```bash
# Create Claude Code project in this directory
cd agent-civ-poc
source venv/bin/activate  # Python 3.13.2 virtual environment
```

### 2. Basic Validation
```bash
# Run tests and generate provenance
bash scripts/run_pytests.sh
python bundle.py
```

### 3. Automated Orchestration
```bash
# Run complete 5-node DAG workflow
python runner.py add_fractions 1

# Run baseline performance measurement
python baseline.py && python baseline.py compare
```

### 4. Manual Agent Workflow (Claude Code)
1. `Use dcp-decomposer to emit 2–4 SPECs for add_fractions`
2. `Use gen-coder` and `adv-challenger` in parallel
3. `Use ver-checker` to evaluate
4. If fail: `Use gen-coder to repair only failing behavior` → re‑run `ver-checker`
5. `Use arb-arbiter` to finalize and write a provenance bundle

## 📊 Current Status

✅ **Production Ready Features**:
- Schema-compliant JSON messages with cryptographic integrity
- Complete provenance tracking (conversation logs → Merkle tree → bundle)
- Automated orchestration with performance baselines
- Agent scaling framework (5→10→20 nodes with variants)
- Policy learning system for agent optimization

✅ **Success Metrics**:
- **Tests**: 7/7 pass (including 3 adversarial edge cases)
- **Belief**: 0.95/1.0 confidence (exceeds 0.9 acceptance threshold)
- **Provenance**: `241e55c3...` Merkle root (cryptographically verifiable)
- **Performance**: ~1.12s execution, ~5K tokens, 10 agent actions

## 🏗️ System Architecture

### 5-Node DAG Flow
```
DCP (Decomposer) 
    ↓ [4× SPEC messages]
GEN (Generator) ∥ ADV (Challenger)
    ↓ [4× CANDIDATE] + [1× CHALLENGE]  
VER (Verifier)
    ↓ [7× CHECK messages]
ARB (Arbiter)
    ↓ [BELIEF + FINAL messages]
```

### Agent Specializations
- **DCP**: Break tasks into testable SPEC contracts with I/O types
- **GEN**: Implement minimal code changes to satisfy SPECs
- **ADV**: Generate adversarial edge-case tests to stress implementations  
- **VER**: Run pytest and emit structured CHECK results
- **ARB**: Calculate belief scores and make accept/repair/escalate decisions

### Cryptographic Provenance
- **Message integrity**: CRC32 (fast) + SHA256 (secure) dual hashing
- **Conversation logs**: Complete NDJSON audit trails (`logs/round-N.ndjson`)
- **Merkle trees**: Binary tree over (name, content) leaves for tamper evidence
- **Versioned bundles**: Timestamped artifacts with root hash verification

## 📚 Documentation

- **[📋 Documentation Index](docs/index.md)** - Complete navigation and getting started
- **[🔧 API Reference](docs/api-reference.md)** - Comprehensive API documentation
- **[🤖 Agent Guide](docs/agent-guide.md)** - Agent development and customization
- **[🔬 Research Notes](docs/research-notes.md)** - Experimental results and insights
- **[⚙️ CLAUDE.md](CLAUDE.md)** - Claude Code integration guide

## 🎯 Key Features

### Multi-Agent Coordination
- **Structured communication**: JSON-only messaging with Pydantic schemas
- **Parallel execution**: GEN||ADV maximize efficiency while maintaining safety
- **Error decorrelation**: Agent variants (conservative, optimized, strict, pragmatic)
- **Committee scaling**: 5→10→20 nodes with intelligent routing and aggregation

### Quality Assurance
- **Adversarial testing**: ADV agents discover edge cases missed by standard tests
- **Multi-round verification**: Automated repair loops for failed implementations
- **Belief-based decisions**: Probabilistic confidence scoring with evidence weighting
- **Performance baselines**: Quantitative measurement of error vs action trade-offs

### Production Readiness
- **Complete auditability**: Every decision traceable through cryptographic proofs
- **Automated orchestration**: Hands-off execution with `runner.py`
- **Policy learning**: Thompson sampling for agent selection optimization
- **Scaling infrastructure**: Framework ready for complex tasks and larger committees

## 🧪 Research & Development

### Current Research Focus
- **Error decorrelation through agent diversity**
- **Adversarial testing effectiveness in improving code quality**
- **Cryptographic provenance utility for AI development trust**
- **Scaling characteristics from 5→10→20 node committees**

### Next-Generation Tasks
- **Symbolic algebra**: SymPy integration with mathematical verification
- **Property-based testing**: Hypothesis framework for automatic edge case generation
- **Multi-file refactoring**: Complex code restructuring with dependency management
- **Structured reasoning**: Multi-step problem solving with intermediate verification

### Scaling Roadmap
- **Phase 1** ✅: 5-node POC with fraction arithmetic (current)
- **Phase 2**: 10-node committees with policy learning
- **Phase 3**: 20-node committees with complex task types
- **Phase 4**: Production deployment with human-in-the-loop

## 🔍 Local Development

### Project Structure
```
agent-civ-poc/
├── Core Framework: schemas.py, provenance.py, bundle.py, solution.py
├── Orchestration: runner.py, baseline.py, policy.json
├── Agent System: .claude/agents/ (10 agent definitions)
├── Test Suite: tests/, scripts/run_pytests.sh
├── Artifacts: logs/, bundle.json, .pytest_results.json
└── Documentation: docs/, CLAUDE.md, README.md
```

### Dependencies
- **Python**: 3.13.2+ (included venv)
- **Core**: Pydantic (message schemas)
- **Testing**: pytest (standard library)
- **Hashing**: hashlib, zlib (standard library)

### Environment
```bash
# Check environment
python --version  # Should be 3.13.2
which python      # Should be venv/bin/python

# Verify bundle integrity
python bundle.py && cat bundle.json | jq .

# Review conversation logs
cat logs/round-1.ndjson | jq -r '.type' | sort | uniq -c
```

## 🏆 Success Criteria

### Acceptance Thresholds
- **ARB Policy**: Accept when VER==pass AND belief p ≥ 0.90
- **Test Coverage**: All original tests + adversarial edge cases pass
- **Provenance**: Complete bundle with verifiable Merkle root
- **Performance**: Consistent execution within token budget ±10%

### Quality Metrics
- **Reliability**: 99%+ test pass rate across multiple runs
- **Efficiency**: <5K tokens per round for fraction-complexity tasks
- **Scalability**: Linear scaling with committee size up to 20 nodes
- **Verifiability**: Any artifact change detectable via cryptographic proof

---

**Status**: ✅ Production Ready POC  
**Version**: 1.1.0  
**Last Updated**: 2025-01-19  
**Merkle Root**: `241e55c3e96e418dda84ba051d8556e10cdd5fcc04a7e10f97bc0efe6e069b3b`
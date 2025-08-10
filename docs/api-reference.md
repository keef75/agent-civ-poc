# API Reference

Complete API documentation for the 5-node DAG POC framework.

## Core Framework APIs

### schemas.py - Message Schema & Canonicalization

#### Functions

##### `canonical_bytes(obj: Any) -> bytes`
Convert Python object to canonical byte representation.
- **Purpose**: Deterministic serialization for hashing
- **Implementation**: `json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))`
- **Returns**: UTF-8 encoded canonical JSON bytes

##### `crc32_hex(b: bytes) -> str`
Calculate CRC32 hash as hex string.
- **Purpose**: Fast collision detection for message integrity
- **Returns**: 8-character uppercase hex string
- **Example**: `"A1B2C3D4"`

##### `sha256_hex(b: bytes) -> str`
Calculate SHA256 hash as hex string.
- **Purpose**: Cryptographic integrity verification
- **Returns**: 64-character lowercase hex string

##### `attach_hashes(msg: BaseModel) -> BaseModel`
Attach CRC32 and SHA256 hashes to message.
- **Input**: Pydantic BaseModel instance
- **Process**: Serialize → hash → attach to copy
- **Returns**: New instance with populated hash fields

#### Message Models

##### `Spec`
Task decomposition specification.
```python
class Spec(BaseModel):
    type: Literal["SPEC"] = "SPEC"
    id: str                           # v1, v2, v3, v4
    contract: Dict[str, Any]          # I/O specification
    tools: Optional[List[str]] = None # Required tools
    crc32: Optional[str] = None       # Fast hash
    sha256: Optional[str] = None      # Cryptographic hash
```

##### `Candidate`
Implementation proposal from generator.
```python
class Candidate(BaseModel):
    type: Literal["CANDIDATE"] = "CANDIDATE"
    spec_id: str                      # Reference to SPEC
    value: Any                        # Implementation description
    rationale: str                    # Reasoning
    schema_ok: bool                   # Schema validation
    crc32: Optional[str] = None
    sha256: Optional[str] = None
```

##### `Check`
Verification result from testing.
```python
class Check(BaseModel):
    type: Literal["CHECK"] = "CHECK"
    spec_id: str                      # Reference to SPEC
    test: Literal["unit", "arith", "schema", "retrieval"]
    result: Literal["pass", "fail"]
    score: float                      # 0.0 to 1.0
    artifact_sha256: Optional[str] = None  # Test result hash
```

##### `Challenge`
Adversarial test case from challenger.
```python
class Challenge(BaseModel):
    type: Literal["CHALLENGE"] = "CHALLENGE"
    spec_id: str                      # Reference to SPEC
    evidence: Dict[str, Any]          # Test case details
    novelty: float                    # 0.0 to 1.0
```

##### `Belief`
Confidence assessment from arbiter.
```python
class Belief(BaseModel):
    type: Literal["BELIEF"] = "BELIEF"
    spec_id: str                      # Reference to SPEC
    p: float                          # Confidence 0.0 to 1.0
    support: List[str] = []           # Evidence types
    notes: str = ""                   # Assessment notes
```

##### `Final`
Final decision from arbiter.
```python
class Final(BaseModel):
    type: Literal["FINAL"] = "FINAL"
    status: Literal["accept", "repair", "escalate"]
    map_assignment: Optional[Dict[str, Any]] = None
    root: Optional[str] = None        # Merkle root if accepting
```

### provenance.py - Merkle Tree Implementation

#### Functions

##### `h(x: bytes) -> bytes`
SHA256 hash function.
- **Input**: Raw bytes
- **Returns**: 32-byte digest

##### `leaf_hash(name: str, content: bytes) -> bytes`
Calculate hash for a named content leaf.
- **Implementation**: `SHA256(name.encode('utf-8') + b'\0' + content)`
- **Purpose**: Unique hash per (name, content) pair

##### `merkle_root(leaves: Iterable[Tuple[str, bytes]]) -> str`
Calculate Merkle root for a set of named content leaves.
- **Algorithm**: Binary tree with duplicate padding
- **Returns**: Hex string of root hash
- **Empty case**: Returns SHA256 of empty bytes

#### Algorithm Details
1. **Leaf hashing**: Each (name, content) → leaf_hash
2. **Tree construction**: Pair-wise hashing up the tree
3. **Odd handling**: Duplicate last node if odd count
4. **Root extraction**: Single remaining hash as hex

### bundle.py - Artifact Bundling

#### Functions

##### `main()`
Generate provenance bundle with Merkle root.

**Process**:
1. **Collect artifacts**: solution.py, .pytest_results.json
2. **Include logs**: All logs/round-*.ndjson files
3. **Add policy**: policy.json if present
4. **Calculate root**: Merkle tree over all artifacts
5. **Generate bundle**: JSON with artifact list + metadata
6. **Write bundle.json**: Versioned output
7. **Print root**: Hex string to stdout

**Bundle Format**:
```json
{
  "artifacts": ["file1", "file2", ...],
  "merkle_root": "hex_string",
  "timestamp": unix_timestamp,
  "version": "1.1.0"
}
```

## Orchestration APIs

### runner.py - Automated Orchestration

#### Class: `DAGRunner`

##### `__init__(self, task: str, round_num: int = 1)`
Initialize DAG runner for specific task and round.
- **task**: Task identifier (e.g., "add_fractions")
- **round_num**: Round number for logging
- **Side effects**: Creates logs directory, initializes log file

##### `log_message(self, msg: Dict[str, Any])`
Log JSON message to both memory and disk.
- **Storage**: Appends to logs/round-N.ndjson
- **Format**: One JSON object per line
- **Memory**: Also stores in self.messages list

##### `run_subprocess(self, cmd: List[str], description: str) -> str`
Execute subprocess with logging and error handling.
- **Returns**: stdout as string, empty string on error
- **Logging**: Prints description and errors
- **Error handling**: Non-zero exit codes logged but don't crash

##### `run(self) -> Dict[str, Any]`
Execute complete 5-node DAG workflow.

**Process**:
1. **DCP**: Generate 2-4 SPEC messages
2. **GEN||ADV**: Parallel candidate generation and challenge creation
3. **VER**: Run pytest and generate CHECK messages
4. **ARB**: Calculate belief and final decision
5. **Bundle**: Generate provenance bundle if accepting
6. **Metrics**: Duration, message count, status tracking

**Returns**:
```python
{
  "round": int,
  "task": str,
  "duration_seconds": float,
  "total_messages": int,
  "specs_count": int,
  "final_status": "accept|repair|escalate",
  "belief_p": float,
  "merkle_root": str
}
```

#### Mock Agent Methods

##### `mock_dcp(self) -> List[Dict[str, Any]]`
Generate SPEC messages for task decomposition.
- **Returns**: List of SPEC dictionaries
- **Side effects**: Logs each SPEC, stores in self.specs

##### `mock_gen(self, spec_id: str) -> Dict[str, Any]`
Generate CANDIDATE message for implementation.
- **Input**: spec_id reference
- **Returns**: CANDIDATE dictionary
- **Side effects**: Logs message

##### `mock_adv(self) -> Dict[str, Any]`
Generate CHALLENGE message with adversarial tests.
- **Returns**: CHALLENGE dictionary with novelty score
- **Side effects**: Logs message

##### `run_ver(self) -> List[Dict[str, Any]]`
Execute actual pytest and generate CHECK messages.
- **Process**: Runs bash scripts/run_pytests.sh
- **Returns**: List of CHECK and CHECK_SUMMARY dictionaries
- **Side effects**: Updates .pytest_results.json

##### `mock_arb(self, checks: List[Dict], challenges: List[Dict]) -> tuple`
Calculate belief and final decision based on evidence.
- **Algorithm**: ARB policy with weighted scoring
- **Formula**: `p = 0.6*u + 0.25*r + 0.15*min(n, 0.8) - 0.3*(f > 0)`
- **Returns**: (BELIEF dict, FINAL dict) tuple
- **Side effects**: Runs bundle.py, logs both messages

### baseline.py - Performance Measurement

#### Functions

##### `run_baseline_no_adv(rounds: int = 5) -> Dict[str, Any]`
Execute baseline measurement without adversarial testing.
- **Process**: Simplified DCP→GEN→VER→ARB flow
- **Metrics**: Duration, agent actions, error rate, token estimates
- **Returns**: Summary with averages across rounds
- **Side effects**: Writes baseline_results.json

##### `compare_with_adv() -> Dict[str, Any]`
Compare baseline vs ADV-enabled performance.
- **Requires**: baseline_results.json from run_baseline_no_adv()
- **Analysis**: Error rate improvement, action count trade-offs
- **Returns**: Comparison dictionary with both results
- **Output**: Printed comparison with recommendations

## Agent Contract APIs

All agents follow strict JSON input/output contracts:

### Input Processing
1. **Parse request**: Extract task description or SPEC references
2. **Tool access**: Use only specified tools (Read, Write, Edit, Bash, Grep)
3. **Context analysis**: Read current state from files

### Output Generation
1. **Message creation**: Generate appropriate JSON message type
2. **Hash attachment**: Include CRC32/SHA256 if implementable
3. **Schema validation**: Ensure Pydantic compliance
4. **Single output**: One JSON object per line, no additional text

### Error Handling
1. **Graceful degradation**: Continue operation despite tool failures
2. **Error reporting**: Include error context in message rationale
3. **Recovery**: Suggest repair actions for failures

## Policy Learning APIs

### policy.json Structure
```json
{
  "generators": {
    "agent-name": {
      "weight": float,           # Selection probability weight
      "successes": int,          # Successful outcomes
      "attempts": int,           # Total attempts
      "avg_reward": float        # Running average reward
    }
  },
  "update_rules": {
    "learning_rate": float,      # Weight update rate
    "exploration_factor": float, # Exploration vs exploitation
    "reward_formula": string,    # Reward calculation
    "ucb_confidence": float      # Upper confidence bound
  }
}
```

### Update Algorithm
1. **Agent selection**: Thompson sampling based on weights
2. **Outcome measurement**: Calculate reward based on formula
3. **Bayesian update**: Adjust weights with learning rate
4. **Exploration**: Include confidence intervals for unknown agents

## File System APIs

### Logging Convention
- **File pattern**: `logs/round-N.ndjson`
- **Format**: Newline-delimited JSON (one message per line)
- **Content**: Complete conversation history in chronological order
- **Persistence**: Permanent audit trail for reproducibility

### Bundle Integration
- **Source files**: solution.py, test results, conversation logs
- **Bundle process**: Collect → hash → Merkle tree → JSON output
- **Verification**: Any file change breaks Merkle root
- **Versioning**: Timestamp and version tracking

### Test Integration
- **Execution**: bash scripts/run_pytests.sh
- **Results**: .pytest_results.json with structured output
- **Coverage**: Unit tests + adversarial edge cases
- **Artifacts**: Test results included in provenance bundle

---

**API Version**: 1.1.0  
**Compatibility**: Python 3.13.2+  
**Dependencies**: Pydantic, standard library only
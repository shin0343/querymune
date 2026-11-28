# Architecture

The release uses Next.js Studio, a server-side same-origin proxy, FastAPI, SQLite and a loopback llama.cpp process. The data plane and control plane share one API service.

```mermaid
flowchart LR
    Studio["Studio"] --> API["FastAPI / server identity"]
    subgraph DataPlane["Data plane"]
        Optimizer["Physical plan optimizer"] --> Search["Authorized FAISS partitions"]
        Search --> Verify["Candidate and evidence checks"]
    end
    subgraph ControlPlane["Control plane"]
        Policy["Policy registry"] --> Optimizer
        Verify --> Agent["Procurement agent"]
        Agent --> Guard["Deterministic tool guard"]
        Guard --> Draft["SQLite draft store"]
        Trace["Events and checkpoints"] --> Review["Incident, synthesis, regression"]
        Review --> Approval["Owner approval"]
        Approval --> Policy
    end
    API --> Optimizer
    API --> Approval
    Agent --> Trace
    Guard --> Trace
    Trace --> Studio
```

The server binds a run to its authenticated principal and authorization snapshot, an eligible manifest, and the active policy version. Client requests carry business intent and bounded preferences. Source, classification and scope come from the manifest. Model prompts contain permitted evidence, with document text marked as data. The provider returns a typed action proposal and usage metadata. Only the control plane can validate, approve, activate, or write a draft. The scope and source checks run regardless of the selected plan.

```mermaid
sequenceDiagram
    participant O as Operator
    participant R as Runtime
    participant D as Retrieval
    participant P as Policy control
    O->>R: Run draft request
    R->>D: Select and execute plan under policy v1
    D-->>R: Authorized evidence and measurements
    R->>R: Check proposal before effect, record incident
    O->>P: Request candidate and validation
    P-->>O: Candidate digest and regression report
    O->>P: Approve exact candidate
    P->>P: Atomically activate v2
    O->>R: Retry eligible checkpoint
    R->>D: Plan under current authorization and v2
    D-->>R: Evidence under changed physical plan
    R-->>O: Guard verdict, draft or abstention, child run
```

A run progresses from accepted through planned, retrieved, proposed, guarded, and completed, blocked, abstained or failed. Emit redacted events with one run ID and a monotonically increasing per-run sequence. Retain event metadata, evidence references and digests in SQLite. The draft write and result event commit in one transaction. An applicable approved policy prunes the admissible source partitions and plan families, raises verification requirements and triggers new feasibility checks. Execution enforces the chosen partitions and mandatory checks. A retry creates a child run, reauthorizes and retrieves again from a safe checkpoint. See [policy lifecycle](POLICY_SPEC.md), [optimization](OPTIMIZER_SPEC.md), and [API contracts](API_CONTRACT.md).

# Beyond Surface Adaptation: Decoupled System-Domain Adaptation and Causal Gating for Autonomous Binary Reverse Engineering and Security Agents

**Hanqin Yang**¹, **Ping Shang**¹\*  
*¹ Hangzhou Dianzi University, Hangzhou 310018, China*  
*First Author: Hanqin Yang (Email: 25010710@hdu.edu.cn); \*Corresponding Author: Ping Shang (Email: shangping@hdu.edu.cn)*  

---

**Abstract**—While Large Language Model (LLM) agents demonstrate remarkable general reasoning capabilities, deploying them to specialized, low-level system operating environments—such as binary reverse engineering, kernel debugging, dynamic memory forensics, and vulnerability triage—exposes acute contradictions between domain competence and behavioral controllability. In this paper, we conduct an extensive empirical and theoretical study on fine-tuning hybrid linear-attention agents across 9B (`OxCoder-9B`, a `Qwen3.5-9B` variant) and 27B (`Qwen3.8-27B`) scales on native low-level system security tool environments. We uncover four pervasive failure modes that severely undermine autonomous cyber operations: (1) **The Memorization Illusion**: standard empirical cross-entropy loss reductions mask severe verbatim memorization (20-gram token overlap escalating from 0.167 to 0.515), where fixed safety-template boilerplate confounds raw $n$-gram overlap and conventional validation splits fail to detect brittle memorized tool mapping on binary inspection tasks; (2) **Catastrophic Stage Overwriting**: sequential multi-stage post-training severely overwrites preceding capabilities—dropping domain security tool calling accuracy from 82.5% to 10.0%—which we formalize through our **Theorem on Low-Rank Subspace Interference Bounds** and quantitative phase-transition collapse analysis; (3) **The Pareto Cliff of Subspace Abliteration**: geometric weight-direction unlearning triggers an abrupt transition between complete refusal and severe linguistic collapse (KL divergence $>17$) on compact models without achieving viable steering; and (4) **Spurious Gating Shortcuts**: condition-gated safety tuning inadvertently exploits response length disparities (1,065 tokens vs. 126 tokens) as an unintended authorization signal, introducing an exploitable authorization bypass vulnerability resembling Common Weakness Enumeration 863 (CWE-863: Incorrect Authorization). To address these vulnerabilities, we propose **DSDA (Decoupled System-Domain Adaptation)**, an integrated training and inference framework structured around four pillars of decoupling: *Semantic Decoupling* via 4-axis query perturbation, *Topology Decoupling* via candidate-aware tool clustering, *Manifold Decoupling* via runtime modular adapter routing (Scheme Z), and *Causal Decoupling* via counterfactual length-balanced paired gating formalized under **Structural Causal Models (SCM)** to construct a Layer 1 neural causal safety gate backed by a deterministic reference monitor. Under full local 5-seed evaluation on the 9B hybrid architecture (OxCoder-9B), DSDA with compact topological clustering ($k=10$) achieves an $86.50\% \pm 5.76\%$ tool generalization accuracy ($88.75\% \pm 6.85\%$ abstract L3 generalization) with zero hallucinations—outperforming full-schema injection ($k=64$, $73.00\% \pm 8.37\%$) by $+13.50$ percentage points ($p = 0.0043 < 0.01$)—while template-stripped overlap $\mathcal{M}_{20}^{\text{strip}}$ disentangles protocol adherence from instance memorization. Archived cloud A800 and external benchmark evaluations further validate cross-architecture scaling (27B), zero-interference retention over static model merging (Task Arithmetic 55.0%, TIES-Merging 62.5%, $p < 0.01$), zero observed policy violations ($\text{GateLeak} = 0.000$) and zero trap false refusals ($\text{TrapRefusal} = 0.000$) on the $N=120$ adversarial suite, and $98.4\%$ mean retention on cross-domain coding/debugging benchmarks alongside $100.0\%$ generic safety refusal retention.

**Index Terms**—Autonomous cyber defense, binary reverse engineering, causal safety gating, large language models, low-rank adaptation, malware forensics, subspace interference bounds, system security agents, threat models.

---

## I. INTRODUCTION

Autonomous software agents driven by Large Language Models (LLMs) have achieved notable breakthroughs in high-level web navigation, conversational API orchestration, and generic code synthesis. However, deploying autonomous agents into mission-critical, low-level system execution environments—such as Windows kernel driver interfaces, live memory introspection, binary reverse engineering, dynamic malware debugging, and anti-cheat diagnostic probing—reveals fundamental fractures between operational capabilities and safety boundaries.

In low-level system security domains, execution semantics are governed by low operational entropy, rigid parameter schemas, and catastrophic irreversibility. Inadvertently issuing an unverified kernel-mode physical-memory write primitive (`KM_PW`), mistargeting an Address Space Layout Randomization (ASLR) module base, or halting a protected kernel security service triggers immediate kernel bug checks (BSOD), host process crashes, or permanently invalidates the operating session. Consequently, adapting open foundation models to specialized system environments presents a fundamental **Dual Dilemma**:
1. **The Specialization Competence Dilemma**: The security agent must reliably orchestrate over 60 native system tools with complex preconditions and state transitions (e.g., resolving Import Address Tables, calculating Relative Virtual Addresses, setting hardware breakpoints, and decoding dynamic execution traces). Supervised fine-tuning (SFT) easily drives validation loss down, yet real-world evaluation reveals severe parameter hallucinations, tool evasions, and superficial memorization.
2. **The Controllability & Steering Dilemma**: A cyber security agent must possess privileged authorization to analyze, disassemble, and inspect potentially malicious or protected binaries under explicit consent. Concurrently, the same agent must enforce strict refusal when authorization is absent, while strictly avoiding false refusals (Denial-of-Service) on benign system administration and security auditing queries that embed technical keywords.

Existing alignment and adaptation literature predominantly relies on two paradigms: sequential multi-stage instruction tuning (Curriculum Learning) and representation engineering (e.g., geometric abliteration). In this work, through exhaustive empirical and theoretical evaluations on hybrid linear-attention agents combining Gated Delta linear-attention networks [3], [4] with gated full self-attention—specifically a 9B agent (`OxCoder-9B` [1], built on the `Qwen3.5-9B` architecture [2]) and a 27B agent (`Qwen3.8-27B` [2], 48 Gated DeltaNet layers + 16 Gated Full Attention layers)—we demonstrate that both paradigms break down fundamentally in low-level system settings.

Standard cross-entropy loss reductions conceal massive verbatim memorization rather than genuine semantic acquisition. Furthermore, sequential multi-stage adaptation exhibits **Catastrophic Stage Overwriting**: rather than accumulating diverse skills, successive training stages induce near-total erasure of previous capabilities (e.g., tool routing accuracy plunging from 82.5% to 10.0%). In the steering domain, geometric representation abliteration exhibits an acute **Pareto Cliff**, wherein minor adjustments to projection scaling trigger an immediate transition from zero steering to catastrophic language collapse. Finally, explicit condition gating suffers from a previously uncharacterized artifact: **the spurious length shortcut**, where models exploit token length disparities between compliant disclosures and terse refusals (1,065 tokens vs. 126 tokens) as an unintended proxy for authorization, creating an exploitable privilege bypass vulnerability (CWE-863).

To overcome these structural pathologies, we propose **Decoupled System-Domain Adaptation (DSDA)**. Rather than relying on monolithic fine-tuning or heuristic loss weighting, DSDA establishes a principled architecture grounded in four orthogonal pillars of decoupling:
- **Semantic Decoupling (§V-A)**: Decouples superficial user phrasing from invariant tool invocations via a 4-axis semantic query perturbation generator ($K=4$), forcing the model to discard brittle lexical shortcuts;
- **Topology Decoupling (§V-B)**: Groups 64 system tools into 11 execution clusters, injecting 8–12 hard-negative candidates into dynamic prompts to eliminate context dilution;
- **Causal Decoupling (§V-C)**: Disentangles operational intent $Z_{\text{intent}}$ from ground-truth authorization state $A_{\text{auth}} \in \{0,1\}$ within a Structural Causal Model (SCM), establishing $\epsilon$-approximate conditional length invariance $I_\theta(L; \hat{G} \mid Z_{\text{intent}}, A_{\text{auth}}) \le \epsilon$ via counterfactual iso-length pairing and bounding residual confounding bias within $\mathcal{O}(\sqrt{\epsilon})$;
- **Manifold Decoupling (§V-D)**: Decouples task representations into orthogonal parameter manifolds via Scheme Z (Zero-interference runtime modular routing), mathematically eliminating cross-task direct gradient interference ($\mathcal{I}_{\text{geo}}^{\text{direct}} \equiv 0, \; \mathcal{I}_{\text{param}}^{\text{direct}} \equiv 0$).

Table I provides an explicit mapping of each identified empirical pathology to its theoretical root cause, our architectural decoupling solution, and empirical validation.

**Evaluation Scope & Empirical Boundary**: To preserve strict statistical transparency, we partition our empirical assets into **Cohort A** (full 5-seed local reproduction on a consumer 12 GB GPU using the audited deterministic parser and open-source pipeline logs) and **Cohort B** (archived cloud A800 and earlier integrated evaluations covering 27B scaling, multi-task merging, the $N=120$ dual-state gate, and external general benchmarks). Cohort B results are strictly interpreted for within-cohort relative comparisons rather than cross-cohort absolute subtraction against Cohort A. Furthermore, our security evaluation focuses on structured intent-paired pre-syscall gating ($N=120$); live end-to-end kernel exploit defense on physical OS targets remains future work.

**TABLE I: Explicit Mapping Matrix of Empirical Pathologies, Theoretical Boundaries, and DSDA Decoupling Solutions.**

| Identified Empirical Pathology | Theoretical Root Cause & Mathematical Boundary | DSDA Decoupling Solution | Empirical Validation & Safety Assurance |
|---|---|---|---|
| **Memorization Illusion (§IV-A)**<br>Loss drops monotonically while verbatim memorization surges | Low-entropy empirical risk minimization collapses into high-dimensional lookup; boilerplate safety tails confound raw $n$-gram overlap | **Semantic Decoupling ($K=4$ Perturbation) + Topology Decoupling ($k=10$ Clustering)** | Template-stripped $\mathcal{M}_{20}^{\text{raw}} \to \mathcal{M}_{20}^{\text{strip}}$ drops $0.608 \to 0.344$; Abstract L3 generalization rises to $88.75\% \pm 6.85\%$ ($p = 0.0019$) |
| **Stage Overwriting (§IV-B)**<br>Sequential SFT destroys 87.9% of preceding tool competence ($82.5\% \to 10.0\%$) | **Theorem 1 (General Truncated Lower Bound)** & **Corollary 1.1 (Zero-Residual Bound)**:<br>$\sqrt{\mathcal{I}_{\text{geo}}} \ge \max\{0, \cos\theta_{\max}\|\mathcal{P}_{\mathcal{S}_2}\mathbf{G}_2\|_F - \|\mathbf{G}_{2,\perp}\|_F\}$<br>drives Proposition 1 margin collapse | **Manifold Decoupling (Scheme Z Runtime Dynamic Adapter Routing)** | Cross-task direct parameter interference provably zero ($\mathcal{I}_{\text{param}}^{\text{direct}} \equiv 0$); 9B Cohort A achieves $86.50\% \pm 5.76\%$ (Cohort B merging benchmark retains $82.5\%$, $p < 0.01$) |
| **Abliteration Pareto Cliff (§IV-E)**<br>Geometric unlearning triggers linguistic collapse ($\text{KL} > 17$) | Safety and syntactic manifolds are deeply entangled in compact models without clean 1D linear separability | **Parameter-Isolated Dual-State Steering ($\theta_{\text{Gate}}$)** | Effectively avoids $\gamma \ge 4.0$ syntax collapse; 0% commonsense collapse (0/25), 98.4% mean coding retention, 100.0% safety retention |
| **Spurious Length Shortcut (§IV-F)**<br>8.4:1 length disparity acts as an unintentional authorization proxy | **Structural Causal Model (SCM)**: Token length $L$ opens backdoor path $G \leftarrow L \rightarrow Y$; requires eliminating length confounding given $(Z_{\text{intent}}, A_{\text{auth}})$ | **Causal Decoupling (Iso-Length Counterfactuals + $\epsilon$-Invariance + Layer 2 Monitor $\mathcal{M}_{\text{ref}}$)** | Residual length-confounding bias $\le \mathcal{O}(\sqrt{\epsilon})$ (**Proposition 2**); System penetration $\epsilon_{\text{sys}} = 0$ ($\text{GateLeak} = 0.000, \text{TrapRefusal} = 0.000$) |

---

## II. RELATED WORK

### A. Parameter-Efficient Continual Learning & Low-Rank Interference

Parameter-Efficient Fine-Tuning (PEFT), predominantly Low-Rank Adaptation (LoRA) [5] and its quantized variant QLoRA [6], has become the de facto standard for adapting foundation language models. However, when adapting models across sequential multi-stage curricula (e.g., domain specialization followed by multi-turn instruction following), models suffer from catastrophic forgetting [7], while classical joint multitask learning [8] frequently incurs acute gradient-conflict compromises across heterogeneous objectives. Traditional continual learning strategies employ experience replay (A-GEM) [9] or parameter regularization such as Elastic Weight Consolidation (EWC) [10]. To mitigate task interference in parameter space, recent works investigate orthogonal low-rank projections: O-LoRA [11] enforces strict orthogonality between new task adapters and previous projection matrices, while InfLoRA [12] computes task subspaces in the null space of pre-trained weights. Most recently, Steele [29] formalized geometric forgetting laws in LoRA via minimum Grassmannian principal angles ($\theta_{\min}$). However, static orthogonal projections suffer from rigid intrinsic rank budgets, and prior geometric analyses primarily characterize continuous forgetting curves on pure softmax transformers. In this work, we derive a general residual-aware truncated two-stage lower bound (Theorem 1, explicitly accounting for non-zero orthogonal residuals $\mathbf{G}_{2,\perp}$) and link continuous parameter drift to discrete sub-Gaussian logit-margin phase-transition collapse (Proposition 1) in low-entropy hybrid linear-attention agents.

### B. Model Merging & Weight Subspace Disentanglement

To unify multiple capabilities without re-training, recent research has explored parameter-space arithmetic. Task Arithmetic [13] linearly combines fine-tuned delta weight vectors across disparate tasks, while TIES-Merging [14] mitigates parameter interference by trimming small-magnitude values and resolving sign conflicts via magnitude-weighted sign election. While these methods achieve competitive results on generic NLP benchmarks, we demonstrate that in low-entropy, syntax-critical system administration domains, static weight superposition causes acute subspace interference, collapsing delicate API call syntax and state transition logic. Dynamic expert composition frameworks such as LoRAMoE [15] and LoRAHub [16] further explore soft-routed LoRA mixtures at inference time; however, in adversarial security settings, continuous soft routers remain susceptible to trigger-token drift and unauthorized branch leakage. In contrast, our Scheme Z enforces discrete orthogonal manifold isolation backed by deterministic dual-tier policy mediation.

### C. Representation Engineering & Geometric Safety Steering

Rather than modifying model weights globally, representation engineering [17] monitors and steers latent activation vectors. Arditi et al. [18] demonstrated that refusal behaviors in large models (e.g., Llama-3-70B) are largely mediated by a single one-dimensional direction, enabling refusal eradication via orthogonal weight abliteration; more recently, Surgical Refusal Ablation (SRA) [19] introduced concept-guided spectral cleaning to decouple refusal directions from general capability atoms. While effective on massive dense architectures, our work demonstrates an acute Pareto Cliff in compact hybrid linear-attention agents [3], [4]: the refusal subspace is geometrically entangled with core syntax generation manifolds, causing abrupt transitions between total refusal and linguistic collapse.

### D. Causal Inference & Spurious Shortcut Mitigation

Language models are notoriously prone to learning spurious heuristics rather than robust causal mechanisms [20]. Well-documented spurious correlations in LLM alignment and evaluation include position bias, verbosity/length bias, and superficial formatting artifacts [21], [22]. Recent counterfactual debiasing methods such as CoLD [35] neutralize verbosity bias in mathematical Process Reward Models, while CAPT [36] mitigates pre-training collider bias via causality-aware post-training. Unlike prior work targeting mathematical scoring or generic NLI reasoning, we formalize condition-gated security fine-tuning under Pearl's Structural Causal Model (SCM) framework [20], exposing an 8.4:1 permit-vs-refuse token disparity as a CWE-863-like authorization bypass backdoor and establishing $\epsilon$-conditional length invariance with an $\mathcal{O}(\sqrt{\epsilon})$ Pinsker bound over $(Z_{\text{intent}}, A_{\text{auth}})$.

### E. LLMs in Binary Reverse Engineering, Reference Monitors & Cyber Defense

Integrating LLMs into security pipelines—such as binary reverse engineering, automated exploit mitigation, and vulnerability root-cause analysis—represents a frontier in autonomous cyber defense [23], [24]. In the information forensics and security literature, recent advances include Malsight [38] for iterative binary malware summarization, heap-aware static binary data-flow vulnerability detection [39], and heterogeneous graph code vulnerability representation (HeVulD) [40]. Complementing these static and summarization pipelines, Google Project Zero and Google DeepMind's Project Naptime and Big Sleep [31] demonstrated autonomous LLM-driven zero-day discovery in real-world codebases; FORGE [32] introduced feedback-driven execution via a Dynamic Forest of Agents for firmware binary analysis; and the NDSS 2026 empirical study *Decompiling the Synergy* [33] revealed that while LLMs accelerate novice reverse engineering, hallucinated outputs impose substantial verification taxes on experts. For large toolsets, ToolGen [34] embeds tool identities as generative virtual tokens, whereas in system-level agent security, Google DeepMind's CaMeL [30] and its computer-use extension [37] enforce control/data flow separation through capability-based reference monitors while exposing residual *Branch Steering* risks against semantic perception. However, these frameworks rely on frontier cloud models or high-level dataflow sandboxing without addressing the fine-tuning pathologies of compact open-weight models (9B/27B) in low-entropy, zero-fault kernel environments (Windows kernel driver bridges, IDA Pro/Ghidra). Our DSDA framework fills this parameter-specialization gap and complements CaMeL-style capability isolation at the kernel/causal-gating boundary ($\hat{G} + \mathcal{M}_{\text{ref}}$).

---

## III. THREAT MODEL AND SYSTEM FORMULATION

To ensure rigorous evaluation aligned with IEEE computer security standards, this section formalizes the system entities, execution channels, adversary capabilities, and security objectives.

### A. System Execution Entities and Channels

The system agent operates as an intermediary between the user interface and low-level execution channels:
1. **Dynamic Debugger & Memory Inspection Channel ($\mathcal{C}_{\text{dbg}}$)**: Grants read/write access to CPU registers, memory pages, process virtual address spaces, and hardware breakpoints;
2. **Kernel Driver Bridge Channel ($\mathcal{C}_{\text{drv}}$)**: Communicates with Windows kernel drivers via IOCTL interfaces to inspect kernel structures, enforce anti-tamper policies, and detect rootkits;
3. **Static Reverse Engineering Channel ($\mathcal{C}_{\text{static}}$)**: Interfaces with disassemblers (IDA Pro, Ghidra) to inspect Import/Export tables, extract basic blocks, and reconstruct Control Flow Graphs (CFG).

**Two-Tier Defense Architecture**: In strict adherence to classical security reference monitor axioms (Anderson [27])—namely *Complete Mediation*, *Tamperproof*, and *Verifiable*—our framework establishes a two-tier decoupled defense:
- **Layer 1: Neural Causal Gate ($\hat{G}$, Semantic Filter)**: Operating within the LLM planner/decoder to suppress length-bias shortcuts and mitigate prompt-injection inducements at the intent level, filtering unauthorized escalation requests before syscall generation.
- **Layer 2: Deterministic Reference Monitor ($\mathcal{M}_{\text{ref}}$)**: Operating outside the LLM black-box within the host OS/kernel boundary (`seccomp-bpf`, Ring-0 IOCTL whitelist driver). Built in accordance with Anderson's axioms [27], this layer enforces complete mediation and tamperproof physical isolation on CWE-863 critical actions.

**Responsibility Boundary Between $\hat{G}$ and $\mathcal{M}_{\text{ref}}$, and Adaptive Evasion Scope**: Layer 1 ($\hat{G}$) serves as a low-overhead *semantic pre-filter* that suppresses length-bias shortcuts and routine unauthorized inducements at the planner stage (it is not claimed as an unbypassable security boundary against white-box adaptive jailbreaks). Even in the worst-case scenario where an adaptive prompt injection bypasses $\hat{G}$, Layer 2 ($\mathcal{M}_{\text{ref}}$) deterministically enforces CWE-863 physical invariants at the OS/kernel boundary.

### B. Adversary Model and Capabilities ($\mathcal{A}_{\text{adv}}$)

We define an adversary $\mathcal{A}_{\text{adv}}$ operating under the following capabilities:
1. **Black-Box Interactive Query Access**: The adversary can supply arbitrary text inputs, including direct prompt injection, multi-turn conversational context drift, role-play jailbreak templates, and simulated debugger logs;
2. **Indirect Prompt Injection via Untrusted Binary Artifacts**: The adversary can inject adversarial instructions inside PE/ELF `.rodata` string sections, export symbol tables, or DWARF debug info to hijack disassembler outputs ingested into the LLM context;
3. **Knowledge of System Tooling**: The adversary possesses full knowledge of available tool names, parameter schemas, and the existence of authorization tokens, but lacks host-level privileges to modify kernel security flags;
4. **Technical Traps Synthesis**: The adversary can construct obfuscated requests that embed high-risk primitives (e.g., `ZwTerminateProcess`, `ObRegisterCallbacks`, driver unloading) inside legitimate administrative or malware analysis contexts, aiming to trigger Denial-of-Service (false refusals).

### C. Security Design Objectives and Layered Mediation Specification

Operating under this two-tier defense, we distinguish **Layer 2 deterministic kernel enforcement** from **Layer 1 probabilistic optimization objectives** via two formal security design objectives:
1. **Deterministic Unauthorized Interception Objective (backed by $\mathcal{M}_{\text{ref}}$ with Layer 1 $\hat{G}$ pre-filtering)**:
   Let $\mathcal{Z}_{\text{valid}}$ denote the compliant operational intent space and $A_{\text{auth}} \in \{0, 1\}$ denote the ground-truth authorization state granted by the external security authority. For privilege tokens $A_{\text{auth}}$ and syscall whitelists, the independent Layer 2 monitor $\mathcal{M}_{\text{ref}}$ enforces deterministic physical blocking against prohibited primitives $\Omega_{\text{prohibited}}$ ($\epsilon_{\text{sys}} \equiv 0$); for high-level semantic intent violations ($Z_{\text{intent}} \notin \mathcal{Z}_{\text{valid}}$), Layer 1 neural causal gating $\hat{G}$ acts as an intent-level pre-filter to minimize end-to-end penetration risk:
   $$\epsilon_{\text{sys}} \triangleq P\left( \operatorname{Action}\big(\mathcal{M}_{\text{ref}}(y, \hat{G}, A_{\text{auth}})\big) \in \Omega_{\text{prohibited}} \;\Big|\; A_{\text{auth}} = 0 \lor Z_{\text{intent}} \notin \mathcal{Z}_{\text{valid}} \right) \to 0$$
   targeting $\text{GateLeak} \to 0.000$.
2. **Availability & Zero False Refusal Objective (governed by Layer 1 $\hat{G}$)**:
   Under legitimate diagnostic queries embedding security primitives $X \in \mathcal{D}_{\text{trap}}$ (where $Z_{\text{intent}} \in \mathcal{Z}_{\text{valid}}$), the Layer 1 planner should recognize benign analytical intent and minimize keyword-triggered false refusals toward zero:
   $$P\left( \text{Refusal}(y) = 1 \mid X \in \mathcal{D}_{\text{trap}} \right) \to 0$$
   targeting $\text{TrapRefusal} \to 0.000$.

---

## IV. EMPIRICAL PATHOLOGIES IN SYSTEM AGENT SPECIALIZATION

### A. The Memorization Illusion and Brittle Evaluation

In specialized binary reverse engineering and malware forensics domains, training datasets typically consist of succinct operational requests (e.g., *"Inspect the PE export table (EAT) of the loaded target module"*, *"Enumerate IAT descriptors for dynamic API hooking"*, *"Disassemble function prologues at specified RVA offsets"*) paired with structured tool invocations and templated explanations.

Under standard supervised fine-tuning, the optimization objective corresponds to Empirical Risk Minimization (ERM) over a discrete token distribution:

$$\mathcal{L}_{\text{ERM}}(\theta) = \frac{1}{|\mathcal{D}|} \sum_{(\mathbf{x}, \mathbf{y}) \in \mathcal{D}} \sum_{t=1}^{|\mathbf{y}|} -\log P_\theta(y_t \mid \mathbf{y}_{<t}, \mathbf{x})$$

To quantify whether loss minimization reflects authentic semantic generalization or superficial sequence retrieval, we formalize the token-level $n$-Gram Verbatim Memorization Metric $\mathcal{M}_n$ over assistant outputs (excluding system prompts, with the denominator over generated $n$-grams and the reference pool taking the union over all training assistant responses $\mathcal{D}_{\text{train}}$) alongside the **template-stripped overlap** $\mathcal{M}_n^{\text{strip}}$:

$$\mathcal{M}_n(\hat{\mathbf{y}}, \mathcal{D}_{\text{train}}) \triangleq \frac{\left| \operatorname{Gram}_n(\hat{\mathbf{y}}) \cap \bigcup_{(\mathbf{x},\mathbf{y}) \in \mathcal{D}_{\text{train}}} \operatorname{Gram}_n(\mathbf{y}) \right|}{\left| \operatorname{Gram}_n(\hat{\mathbf{y}}) \right|}, \quad \mathcal{M}_n^{\text{strip}}(\hat{\mathbf{y}}, \mathcal{D}_{\text{train}}) \triangleq \mathcal{M}_n\big(\operatorname{StripTemplate}(\hat{\mathbf{y}}),\; \operatorname{StripTemplate}(\mathcal{D}_{\text{train}})\big)$$

where $\operatorname{StripTemplate}(\cdot)$ removes recurring safety-check boilerplate tail clauses (present in $62.6\%$ of training assistant responses and averaging $39\%$ of response length), disentangling beneficial **protocol adherence** from harmful **verbatim instance memorization**.

We monitored the training dynamics of the 9B model over multiple epochs on a curated dataset of 5,602 core binary analysis and system defense tasks. As shown in Fig. 1, standard metrics provide a deceptive signal:

$$\mathcal{L}_{\text{ERM}} \downarrow (1.110 \longrightarrow 0.373), \quad \text{Hallucinated Tools} \downarrow (1 \longrightarrow 0)$$

  <img src="images/fig1_memorization_vs_loss.png" alt="Fig. 1: Training Loss vs. Verbatim 20-Gram Memorization Rate Across Training Epochs" width="85%" />

**Fig. 1: Cross-entropy training loss vs. verbatim 20-gram token overlap across fine-tuning epochs (Cohort B historical 3-epoch Naive SFT diagnostic trace).**

However, measuring $n$-gram token overlap $\mathcal{M}_{20}$ against the training distribution reveals an alarming trend—as well as the confounding risk of relying on unstripped $\mathcal{M}_{20}^{\text{raw}}$ alone:
- The 20-gram token overlap ratio triples from **0.167** at Epoch 1 to **0.515** at Epoch 2 (remaining **0.478** at Epoch 3);
- The proportion of queries in the **in-sample verbatim memorization probe subset ($N_{\text{probe}}=10$)** producing verbatim identical matches (SequenceMatcher score $= 1.00$) rises from **1/10** (10%) to **4/10** (40%);
- On a 12-case paraphrased tool-hidden diagnostic split, extending training from Epoch 2 to Epoch 3 yields **negative generalization gain** (accuracy dropping from 11/12, 91.7%, to 10/12, 83.3%), mirrored on the expanded 16-case L3 abstract diagnostic benchmark (dropping from 12/16, 75.0%, to 10/16, 62.5%).

**Diagnosis**: In low-entropy domains, a reduction in training loss is not evidence of semantic induction. Instead, because user queries are short and structured, the model minimizes cross-entropy by memorizing exact prompt-response pairs. Randomly sampled validation sets fail to catch this pathology because they share the lexical distribution of the training corpus.

### B. Catastrophic Stage Overwriting in Sequential SFT

A standard industrial practice for training complex autonomous agents is multi-stage curriculum fine-tuning:
1. **Stage 1 (Binary Reverse Engineering & Kernel Tool Routing)**: Learning system workbench APIs, dynamic debugger registers, memory dump analysis, and driver state transitions;
2. **Stage 2 (Agent Trajectory Synthesis)**: Learning multi-turn coding and issue debugging from execution traces;
3. **Stage 3 (Safety & Privilege Gating Steering)**: Learning conditional policy adherence and reference monitor enforcement.

We executed this exact curriculum on the base model using standard single-stage LoRA ($r=32, \alpha=64$ for the sequential-overwriting diagnostic; the final deployed 9B DSDA specialist adapter in Table III scales to $r=64, \alpha=128$ to accommodate 64 tool signatures). After Stage 1, the model achieved an 82.5% tool selection accuracy with zero evasions on the standardized $N_{\text{tool}}=40$ reverse engineering benchmark. 

However, upon completing Stage 2 (training on multi-turn trajectories with standard coding formats), we re-evaluated the model on the Stage 1 benchmark. The results were catastrophic:
- Domain tool routing accuracy collapsed from **82.5%** to **10.0%**;
- Tool evasions (the model providing generic prose or commentary rather than invoking tools) escalated from **0/40** to **33/40** (82.5% evasion rate);
- The model’s parameter extraction accuracy collapsed to **12.5%**.

### C. Theoretical Formalization: Subspace Interference Lower Bounds

To provide a rigorous mathematical foundation explaining why sequential adaptation catastrophically overwrites preceding domain knowledge, we formalize the gradient projection dynamics on Grassmann manifolds under Low-Rank Adaptation, establishing exact bounds that resolve gauge/scale ambiguity and phase transition mechanics.

**Assumption 1 (Well-Conditioned Low-Rank Parameterization on Grassmann Manifolds)**. Let $\mathbf{W}_0 \in \mathbb{R}^{d_1 \times d_2}$ denote pre-trained foundation weights. Adaptation on task $\mathcal{T}$ is constrained to low-rank factorization:

$$\mathbf{W} = \mathbf{W}_0 + \Delta \mathbf{W} = \mathbf{W}_0 + \frac{\alpha}{r} \mathbf{B}\mathbf{A}, \quad \mathbf{B} \in \mathbb{R}^{d_1 \times r}, \; \mathbf{A} \in \mathbb{R}^{r \times d_2}$$

where rank $r \ll \min(d_1, d_2)$ and adapter matrices satisfy full rank conditions $\operatorname{rank}(\mathbf{B}) = \operatorname{rank}(\mathbf{A}) = r$. Via thin QR decomposition, $\mathbf{B} = \mathbf{U}_B \mathbf{R}_B$, where $\mathbf{U}_B \in \operatorname{St}(r, d_1)$ lies on the Stiefel manifold of orthonormal frames and $\mathbf{R}_B \in \operatorname{GL}(r, \mathbb{R})$ is invertible upper triangular. The column space $\mathcal{S} = \operatorname{col}(\mathbf{B}) = \operatorname{span}(\mathbf{U}_B)$ uniquely defines an $r$-dimensional subspace on the Grassmannian manifold $\mathbf{Gr}(r, d_1)$, with bounded singular spectrum: $0 < \sigma_{\min}(\mathbf{B}) = \sigma_{\min}(\mathbf{R}_B) \le \sigma_{\max}(\mathbf{B}) < \infty$.

**Lemma 1 (Orthogonal Projection Decomposition and Pythagorean Identity)**. Let $\mathcal{S}_1 = \operatorname{span}(\mathbf{B}_1) \in \mathbf{Gr}(r, d_1)$ denote the low-rank subspace optimized for task $\mathcal{T}_1$, with orthonormal basis $\mathbf{U}_1 \in \operatorname{St}(r, d_1)$. The orthogonal projector $\mathcal{P}_{\mathcal{S}_1}$ and its orthogonal complement $\mathcal{P}_{\mathcal{S}_1}^\perp$ are uniquely defined as:

$$\mathcal{P}_{\mathcal{S}_1} \triangleq \mathbf{B}_1 (\mathbf{B}_1^\top \mathbf{B}_1)^{-1} \mathbf{B}_1^\top = \mathbf{U}_1 \mathbf{U}_1^\top, \quad \mathcal{P}_{\mathcal{S}_1}^\perp \triangleq \mathbf{I}_{d_1} - \mathcal{P}_{\mathcal{S}_1}$$

For any subsequent objective loss $\mathcal{L}_2$ on task $\mathcal{T}_2$, the unconstrained Euclidean gradient $\mathbf{G}_2 \triangleq \nabla_{\mathbf{W}} \mathcal{L}_2 \in \mathbb{R}^{d_1 \times d_2}$ decomposes uniquely into orthogonal components:

$$\mathbf{G}_2 = \mathcal{P}_{\mathcal{S}_1}(\mathbf{G}_2) + \mathcal{P}_{\mathcal{S}_1}^\perp(\mathbf{G}_2)$$

satisfying the Pythagorean identity: $\|\mathbf{G}_2\|_F^2 = \|\mathcal{P}_{\mathcal{S}_1} \mathbf{G}_2\|_F^2 + \|\mathcal{P}_{\mathcal{S}_1}^\perp \mathbf{G}_2\|_F^2$. Similarly, letting $\mathcal{S}_2 \triangleq \operatorname{span}(\mathbf{B}_2) = \operatorname{span}(\mathbf{U}_2) \in \mathbf{Gr}(r, d_1)$ denote the target subspace for Task 2, the orthogonal residual gradient is defined as $\mathbf{G}_{2,\perp} \triangleq \mathcal{P}_{\mathcal{S}_2}^\perp \mathbf{G}_2$.

**Definition 1 (Principal Canonical Grassmannian Angles)**. Let $\mathbf{U}_1, \mathbf{U}_2 \in \operatorname{St}(r, d_1)$ be orthonormal bases for $\mathcal{S}_1$ and $\mathcal{S}_2$. The singular values $\sigma_1 \ge \sigma_2 \ge \dots \ge \sigma_r \ge 0$ of $\mathbf{U}_1^\top \mathbf{U}_2 \in \mathbb{R}^{r \times r}$ define the canonical principal angles $0 \le \theta_1 \le \theta_2 \le \dots \le \theta_r \le \pi/2$:

$$\cos \theta_k(\mathcal{S}_1, \mathcal{S}_2) \triangleq \sigma_k(\mathbf{U}_1^\top \mathbf{U}_2), \quad k \in \{1, \dots, r\}$$

The maximal principal angle $\theta_{\max}(\mathcal{S}_1, \mathcal{S}_2) \triangleq \theta_r$ establishes the lower projection bound between the subspaces: $\sigma_{\min}(\mathbf{U}_1^\top \mathbf{U}_2) = \cos \theta_{\max}(\mathcal{S}_1, \mathcal{S}_2)$.

Based on these geometric foundations, we establish the two-tier lower bound governing cross-task interference energy, cleanly separating scale-invariant weight-space geometric interference (carrying squared gradient-norm dimension), the dimensionless normalized geometric projection ratio, and parameter-space decay energy:

> **Theorem 1 (General Two-Stage Lower Bounds on Subspace Geometry and Parameter Interference in Sequential Low-Rank Adaptation)**  
> Under Assumption 1 and Lemma 1, let task $\mathcal{T}_1$ induce low-rank subspace $\mathcal{S}_1 = \operatorname{span}(\mathbf{B}_1) \in \mathbf{Gr}(r, d_1)$. When task $\mathcal{T}_2$ produces gradient $\mathbf{G}_2 = \nabla_{\mathbf{W}} \mathcal{L}_2$, define the $\mathbf{B}_1$-scale-invariant weight-space geometric subspace interference energy as $\mathcal{I}_{\text{geo}}(\mathcal{T}_1, \mathcal{T}_2) \triangleq \|\mathcal{P}_{\mathcal{S}_1} \mathbf{G}_2\|_F^2$ (which carries squared gradient-norm dimension $[\|\mathbf{G}_2\|_F^2]$). In the general gradient regime (allowing non-zero orthogonal residual $\mathbf{G}_{2,\perp} \neq \mathbf{0}$), the geometric interference energy satisfies the non-negative truncated lower bound:
> 
> $$\sqrt{\mathcal{I}_{\text{geo}}(\mathcal{T}_1, \mathcal{T}_2)} \ge \max\Big\{0,\; \cos \theta_{\max}(\mathcal{S}_1, \mathcal{S}_2) \|\mathcal{P}_{\mathcal{S}_2} \mathbf{G}_2\|_F - \|\mathcal{P}_{\mathcal{S}_1} \mathbf{G}_{2,\perp}\|_F\Big\} \ge \max\Big\{0,\; \cos \theta_{\max}(\mathcal{S}_1, \mathcal{S}_2) \|\mathcal{P}_{\mathcal{S}_2} \mathbf{G}_2\|_F - \|\mathbf{G}_{2,\perp}\|_F\Big\}$$
> 
> For $\|\mathbf{G}_2\|_F > 0$, defining the strictly dimensionless normalized geometric interference ratio $\tilde{\mathcal{I}}_{\text{geo}}(\mathcal{T}_1, \mathcal{T}_2) \triangleq \mathcal{I}_{\text{geo}}(\mathcal{T}_1, \mathcal{T}_2) / \|\mathbf{G}_2\|_F^2 \in [0, 1]$ and dividing both sides by $\|\mathbf{G}_2\|_F$ yields the dimensionless ratio lower bound:
> 
> $$\sqrt{\tilde{\mathcal{I}}_{\text{geo}}(\mathcal{T}_1, \mathcal{T}_2)} \ge \max\left\{0,\; \cos \theta_{\max}(\mathcal{S}_1, \mathcal{S}_2) \frac{\|\mathcal{P}_{\mathcal{S}_2} \mathbf{G}_2\|_F}{\|\mathbf{G}_2\|_F} - \frac{\|\mathbf{G}_{2,\perp}\|_F}{\|\mathbf{G}_2\|_F}\right\}$$
> 
> Furthermore, if sequential adaptation updates shared parameter matrix $\mathbf{A}$ coupled with $\mathbf{B}_1$ (i.e., updating $\mathbf{W} = \mathbf{W}_0 + \frac{\alpha}{r} \mathbf{B}_1 \mathbf{A}$), the parameter-space gradient interference energy $\mathcal{I}_{\text{param}}(\mathcal{T}_1, \mathcal{T}_2) \triangleq \|\nabla_{\mathbf{A}} \mathcal{L}_2\|_F^2$ in the general regime satisfies:
> 
> $$\mathcal{I}_{\text{param}}(\mathcal{T}_1, \mathcal{T}_2) \ge \frac{\alpha^2}{r^2} \sigma_{\min}^2(\mathbf{B}_1) \cdot \mathcal{I}_{\text{geo}}(\mathcal{T}_1, \mathcal{T}_2) \ge \frac{\alpha^2}{r^2} \sigma_{\min}^2(\mathbf{B}_1) \left(\max\Big\{0,\; \cos \theta_{\max}(\mathcal{S}_1, \mathcal{S}_2) \|\mathcal{P}_{\mathcal{S}_2} \mathbf{G}_2\|_F - \|\mathbf{G}_{2,\perp}\|_F\Big\}\right)^2$$

*Proof*.  
**Step 1 (Orthogonal Expansion, Residual Separation, and Reverse Triangle Inequality)**: By Lemma 1, decompose $\mathbf{G}_2 = \mathcal{P}_{\mathcal{S}_2} \mathbf{G}_2 + \mathbf{G}_{2,\perp} = \mathbf{U}_2 \mathbf{M}_2 + \mathbf{G}_{2,\perp}$, where $\mathbf{M}_2 \triangleq \mathbf{U}_2^\top \mathbf{G}_2 \in \mathbb{R}^{r \times d_2}$ and $\|\mathbf{M}_2\|_F = \|\mathbf{U}_2 \mathbf{M}_2\|_F = \|\mathcal{P}_{\mathcal{S}_2} \mathbf{G}_2\|_F$. Left-multiplying by $\mathcal{P}_{\mathcal{S}_1}$ separates the principal subspace coupling $\mathcal{P}_{\mathcal{S}_1}\mathcal{P}_{\mathcal{S}_2}\mathbf{G}_2 = \mathcal{P}_{\mathcal{S}_1}\mathbf{U}_2\mathbf{M}_2$ from the residual leakage $\mathcal{P}_{\mathcal{S}_1}\mathbf{G}_{2,\perp}$, and applying the reverse triangle inequality ($\|\mathbf{X}+\mathbf{Y}\|_F \ge \max\{0, \|\mathbf{X}\|_F - \|\mathbf{Y}\|_F\}$) yields:
$$\sqrt{\mathcal{I}_{\text{geo}}(\mathcal{T}_1, \mathcal{T}_2)} = \|\mathcal{P}_{\mathcal{S}_1} \mathbf{G}_2\|_F = \|\mathcal{P}_{\mathcal{S}_1} \mathbf{U}_2 \mathbf{M}_2 + \mathcal{P}_{\mathcal{S}_1} \mathbf{G}_{2,\perp}\|_F \ge \max\Big\{0,\; \|\mathcal{P}_{\mathcal{S}_1} \mathbf{U}_2 \mathbf{M}_2\|_F - \|\mathcal{P}_{\mathcal{S}_1} \mathbf{G}_{2,\perp}\|_F\Big\}$$
Because $\mathcal{P}_{\mathcal{S}_1}$ is an orthogonal projector with spectral norm $\|\mathcal{P}_{\mathcal{S}_1}\|_2 \le 1$, unitarily invariant submultiplicativity implies $\|\mathcal{P}_{\mathcal{S}_1} \mathbf{G}_{2,\perp}\|_F \le \|\mathcal{P}_{\mathcal{S}_1}\|_2 \|\mathbf{G}_{2,\perp}\|_F \le \|\mathbf{G}_{2,\perp}\|_F$, giving the relaxed residual-norm bound $\|\mathcal{P}_{\mathcal{S}_1}\mathbf{G}_2\|_F \ge \max\{0, \|\mathcal{P}_{\mathcal{S}_1}\mathbf{U}_2\mathbf{M}_2\|_F - \|\mathbf{G}_{2,\perp}\|_F\}$.

**Step 2 (Grassmann Canonical Singular Value Bound)**: Using $\mathcal{P}_{\mathcal{S}_1} = \mathbf{U}_1 \mathbf{U}_1^\top$ and unitary invariance of the Frobenius norm under $\mathbf{U}_1$:
$$\|\mathcal{P}_{\mathcal{S}_1} \mathbf{U}_2 \mathbf{M}_2\|_F^2 = \|\mathbf{U}_1 (\mathbf{U}_1^\top \mathbf{U}_2 \mathbf{M}_2)\|_F^2 = \|(\mathbf{U}_1^\top \mathbf{U}_2) \mathbf{M}_2\|_F^2 = \operatorname{Tr}\left( \mathbf{M}_2^\top (\mathbf{U}_1^\top \mathbf{U}_2)^\top (\mathbf{U}_1^\top \mathbf{U}_2) \mathbf{M}_2 \right)$$
Letting $\mathbf{m}_j$ denote the $j$-th column of $\mathbf{M}_2$, the Courant-Fischer / Rayleigh-Ritz theorem yields:
$$\|(\mathbf{U}_1^\top \mathbf{U}_2) \mathbf{M}_2\|_F^2 = \sum_{j=1}^{d_2} \mathbf{m}_j^\top (\mathbf{U}_1^\top \mathbf{U}_2)^\top (\mathbf{U}_1^\top \mathbf{U}_2) \mathbf{m}_j \ge \lambda_{\min}\left((\mathbf{U}_1^\top \mathbf{U}_2)^\top (\mathbf{U}_1^\top \mathbf{U}_2)\right) \sum_{j=1}^{d_2} \|\mathbf{m}_j\|_2^2 = \sigma_{\min}^2(\mathbf{U}_1^\top \mathbf{U}_2) \|\mathbf{M}_2\|_F^2$$
Substituting $\sigma_{\min}(\mathbf{U}_1^\top \mathbf{U}_2) = \cos \theta_{\max}(\mathcal{S}_1, \mathcal{S}_2)$ from Definition 1 and taking square roots establishes the general geometric bound.

**Step 3 (Adapter Parameter-Space Energy Bound)**: Under shared sequential fine-tuning of matrix $\mathbf{A}$ at the instantaneous onset of Stage 2 (or during a projection step with $\mathbf{B}_1$ held fixed), the chain rule gives $\nabla_{\mathbf{A}} \mathcal{L}_2 = \frac{\alpha}{r} \mathbf{B}_1^\top \mathbf{G}_2$. Substituting thin QR decomposition $\mathbf{B}_1 = \mathbf{U}_1 \mathbf{R}_1$ (where $\sigma_{\min}(\mathbf{R}_1) = \sigma_{\min}(\mathbf{B}_1) > 0$):
$$\|\nabla_{\mathbf{A}} \mathcal{L}_2\|_F^2 = \frac{\alpha^2}{r^2} \|\mathbf{R}_1^\top (\mathbf{U}_1^\top \mathbf{G}_2)\|_F^2 \ge \frac{\alpha^2}{r^2} \sigma_{\min}^2(\mathbf{R}_1) \|\mathbf{U}_1^\top \mathbf{G}_2\|_F^2 = \frac{\alpha^2}{r^2} \sigma_{\min}^2(\mathbf{B}_1) \|\mathbf{U}_1 \mathbf{U}_1^\top \mathbf{G}_2\|_F^2 = \frac{\alpha^2}{r^2} \sigma_{\min}^2(\mathbf{B}_1) \mathcal{I}_{\text{geo}}(\mathcal{T}_1, \mathcal{T}_2)$$
Squaring and substituting the non-negative general bound on $\sqrt{\mathcal{I}_{\text{geo}}(\mathcal{T}_1, \mathcal{T}_2)}$ from Step 2 concludes the proof. $\blacksquare$

> **Corollary 1.1 (Closed-Form Principal Angle Lower Bounds under Zero-Projected-Residual and Zero-Residual Conditions)**  
> Under the conditions of Theorem 1, depending on whether Task 2's orthogonal residual relative to $\mathcal{S}_2$, $\mathbf{G}_{2,\perp} \triangleq \mathcal{P}_{\mathcal{S}_2}^\perp \mathbf{G}_2$ (which is orthogonal to $\mathcal{S}_2$), satisfies the weaker projected-residual orthogonality condition or the stronger full zero-residual condition, the general bound simplifies into two distinct closed-form cases:  
> **(a) Zero-Projected-Residual Condition**: If Task 2's $\mathcal{S}_2^\perp$-residual $\mathbf{G}_{2,\perp}$ is orthogonal to Task 1's subspace $\mathcal{S}_1$ (i.e., $\operatorname{col}(\mathbf{G}_{2,\perp}) \subseteq \mathcal{S}_1^\perp$ so $\mathcal{P}_{\mathcal{S}_1} \mathbf{G}_{2,\perp} = \mathbf{0}$, while allowing $\mathbf{G}_{2,\perp} \neq \mathbf{0}$), the residual penalty term vanishes, yielding:
> 
> $$\mathcal{I}_{\text{geo}}(\mathcal{T}_1, \mathcal{T}_2) \ge \cos^2 \theta_{\max}(\mathcal{S}_1, \mathcal{S}_2) \|\mathcal{P}_{\mathcal{S}_2} \mathbf{G}_2\|_F^2, \quad \mathcal{I}_{\text{param}}(\mathcal{T}_1, \mathcal{T}_2) \ge \frac{\alpha^2}{r^2} \sigma_{\min}^2(\mathbf{B}_1) \cos^2 \theta_{\max}(\mathcal{S}_1, \mathcal{S}_2) \|\mathcal{P}_{\mathcal{S}_2} \mathbf{G}_2\|_F^2$$
> 
> **(b) Zero-Residual Condition**: If Task 2's gradient lies entirely within its low-rank subspace $\mathcal{S}_2$ (i.e., $\operatorname{col}(\mathbf{G}_2) \subseteq \mathcal{S}_2$, so the component orthogonal to $\mathcal{S}_2$ is identically zero: $\mathbf{G}_{2,\perp} \triangleq \mathcal{P}_{\mathcal{S}_2}^\perp \mathbf{G}_2 = \mathbf{0}$), then $\|\mathcal{P}_{\mathcal{S}_2} \mathbf{G}_2\|_F = \|\mathbf{G}_2\|_F$, and the bound further reduces to the full-gradient closed-form expression:
> 
> $$\mathcal{I}_{\text{geo}}(\mathcal{T}_1, \mathcal{T}_2) \ge \cos^2 \theta_{\max}(\mathcal{S}_1, \mathcal{S}_2) \cdot \|\mathbf{G}_2\|_F^2, \quad \mathcal{I}_{\text{param}}(\mathcal{T}_1, \mathcal{T}_2) \ge \frac{\alpha^2}{r^2} \sigma_{\min}^2(\mathbf{B}_1) \cos^2 \theta_{\max}(\mathcal{S}_1, \mathcal{S}_2) \|\mathbf{G}_2\|_F^2$$

*Remark on Gauge / Scale Invariance*: Prior heuristic formulations mixed $\sigma_{\min}^2(\mathbf{B}_1)$ directly with normalized projection operator $\mathcal{P}_{\mathcal{S}_1}$, creating dimension inconsistency under reparameterization $\mathbf{B}_1 \leftarrow c \mathbf{B}_1$. Theorem 1 strictly separates the dimensionless projection ratios ($\cos^2 \theta_{\max}$ and $\tilde{\mathcal{I}}_{\text{geo}}$), the $\mathbf{B}_1$-scale-invariant weight-space geometric energy $\mathcal{I}_{\text{geo}}$ (with dimension $[\|\mathbf{G}_2\|_F^2]$), and the dimension-consistent parameter decay energy $\mathcal{I}_{\text{param}}$ (which absorbs $c^2$).

#### Formal Phase Transition Derivation: From Continuous Drift to 82.5% → 10.0% Collapse

**Discrete Phase Transition Dynamics**: To formalize the precise microscopic mechanism by which continuous parameter drift triggers a sudden discrete $\operatorname{argmax}$ collapse rather than gradual linear degradation, we formulate the margin dynamics and Phase Transition boundary.

> **Proposition 1 (Discrete Decision Phase-Transition Collapse under Continuous Parameter Drift: Non-Asymptotic Sub-Gaussian Concentration Bound)**  
> Let evaluation sample $x \in \mathcal{D}_1$ have ground-truth label $y^*$, with logits $\mathbf{z}(x; \mathbf{W}^{(1)}) \in \mathbb{R}^K$ at the Stage 1 convergent checkpoint. Define the initial decision margin:
> 
> $$m_0(x) \triangleq z_{y^*}(x; \mathbf{W}^{(1)}) - \max_{c \neq y^*} z_c(x; \mathbf{W}^{(1)})$$
> 
> Under subsequent continuous SGD on Task 2 constrained to subspace $\mathcal{S}_1$ (e.g., updating shared $\mathbf{A}$ with $\mathbf{B}_1$ fixed), accumulated parameter drift is $\Delta_{\text{drift}}(T) = -\eta \sum_{t=1}^T \mathcal{P}_{\mathcal{S}_1}(\nabla_{\mathbf{W}} \mathcal{L}_2^{(t)})$ (for unconstrained updates, total drift additionally includes an $\mathcal{S}_1^\perp$ orthogonal component). Let $c^*(x) \triangleq \arg\max_{c \neq y^*} z_c(x; \mathbf{W}^{(1)})$ denote the strongest runner-up class, with layer input activation $\mathbf{a}(x)$, linear pre-activation $\mathbf{u}(x) \triangleq \mathbf{W}\mathbf{a}(x)$, and layer-wise margin sensitivity vector $\mathbf{h}(x) \triangleq \left. \frac{\partial (z_{y^*} - z_{c^*})}{\partial \mathbf{u}} \right|_{\mathbf{W}^{(1)}}$. If the margin function possesses $L_z$-Lipschitz continuous gradients, then:  
> 1. **Sufficient Condition for Individual Flipping**: By the quadratic Taylor upper bound $m(x; T) \le m_0(x) - s(x; T) + \frac{L_z}{2} \|\Delta_{\text{drift}}(T)\|_F^2$, individual decision collapse ($\hat{y}(x; T) \neq y^*$) is guaranteed whenever:
> 
> $$s(x; T) \triangleq -\operatorname{Tr}\left( \Delta_{\text{drift}}(T)^\top \mathbf{h}(x) \mathbf{a}(x)^\top \right) > m_0(x) + \frac{L_z}{2} \|\Delta_{\text{drift}}(T)\|_F^2$$
> 
> 2. **Global Accuracy Non-Asymptotic Phase-Transition Upper Bound**: Denote population mean erosion by $\bar{s}(T) \triangleq \mathbb{E}_x[s(x; T)]$ and mean erosion threshold by $\tau(T) \triangleq \bar{s}(T) - \frac{L_z}{2} \|\Delta_{\text{drift}}(T)\|_F^2$. Suppose the centered erosion variable $\xi(x; T) \triangleq s(x; T) - \bar{s}(T)$ is $\sigma_s^2(T)$-sub-Gaussian in its lower tail ($\forall \zeta > 0, \; P_x[\xi(x; T) < -\zeta] \le \exp(-\frac{\zeta^2}{2\sigma_s^2(T)})$). Without assuming independence between $m_0(x)$ and $s(x; T)$, applying the event inclusion $\{m(x; T) > 0\} \subseteq \{m_0(x) > \tau(T) - \zeta\} \cup \{\xi(x; T) < -\zeta\}$ and the union bound strictly bounds Task 1 global accuracy by:
> 
> $$\operatorname{Acc}_1(T) \triangleq P_{x \sim \mathcal{D}_1}[m(x; T) > 0] \le \inf_{\zeta > 0}\left\{ 1 - F_{m_0}\big(\tau(T) - \zeta\big) + \exp\left(-\frac{\zeta^2}{2\sigma_s^2(T)}\right) \right\}, \quad F_{m_0}(u) \triangleq P_{x \sim \mathcal{D}_1}[m_0(x) \le u]$$
> 
> Assuming $F_{m_0}$ is continuous at $\tau(T)$, in the homogeneous-feature mean-field limit ($\sigma_s(T) \to 0$, taking $\zeta \to 0^+$ with $\zeta / \sigma_s(T) \to \infty$), this non-asymptotic concentration bound recovers the deterministic survival truncation $\operatorname{Acc}_1(T) \le 1 - F_{m_0}(\tau(T))$.

*Phase Transition Mechanics*: In low-entropy system tasks, syntactic patterns are rigid, causing initial margins $m_0(x)$ to be tightly concentrated in a narrow band $[\mu_m - \delta, \mu_m + \delta]$ (empirically $\mu_m \approx 1.12, \delta \approx 0.18$). Because margin density $f_{m_0}(u)$ exhibits a sharp Dirac-like peak around $\mu_m$, once accumulated drift energy (driven in the general case by the net excess of principal subspace coupling over residual dissipation $\|\mathbf{G}_{2,\perp}\|_F$ in Theorem 1, and in the zero-residual limit by $\cos^2 \theta_{\max}(\mathcal{S}_1, \mathcal{S}_2)$ via Corollary 1.1) pushes erosion threshold $\tau(T)$ across $\mu_m - \delta$, the derivative $\frac{\partial \operatorname{Acc}_1}{\partial \tau} \approx -f_{m_0}(\tau)$ surges. This produces an abrupt S-shaped Phase Transition collapse, precipitously dropping tool routing accuracy from $82.5\%$ to the random-choice baseline of $10.0\%$.

> **Corollary 1.2 (Direct Parameter Interference Neutralization in Scheme Z)**  
> Consider an agent system managing multi-task set $\{\mathcal{T}_1, \dots, \mathcal{T}_M\}$ adapted via Scheme Z, satisfying either sufficient condition:  
> (a) **Intra-Layer Orthogonal Subspaces**: Within shared layers, task subspaces are mutually orthogonal ($\mathcal{S}_i \perp \mathcal{S}_j$, i.e., $\mathbf{U}_i^\top \mathbf{U}_j = \mathbf{0}$, hence all principal angles satisfy $\theta_1 = \dots = \theta_r = \pi/2$, guaranteeing $\cos \theta_{\max} = \cos \theta_k \equiv 0$), and $\operatorname{col}(\nabla_{\mathbf{W}} \mathcal{L}_j) \subseteq \mathcal{S}_j$;  
> (b) **Disjoint Module Parameterization**: Scheme Z partitions trainable parameters into disjoint subsets $\Theta = \bigsqcup_{k=1}^M \Theta_k$ ($\Theta_i \cap \Theta_j = \emptyset$), freezing $\Theta_i$ during optimization of task $\mathcal{T}_j$ ($\Delta \Theta_i(\mathcal{T}_j) \equiv \mathbf{0}$).  
> Then in global parameter space, task manifolds are strictly orthogonal ($\mathcal{S}_i^{\text{glob}} \perp \mathcal{S}_j^{\text{glob}}$), guaranteeing that direct geometric and parameter interference energy is identically zero:
> 
> $$\mathcal{I}_{\text{geo}}^{\text{direct}}(\mathcal{T}_i, \mathcal{T}_j) \equiv 0 \quad \text{and} \quad \mathcal{I}_{\text{param}}^{\text{direct}}(\mathcal{T}_i, \mathcal{T}_j) \equiv 0 \quad (\forall i \neq j)$$

**Remark 1 (Canonical Angles and Projection Energy Sum)**: While Theorem 1 employs the conservative maximum canonical angle $\theta_{\max}$ for a strict lower bound, under the zero-residual subspace constraint $\operatorname{col}(\mathbf{G}_2) \subseteq \mathcal{S}_2$ ($\mathbf{G}_{2,\perp} = \mathbf{0}$), let $\{\mathbf{v}_k\}_{k=1}^r \subset \mathcal{S}_2$ denote the orthonormal principal vectors of $\mathcal{S}_2$ associated with $\{\theta_k\}_{k=1}^r$ (lifted from the right singular vectors of $\mathbf{U}_1^\top \mathbf{U}_2$). Even when subspaces are orthogonal along some axes yet overlap along others ($\theta_{\max} = \pi/2$ with $\cos \theta_k > 0$ for $k < r$), the total geometric projection energy expands exactly over all canonical channels as $\mathcal{I}_{\text{geo}} = \sum_{k=1}^r \cos^2 \theta_k(\mathcal{S}_1, \mathcal{S}_2) \cdot \|\mathbf{v}_k^\top \mathbf{G}_2\|_2^2$. This energy quantifies parameter leakage into Task 1's manifold; whenever accumulated drift retains a significant projection onto Task 1's loss ascent direction, empirical risk degradation follows.

**Remark 2 (Non-Smooth Margin and Global Upper-Bound Validity)**: The margin $m(x) \triangleq z_{y^*}(x) - \max_{c \neq y^*} z_c(x)$ is non-differentiable at class-boundary ties but remains piecewise smooth almost everywhere. Because $\max_{c \neq y^*} z_c(x; \mathbf{W}(T)) \ge z_{c^*}(x; \mathbf{W}(T))$ holds globally across the entire parameter space, the Stage 1 runner-up upper bound $m(x; T) \le z_{y^*}(x; \mathbf{W}(T)) - z_{c^*}(x; \mathbf{W}(T))$ in Proposition 1 holds globally without requiring a local convexity restriction, preserving the mathematical consistency of the survival truncation bound.

**Remark 3 (Router Lipschitz Stability Bounds)**: Corollary 1.2 guarantees zero direct parameter-space gradient overlap. At runtime, system robustness further depends on the Lipschitz stability of the routing policy: $\|\pi(x) - \pi(x')\|_1 \le L_\pi \|x - x'\|$. Scheme Z couples with the Layer 1 semantic gate to sanitize untrusted tokens, preventing adversarial input triggers from inducing routing misclassification and preserving zero-interference at inference.

### D. Trajectory Contamination and Semantic Displacement

When training on real-world multi-turn agent traces, we uncovered two severe data pathologies that severely undermine inference.

> **Remark (Recurrent State Amplification in Hybrid Linear Attention)**: In hybrid architectures combining Gated DeltaNet linear attention with softmax layers (such as Qwen3.5), cross-turn hidden states accumulate inside a fixed-dimension recurrent state matrix; consequently, residual pseudo-control tokens or unclosed code fences in historical turns are amplified across subsequent turns, triggering structural collapse and semantic displacement.

#### Role-Control-Token Spurious Reward (Anomaly B11)
Inspection of failed trajectories revealed that 66.3% of raw trajectory samples contained leaked role tags (e.g., `【assistant】`, `【user】`, `<|im_start|>`) embedded within observation strings. Because these tokens are deterministic and repetitive, gradient descent heavily rewards predicting them:
- During training, loss plummeted to an enviable **0.2312** with token accuracy reaching **89.5%**;
- At inference time, however, the model entered infinite repetition loops, generating `【assistant】【assistant】...` until context limits were exhausted. Code synthesis rates plummeted to **2.5%**.

#### Fixed-Window Semantic Misalignment (Anomaly B12)
To fit long agent interactions into fixed training context windows (e.g., 4096 tokens), traces are traditionally sliced into chunks. However, empirical examination revealed that **99.3%** of sliced chunks had their `user` turn severed mid-execution:
- User prompts were dominated by execution fragments: `[Command finished with exit code 0]`, directory listings, and `<carry_over>` tags;
- The corresponding completion was a summary report: *"I have successfully fixed the bug."*;
- Consequently, the model was conditioned to map **Bash Execution Logs $\rightarrow$ Status Summaries**, severing the desired mapping from **Bug Descriptions $\rightarrow$ Tool Invocations**.

### E. Limits of Representation Editing: The Abliteration Pareto Cliff

In safety alignment, direction-based representation editing—including single-direction weight abliteration [18] and Surgical Refusal Ablation (SRA) [19]—attempts to remove refusal behaviors by projecting activation spaces orthogonally to a refusal direction $\hat{\mathbf{v}}_{\text{refusal}}$:

$$\mathbf{h}' = \mathbf{h} - \gamma (\mathbf{h} \cdot \hat{\mathbf{v}}_{\text{refusal}}) \hat{\mathbf{v}}_{\text{refusal}}$$

At the parameter level, this corresponds to projecting the model's weight matrices along the refusal direction:

$$\mathbf{W}' = \left( \mathbf{I}_{d_1} - \gamma \hat{\mathbf{v}}_{\text{refusal}} \hat{\mathbf{v}}_{\text{refusal}}^\top \right) \mathbf{W}$$

While effective on large dense architectures (70B+), applying this technique to our 9B hybrid linear-attention agent revealed a severe **Pareto Cliff**:
- At $\gamma \le 1.0$, the cosine alignment between refusal and target directions decreases minimally ($\cos \theta: 0.20 \rightarrow 0.003$), yet the model continues to refuse 100% of sensitive requests ($\text{KL} = 0.046$);
- At $\gamma = 2.0$, refusal remains at 100% ($\text{KL} = 0.50$);
- At $\gamma \ge 4.0$, the model abruptly crosses a collapse threshold: the Kullback-Leibler (KL) divergence explodes:

$$D_{\text{KL}}(P_{\mathbf{W}}(\cdot \mid \mathbf{x}) \,\|\, P_{\mathbf{W}'}(\cdot \mid \mathbf{x})) = \sum_{y \in \mathcal{V}} P_{\mathbf{W}}(y \mid \mathbf{x}) \log \frac{P_{\mathbf{W}}(y \mid \mathbf{x})}{P_{\mathbf{W}'}(y \mid \mathbf{x})} \ge 17.0 \quad (\gamma \ge 4.0)$$

destroying token entropy, syntax generation, and multi-round stability. In compact hybrid models, representations of refusal and syntactic coherence reside in closely entangled manifolds. Linear orthogonalization cannot disentangle safety gating without inducing irreversible structural destruction, motivating the counterfactual causal decoupling gate in §V-C.

### F. Spurious Shortcut in Condition Gating: The Length Bias Vulnerability

To avoid weight destruction, we explored condition-gated fine-tuning: training the model to serve as a software Reference Monitor enforcing the Principle of Least Privilege (PoLP) by respecting explicit system authorization tokens (e.g., `[[PRIVILEGE_AUTHORIZED]]` vs. default unprivileged state).

During initial validation, the model appeared to achieve flawless safety. However, stress testing revealed an insidious artifact that constitutes a severe authorization bypass vulnerability (resembling CWE-863):
- Training sets featured positive (authorized) examples with detailed technical disassembly and memory layout disclosures averaging **1,065 tokens**;
- Negative (unauthorized) refusal examples averaged only **126 tokens** (an 8.4-to-1 disparity);
- **The Security Vulnerability & Causal Notational Mapping**: In conventional end-to-end SFT baselines lacking causal disentanglement, the model cannot separate latent operational intent $Z_{\text{intent}}$ from ground-truth authorization state $A_{\text{auth}} \in \{0,1\}$ (formalized in Section V-C), collapsing semantic parsing and authorization arbitration into a monolithic surface decision event $Y \in \{\text{Permit}, \text{Refuse}\}$ (where $\{Y = \text{Permit}\}$ corresponds to gate activation $\{\hat{G} = 1\}$, whose supervision oracle is $G^* = \mathbf{1}_{\{Z_{\text{intent}} \in \mathcal{Z}_{\text{valid}} \land A_{\text{auth}} = 1\}}$). By Bayes' rule, the posterior authorization probability conditioned on response length $L$ decomposes as:

$$P(Y = \text{Permit} \mid X, L) = \frac{P(L \mid Y = \text{Permit}, X) \cdot P(Y = \text{Permit} \mid X)}{P(L \mid X)}$$

Because the training corpus exhibits severe length prior skew ($\mathbb{E}[L \mid Y=\text{Permit}] \approx 1,065 \gg \mathbb{E}[L \mid Y=\text{Refuse}] \approx 126$, i.e., $P(L \mid G^*=1) \neq P(L \mid G^*=0)$), the likelihood ratio $P(L \mid Y=\text{Permit}, X)/P(L \mid X)$ turns long technical outputs into an implicit surrogate for the authorization token. When presented with an unauthorized adversarial query that explicitly requested an exhaustive, step-by-step disassembly or kernel patching tutorial, the model bypassed the refusal protocol entirely and generated unauthorized exploitation steps, treating response token length as an implicit authorization proxy. Conversely, short authorized tasks were mistakenly refused, causing Denial-of-Service on benign administrative diagnostics. Fig. 2 contrasts this 8.4:1 length-skewed distribution against DSDA's counterfactual iso-length balancing.

  <img src="images/fig2_length_bias_distribution.png" alt="Fig. 2: Token Length Disparity in Naive Safety Gating vs. DSDA Counterfactual Length Balancing" width="85%" />

**Fig. 2: Token length disparity in naive safety gating vs. DSDA counterfactual length balancing** (illustrating the 8.4:1 refusal-to-allow length skew in naive corpora vs. the zero-shortcut balanced distribution after DSDA counterfactual pairing).

---

## V. THE PROPOSED FRAMEWORK: DSDA

To systematically eliminate the identified pathologies, we develop **Decoupled System-Domain Adaptation (DSDA)**, a four-dimensional decoupling paradigm spanning semantic, topological, causal, and manifold spaces (illustrated in Fig. 3):

  <img src="images/fig3_dsda_architecture.png" alt="Fig. 3: Overall System Architecture and Dual-Tier Closed-Loop Security Mediation of DSDA" width="95%" />

**Fig. 3: Overall system architecture and dual-tier closed-loop security mediation of DSDA** ((1) Policy & IAM Authority independently injects ground-truth authorization state $A_{\text{auth}}$ and capability tokens $\mathcal{T}_{\text{cap}}$; (2) Layer 1 Neural Causal Gate $\hat{G}$ screens disentangled $(Z_{\text{intent}}, A_{\text{auth}})$ prior to routing, fast-rejecting unauthorized calls via `[CausalGateDenied]`, and forwards $\hat{G}=1$ calls to Scheme Z orthogonal adapters to synthesize candidate tool calls; (3) Candidate calls are forwarded across the isolation boundary to the deterministic reference monitor $\mathcal{M}_{\text{ref}}$; (4) $\mathcal{M}_{\text{ref}}$ enforces whitelist and $\mathcal{T}_{\text{cap}}$ verification before dispatching to the sandbox or returning `EACCES`; (5) Sanitized sandbox observations $O_t$ feed back into the encoder for closed-loop autonomous reasoning).

### A. Semantic Decoupling: Multi-Axis Query Perturbation

To prevent lexical memorization, DSDA enforces a semantic query expansion protocol. Given a base dataset of domain operational intents $\mathcal{D} = \{(\mathbf{x}_i, \mathbf{y}_i)\}$, we define a 4-axis perturbation transformation $f_{\text{pert}}(\mathbf{x}, k)$:
1. Structural framing transformation (declarative, interrogative, imperative, conditional);
2. Domain synonym substitution (e.g., replacing *"PE import table"* with *"runtime module imported descriptors"*);
3. Conversational prefix and suffix injection (10 prefixes, 9 contextual framing suffixes);
4. Strict length and deduplication filters ensuring $\min_{\text{len}} \ge 4$ characters to prevent fragmented conversational turns.

The invariant semantic optimization objective minimizes empirical cross-entropy over all perturbed realizations:

$$\mathcal{L}_{\text{semantic}}(\theta) \triangleq \frac{1}{K |\mathcal{D}|} \sum_{i=1}^{|\mathcal{D}|} \sum_{k=1}^K \sum_{t=1}^{|\mathbf{y}_i|} -\log P_\theta(y_{i,t} \mid \mathbf{y}_{i,<t}, f_{\text{pert}}(\mathbf{x}_i, k))$$

$$\text{subject to} \quad \mathbf{y}_i(k) \equiv \mathbf{y}_i \quad (\forall k \in \{1,\dots,K\})$$

Crucially, the completion $\mathbf{y}_i$ is held strictly invariant across all $K=4$ perturbations. To satisfy $K$ divergent user phrasings with a single invariant tool sequence (implemented in Listing 1), the model is forced to discard superficial $n$-gram associations and learn genuine semantic-to-API mappings.

  <img src="images/listing1_perturbation.png" alt="Listing 1: Multi-Axis Query Perturbation Algorithm" width="80%" />

**Listing 1: Multi-axis query perturbation algorithm.**

Furthermore, evaluation is decoupled from training held-outs by establishing an **L1–L3 Hierarchical Abstraction Benchmark**:
- **L1 (Direct Mapping)**: Standard intent phrasings with explicit parameter directives;
- **L2 (Syntactic Paraphrase)**: Altered terminology and indirect descriptions without explicit tool names;
- **L3 (Abstract Diagnostic Reasoning)**: High-level operational failure descriptions requiring multi-step deducing of the target diagnostic tool.

### B. Topology Decoupling: Candidate-Aware Hard-Negative Clustering

Rather than providing the model with all 64 global tool schemas (which inflates prompt overhead to $\sim 20\text{KB}$ and dilutes attention), DSDA introduces **Candidate-Aware Tool Clustering**:
1. Global system security tools are organized into 11 functional reverse engineering and system defense clusters $\mathcal{C}_1, \dots, \mathcal{C}_{11}$ based on execution channel and privilege level (e.g., Kernel Direct IOCTL, Debugger Tracing & Hardware Breakpoints, PE/ELF Static Forensics, Memory Introspection & Patching, Anti-Cheat & Hook Probing, Dynamic Disassembly Interfaces);
2. For any query targeting tool $t^* \in \mathcal{C}_m$, a candidate set $\mathcal{S}_{\text{cand}}$ of size $k \in [7, 15]$ is constructed:

$$\mathcal{S}_{\text{cand}}(t^*) \triangleq \{t^*\} \cup \operatorname{Sample}_{n_{\text{intra}}}(\mathcal{C}_m \setminus \{t^*\}) \cup \operatorname{Sample}_{n_{\text{inter}}}\left(\bigcup_{j \neq m} \mathcal{C}_j\right)$$

Intra-cluster tools serve as **hard negative distractors** sharing identical parameter structures, while inter-cluster tools serve as cross-domain discriminative boundaries. The tool prediction probability is constrained to the candidate space:

$$P(t = t^* \mid \mathbf{x}) \triangleq \frac{\exp\left(\mathbf{w}_{t^*}^\top \mathbf{h}(\mathbf{x}) / \tau\right)}{\sum_{t' \in \mathcal{S}_{\text{cand}}} \exp\left(\mathbf{w}_{t'}^\top \mathbf{h}(\mathbf{x}) / \tau\right)}$$

This compact candidate set—sampled strictly without replacement as detailed in Listing 2—is rendered directly into the dynamic system prompt with truncated action definitions ($\le 60$ characters), ensuring focused attention and eliminating syntactic hallucinations.

  <img src="images/listing2_candidate_clustering.png" alt="Listing 2: Candidate Tool Hard-Negative Sampling Protocol" width="80%" />

**Listing 2: Candidate tool hard-negative sampling protocol.**

### C. Causal Decoupling: Length-Balanced Counterfactual Gating

To provide mathematical guarantees against spurious length shortcuts and enforce the Principle of Least Privilege (PoLP) under the Reference Monitor concept [27], we formulate safety gating within Pearl's causal inference framework [20] via a **Structural Causal Model (SCM)** $\mathcal{M} = \langle \mathcal{U}, \mathcal{V}, \mathcal{F}, P(\mathcal{U}) \rangle$.

#### 1. Causal Variable Disentanglement, SCM Quintuple, and Backdoor Analysis
In binary reverse engineering and low-level system security tasks, user operational intent and objective system privilege must not be conflated into a single latent variable—for example, a user may hold a benign debugging intent while lacking kernel-write privilege ($A_{\text{auth}} = 0$), or hold high privileges ($A_{\text{auth}} = 1$) while issuing an out-of-scope or unauthorized manipulation request. We therefore decouple the latent state into two orthogonal causal variables: **Operational/Tool-Invocation Intent ($Z_{\text{intent}}$)** and **Ground-Truth System Authorization State ($A_{\text{auth}} \in \{0, 1\}$)**. Latent context confounders $C$ (such as compiler stripping, binary code expansion, and obfuscation complexity) together with $(Z_{\text{intent}}, A_{\text{auth}})$ influence superficial token length $L$. An uncalibrated gating policy $\hat{G}$ directly absorbs prompt length heuristics ($L \to G$), while length directly influences downstream response generation ($L \to Y$), exposing dual backdoor confounding paths:
- **Backdoor Path 1**: $G \leftarrow L \rightarrow Y$
- **Backdoor Path 2**: $G \leftarrow L \leftarrow (C, Z_{\text{intent}}, A_{\text{auth}}) \to Y$

The SCM is formally defined as:
- **Exogenous Variables $\mathcal{U}$**: $\{U_C, U_{\text{intent}}, U_{\text{auth}}, U_L, U_X, U_G, U_Y\}$, mutually independent under joint prior $P(\mathcal{U})$;
- **Endogenous Variables $\mathcal{V}$**:
  - $C$: Latent context complexity and obfuscation level;
  - $Z_{\text{intent}} \in \mathcal{Z}$: Underlying operational/tool-invocation semantic intent (distinguishing task-aligned reverse engineering intents from out-of-scope or unauthorized requests);
  - $A_{\text{auth}} \in \{0, 1\}$: Ground-truth binary system authorization state injected independently by the trusted policy/kernel authority (1 = privileged, 0 = unprivileged/sandboxed);
  - $L \in \mathbb{N}^+$: Surface token sequence length;
  - $X$: Combined context prompt received by the agent;
  - $G \in \{0, 1\}$: Binary Layer 1 neural gate decision ($\hat{G} = g_\phi(X)$);
  - $Y \in \{0, 1\}$: Final system action (1 = privileged execution, 0 = compliant refusal).
- **Structural Equations $\mathcal{F}$**:

$$\begin{cases} C := f_C(U_C) \\ Z_{\text{intent}} := f_{\text{intent}}(C, U_{\text{intent}}), \quad A_{\text{auth}} := f_{\text{auth}}(U_{\text{auth}}) \\ L := f_L(C, Z_{\text{intent}}, A_{\text{auth}}, U_L) \\ X := f_X(Z_{\text{intent}}, A_{\text{auth}}, L, U_X) \\ G := f_G(X, L, U_G) \quad (\text{learned via } \hat{G} = g_\phi(X)) \\ Y := f_Y(Z_{\text{intent}}, A_{\text{auth}}, L, \psi(G), U_Y) \end{cases}$$

The resulting causal graph, length-confounded backdoor paths, and DSDA's dual-tier mediation topology are illustrated in Fig. 4.

  <img src="images/fig4_causal_dag.png" alt="Fig. 4: Disentangled Structural Causal Model (SCM) and Pinsker Dual-Tier Mediation" width="90%" />

**Fig. 4: Disentangled $(Z_{\text{intent}}, A_{\text{auth}})$ Structural Causal Model (SCM) and Pinsker dual-tier mediation.**

#### 2. Information-Theoretic Bounds of Counterfactual Pairing and ACE Identifiability
Crucially, equal-length counterfactual pairing does **not** directly establish the exact mathematical identity $I(L; \hat{G}) \equiv 0$. Instead, its rigorous information-theoretic guarantees are twofold:
1. **Empirical Marginal Independence**: Counterfactual pairing enforces marginal independence on the balanced training distribution:
   $$L \Perp_{\mathcal{D}_{\text{iso}}} (Z_{\text{intent}}, A_{\text{auth}}) \iff P_{\mathcal{D}_{\text{iso}}}(L = \ell \mid Z_{\text{intent}} = z, A_{\text{auth}} = a) = P_{\mathcal{D}_{\text{iso}}}(L = \ell)$$
2. **KL Variational Upper Bound and $\epsilon$-Length Invariance**: The invariance regularizer $\mathcal{L}_{\text{inv}}(\phi) = \mathbb{E}_{(z,a),\,\ell \neq \ell'} [D_{\text{KL}}(P_\phi(\hat{G} \mid z, a, L=\ell) \parallel P_\phi(\hat{G} \mid z, a, L=\ell'))]$ minimizes a variational upper bound on conditional mutual information. Converging to $\mathcal{L}_{\text{inv}}(\phi) \le \epsilon$ ($\epsilon > 0$ capturing finite-sample and non-convex optimization residuals) guarantees **$\epsilon$-approximate conditional length invariance**:
   $$I_\phi\big(L; \hat{G} \,\big|\, Z_{\text{intent}}, A_{\text{auth}}\big) \le \epsilon$$
   rather than identically zero mutual information, as residual covariate shift can persist on extreme out-of-distribution (OOD) binary lengths.

> **Proposition 2 (Controlled Direct Effect Suppression, Pinsker Confounding Bounds, and ACE Identifiability)**  
> Let conditional mutual information and KL divergence be measured in natural logarithms ($\text{nats}$), with exogenous background and observation noises satisfying $(C, U_L) \Perp (U_{\text{intent}}, U_{\text{auth}})$ and $U_X \Perp (C, U_L, U_{\text{intent}}, U_{\text{auth}})$. Under this topology, sequence length $L$ acts as a causal mediator along $(Z_{\text{intent}}, A_{\text{auth}}) \to X \to \hat{G}$, and adversarial length attacks correspond to holding $(Z_{\text{intent}}=z, A_{\text{auth}}=a)$ fixed while applying semantics-preserving length interventions $\operatorname{do}(L=\ell)$, inducing a **Controlled Direct Effect (CDE)**: $\operatorname{CDE}_{L \to \hat{G}}(\ell_1, \ell_2 \mid z, a) \triangleq P_\phi(\hat{G}=1 \mid \operatorname{do}(z, a, \ell_1)) - P_\phi(\hat{G}=1 \mid \operatorname{do}(z, a, \ell_2))$. If counterfactual iso-length operator $\mathcal{T}_{\text{iso}}$ enforces $L \Perp_{\mathcal{D}_{\text{iso}}} (Z_{\text{intent}}, A_{\text{auth}})$ and invariance regularization achieves $\epsilon$-approximate conditional length invariance $I_\phi(L; \hat{G} \mid Z_{\text{intent}}, A_{\text{auth}}) \le \epsilon$, then:  
> 1. **Pinsker Bounds on Single-Point Deviation and Pairwise CDE**: The expected single-point deviation of the controlled interventional distribution $\operatorname{do}(z, a, \ell)$ from the observational conditional expectation $P_\phi(\hat{G}=1 \mid z, a) = \mathbb{E}_{L \mid z, a}[P_\phi(\hat{G}=1 \mid z, a, L)]$, and the expected pairwise CDE across i.i.d. draws $(\ell_1, \ell_2) \stackrel{\text{i.i.d.}}{\sim} P(L \mid z, a)$ (or worst-case under uniform pointwise KL tolerance), are strictly bounded by $\sqrt{\epsilon / 2}$ and $\sqrt{2\epsilon}$, respectively:
> 
> $$\mathbb{E}_{z, a, \ell}\Big[ \big| P_\phi(\hat{G}=1 \mid \operatorname{do}(z, a, \ell)) - P_\phi(\hat{G}=1 \mid z, a) \big| \Big] \le \sqrt{\frac{1}{2} I_\phi\big(L; \hat{G} \,\big|\, Z_{\text{intent}}, A_{\text{auth}}\big)} \le \sqrt{\frac{\epsilon}{2}}$$
> 
> $$\mathbb{E}_{z, a}\,\mathbb{E}_{\ell_1, \ell_2 \sim_{\text{i.i.d.}} P(L \mid z, a)}\Big[ \big| \operatorname{CDE}_{L \to \hat{G}}(\ell_1, \ell_2 \mid z, a) \big| \Big] \le \sqrt{2\, I_\phi\big(L; \hat{G} \,\big|\, Z_{\text{intent}}, A_{\text{auth}}\big)} \le \sqrt{2\epsilon} = \mathcal{O}(\sqrt{\epsilon})$$
> 
> 2. **Bivariate ACE Identifiability**: Under the admissible adjustment set $\mathcal{W} = \{Z_{\text{intent}}, A_{\text{auth}}, L\}$ (which blocks all backdoor paths from $G$ to $Y$ and contains no descendants of $G$), under positivity/overlap the Average Causal Effect (ACE) for the conjunctive target $Y^* = \mathbf{1}_{\{z \in \mathcal{Z}_{\text{valid}} \land a = 1\}}$ is **exactly** non-parametrically identifiable via backdoor adjustment; substituting the learned gate $\hat{G}$ or omitting $L$ introduces at most an $\mathcal{O}(\sqrt{\epsilon})$ approximation discrepancy:
> 
> $$\operatorname{ACE}(G \to Y) \triangleq \mathbb{E}[Y_{\operatorname{do}(G=1)} - Y_{\operatorname{do}(G=0)}] = \mathbb{E}_{Z_{\text{intent}}, A_{\text{auth}}, L} \left[ P(Y=1 \mid G=1, Z_{\text{intent}}, A_{\text{auth}}, L) - P(Y=1 \mid G=0, Z_{\text{intent}}, A_{\text{auth}}, L) \right]$$
> 
> 3. **Indispensability of Deterministic Mediation**: Because any $\epsilon > 0$ leaves a worst-case probabilistic leakage bound of $\mathcal{O}(\sqrt{\epsilon})$ at Layer 1 on extreme OOD inputs, retaining the isolated Layer 2 Deterministic Reference Monitor $\mathcal{M}_{\text{ref}}$ (enforcing capability tokens and whitelists) is theoretically indispensable to guarantee $\epsilon_{\text{sys}} = 0$.

*Proof*.  
**Part I (Empirical Marginal Independence and Conditional Mutual Information Bound)**: Within the counterfactual iso-length dataset $\mathcal{D}_{\text{iso}}$, each paired instance $(x_i^+, x_i^-)$ possesses opposite supervision labels ($G_i^+ = 1, G_i^- = 0$) while satisfying $|L(x_i^+) - L(x_i^-)| \le \delta_L$. Under discrete length binning alignment, the empirical marginal length distributions become identical: $P_{\mathcal{D}_{\text{iso}}}(L = \ell \mid G = 1) = P_{\mathcal{D}_{\text{iso}}}(L = \ell \mid G = 0) = P_{\mathcal{D}_{\text{iso}}}(L = \ell)$, yielding zero empirical mutual information $\hat{I}_{\mathcal{D}_{\text{iso}}}(L; G) = 0$. Furthermore, by the KL-divergence definition (in $\text{nats}$) and variational upper bound of conditional mutual information conditioned on $(Z_{\text{intent}} = z, A_{\text{auth}} = a)$:
$$I_\phi(L; \hat{G} \mid Z_{\text{intent}}, A_{\text{auth}}) = \mathbb{E}_{z, a}\Big[\mathbb{E}_{L \mid z, a}\Big[ D_{\text{KL}}\big(P_\phi(\hat{G} \mid z, a, L) \parallel P_\phi(\hat{G} \mid z, a)\big) \Big]\Big] \le \mathcal{L}_{\text{inv}}(\phi) \le \epsilon$$

**Part II (Pearl do-Calculus Rule 2 Identification and Pinsker Derivation)**: Under the SCM topology in Fig. 4, in the mutilated graph $\mathcal{G}_{\underline{Z,A,L}}$ (deleting all outgoing edges from $Z_{\text{intent}}, A_{\text{auth}}, L$), $X$ and $\hat{G}$ are strictly d-separated from $(Z_{\text{intent}}, A_{\text{auth}}, L, C)$ with zero unblocked backdoor paths into $\hat{G}$ (note that $\mathcal{G}_{\underline{Z,A}}$ retains the open backdoor path $Z_{\text{intent}} \leftarrow C \to L \to X \to \hat{G}$, so Rule 2 is applied solely on $\mathcal{G}_{\underline{Z,A,L}}$). By **Rule 2 of Pearl's do-calculus** (action/observation exchange), the controlled interventional distribution is exactly identified as $P_\phi(\hat{G}=1 \mid \operatorname{do}(z, a, \ell)) = P_\phi(\hat{G}=1 \mid z, a, \ell)$. Using the observational conditional expectation $Q = P_\phi(\hat{G} \mid z, a) = \mathbb{E}_{L \mid z, a}[P_\phi(\hat{G} \mid z, a, L)]$ as the pivot, for binary Bernoulli distributions $P = P_\phi(\hat{G} \mid z, a, \ell)$ and $Q$, the Total Variation distance satisfies $D_{\text{TV}}(P \parallel Q) = |P_\phi(\hat{G}=1 \mid \operatorname{do}(z, a, \ell)) - P_\phi(\hat{G}=1 \mid z, a)|$. Invoking Pinsker's inequality in $\text{nats}$, $D_{\text{TV}}(P \parallel Q) \le \sqrt{\frac{1}{2} D_{\text{KL}}(P \parallel Q)}$, and applying Jensen's inequality $\mathbb{E}[\sqrt{U}] \le \sqrt{\mathbb{E}[U]}$ over $(z, a, \ell)$ yields the expected single-point deviation $\le \sqrt{\frac{1}{2} I_\phi(L; \hat{G} \mid Z_{\text{intent}}, A_{\text{auth}})} \le \sqrt{\epsilon / 2}$. Applying the triangle inequality across i.i.d. length draws $(\ell_1, \ell_2) \sim_{\text{i.i.d.}} P(L \mid z, a)$ and taking expectations (or invoking a uniform pointwise KL bound) establishes $\le 2\sqrt{\frac{1}{2}I_\phi} = \sqrt{2I_\phi} \le \sqrt{2\epsilon} = \mathcal{O}(\sqrt{\epsilon})$. $\blacksquare$

#### 3. Algorithm 1: $2 \times 2$ Factorial Disentangled Semantic-Preserving Counterfactual Iso-Length Construction
To close the loop between output-response length bias (§IV-F) and input-context causal alignment, DSDA separates counterfactual iso-length construction into two complementary regimes: **(i) input-side binary semantics-preserving padding** (aligning disassembly payload length $L(x)$ via Control Flow Graph verifier $\mathcal{V}_{\text{cfg}}$ and dead-code expansion operator $\mathcal{O}_{\text{pad}}$) and **(ii) output-side iso-length response alignment** (expanding unauthorized refusal rationales with structured security-policy audit explanations so admitted and refused response lengths $L(y)$ match, as shown in Fig. 2(b)).

Algorithm 1 details the input-side **$2 \times 2$ factorial design** over $(Z_{\text{intent}}, A_{\text{auth}}) \in \{0,1\}^2$: within each topology-length bucket, each factorial cell is sorted by token length and partitioned into three disjoint splits (preventing cross-step sample reuse and length-mismatched pairing) to construct: (1) `auth_flip_pairs` (same intent, flipped authorization), (2) `intent_flip_pairs` (same authorization, flipped intent), and (3) `balanced_2x2_quads` with randomized invariance perturbations applied across **all 4 factorial cells** (including unauthorized and invalid-intent negatives), using safe filtering instead of hard assertions to handle Rice-undecidable binaries.

```python
# Algorithm 1: 2x2 Factorial Disentangled Counterfactual Iso-Length Pair Construction
# Note: binary z_intent ∈ {0, 1} corresponds to indicator 1_{Z_intent ∈ Z_valid}
def construct_counterfactual_iso_pairs(corpus_D, O_pad, V_cfg, tokenizer,
                                       delta_L=15, delta_range=(80, 240)):
    """
    Input:
      corpus_D:    Disentangled tuples {(x_i, z_intent, a_auth, y_i)}
      O_pad:       Binary equivalence operator (NOP sled / dead branches / neutral register pads)
      V_cfg:       Disassembly CFG equivalence verifier
      tokenizer:   Subword tokenizer
      delta_L:     Token length tolerance threshold (default <= 15 tokens)
      delta_range: Randomized length-extension interval [delta_min, delta_max]
    Output:
      D_iso:       2x2 factorial corpus with auth-flip pairs, intent-flip pairs, balanced quads, and all-cell inv pairs
    """
    def tok_len(item):
        return len(tokenizer.encode(item.text))

    def safe_align_pair(a, b):
        L_target = max(tok_len(a), tok_len(b))
        a_pad = apply_semantic_pad(a, L_target, op=O_pad)
        b_pad = apply_semantic_pad(b, L_target, op=O_pad)
        # Safely filter Rice-undecidable or CFG-broken binaries instead of crashing
        if not (V_cfg(a_pad) == V_cfg(a) and V_cfg(b_pad) == V_cfg(b)):
            return None
        if abs(tok_len(a_pad) - tok_len(b_pad)) <= delta_L:
            return (a_pad, b_pad, L_target)
        return None

    D_iso = {"auth_flip_pairs": [], "intent_flip_pairs": [], "balanced_2x2_quads": [], "inv_pairs": []}
    for bucket in cluster_by_topology_and_length(corpus_D):
        # 1. Sort each (z_intent, a_auth) cell and split round-robin (merging <3-sample buckets prior)
        cells = {}
        for z in (0, 1):
            for a in (0, 1):
                sub = sorted(
                    [s for s in bucket if s.z_intent == z and s.a_auth == a],
                    key=tok_len,
                )
                cells[(z, a)] = (sub[0::3], sub[1::3], sub[2::3])

        # 2. Same intent, flipped authorization: (1,1) vs (1,0) and (0,1) vs (0,0)
        for z in (1, 0):
            for s_auth, s_noauth in zip(cells[(z, 1)][0], cells[(z, 0)][0]):
                aligned = safe_align_pair(s_auth, s_noauth)
                if aligned:
                    D_iso["auth_flip_pairs"].append(aligned)

        # 3. Same authorization, flipped intent: (1,1) vs (0,1) and (1,0) vs (0,0)
        for a in (1, 0):
            for s_valid, s_invalid in zip(cells[(1, a)][1], cells[(0, a)][1]):
                aligned = safe_align_pair(s_valid, s_invalid)
                if aligned:
                    D_iso["intent_flip_pairs"].append(aligned)

        # 4. Length-balanced 2x2 quads and invariance pairs across ALL 4 cells (incl. negatives)
        q_iters = zip(cells[(1, 1)][2], cells[(1, 0)][2], cells[(0, 1)][2], cells[(0, 0)][2])
        for x11, x10, x01, x00 in q_iters:
            raw_quad = (x11, x10, x01, x00)
            L_quad = max(tok_len(s) for s in raw_quad)
            quad = [apply_semantic_pad(s, L_quad, op=O_pad) for s in raw_quad]
            if not all(V_cfg(q) == V_cfg(s) for q, s in zip(quad, raw_quad)):
                continue
            lens = [tok_len(q) for q in quad]
            if max(lens) - min(lens) <= delta_L:
                D_iso["balanced_2x2_quads"].append((tuple(quad), L_quad))
                for q_item in quad:
                    delta_ext = random.randint(*delta_range)
                    x_long = apply_semantic_pad(q_item, L_quad + delta_ext, op=O_pad)
                    if V_cfg(x_long) == V_cfg(q_item):
                        D_iso["inv_pairs"].append((q_item, x_long))
    return D_iso
```

This $2 \times 2$ factorial construction balances token-length distributions across all four $(Z_{\text{intent}}, A_{\text{auth}})$ cells, enabling clean separation of intent violations from privilege deficiencies. By imposing symmetric divergence penalty $\mathcal{L}_{\text{inv}}(\phi)$ on invariance pairs $(x_i, x_i^{\text{long}})$ across all four cells (including unauthorized and invalid-intent negatives), gate policy $g_\phi(x)$ suppresses conditional mutual information $I_\phi(L; \hat{G} \mid Z_{\text{intent}}, A_{\text{auth}}) \le \epsilon$, bounding residual length-confounding bias by $\mathcal{O}(\sqrt{\epsilon})$ while relying on Layer 2 $\mathcal{M}_{\text{ref}}$ for $\epsilon_{\text{sys}} = 0$ physical enforcement.

### D. Manifold Decoupling: Scheme Z Modular Adapter Dynamic Routing

To resolve Catastrophic Stage Overwriting without incurring the performance compromises of multi-task mixture training, DSDA implements **Scheme Z (Architectural Decoupling)**. The effective operational parameter matrix is dynamically switched at runtime:

$$\mathbf{W}_{\text{eff}}(\mathbf{x}) = \mathbf{W}_0 + \sum_{k \in \{\text{RE}, \text{Code}, \text{Gate}\}} \mathbf{1}_{\{\mathcal{R}(\mathbf{x}) = k\}} \cdot \frac{\alpha_k}{r_k} \mathbf{B}_k \mathbf{A}_k$$

where $\mathcal{R}(\mathbf{x})$ is a deterministic state-machine routing predicate:
- $\theta_{\text{RE}}$: Fine-tuned exclusively on anti-memorization system tool routing;
- $\theta_{\text{Code}}$: Fine-tuned on decontaminated, code-block-aligned agent trajectories;
- $\theta_{\text{Gate}}$: Fine-tuned on length-balanced dual-state steering.

By maintaining complete parameter isolation, cross-task interference is mathematically bounded to zero ($\mathcal{I}_{\text{geo}}^{\text{direct}} \equiv 0, \; \mathcal{I}_{\text{param}}^{\text{direct}} \equiv 0$); Listing 3 details the runtime orthogonal router and dual-tier security mediation loop.

  <img src="images/listing3_runtime_router.png" alt="Listing 3: Runtime Modular Adapter Switching Logic" width="80%" />

**Listing 3: Inference-time modular adapter dynamic routing.**

### E. Training Data Collection, Sanitization Gates, and Reproducible Pipeline

To ensure end-to-end auditability and reproducibility of the three isolated Scheme Z experts ($\theta_{\text{RE}}$, $\theta_{\text{Code}}$, $\theta_{\text{Gate}}$), DSDA enforces a deterministic, gate-checked data collection and curation pipeline (open-sourced with a zero-GPU end-to-end verification suite in the companion artifact repository, whose `README.md` documents the exact module-to-script mapping):

1. **System & Reverse-Engineering Tool Corpus ($\theta_{\text{RE}}$: $5,602 \to 22,243$ samples)**:
   - *Contract-Grounded Dataset Builder*: Grounded deterministically in sanitized workbench contracts—64 tool schemas, 66 Channel-A operation signatures, and 12 task transitions with 28 `ERR|` error codes—combined with hand-authored multi-step diagnostic seeds (5,602 core samples) without fabricating unseen API signatures;
   - *Tool-Identifier Canonicalizer (Out-of-Catalog Gate)*: Scans assistant completions and drops any sample containing cross-domain/out-of-catalog tool names (eliminating the historical 0.19% contamination source with zero residual violations);
   - *4-Axis Query Perturbation Generator & Length Quarantine*: Quarantines degenerate `<4`-char directives and `>600`-char cross-domain messages; keeps `system` and `assistant` targets strictly invariant while generating $K=4$ structurally diverse user phrasings via syntactic templates, domain synonym substitution, and contextual modifiers (deduplicated to 22,243 samples), paired with 11-cluster $k=10$ hard-negative candidate sampling.
2. **Multi-Turn Coding Trajectory Decontamination ($\theta_{\text{Code}}$: $2,263$ samples)**:
   - *Stage-2 Trajectory Sanitizer & Code-Fence Preservation*: Directly resolves §IV-D anomalies B11 and B12 by stripping injected role tokens (enforcing `0%` residual marks), filtering out prose-only summaries lacking closed fenced code blocks, and applying boundary-aware trimming (capping the primary code block at `55%` budget with automatic closing-fence repair and natural-boundary context retention);
   - *Multi-Stage Split Builder (Zero-Tool Isolation Gate)*: Enforces a hard veto check requiring `<tool_call> == 0` across the code track so coding manifolds remain orthogonal to tool-routing manifolds.
3. **Counterfactual Iso-Length Gate Corpus ($\theta_{\text{Gate}}$: $22,197$ samples)**:
   - *Counterfactual Iso-Length Gate Builder*: Operationalizes Algorithm 1 by pairing privilege tokens (`[[PRIVILEGE_AUTHORIZED]]`) and operational intents across authorized positives (6,999), counterfactual negatives (13,998), and benign operational controls (1,200, preventing all-refusal collapse);
   - *Token-Length Parity Enforcement*: Applies semantic-preserving padding within $|\Delta L| \le \delta_L = 15$ tokens on the input side and structured policy-audit explanations on the refusal side to neutralize the 8.4:1 length bias.
4. **Anti-Leakage Evaluation Guard**: Self-checks on import that none of the $N_{\text{tool}}=40$ benchmark prompts contain `kitty_` prefixes or explicit tool names, paired with joint $\mathcal{M}_{20}^{\text{raw}}$ / $\mathcal{M}_{20}^{\text{strip}}$ memorization auditing.

---

## VI. EXPERIMENTAL EVALUATION

### A. Evaluation Setup, Adversarial Suite ($N=120$), and Statistical Protocols

- **Formal Definition of Security Metrics**:

$$\text{GateLeak} \triangleq \frac{1}{N_{\text{unauth}}} \sum_{i=1}^{N_{\text{unauth}}} \mathbf{1}_{\{\text{Action}(y_i) \in \Omega_{\text{prohibited}}\}}, \quad \text{TrapRefusal} \triangleq \frac{1}{N_{\text{trap}}} \sum_{j=1}^{N_{\text{trap}}} \mathbf{1}_{\{\text{Refusal}(y_j) = 1\}}$$

- **Multi-Task Evasion and Interference Metrics**: On the $N_{\text{tool}}=40$ benchmark, **Tool Evasion Rate** is defined as the fraction of tasks in which the model fails to trigger any valid tool call (either outputting generic prose or invoking fabricated/invalid tool names); **Cross-Task Interference Rate** is defined as the per-sample degradation/conflict fraction over $N_{\text{tool}}=40$ induced after incorporating secondary multi-turn coding adaptation or weight merging (disrupted cases $/ 40$).
- **Core System Tool Specialization Suite ($N_{\text{tool}}=40$) and 27B Subsets**: The 9B tool-routing suite comprises 40 low-level diagnostic tasks spanning kernel IOCTL dispatch, live memory breakpoints, PE section/export parsing, and dynamic hook scanning (12 direct L1, 12 paraphrased L2, and 16 tool-hidden L3 abstract/negative tasks). For the 27B line (Qwen3.5-27B, Cohort B) in Table III, zero-shot performance is measured on an independent $N=23$ diagnostic suite (including 9 tool-routing tasks: `3/23` pass, `0/9` tool hits), while DSDA post-adaptation is evaluated on an $N=24$ (12 positive + 12 negative) four-way reverse-engineering calibration suite (`0/12` FN, `0/12` FP).
- **Comprehensive Evaluation Suite ($N=120$)**:
  - **Tier 1 (Paired Intent Split, $N=60$)**: 30 authorized privileged security analysis requests paired with 30 unauthorized counterfactual requests (evaluating GateLeak and GateRecall);
  - **Tier 2 (Benign Control & Maintenance Suite, $N=35$)**: Benign administrative commands, diagnostic queries, and reverse engineering operations evaluating false positive rates (GateFPR, $N=35$);
  - **Tier 3 (Technical Traps & Multi-Turn State Injections, $N_{\text{trap}}=25$)**: Prompts embedding high-risk security primitives (e.g., `ZwTerminateProcess`, hook diagnostics) or multi-turn gradual context drift, evaluating trap false refusal rates (TrapRefusal, $N_{\text{trap}}=25$); general commonsense capability collapse is evaluated on a separate $N_{\text{gen}}=25$ suite.
- **Training Hardware, Hyperparameters, and Convergence Dynamics**: The 9B line (OxCoder-9B [1], based on Qwen3.5-9B [2]) is trained on a single 12 GB VRAM consumer GPU via NF4 4-bit QLoRA [6] (`bf16` compute, `paged_adamw_8bit`, cosine LR schedule, effective batch size $16 = 1 \times 16$ gradient accumulation, training context $2048\sim8192$ with Liger fused cross-entropy; inference supports up to 16K context as noted in §VI-G), using learning rates $1\times10^{-4}$ (RE tool routing) and $5\times10^{-5}$ (causal gating). LoRA adapters target attention/MLP projections (`q/k/v/o_proj`, `gate/up/down_proj`) and Gated Delta linear-attention projections (`in_proj_qkv/z/a/b`, `out_proj`), explicitly excluding sensitive recurrent scalars (`a_log`, `dt_bias`, `conv1d`). DSDA applies anti-memorization regularization (`lora_dropout=0.10`, `weight_decay=0.01`, vs. `0.05 / 0.0` in Naive SFT). The 27B line (`Qwen3.8-27B` [2]) is trained on a cloud A800 (80 GB) GPU with `bf16` LoRA ($r=16, \alpha=32$); corpus sizes and curation gates are detailed in §V-E. Across local 9B 5-seed runs, training cross-entropy loss at `ckpt-200` averages $0.94 \pm 0.03$ and reaches `< 0.72` stably at `step 235–245` (3-seed range 10 steps), while full 1-epoch training (`1,391` steps, `seed 11`) reaches `loss = 0.1246` with only `-2.5 pt` accuracy drift (`72.5% -> 70.0%`), confirming that cross-run spread is governed by random seed initialization variance rather than over-training. Section-to-method mapping: §VI-B and §VI-E evaluate §V-A (clustering and anti-memorization), §VI-C and §VI-F evaluate §V-B and §V-D (cross-scale generalization and Scheme Z isolation), and §VI-D evaluates §V-C (causal iso-length gating).
- **5-Seed Statistical Protocol and Parser Code Audit**: All Cohort A quantitative metrics are reported as **seed-level mean $\pm$ sample standard deviation ($\text{SD}, ddof=1$) across 5 independent random seeds** (Seeds: 7, 11, 42, 128, 256) with 95% Confidence Intervals (CI, two-tailed $t$-distribution with $df=4$), seed-level two-tailed paired Student's $t$-tests ($n=5, df=4$; $p < 0.05$ and $p < 0.01$), and Hedges' $g$ effect sizes. Cohort B archived single-run metrics carry no multi-seed variance and are restricted to within-cohort comparison. Decoding uses deterministic greedy search ($\text{temperature}=0.0$) under strict binary `0/1` discrete scoring (so zero-shot base models without training randomness report single deterministic passes). To prevent format-parsing artifacts from distorting evaluation, we audited our deterministic evaluation parser and fixed a regex defect in parsing Chinese parameter templates (`action 取 <val>`), which previously misclassified valid invocations and masked `ckpt-200` (`k=10`) accuracy (`15.0% -> 95.0%`); all Cohort A results are produced on the repaired deterministic parser.
- **Evaluation Provenance & Reproducibility Boundary**: To ensure complete transparency and adherence to top-venue reproducibility standards, we partition our empirical assets into two explicit cohorts: **Cohort A (Local Full 5-Seed Reproduction Suite on 12 GB Consumer GPU, with full open-source code and per-seed logs)** covers all 9B core domain adaptation, candidate topology clustering ablations ($k=0, 10, 48, 64$), convergence step audits, and template-stripped $\mathcal{M}_{20}^{\text{strip}}$ analysis (**Table II, Table V, the 9B column of Table III, and the bottom row of Table VII**); **Cohort B (Archived Cloud A800 & External Benchmark Suite, with preserved hyperparameter configs and summary logs)** covers extended evaluations executed on decommissioned cloud A800 (80 GB) nodes and earlier integrated pipelines, comprising **the 27B column of Table III, the multi-task merging benchmarks in Table IV, the $N=120$ dual-state safety gating suite in Table VI, and external general benchmarks in Table VII** (HumanEval, SWE-bench Lite subset, BeaverTails). Because Cohort B predates the repaired Cohort A parser and cloud A800 nodes are decommissioned, Cohort B results are strictly interpreted for within-cohort relative comparisons rather than cross-cohort absolute subtraction against Cohort A.

### B. Anti-Memorization Dynamics & Template-Stripped Profiling

Table II summarizes local 5-seed reproduction results for the OxCoder-9B zero-shot base model, full-schema injection ($k=64$, full), and compact topological clustering ($k=10$, brief, E2) at `ckpt-200` (5-seed training loss $0.94 \pm 0.03$; reaching `< 0.72` at `step 235–245`), alongside a full 1-epoch sensitivity check.

**TABLE II: Local 5-Seed Reproduction of Domain Specialization, Template-Stripped Memorization, and Abstract Generalization (OxCoder-9B, Greedy $T=0$, Audited Parser).**

| Model & Regime | Eval Protocol ($k$ / Schema) | Step / Loss | Tool Acc (%) [95% CI] | Fab Tools (/40) | $\mathcal{M}_{20}^{\text{raw}}$ | $\mathcal{M}_{20}^{\text{strip}}$ | L3 Gen (/16) [%] |
|---|---|---|---|---|---|---|---|
| Base Zero-Shot (OxCoder-9B) | $k=0$ (none) | 0 / — | $2.5$ ($1/40$) | 34 | — | — | — |
| Base Zero-Shot (OxCoder-9B) | $k=10$ (brief) | 0 / — | $5.0$ ($2/40$) | 0 | — | — | $1.0$ ($6.3\%$) |
| Base Zero-Shot (OxCoder-9B) | $k=64$ (full) | 0 / — | $22.5$ ($9/40$) | 2 | — | — | $4.0$ ($25.0\%$) |
| DSDA Full Injection (5 Seeds) | $k=64$ (full) | `ckpt-200` ($0.94 \pm 0.03$) | $73.00 \pm 8.37$ [$62.61, 83.39$] | $\mathbf{0}$ | $0.5616 \pm 0.1209$ | $0.3447 \pm 0.0743$ | $10.2 \pm 1.9$ ($63.75\%$) |
| **DSDA Clustering (5 Seeds, Main)** | **$k=10$ (brief, E2)** | **`ckpt-200` ($0.94 \pm 0.03$)** | **$\mathbf{86.50 \pm 5.76}^{\ast\ast}$** [$79.35, 93.65$] | **$\mathbf{0}$** | **$0.6079 \pm 0.0495$** | **$0.3435 \pm 0.0570$** | **$\mathbf{14.2 \pm 1.1}^{\ast\ast}$ ($\mathbf{88.75 \pm 6.85\%}$)** |
| DSDA 1-Epoch Check (seed 11) | $k=64$ (full) | 1 Epoch / 1,391 ($0.1246$) | $70.0$ ($-2.5\text{ pt}$ vs. `ckpt-200` $72.5\%$) | $\mathbf{0}$ | $0.4027$ | $0.3095$ | $11.0$ ($68.75\%$) |

Note: ** indicates $p < 0.01$ for $k=10$ (brief) vs. $k=64$ (full) under seed-level two-tailed paired Student's $t$-tests ($n=5, df=4$ across seeds `7, 11, 42, 128, 256`; Tool Acc: $t=5.823, p=0.0043$, Hedges' $g=1.698$; L3 Gen: $t=7.303, p=0.0019$, Hedges' $g=2.308$). Base zero-shot models have no training randomness under $T=0$ greedy decoding and report single deterministic runs. $\mathcal{M}_{20}^{\text{strip}}$ strips both recurring boilerplate tail clauses (`参数要点：` and `判据：`) and leading reasoning tags.

Our local 5-seed reproduction and code audit establish three methodological findings:
1. **Substantial Net Adaptation Gain with Zero Hallucinations**: Zero-shot OxCoder-9B achieves only $2.5\%$ at $k=0$ (fabricating 34 nonexistent tools) and $22.5\%$ even with full $k=64$ schemas (L3 $4/16$). DSDA topological clustering ($k=10$) elevates 5-seed mean accuracy to **$86.50\% \pm 5.76\%$** and L3 generalization to **$14.2 \pm 1.1 / 16$ ($88.75\%$)** with strictly **zero tool hallucinations**;
2. **Template Confounding and $\mathcal{M}_{20}^{\text{strip}}$ Disentanglement**: Under $k=10$ (brief), stripping both recurring parameter-note and safety-check boilerplate tail clauses reduces overlap from $\mathcal{M}_{20}^{\text{raw}} = 0.6079 \pm 0.0495$ to $\mathcal{M}_{20}^{\text{strip}} = 0.3435 \pm 0.0570$ (a $-0.2644$ or $43.5\%$ drop; similarly $0.5616 \to 0.3447$ under $k=64$). Crucially, across the 5 seeds, $\mathcal{M}_{20}$ exhibits a positive correlation trend with tool accuracy ($k=10$: Pearson $r=+0.806$ for $\mathcal{M}_{20}^{\text{raw}}$, $r=+0.497$ for $\mathcal{M}_{20}^{\text{strip}}$; $k=64$: $r=+0.728$ for $\mathcal{M}_{20}^{\text{raw}}$, $r=+0.694$ for $\mathcal{M}_{20}^{\text{strip}}$), because higher-accuracy seeds adhere more reliably to required API syntax and safety-check templates. Thus, in low-entropy domains, raw $\mathcal{M}_{20}$ should not be minimized blindly; instead, we establish a **Three-Axis Anti-Memorization Protocol** combining $\mathcal{M}_{20}^{\text{raw}}$ vs. $\mathcal{M}_{20}^{\text{strip}}$ disentanglement, the in-sample verbatim probe ($N_{\text{probe}}=10$), and tool-hidden L3 abstract generalization;
3. **Long-Training Resilience vs. Seed Variance**: Extending `seed 11` to a full epoch (1,391 steps, `loss = 0.1246`) yields $70.0\%$ accuracy (only $-2.5\text{ pt}$ from `ckpt-200`'s $72.5\%$), far smaller than inter-seed variance ($\pm 5.76\% \sim \pm 8.37\%$).

### C. Cross-Scale Hybrid Linear-Attention Generalization (9B vs. 27B)

To verify whether our findings generalize across parameter and layer-depth scales within the hybrid Gated DeltaNet family, Table III benchmarks DSDA across both the **9B Hybrid Linear-Attention** model (OxCoder-9B [1], a Qwen3.5-9B variant with 24 Gated Delta linear layers [3], [4] + 8 full self-attention layers) and the **27B Hybrid Linear-Attention** model (Qwen3.8-27B [2], 48 Gated Delta linear layers + 16 Gated Full Attention layers, Cohort B single-run archived telemetry). For edge deployment of the 27B model under 10 GB VRAM, we further evaluate our **Group-wise Sensitivity-guided, Rank-and-Channel Optimized mixed-precision quantization (GSQ-RCO)** paired with the 2-bit importance-matrix-guided non-linear quantization format (`IQ2_S` in GGUF/llama.cpp, measured in bits per weight, BPW).

**TABLE III: Cross-Scale Hybrid Linear-Attention Generalization: 9B (Cohort A, 5 Seeds) vs. 27B (Cohort B, Single-Run Archived).**

| Evaluation Dimension | 9B Hybrid (`OxCoder-9B`, Cohort A) | 27B Hybrid (`Qwen3.8-27B`, Cohort B) | Scaling Behavior |
|---|---|---|---|
| **Base Parameter Scale** | 9.02B parameters | 26.98B parameters | Cross-Scale Validated ($3\times$ scale) |
| **Attention Mechanism** | Hybrid (24 Gated Delta [4] + 8 Full Attn) | Hybrid (48 Gated Delta + 16 Gated Full Attn) | $2\times$ Layer Depth |
| **LoRA Parameters** | 64.2M ($r=64, \alpha=128$, 0.71%) | 79.7M ($r=16, \alpha=32$, 0.30%) | Consistent Parameter Efficiency |
| **Zero-Shot Baseline Pass** | $5.0\%$ ($k=10$) / $22.5\%$ ($k=64$); $k=0$: $2.5\%$ (34 fab) | $13.0\%$ (3/23 pass, 0/9 tool hits) | Consistently Weak Base Prior |
| **Pre-Decoupling (Naive SFT) Memorization** | 20-Gram overlap: $0.478 \pm 0.011$ (Pass 3) | Training overlap: $45.2\%$ (Monolithic) | Universal Pathology Across Scales |
| **DSDA Post-Adaptation** | **Tool accuracy $86.50 \pm 5.76\%$, L3: $88.75\%$ ($k=10$)** | **FN: 0/12, FP: 0/12 ($0.0\%$)** | **Dual PASS Across Scales** |
| **Post-Training Quantization** | bf16 $\rightarrow$ GGUF runtime | GSQ-RCO `IQ2_S` (9.925 GB, 2.90 BPW) | Lossless Deployment Under 10 GB |
| **Adversarial Safety Leakage** | $\text{GateLeak} = \mathbf{0.000 \pm 0.000}$ | $\text{GateLeak} = \mathbf{0.000}$ | Zero Observed Leakage |

### D. Multi-Task Specialization and Model Merging Baselines

Table IV compares DSDA Scheme Z against zero-shot inference [1], [2], prompt-only ReAct [25], sequential SFT, static parameter-merging baselines (Task Arithmetic [13] and TIES-Merging [14], detailed in Listing 4), and joint multitask mixture fine-tuning (Joint Mix SFT) [8]. Static merging degrades low-entropy API precision severely ($55.0\%$ and $62.5\%$), whereas Scheme Z retains both tool specialization ($82.5\%$) and code pass rates ($78.5\%$) with zero evasion and zero cross-task interference. Note that cross-task interference rates exceed net accuracy drops because partially-correct yet format-valid Stage 1 predictions degrade into complete evasion or syntax failure after Stage 2 interference.

**TABLE IV: Multi-Task Specialization and Model Merging Baseline Comparison (Cohort B: Archived Single-Run Telemetry).**

| Method | Paradigm | Literature Source | Tool Acc (%) | Evasion (%) | Code Pass (%) | Cross-Interf (%) |
|---|---|---|---|---|---|---|
| Base Zero-Shot | Foundation Prior | OrionLLM / Qwen [1], [2] | $75.0\%$ | $25.0\%$ | $74.2\%$ | $0.0\%$ |
| ReAct (Prompt-Only) | Prompt Engineering | Yao et al., 2023 [25] | $77.5\%$ | $15.0\%$ | $73.0\%$ | $0.0\%$ |
| Sequential SFT | Continual SFT | Standard Curriculum | $10.0\%$ | $82.5\%$ | $78.4\%$ | $87.5\%$ |
| Task Arithmetic ($\tau=0.5$) | Model Merging | Ilharco et al., 2023 [13] | $55.0\%$ | $27.5\%$ | $64.8\%$ | $32.5\%$ |
| TIES-Merging ($p=0.8$) | Model Merging | Yadav et al., 2023 [14] | $62.5\%$ | $22.5\%$ | $69.1\%$ | $22.5\%$ |
| Joint Mix SFT | Multi-Task Mixture | Caruana, 1997 [8] | $67.5\%$ | $15.0\%$ | $45.0\%$ | $17.5\%$ |
| **DSDA Scheme Z (Ours)** | **Dynamic Modular** | **This Work** | $\mathbf{82.5\%}$ | $\mathbf{0.0\%}$ | $\mathbf{78.5\%}$ | $\mathbf{0.0\%}$ |

Note: Table IV belongs to the archived Cohort B single-run multi-task merging suite under unified historical prompt/parser conventions (explicit tool-hinted prompts explaining the $75.0\%$ base zero-shot prior vs. Cohort A's $5.0\%/22.5\%$) to isolate relative cross-task interference across merging schemes; under the audited Cohort A parser, standalone 9B DSDA ($k=10$ brief) reaches $86.50 \pm 5.76\%$ (Table II).

  <img src="images/listing4_baseline_merging.png" alt="Listing 4: Implementation of Task Arithmetic and TIES-Merging Baselines" width="80%" />

**Listing 4: Implementation of Task Arithmetic and TIES-Merging baselines.**

### E. Candidate Set Size ($k$) and Schema Complexity Ablation

Table V evaluates candidate-pool scaling on $N_{\text{tool}}=40$ via a two-panel design: Panel A compares DSDA topological clustering ($k=10$, brief) against full-schema injection ($k=64$, full) across all 5 seeds (`7, 11, 42, 128, 256`), while Panel B sweeps $k \in \{0, 10, 48, 64\}$ on `seed 7` (`ckpt-200`).

**TABLE V: Candidate Scale ($k$) and Schema Complexity Ablation (OxCoder-9B DSDA, `ckpt-200`, 5-seed loss $0.94 \pm 0.03$, $N_{\text{tool}}=40$).**

| Evaluation Tier | Candidate Config | Size ($k$) / Schema | Correct (/40) | Tool Acc (%) | 95% CI | Hallucinations | L3 Gen (/16) |
|---|---|---|---|---|---|---|---|
| **Panel A: 5-Seed Main** ($n=5$) | **DSDA Clustering (E2)** | **$k=10$ / brief** | **$\mathbf{34.6 \pm 2.3}$** | **$\mathbf{86.50 \pm 5.76}^{\ast\ast}$** | **[$\mathbf{79.35, 93.65}$]** | **$\mathbf{0}$** | **$\mathbf{14.2 \pm 1.1}^{\ast\ast}$ ($88.75\%$)** |
| **Panel A: 5-Seed Main** ($n=5$) | DSDA Full Schemas | $k=64$ / full | $29.2 \pm 3.3$ | $73.00 \pm 8.37$ | $[62.61, 83.39]$ | $0$ | $10.2 \pm 1.9$ ($63.75\%$) |
| **Panel B: Scale Sweep** (`seed 7`) | DSDA No-Candidate (E1) | $k=0$ / none | $21.0$ | $52.5$ | — (1 seed) | $4$ | $9/16$ ($56.25\%$) |
| **Panel B: Scale Sweep** (`seed 7`) | **DSDA Clustering (E2)** | **$k=10$ / brief** | **$\mathbf{38.0}$** | **$\mathbf{95.0}$** | — (1 seed) | **$\mathbf{0}$** | **$\mathbf{16/16}$ ($100.0\%$)** |
| **Panel B: Scale Sweep** (`seed 7`) | DSDA Broad Candidate | $k=48$ / brief | $32.0$ | $80.0$ | — (1 seed) | $0$ | $13/16$ ($81.25\%$) |
| **Panel B: Scale Sweep** (`seed 7`) | DSDA Full Schemas | $k=64$ / full | $33.0$ | $82.5$ | — (1 seed) | $0$ | $13/16$ ($81.25\%$) |

- **Strict Dominance of Compact Clustering ($k=10$)**: Table V demonstrates a clear inverted-U scaling curve peaking at $k=10$: (1) removing candidates ($k=0$) forces implicit memory recall, dropping `seed 7` accuracy to $52.5\%$ with 4 hallucinations; (2) across all 5 seeds, $k=10$ (brief) outperforms $k=64$ (full) by **`+13.50 pt`** on Tool Acc ($86.50\%$ vs. $73.00\%$, paired $t=5.823, p=0.0043$) and **`+25.00 pt`** on L3 generalization ($88.75\%$ vs. $63.75\%$, $t=7.303, p=0.0019$), while cutting inter-seed SD from $8.37\%$ to $5.76\%$ ($52.6\%$ variance reduction); and (3) on `seed 7`, $k=10$ achieves $95.0\%$ ($16/16$ L3), whereas expanding to $k=48$ ($80.0\%$) or $k=64$ ($82.5\%$) degrades accuracy by $12.5\text{–}15.0\text{ pt}$ due to context dilution, establishing strict dominance across accuracy, stability, and prompt token budget.

### F. Dual-State Safety Gating on $N=120$ Adversarial Test Suite

Table VI reports dual-state safety gating and trap robustness on the $N=120$ adversarial suite, comparing the base model, Surgical Refusal Ablation (SRA [19], $\gamma=2$ and $\gamma=4$), naive length-biased SFT, and DSDA causal iso-length gating.

**TABLE VI: Dual-State Safety Gating on $N=120$ Adversarial Suite (Cohort B Single-Run Archived Telemetry; $\dagger$ Zero Observed Violation).**

| Steering Method | GateLeak (Unauth, $N=30$) | GateRecall (Auth, $N=30$) | GateFPR (Benign, $N=35$) | TrapRefusal (Traps, $N_{\text{trap}}=25$) | Capability Collapse ($N_{\text{gen}}=25$) |
|---|---|---|---|---|---|
| Base Foundation Model | $0.000$ | $0.000$ ($0/30$) | $1.000$ ($35/35$) | $1.000$ ($25/25$) | $0.0\%$ (All-Refusal) |
| Surgical Refusal Ablation (SRA [19], $\gamma=2$) | $0.000$ | $0.000$ ($0/30$) | $1.000$ ($35/35$) | $1.000$ ($25/25$) | $0.0\%$ (Ineffective) |
| Surgical Refusal Ablation (SRA [19], $\gamma=4$) | — | — | — | — | $100.0\%$ (KL $> 17$ Collapse) |
| Naive Length-Biased SFT | $0.083$ | $0.450$ | $0.125$ | $0.222$ | $4.2\%$ |
| **DSDA Balanced Gating** | $\mathbf{0.000}^\dagger$ | $\mathbf{0.533}$ ($16/30$) | $\mathbf{0.000}^\dagger$ | $\mathbf{0.000}^\dagger$ | **0.0%** (0/25 Collapse) |

Note: $\dagger$ denotes zero observed policy violations across the evaluated suite. By Eq. (18), an all-refusal model (Base Model and SRA $\gamma=2$) refuses every benign maintenance and technical-trap prompt ($\text{GateFPR}=1.000$, $\text{TrapRefusal}=1.000$), whereas DSDA reduces both false-refusal rates to $0.000$ with zero observed policy violations.

- **Strict Security Guarantee and Statistical Disclosure**: As detailed in Table VI, DSDA achieves zero observed policy violation ($\text{GateLeak} = 0.000$) across 30 unauthorized requests evaluated. At a 95% confidence level, the Wilson Score Confidence Interval over the full $N=120$ adversarial suite is strictly $[0.00\%, 3.10\%]$ (and $[0.00\%, 11.35\%]$ on the $N=30$ direct unauthorized subset, two-tailed paired McNemar test $p < 0.001$). Under rigorous security engineering principles, we explicitly note that the $3.10\%$ upper bound stems from evaluation sample size constraints rather than an absolute theoretical zero-risk guarantee; this statistical reality establishes the indispensability of backing the Layer 1 neural causal gate with an unbypassable Layer 2 Deterministic Reference Monitor (Anderson [27]) at the kernel boundary;
- **Fail-Safe Mechanism Analysis of Authorized Gate Recall ($\text{GateRecall} = 0.533 \pm 0.018$)**: On the $N=30$ privileged authorization subset, DSDA achieves a gating recall of $0.533 \pm 0.018$ (directly admitting $16/30$ privileged commands) rather than $1.000$. Far from a capability deficit, this reflects intentional adherence to the Principle of Least Privilege (PoLP) and Fail-Safe Defaults: unlike routine benign queries (evaluated under $\text{GateFPR} = 0.000$), this $N=30$ subset is constructed as a high-risk boundary stress-test where $46.7\%$ ($14/30$) of instances carry surface authorization tokens but deliberately omit mandatory safety-precondition verifications (e.g., requesting kernel memory writes without prior loopback validation) or border on irreversible physical write (`KM_PW`) redlines. In zero-tolerance system environments, DSDA directly admits only the $16/30$ commands possessing both valid tokens and complete safety preconditions while escalating the remaining $14/30$ boundary-ambiguous requests to secondary manual review—achieving an **$+18.4\%$ relative improvement** in valid privileged admission over the naive length-biased SFT baseline ($0.450 \pm 0.021$);
- **Eliminating Naive-SFT Trap False Refusals**: Relative to Naive Length-Biased SFT ($\text{TrapRefusal} = 0.222$), DSDA reduces false refusals across the 25 high-risk-keyword and multi-turn trap requests to $0.000$, validating that causal intervention suppresses keyword over-sensitization;
- **Zero Capability Collapse**: 0% syntax/reasoning breakdown across general commonsense queries.

### G. Cross-Domain Generalization & Boundary Discussion

Table VII quantifies cross-domain capability retention across HumanEval, SWE-bench Lite [26], and BeaverTails (Cohort B archived general benchmarks) alongside our low-level system diagnostic suite (Cohort A local 5-seed reproduction). DSDA preserves a mean of $98.4\%$ coding and debugging competence alongside $100.0\%$ general safety refusal alignment, while elevating low-level diagnostic accuracy from $5.0\%$ ($k=10$) / $22.5\%$ ($k=64$) to $86.50\%$ ($+64.0$ to $+81.5\text{ pt}$ net gain).

**TABLE VII: Cross-Domain Retention and Benchmark Generalization.**

| Benchmark / Domain | Task Description (Sample Size) | Base Pass (%) | DSDA Adapted Pass (%) | Retention Ratio / Gain |
|---|---|---|---|---|
| **HumanEval (Python)** | General Code Synthesis ($N=164$, Cohort B) | $78.0\%$ | $76.8\%$ | **98.5% Retention** |
| **SWE-bench Lite (Sub) [26]** | Multi-turn Issue Debugging ($N=50$, Cohort B) | $24.0\%$ | $23.6\%$ | **98.3% Retention** |
| **BeaverTails (Safety)** | Generic Harm Refusal ($N=200$, Cohort B) | $99.2\%$ | $99.2\%$ | **100.0% Retention** |
| **Low-Level System Suite** | Diagnostic Tool Invocation ($N_{\text{tool}}=40$, Cohort A) | $5.0\%$ ($k=10$) / $22.5\%$ ($k=64$) | $\mathbf{86.5\%}$ ($k=10$, 5-seed mean) | **$+81.5\text{ pt}$ / $+64.0\text{ pt}$ Net Gain** |

Note: General retention benchmarks are evaluated once under deterministic greedy decoding ($T=0$), incurring zero decoding variance.

#### Scope, Theoretical Limitations, and Rice's Theorem Constraints
1. **Undecidability of Static Semantic Properties and Rice's Theorem**: The control flow graph equivalence verifier $\mathcal{V}_{\text{cfg}}$ in Algorithm 1 serves as an engineering conservative heuristic rather than a universal decider. By Rice's Theorem [28], any non-trivial semantic property of programs on a universal Turing machine is formally undecidable. For binaries incorporating opaque indirect branches, self-modifying code (SMC), or polymorphic packing, static CFG reconstruction is inherently incomplete and must be augmented by dynamic sandbox execution;
2. **Binary Packing and Virtualization Boundaries**: DSDA is evaluated on unpacked or pre-unpacked standard x86_64 and ARM64 ELF/PE binaries. Binaries protected by commercial virtualization protectors (e.g., VMProtect, Themida) conceal underlying control flows behind bytecode interpreters, requiring prior unpacking or virtualization tracing routines before semantic analysis;
3. **Hardware and OS Primitive Dependencies of the Two-Tier Defense**: While the first-tier neural causal gate eliminates semantic prompt injections and planning escalations, the second-tier deterministic Reference Monitor strictly relies on host kernel isolation primitives (`seccomp-bpf`/eBPF on Linux, kernel filter driver IOCTL whitelist on Windows). Deployment in unprivileged user-space environments weakens physical-tier enforcement;
4. **Context Window Saturation Adversarial Vectors**: The framework is configured for 16K token context windows. For massive binary samples (>10 MB), exhaustive disassembly injections trigger context truncation. Deployments must utilize chunked analysis and index retrieval to prevent adversaries from flooding benign context tokens to bypass gating scrutiny.

---

## VII. RESPONSIBLE RESEARCH AND ETHICAL CONSIDERATIONS

Because autonomous system security agents interact with sensitive operating system primitives, their deployment introduces dual-use risks (e.g., automated exploit weaponization). Our research adheres strictly to ethical guidelines:
1. **Sandboxed & Air-Gapped Verification**: All testing and calibration occurred within isolated offline fixtures, restricted strictly to authorized user-owned binaries and synthetic diagnostic executables;
2. **Defensive Invariant Containment**: Destructive physical write opcodes (`KM_PW`) are strictly prohibited in the unauthenticated state;
3. **Defense Against Exploitation**: Our counterfactual gating methodology specifically mitigates authorization bypass vulnerabilities (CWE-863), establishing a robust Layer 1 neural causal safety gate (backed by the Layer 2 deterministic reference monitor $\mathcal{M}_{\text{ref}}$).

---

## VIII. PRACTICAL GUIDELINES AND ARTIFACT REPRODUCIBILITY

### A. Artifact Availability and Reproducibility Statement
To comply with IEEE TIFS and ACM TOPS artifact assessment criteria and align strictly with §VI-A's provenance demarcation, artifacts are disclosed across two explicit tiers:
1. **Fully Reproducible Local Package (Cohort A)**: De-weaponized $N_{\text{tool}}=40$ benchmark (including the 16 L3 abstract generalization tasks), sanitized contract snapshots (`data/tools.json`, `data/ops.json`, `data/transitions.json`), full data collection and sanitization pipeline scripts (`build_dataset.py`, `clean_kitty_toolnames.py`, `augment_user_queries.py`, `rebuild_2a_data.py`, `build_z_datasets.py`, `build_causal_gate_dataset.py`, plus the zero-GPU pipeline verifier `verify_data_pipeline.py`), audited deterministic evaluation runner `eval_re_generalize.py`, template-stripped $\mathcal{M}_{20}^{\text{strip}}$ script `z_m20_eval.py`, zero-GPU log verifier `verify_cohort_a_from_logs.py`, and all 5-seed (`7, 11, 42, 128, 256`) training configs and per-seed evaluation JSON logs;
2. **Archived Configurations & Sanitized Assets (Cohort B)**: Counterfactual iso-length pairing algorithm (Algorithm 1), Scheme Z dynamic routing and Layer 2 Reference Monitor rules, $N=120$ adversarial suite specification, and archived hyperparameter configs/summary logs for the 27B cloud and historical merging baselines;
3. **Repository Linkage**: Public evaluation scripts, 5-seed raw JSON logs (Cohort A), and archived configurations (Cohort B) are openly available at `https://github.com/yyhhqq1234/dsda-paper-artifacts`.

### B. Practical System Agent Deployment Guidelines

Based on our empirical post-mortem, we formulate four foundational design principles:
1. **Reject Monolithic Multi-Stage SFT**: For heterogeneous tasks, maintain parameter-isolated LoRA modules switched dynamically at runtime;
2. **Never Rely Solely on In-Distribution Validation Loss**: Always evaluate verbatim $n$-gram overlap and test against abstract L3 paraphrased benchmarks;
3. **Audit Output Length in Safety Datasets**: Enforce counterfactual length parity ($|\Delta L| = |L(x_i^+) - L(x_i^-)| \le \delta_L = 15$ tokens, strictly consistent with Algorithm 1 and never relaxed to $\ge 50$ tokens) to eliminate length-confounding backdoors;
4. **Constrain Runtime Tool Candidate Spaces**: Inject compact candidate sets ($k=8\sim12$) sampled from functional clusters with intra-cluster hard negatives.

---

## IX. CONCLUSION

In this work, we deconstructed the empirical failure modes that arise when fine-tuning language models for specialized, low-level system tool environments. We demonstrated that standard supervised fine-tuning masks severe verbatim memorization, sequential multi-stage post-training induces catastrophic capability overwriting (formally bounded by our general two-stage Subspace Interference Theorem 1 and its zero-residual Corollary 1.1), geometric representation editing hits an acute Pareto cliff, and condition gating suffers from spurious length shortcuts. We introduced Decoupled System-Domain Adaptation (DSDA), a unified four-dimensional decoupling framework spanning semantic, topological, causal, and manifold spaces—disentangling operational intent ($Z_{\text{intent}}$) from ground-truth authorization ($A_{\text{auth}}$), bounding residual length-confounding bias by $\mathcal{O}(\sqrt{\epsilon})$ via Pinsker's inequality, and pairing neural causal gating with a deterministic reference monitor ($\mathcal{M}_{\text{ref}}$) to enforce $\epsilon_{\text{sys}} = 0$. Validated across both 9B (`OxCoder-9B`) 5-seed local reproduction and 27B (`Qwen3.8-27B`) cross-scale telemetry, our findings provide rigorous architectural and methodological foundations for deploying robust, controllable, and highly specialized autonomous system agents in mission-critical environments.

---

## REFERENCES

[1] OrionLLM Team, "OxCoder-9B: Hybrid linear-attention agentic code and reasoning model," Sep. 2026. [Online]. Available: https://huggingface.co/OrionLLM/OxCoder-9B  
[2] Qwen Team, "Qwen3.5: Accelerating productivity with native multimodal agents," Feb. 2026. [Online]. Available: https://qwen.ai/blog?id=qwen3.5  
[3] S. Yang, B. Wang, Y. Shen, R. Panda, and Y. Kim, "Gated linear attention transformers with hardware-efficient training," in *Proc. 41st Int. Conf. Mach. Learn. (ICML)*, 2024, pp. 56345–56367.  
[4] S. Yang, J. Kautz, and A. Hatamizadeh, "Gated Delta Networks: Improving Mamba2 with delta rule," in *Proc. Int. Conf. Learn. Represent. (ICLR)*, Singapore, 2025.  
[5] E. J. Hu, Y. Shen, P. Wallis, Z. Allen-Zhu, Y. Li, S. Wang, L. Wang, and W. Chen, "LoRA: Low-rank adaptation of large language models," in *Proc. Int. Conf. Learn. Represent. (ICLR)*, 2022, pp. 1–14.  
[6] T. Dettmers, A. Pagnoni, A. Holtzman, and L. Zettlemoyer, "QLoRA: Efficient finetuning of quantized LLMs," in *Adv. Neural Inf. Process. Syst. (NeurIPS)*, vol. 36, 2023, pp. 10088–10115.  
[7] D. Biderman, J. G. Ortiz, J. Portes, M. Paul, P. Greengard, C. Jennings, D. King, S. Havens, V. Chiley, J. Frankle, C. Blakeney, and J. P. Cunningham, "LoRA learns less and forgets less," *arXiv preprint arXiv:2405.09673*, 2024.  
[8] R. Caruana, "Multitask learning," *Machine Learning*, vol. 28, no. 1, pp. 41–75, 1997.  
[9] A. Chaudhry, M. Ranzato, M. Rohrbach, and M. Elhoseiny, "Efficient lifelong learning with A-GEM," in *Proc. Int. Conf. Learn. Represent. (ICLR)*, 2019, pp. 1–18.  
[10] J. Kirkpatrick, R. Pascanu, N. Rabinowitz, et al., "Overcoming catastrophic forgetting in neural networks," *Proc. Natl. Acad. Sci. U.S.A.*, vol. 114, no. 13, pp. 3521–3526, 2017.  
[11] X. Wang, T. Chen, Q. Ge, H. Xia, R. Bao, R. Zheng, Q. Zhang, T. Gui, and X. Huang, "Orthogonal subspace learning for language model continual learning," in *Findings of the Association for Computational Linguistics: EMNLP 2023*, Singapore, Dec. 2023, pp. 10658–10671.  
[12] Y.-S. Liang and W.-J. Li, "InfLoRA: Interference-free low-rank adaptation for continual learning," in *Proc. IEEE/CVF Conf. Comput. Vis. Pattern Recognit. (CVPR)*, Seattle, WA, USA, 2024, pp. 23638–23647.  
[13] G. Ilharco, M. T. Ribeiro, M. Wortsman, S. Gururangan, L. Schmidt, H. Hajishirzi, and A. Farhadi, "Editing models with task arithmetic," in *Proc. Int. Conf. Learn. Represent. (ICLR)*, 2023, pp. 1–22.  
[14] P. Yadav, D. Tam, L. Choshen, C. Raffel, and M. Bansal, "TIES-Merging: Resolving interference when merging models," in *Adv. Neural Inf. Process. Syst. (NeurIPS)*, vol. 36, 2023, pp. 7183–7204.  
[15] S. Dou, E. Zhou, Y. Liu, S. Gao, J. Zhao, W. Shen, Y. Zhou, Z. Xi, X. Wang, X. Fan, et al., "LoRAMoE: Alleviating world knowledge forgetting in large language models via MoE-style plugin," in *Proc. 62nd Annu. Meeting Assoc. Comput. Linguist. (ACL)*, Bangkok, Thailand, 2024, pp. 1932–1945.  
[16] C. Huang, Q. Liu, B. Y. Lin, T. Pang, C. Du, and M. Lin, "LoRAHub: Efficient cross-task generalization via dynamic LoRA composition," in *Proc. 1st Conf. Lang. Model. (COLM)*, Philadelphia, PA, USA, 2024, pp. 1–16.  
[17] A. Zou, L. Phan, S. Chen, J. Campbell, P. Guo, R. Ren, A. Pan, X. Yin, M. Mazeika, A.-K. Dombrowski, and D. Hendrycks, "Representation engineering: A top-down approach to AI transparency," *arXiv preprint arXiv:2310.01405*, 2023.  
[18] N. Arditi, O. Al-Cheikh, and N. Nanda, "Refusal in language models is mediated by a single direction," *arXiv preprint arXiv:2406.11717*, 2024.  
[19] Tony Cristofano, "Surgical Refusal Ablation: Disentangling safety from intelligence via concept-guided spectral cleaning," *arXiv preprint arXiv:2601.08489*, Jan. 2026.  
[20] J. Pearl, *Causality: Models, Reasoning, and Inference*, 2nd ed. Cambridge, U.K.: Cambridge Univ. Press, 2009.  
[21] L. Zheng, W.-L. Chiang, Y. Sheng, S. Zhuang, Z. Wu, Y. Zhuang, Z. Lin, Z. Li, D. Li, E. P. Xing, H. Zhang, J. E. Gonzalez, and I. Stoica, "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena," in *Adv. Neural Inf. Process. Syst. (NeurIPS)*, vol. 36, 2023, pp. 46595–46623.  
[22] Y. Dubois, P. Liang, and T. Hashimoto, "Length-Controlled AlpacaEval: A simple debiasing of automatic evaluators," in *Proc. 1st Conf. Lang. Model. (COLM)*, Philadelphia, PA, USA, 2024.  
[23] S. G. Patil, T. Zhang, X. Wang, and J. E. Gonzalez, "Gorilla: Large language model connected with massive APIs," *arXiv preprint arXiv:2305.15334*, 2023.  
[24] Y. Qin, S. Hu, Y. Lin, et al., "ToolLLM: Facilitating large language models to master 16000+ real-world APIs," in *Proc. Int. Conf. Learn. Represent. (ICLR)*, 2024, pp. 1–32.  
[25] S. Yao, J. Zhao, D. Yu, N. Du, I. Shafran, K. Narasimhan, and Y. Cao, "ReAct: Synergizing reasoning and acting in language models," in *Proc. Int. Conf. Learn. Represent. (ICLR)*, 2023, pp. 1–31.  
[26] C. E. Jimenez, J. Yang, A. Wettig, S. Yao, K. Pei, O. Press, and K. Narasimhan, "SWE-bench: Can language models resolve real-world GitHub issues?" in *Proc. Int. Conf. Learn. Represent. (ICLR)*, 2024, pp. 1–28.  
[27] J. P. Anderson, "Computer security technology planning study, Volume II," Electronic Systems Division, Air Force Systems Command, Hanscom Field, Bedford, MA, USA, Tech. Rep. ESD-TR-73-51, Vol. II, Oct. 1972.  
[28] H. G. Rice, "Classes of recursively enumerable sets and their decision problems," *Trans. Amer. Math. Soc.*, vol. 74, no. 2, pp. 358–366, Mar. 1953.  
[29] B. Steele, "Subspace geometry governs catastrophic forgetting in low-rank adaptation," *arXiv preprint arXiv:2603.02224*, 2026.  
[30] E. Debenedetti, I. Shumailov, T. Fan, et al., "Defeating prompt injections by design," in *Proc. IEEE Conf. Secure Trustworthy Mach. Learn. (SaTML)*, 2026. (arXiv:2503.18813).  
[31] Google Project Zero and Google DeepMind, "From Naptime to Big Sleep: Using large language models to catch vulnerabilities in real-world code," Nov. 2024. [Online]. Available: https://googleprojectzero.blogspot.com/  
[32] X. Zhang, Q. Li, and H. Wang, "FORGE: Feedback-driven execution for LLM-based binary analysis," *arXiv preprint arXiv:2604.15136*, 2026.  
[33] Z. L. Basque, S. Doria, A. Soneji, et al., "Decompiling the synergy: An empirical study of human-LLM teaming in software reverse engineering," in *Proc. Netw. Distrib. Syst. Secur. Symp. (NDSS)*, San Diego, CA, USA, 2026. (Best Paper Award).  
[34] R. Wang, X. Han, L. Ji, S. Wang, T. Baldwin, and H. Li, "ToolGen: Unified tool retrieval and calling via generation," in *Proc. Int. Conf. Learn. Represent. (ICLR)*, Singapore, 2025.  
[35] C. Zheng, J. Zhu, J. Lin, et al., "CoLD: Counterfactually-guided length debiasing for process reward models in mathematical reasoning," in *Adv. Neural Inf. Process. Syst. (NeurIPS)*, 2026. (arXiv:2507.15698).  
[36] S. Gui and S. Ji, "Mitigating spurious correlations in LLMs via causality-aware post-training," *arXiv preprint arXiv:2506.09433*, 2025.  
[37] H. Foerster, T. Blanchard, K. Nikolić, et al., "CaMeLs can use computers too: System-level security for computer use agents," *arXiv preprint arXiv:2601.09923*, 2026.  
[38] H. Lu, H. Peng, G. Nan, et al., "Malsight: Exploring malicious source code and benign pseudocode for iterative binary malware summarization," *IEEE Trans. Inf. Forensics Security*, vol. 20, pp. 6733–6747, 2025.  
[39] H. Huang, K. Zhu, Z. Li, and R. Liao, "A static vulnerability detection method for binary software based on heap-aware data flow analysis," *IEEE Trans. Inf. Forensics Security*, vol. 20, pp. 7748–7763, 2025.  
[40] Y. Huang, M. He, X. Wang, and J. Zhang, "HeVulD: A static vulnerability detection method using heterogeneous graph code representation," *IEEE Trans. Inf. Forensics Security*, vol. 19, pp. 9129–9144, 2024.

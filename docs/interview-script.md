# Interview Defense & STAR Story Script
## Project: Spreadsheet-Sentinel (Self-Healing Data Hygiene & Universal Reconciliation Engine)
**Candidate:** Vivek Kumar | TISS Mumbai M.Sc. in Analytics

---

### The 60-Second Elevator Pitch (STAR Framework)

> **Interviewer:** *"Can you describe an automation or data engineering project you built that drove immediate enterprise value?"*
>
> **Vivek:**  
> *"Across operations and analytics at TISS Mumbai and in my prior industry roles, I saw that nearly every department—Finance, HR, Operations, and Sales—loses dozens of hours each week manually cleaning corrupted Excel dumps and reconciling mismatched tables during month-end closing.
> 
> To solve this universal pain point, I architected and built **Spreadsheet-Sentinel**: an autonomous self-healing data hygiene and multi-table reconciliation engine in Python and Streamlit. The system scans incoming spreadsheets for 12 anomaly categories—like floating-point ID corruption, mixed date serials, casing drift, and row math mismatches. It deterministically self-heals these errors, generates an immutable cell-level audit changelog, and executes two-stage reconciliation using exact keys and token-set fuzzy matching with RapidFuzz.
> 
> The engine reduces routine reconciliation time by 85%, identifies financial variance exposures with sub-second latency, and automatically compiles an executive, multi-tab board-ready Excel workbook with full exception isolation."*

---

### Hostile Technical Cross-Examination & Defense Q&A

#### Q1: "Why did you build deterministic self-healing rules rather than just feeding the spreadsheet to an LLM like GPT-4 or Gemini?"
**Defense:**
> *"Feeding full tabular financial ledgers to an LLM creates three severe enterprise hazards:
> 1. **Data Security & Privacy:** Transmitting internal payroll or unmasked bank statements to cloud LLMs violates corporate data residency and GDPR/DPDP norms.
> 2. **Stochastic Inconsistency:** LLMs are probabilistic; running the same dirty ledger twice can yield different cleaning decisions. In financial audits, transformations must be 100% deterministic and reproducible.
> 3. **Latency & Cost:** Processing 10,000 spreadsheet rows via LLM context windows incurs high API token costs and several minutes of latency.
> 
> Instead, I decoupled the architecture: our vectorized Python/Regex engine handles deterministic hygiene and RapidFuzz reconciliation in under 2 seconds on-premise, while LLMs are utilized strictly for high-level executive variance commentary."*

#### Q2: "How do you handle edge cases in fuzzy string matching where a false positive could link two completely different vendors?"
**Defense:**
> *"We enforce a strict multi-layer defense against false positives:
> 1. Exact primary keys are always prioritized in Stage 1.
> 2. Fuzzy matching in Stage 2 is restricted to the residual pool and requires a configurable token-set similarity threshold (default $\ge 80\%$).
> 3. We pair fuzzy textual matching with a secondary numerical variance check: if the entity names match fuzzily but the transaction amounts diverge beyond the tolerance threshold, the record is flagged as a `VALUE_VARIANCE` rather than an exact match.
> 4. All matches and variances are isolated into dedicated tabs in the export workbook, allowing human auditors to sign off on flagged borderline cases."*

#### Q3: "How does this engine prevent silent data corruption during automated date conversion?"
**Defense:**
> *"Date fragmentation is notorious because `04/05/2026` could be April 5th or May 4th. Our universal date parser implements localized heuristics (defaulting to Day-First for UK/Indian institutional standards) paired with strict format validation. If a date serial fails strict parsing, the engine does not guess—it preserves the original string, flags it as an unparseable anomaly in the profile report, and writes a warning entry to the audit changelog for human review."*

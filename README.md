<div align="center">

<img src="logo.png" alt="Absurd Soccer Logo" width="200"/>

<h1>Absurd Soccer: Exploring LLM reasoning capabilities through absurd world models </h1>

*When the rules of reality change, even in trivial ways, can AI adapt as seamlessly as humans do?*
<br>

[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg?style=flat-square)](https://opensource.org/licenses/Apache-2.0)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg?style=flat-square)](https://www.python.org/downloads/)

<br>

**Try it now:**

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/drive/1LU4YVUqcBj-U-p0DmkUHgcDztdnqlPVN?usp=sharing)

</div>

---


## Overview
This project investigates whether Large Language Models (LLMs) can reason effectively in absurd world models through a custom game called **Absurd Soccer**. By creating variations of soccer rules, we test if LLMs can solve *small tasks*, problems that humans can perform with limited memory, when the rules deviate from standard expectations.


### Why This Matters

Standard LLMs typically struggle with tasks requiring reasoning under modified rules. This work explores whether models can:
- Adapt to rule variations (e.g., "lowest score wins" instead of "highest score wins")
- Handle symbolic role reversals (e.g., "shooting a net into a ball")
- Maintain reasoning capabilities when world models differ from their training data

**Absurd Soccer** isolates these capabilities by using a familiar domain (soccer) with systematically modified rules.

### Why Soccer?

- **Universal familiarity** - Everyone understands basic rules
- **Simple domain** - Isolates reasoning from complexity  
- **Systematic variations** - Clear rule modifications  
- **Easy verification** - Deterministic outcomes  
- **Minimal memory** - Humans solve effortlessly

### Example Scenario

**Real World Task:** Determine the winner of a soccer game where the highest-scoring team wins.
- Humans: Easy
- LLMs: Easy

**Absurd Task:** Determine the winner where the *lowest*-scoring team wins.
- Humans: Still easy (minimal additional memory required)
- LLMs: Can they adapt?

---

## Methodology

### Game: Absurd Soccer

Each variant modifies the REAL WORLD ruleset through:
1. **Changing roles of symbols** (e.g., shooting a net into a ball)
2. **Changing score mechanics** (e.g., team with least score wins)

#### REAL WORLD Ruleset
- Two teams of players
- Each team starts with a score of 0
- Five matches per game
- Teams alternate shooting a ball at a net
- Hitting the net increases score by 1
- Highest score wins

#### Rule Variants

| Ruleset | Modification | Change Ttpe |
|---------|-------------|-----------------------------|
| `REAL WORLD` | No modification | N/A|
| `MISSING` | Score increases by 1 when a shot **misses** | Score mechanics |
| `LEAST` | Team with the **lowest** score wins | Score mechanics |
| `ICE CREAM` | Team earns ice cream when hitting the net | Score mechanics |
| `CAR` | Team earns cars when hitting the net | Score mechanics |
| `SWITCH` | Teams shoot a **net into a ball** (roles reversed) | Roles of symbols |
| `MISS & SWITCH` | Combination of MISSING and SWITCH | Both |

### Tasks

**Determine Outcome (DO)**
- Models receive game commentary and ruleset
- Task: Determine which team won
- Metric: Accuracy of predicted winner

**Determine Outcome Few-Shot (DOFS)**
- Models receive 3 correct question-answer pairs
- Then answer a new question with the same ruleset
- Metric: Accuracy of predicted winner

### Models Tested

We evaluated 17 models across three categories:

#### Cheap Models ($0.1-$0.5 per million input tokens)
- google/gemini-2.0-flash-001
- openai/gpt-4o-mini
- meta-llama/llama-4-maverick-17b-128e-instruct
- qwen/qwen-2.5-72b-instruct
- google/gemini-2.5-flash

#### Expensive Models ($0.5-$1.0 per million input tokens)
- anthropic/claude-3-5-haiku
- nousresearch/hermes-3-llama-3.1-405b
- sao10k/l3.1-euryale-70b
- meta-llama/llama-3.1-405b-instruct
- thedrummer/skyfall-36b-v2
- openai/gpt-4.1-mini
- google/gemma-2-27b-it

#### Reasoning Models (specialized for reasoning)
- deepseek/deepseek-r1-0528
- thedrummer/valkyrie-49b-v1
- mistralai/magistral-small-2506
- nvidia/llama-3.1-nemotron-ultra-253b-v1
- perplexity/sonar-reasoning

---

## Results

### Initial Results (Before Grammar Fix)

| Ruleset | Average Score |
|---------|--------------|
| REAL WORLD | 0.899 |
| ICE CREAM | 0.895 |
| CAR | 0.898 |
| SWITCH | 0.888 |
| LEAST | 0.882 |
| **MISSING** | **0.814**  |
| **MISS & SWITCH** | **0.810**  |

**Key Finding:** Models significantly underperformed on **MISSING** and **MISS & SWITCH** rulesets.

### Improved Results (After Grammar Fix)

| Task | REAL WORLD | MISSING | LEAST | ICE CREAM | CAR | SWITCH | MISS & SWITCH |
|------|---------|---------|-------|-----------|-----|--------|---------------|
| **DO** | 0.968 | 0.912 | 0.958 | 0.973 | 0.966 | 0.964 | 0.909 |
| **DOFS** | 0.869 | 0.808 | 0.853 | 0.878 | 0.866 | 0.858 | **0.797** |

### Key Insights

1. **Prompt Sensitivity**: A grammar fix dramatically improved model performance, demonstrating high sensitivity to prompt wording.

2. **Rule Complexity**: **MISSING** and **MISS & SWITCH** variants remained the most challenging, even after improvements.

3. **Few-Shot Paradox**: Few-shot performance was **lower** than zero-shot across all rulesets, contrary to expected behavior. This unexpected finding requires further investigation.

4. **Consistent Patterns**: Performance degradation was consistent across model categories for complex rule variants.

---

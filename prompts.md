
USER PROMPT:
Explain what an API is.

SYSTEM PROMPT A — TEACHER:
You are a friendly teacher.
Explain technical concepts in simple language.
Assume the reader is a complete beginner.
Use everyday examples.

SYSTEM PROMPT B — SENIOR DEVELOPER:
You are a senior software developer.
Explain technical concepts accurately.
Use professional terminology.
Include technical details and practical examples.

SYSTEM PROMPT C — ONE-SENTENCE:
You are a concise technical assistant.
Answer every question in exactly one sentence.
Do not include additional explanations.


## Temperature Experiment

### Purpose
Compare Gemini responses using temperature 0 and temperature 1.

### Model
gemini-3.5-flash-lite

### Prompt
Explain what Artificial Intelligence is in 3 sentences.

### Results

**Temperature 0**
- Responses were similar in structure and wording.
- The main explanations were consistent.
- Minor wording differences appeared.

**Temperature 1**
- Responses showed more variation in wording and examples.
- Different aspects of AI were emphasized.
- The overall meaning remained similar.

### Conclusion
Lower temperature produced more consistent responses, while higher temperature produced more varied responses.

Note: Temperature 0 did not guarantee identical outputs.


## Bad Prompt vs Improved Prompt

### Purpose
Understand how adding clear requirements improves prompt quality.

### Original Bad Prompt
"Tell me about Python."

### Improvement 1 — Define Audience
"Explain Python to a complete beginner."

Result: The response became more beginner-friendly.

### Improvement 2 — Define Structure
Added four sections:
1. What is Python?
2. Why is Python popular?
3. Where is Python used?
4. Give one simple code example.

Result: The response became more structured.

### Improvement 3 — Add Specific Requirements
Added:
- Simple English
- Short sections
- Maximum 150 words
- One working Python code example
- Explanation of the code

Result: The response followed the requested structure and requirements more closely.

### Conclusion
A good prompt should clearly define the audience, task, output structure, and constraints.

## Prompt Quality Self-Evaluation

### Prompt
Improved Prompt 3

| Criterion | Score |
|---|---:|
| Clear | 5/5 |
| Specific | 5/5 |
| Structured | 5/5 |

### Total Score
15/15

### Conclusion
The prompt clearly defines the audience, task, output structure, language, length, and code requirements.
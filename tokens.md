# Gemini API — Token Usage

## 1. What is a Token?

A token is a small unit of text that an LLM processes. A token can be a word, part of a word, number, or symbol.

## 2. Token Statistics

In the Gemini API response object:

- `prompt_token_count` — number of input tokens
- `candidates_token_count` — number of output tokens
- `total_token_count` — total number of tokens used

## 3. Mock Token Usage Example

- Input tokens: 10
- Output tokens: 12
- Total tokens: 22

**Note:** These numbers are example values from our mock test, not actual API measurements.

## 4. Token Usage Experiments

We tested five prompts with different lengths.

1. Short: "What is AI?"
2. Medium: "Explain how machine learning works and give one practical example."
3. Long: "Explain the differences between Artificial Intelligence, Machine Learning, and Deep Learning. Include practical examples of each."
4. Azerbaijani: "Süni intellekt nədir və gündəlik həyatda hansı məqsədlər üçün istifadə olunur?"
5. English: "What is artificial intelligence and how is it used in everyday life?"

## 5. API Cost Calculation

API cost depends on the number of input and output tokens.

Formula:

Cost = (Input Tokens / 1,000,000 × Input Price)
     + (Output Tokens / 1,000,000 × Output Price)

Example:

- Input tokens: 1,000,000
- Output tokens: 500,000
- Input price: $0.10 per 1M tokens
- Output price: $0.40 per 1M tokens

Total cost:

$0.10 + $0.20 = $0.30

**Note:** These prices are hypothetical and used only for demonstrating the formula.

## 6. Gemini 3.5 Flash-Lite Pricing

Official Gemini API pricing (December 2026):

| Token Type | Free Tier | Paid Tier (per 1M tokens) |
|---|---:|---:|
| Input | Free | $0.30 |
| Output | Free | $2.50 |

Source: https://ai.google.dev/gemini-api/docs/pricing

**Note:** Free Tier usage is subject to Google's quotas and availability limits.

## 7. Daily and Monthly Cost Estimation

Example assumptions:

- 10 input tokens per request
- 12 output tokens per request
- 1,000 requests per day
- 30 days per month

Using Gemini 3.5 Flash-Lite Paid Tier pricing:

Daily cost:

- Input: 10,000 × $0.30 / 1,000,000 = $0.003
- Output: 12,000 × $2.50 / 1,000,000 = $0.030
- Total: $0.033

Monthly cost:

$0.033 × 30 = $0.99

**Note:** This is a hypothetical calculation using example token counts and Paid Tier prices.

## 8. Actual Token Usage Results

Model: Gemini 3.5 Flash-Lite

| Prompt | Input Tokens | Output Tokens | Total Tokens |
|---|---:|---:|---:|
| What is AI? | 5 | 246 | 251 |
| Machine Learning | 12 | 246 | 258 |
| AI vs ML vs DL | 21 | 246 | 267 |
| Azerbaijani AI prompt | 29 | 246 | 275 |
| English AI prompt | 14 | 246 | 260 |
| **Total** | **81** | **1,230** | **1,311** |

### Observations

- All five API requests were successful.
- The Azerbaijani prompt used 29 input tokens.
- The English prompt with a similar meaning used 14 input tokens.
- In this experiment, the Azerbaijani prompt used approximately 2.07 times more input tokens than the English prompt.

### Important Note About MAX_TOKENS

All five responses reached the `MAX_TOKENS` finish reason.

The output token count was 246 for every response because the `max_output_tokens` limit was set to 250.

Therefore, these output counts do not represent the model's natural response lengths. The responses were truncated because of the output limit.
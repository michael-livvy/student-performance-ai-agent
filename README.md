# Student Performance Analysis AI Agent

**University lab experiment:** Build Your Own Intelligent AI Agent Using a Free API  
**Student:** Olivia Michael  
**Programme:** B.Sc. Data Science and AI  
**Platform:** Google Colab  
**Language:** Python  
**LLM API:** Groq (OpenAI-compatible API)  
**Framework:** Semantic Kernel

## 1. Project overview

The Student Performance Analysis AI Agent helps students analyse marks using natural-language requests. The project combines a Groq-hosted language model with deterministic Python functions that calculate average marks, identify the weakest subject, and calculate percentages.

The language model interprets requests and may select available tools. Python functions validate inputs and perform the calculations. Semantic Kernel is used to register and invoke the calculation functions through a plugin.

## 2. Features

- Calculate the average of subject marks.
- Identify the subject or subjects with the lowest marks.
- Calculate a percentage from obtained and total marks.
- Validate marks and reject values outside the range 0–100.
- Use OpenAI-compatible tool/function calling through Groq.
- Register calculation functions as a Semantic Kernel plugin.
- Test valid requests, invalid marks, missing information, and out-of-scope prompts.
- Export prompt test results to CSV.

## 3. Files

```text
student-performance-ai-agent/
├── Student_Performance_Analysis_AI_Agent_Fixed.ipynb
├── README.md
└── requirements.txt
```



## 4. Example prompt

> My marks in Python, Statistics and Machine Learning are 85, 65 and 90. Calculate my average and identify my weakest subject.

Expected numerical results:

- Average marks: 80
- Weakest subject: Statistics
- Lowest mark: 65

## 5. Testing

The notebook includes five live prompt tests:

1. Single academic calculation.
2. Multiple calculations in one request.
3. Invalid input (marks above 100).
4. Missing information.
5. Request outside the intended scope.

It also includes deterministic Python validation tests. Live prompt tests require a working Groq API secret and network access. The notebook's simple text-based evaluator is a screening aid; inspect the actual model response when a test is marked `REVIEW`. Do not report unexecuted tests as successful.

## 6. Security and limitations

- Never commit `GROQ_API_KEY` or other credentials.
- API usage depends on Groq availability, model availability, account limits, and network access.
- The model can misunderstand ambiguous prompts. The calculation functions and their validation checks are responsible for the numerical results.
- The prompt-result evaluator uses keyword checks and is not a complete measure of language-model quality.
- Dependency versions in hosted notebooks may differ. If installation reports a dependency conflict, inspect the warning and verify that the required imports and cells still run.

## 7. Technology references

- Groq API documentation: https://console.groq.com/docs
- OpenAI Python SDK: https://github.com/openai/openai-python
- Semantic Kernel: https://github.com/microsoft/semantic-kernel
- Google Colab: https://colab.research.google.com/



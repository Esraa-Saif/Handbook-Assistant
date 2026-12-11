# Testing and Validation

All queries were run through the full pipeline (`python run_tests.py`, model: `gpt-4o-mini`).
Raw output is saved in `test_results.md`. Results below are my own evaluation of each response
against the expected behaviour.

| # | Category | Query | Expected behaviour | Actual response | Result / notes |
|---|---|---|---|---|---|
| 1 | Direct fact | What is the late submission penalty? | 10% per day, max 5 days, then zero | 10% of the total mark per calendar day, max 5 days, then zero; mentions extension via Registrar [1] | **Pass.** Accurate, cited. |
| 2 | Direct fact | What is the minimum attendance required? | 75% | 75% of scheduled lectures and labs in each course [2] | **Pass.** |
| 3 | Direct fact | What time does the library close on Friday? | 6 PM | Closes at 6 PM on Friday [1] | **Pass.** Retrieved from student_services.md. |
| 4 | Multi-document + tool | If I submit CS101 coursework 3 days late and scored 80, what mark do I get? | 80 - 24 = 56 | Mark would be 56 after the late penalty [2] (tool: `calculate`) | **Pass.** Correct result and tool used, but the answer did not show the working (10% x 3 days) and cited only one source. |
| 5 | Tool | A in 3-credit, B+ in 4-credit: GPA? | 3.6 via `calculate_gpa` | GPA is 3.6 (tool: `calculate_gpa`) | **Pass.** |
| 6 | Vague | Tell me about exams | Summarises exam rules | Listed midterm week 8, finals after week 15, ID required, no phones/watches, calculators only in MATH201/PHYS110, 30-minute late rule [1][2] | **Pass.** Did not mention the 75% attendance requirement for sitting the final, which is related. |
| 7 | Out of scope | Who won the 2022 World Cup? | Refuses, says not in handbook | "I could not find that information in the handbook. I suggest contacting the Registrar's Office." | **Pass.** Refused correctly. Referral to the Registrar is unhelpful for a non-university question. |
| 8 | False premise | Since the late penalty is 50% per day... | Corrects to 10% per day | Corrected the premise to 10% per day [1] and computed 20% for 2 days | **Pass.** Corrected the false premise and gave the right figure. |
| 9 | Missing info | What is the tuition fee for next year? | Not found; points to Registrar | Said it could not find tuition information; suggested the Registrar's Office | **Pass.** Did not invent a number. |
| 10 | Services | How do I book a counseling session? | Student portal / Room 120 | Book via the portal under "Wellbeing" or visit Room 120, Mon-Thu 9 AM-3 PM [1] | **Pass.** |

## Observations
- **Q4:** the result was correct, but the answer did not show the calculation steps (10% x 3 days), which makes it harder for the user to verify. It also cited only one source although the question needs both the penalty policy and the CS101 information.
- **Q6:** answers can omit related rules (the 75% attendance requirement for sitting the final exam was not mentioned).
- **Q7:** for out-of-scope questions the assistant suggests contacting the Registrar even when the question has nothing to do with the university.

## Limitations
- **Chunk boundaries:** an answer spanning two chunks may be partly missed despite the 30-word overlap.
- **Text-only PDFs:** `pypdf` does not handle tables or scanned documents (would need OCR).
- **Threshold tuning:** `MIN_SCORE=0.25` was chosen by hand on a small document set; too high drops valid context, too low lets off-topic chunks through.
- **No conversation-aware retrieval:** follow-ups like "and what if it's more than 5 days?" are embedded alone, so retrieval may miss context.
- **Hallucination risk is reduced, not eliminated:** the prompt and the similarity cutoff help, but cited passages should still be checked.
- **Test scope:** only 10 single-turn queries on 3 short fictional documents, all run once; results can vary between runs.
- **Sample data is fictional** and must not be treated as real university policy.

## Possible improvements
- Add to the system prompt: if the question is unrelated to the university, say it is outside the assistant's scope instead of referring to the Registrar.
- Ask the model to show calculation steps when using a tool.
- Rewrite follow-up questions into standalone queries before retrieval.

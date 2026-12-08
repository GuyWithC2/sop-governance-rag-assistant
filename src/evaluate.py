import json
import sys
from pathlib import Path
from typing import Dict, List

sys.path.insert(0, str(Path(__file__).parent))

from src.rag_engine import query_rag, RAGResponse


def load_test_questions() -> List[Dict]:
    eval_path = Path(__file__).parent.parent / "eval" / "test_questions.json"
    with open(eval_path, "r", encoding="utf-8") as f:
        return json.load(f)


def run_evaluation() -> Dict:
    questions = load_test_questions()
    results = []
    
    retrieval_correct = 0
    retrieval_total = 0
    refusal_correct = 0
    refusal_total = 0
    llm_calls_avoided = 0
    total_llm_calls = 0
    
    print("=" * 80)
    print("EVALUATION BENCHMARK - SOP Governance RAG Assistant")
    print("=" * 80)
    print(f"{'ID':<4} {'Question':<50} {'Expected':<10} {'Got':<10} {'Conf':<7} {'Refused':<8} {'Match':<6}")
    print("-" * 80)
    
    for q in questions:
        response: RAGResponse = query_rag(q["question"])
        
        expected_refusal = q["expected_refusal"]
        actual_refusal = response.refused
        
        source_match = False
        if q["expected_source"] and response.citations:
            actual_source = response.citations[0]["source_file"]
            source_match = (actual_source == q["expected_source"])
        
        if not expected_refusal and q["expected_source"]:
            retrieval_total += 1
            if source_match:
                retrieval_correct += 1
        
        if expected_refusal:
            refusal_total += 1
            if actual_refusal:
                refusal_correct += 1
        
        if response.refused:
            llm_calls_avoided += 1
        else:
            total_llm_calls += 1
        
        status = "[OK]" if (
            (not expected_refusal and source_match) or
            (expected_refusal and actual_refusal)
        ) else "[FAIL]"
        
        print(
            f"{q['id']:<4} "
            f"{q['question'][:48]:<50} "
            f"{'Refuse' if expected_refusal else 'Answer':<10} "
            f"{'Refuse' if actual_refusal else 'Answer':<10} "
            f"{response.confidence:.2%} "
            f"{str(actual_refusal):<8} "
            f"{status:<6}"
        )
        
        results.append({
            "id": q["id"],
            "question": q["question"],
            "expected_refusal": expected_refusal,
            "actual_refusal": actual_refusal,
            "expected_source": q["expected_source"],
            "actual_source": response.citations[0]["source_file"] if response.citations else None,
            "source_match": source_match,
            "confidence": response.confidence,
            "pii_detected": response.pii_detected,
            "refused": response.refused
        })
    
    print("-" * 80)
    
    retrieval_precision = (retrieval_correct / retrieval_total * 100) if retrieval_total > 0 else 0
    refusal_rate = (refusal_correct / refusal_total * 100) if refusal_total > 0 else 0
    total_questions = len(questions)
    llm_call_rate = (total_llm_calls / total_questions * 100) if total_questions > 0 else 0
    tokens_saved_estimate = llm_calls_avoided * 800
    cost_saved_estimate = tokens_saved_estimate * 0.0000015
    
    print("\n[SUMMARY METRICS]")
    print("=" * 80)
    print(f"Retrieval Precision:     {retrieval_precision:.1f}% ({retrieval_correct}/{retrieval_total} answerable questions)")
    print(f"Hallucination Refusal:   {refusal_rate:.1f}% ({refusal_correct}/{refusal_total} out-of-scope blocked)")
    print(f"LLM Calls Avoided:       {llm_calls_avoided}/{total_questions} ({llm_calls_avoided/total_questions*100:.1f}% gated by confidence)")
    print(f"Est. Tokens Saved:       ~{tokens_saved_estimate:,} tokens")
    print(f"Est. Cost Saved (Ollama): ~${cost_saved_estimate:.4f} (local compute only)")
    print(f"PII Guardrail Triggers:  {sum(1 for r in results if r['pii_detected'])} queries")
    
    return {
        "retrieval_precision": retrieval_precision,
        "refusal_rate": refusal_rate,
        "llm_calls_avoided": llm_calls_avoided,
        "total_questions": total_questions,
        "tokens_saved_estimate": tokens_saved_estimate,
        "cost_saved_estimate": cost_saved_estimate,
        "pii_triggers": sum(1 for r in results if r['pii_detected']),
        "details": results
    }


if __name__ == "__main__":
    run_evaluation()
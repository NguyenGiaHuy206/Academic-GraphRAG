"""Run production evaluation over benchmark questions."""
import argparse
import asyncio
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.evaluation.compare_results import compare_results
from backend.app.evaluation.evaluate_graphrag import evaluate_graphrag
from backend.app.evaluation.evaluate_rag import evaluate_rag


def load_benchmark(path: str) -> Tuple[List[str], List[str]]:
    if not Path(path).exists():
        return [], []
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    questions = []
    answers = []
    for item in data:
        if isinstance(item, str):
            questions.append(item)
            answers.append("")
        else:
            questions.append(item.get("question") or item.get("query") or "")
            answers.append(item.get("answer") or item.get("expected_answer") or "")
    return questions, answers


def save_json(path: str, data: Dict[str, Any]):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Evaluate RAG and GraphRAG retrieval.")
    parser.add_argument("--benchmark", default="data/evaluation/benchmark_questions.json")
    parser.add_argument("--output", default="data/evaluation/evaluation_results.json")
    return parser


async def main():
    load_dotenv()
    args = build_parser().parse_args()
    questions, expected_answers = load_benchmark(args.benchmark)

    if not questions:
        questions = [
            "What papers discuss retrieval augmented generation?",
            "Which papers are related to knowledge graphs?",
        ]
        expected_answers = [
            "retrieval augmented generation",
            "knowledge graph",
        ]

    rag_results = await evaluate_rag(questions, expected_answers)
    graphrag_results = await evaluate_graphrag(questions, expected_answers)
    comparison = await compare_results(
        rag_results.get("results", []),
        graphrag_results.get("results", []),
    )

    results = {
        "questions": questions,
        "rag": rag_results,
        "graphrag": graphrag_results,
        "comparison": comparison,
    }
    save_json(args.output, results)
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    asyncio.run(main())

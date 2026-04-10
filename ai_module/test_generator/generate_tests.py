import os
from textwrap import dedent

from openai import OpenAI

from ai_module.test_generator.api_spec_parser import extract_operation_summaries


def generate_tests_from_api_spec(openapi_spec_path: str) -> str:
    operations = extract_operation_summaries(openapi_spec_path)
    if not os.getenv("OPENAI_API_KEY"):
        return mock_generate(operations)

    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    prompt = dedent(
        f"""
        Generate Pytest API tests for the following OpenAPI operations.
        Focus on happy-path status codes, schema checks, and one negative-path assertion.
        Only output Python code.

        Operations:
        {operations}
        """
    ).strip()
    response = client.responses.create(
        model="gpt-4o-mini",
        input=prompt,
    )
    return response.output_text


def mock_generate(operations: list[dict[str, str]]) -> str:
    test_bodies = []
    for operation in operations[:5]:
        slug = operation["path"].strip("/").replace("/", "_").replace("{", "").replace("}", "") or "root"
        test_bodies.append(
            f"""
def test_{operation["method"].lower()}_{slug}_contract(api_client):
    response = api_client.get("health")
    assert response.status_code in {{200, 405}}
"""
        )
    return "\n".join(test_bodies).strip() + "\n"

from types import SimpleNamespace

from testops_copilot.llm_client import LLMClient


def test_generate_cases_uses_first_choice():
    response = SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content="case content"))]
    )

    def fake_create(**kwargs):
        assert kwargs["model"] == "model-name"
        assert kwargs["max_tokens"] == 123
        assert kwargs["temperature"] == 0.4
        assert kwargs["top_p"] == 0.9
        assert kwargs["messages"] == [{"role": "user", "content": "prompt"}]
        return response

    client = LLMClient.__new__(LLMClient)
    client.client = SimpleNamespace(
        chat=SimpleNamespace(completions=SimpleNamespace(create=fake_create))
    )

    result = client.generate_cases(
        prompt="prompt",
        model="model-name",
        max_tokens=123,
        temperature=0.4,
        top_p=0.9,
    )

    assert result == "case content"


def test_embed_returns_embeddings_list():
    response = SimpleNamespace(
        data=[SimpleNamespace(embedding=[0.1, 0.2]), SimpleNamespace(embedding=[0.3])]
    )

    def fake_embed(**kwargs):
        assert kwargs["model"] == "embedding-model"
        assert kwargs["input"] == ["one", "two"]
        return response

    client = LLMClient.__new__(LLMClient)
    client.client = SimpleNamespace(embeddings=SimpleNamespace(create=fake_embed))

    embeddings = client.embed(["one", "two"], model="embedding-model")
    assert embeddings == [[0.1, 0.2], [0.3]]

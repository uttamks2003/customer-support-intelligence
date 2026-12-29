import pytest

from app.rag import (
    NOT_FOUND,
    Chunk,
    answer,
    build_index,
    chunk_text,
    load_documents,
    retrieve,
    select_sources,
)


@pytest.fixture(scope="module")
def index():
    return build_index(load_documents())


def refuse_to_call(prompt):
    raise AssertionError("LLM must not be called for out-of-scope questions")


def fake_llm(prompt):
    return "Refunds usually take 5 to 7 working days to reach your bank."


def test_chunks_respect_word_limit():
    text = " ".join(["This is a sentence."] * 200)
    for chunk in chunk_text(text, max_words=80):
        assert len(chunk.split()) <= 80


def test_chunks_do_not_split_sentences():
    text = " ".join(["This is a sentence."] * 200)
    for chunk in chunk_text(text, max_words=80):
        assert chunk.endswith(".")


def test_refund_question_retrieves_refund_article(index):
    hits = retrieve("how long do refunds take to reach my bank", index)
    assert hits[0][0].source == "refunds"


def test_out_of_scope_question_skips_llm(index):
    result = answer("what is the weather in Paris", index, llm=refuse_to_call)
    assert result == {"answer": NOT_FOUND, "sources": [], "found": False}


def test_answer_cites_source_when_evidence_found(index):
    result = answer("how long do refunds take", index, llm=fake_llm)
    assert result["found"] is True
    assert "refunds" in result["sources"]

def test_weak_source_is_not_cited():
    refunds = Chunk("refunds", "refund text")
    password = Chunk("password_reset", "password text")
    hits = [(refunds, 0.73), (password, 0.40)]
    assert select_sources(hits) == ["refunds"]

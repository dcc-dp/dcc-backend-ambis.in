from app.core.prompts import render_prompt


def test_contract_forbids_caret_powers_and_asks_for_pangkat_words():
    text = render_prompt("_visual_spec_contract", allowed=["note", "step_flow"], allow_answer=True)
    assert '"2 pangkat 3"' in text
    assert "2 x 2 x 2 = 8" in text
    assert "never use" in text and '"^"' in text


def test_contract_forbids_caret_even_when_the_student_asks_how_to_write_a_power():
    text = render_prompt("_visual_spec_contract", allowed=["note"], allow_answer=False)
    assert "asks how a power is written" in text
    assert "angka kecil di kanan" in text

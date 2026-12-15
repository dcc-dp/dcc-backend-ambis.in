from app.core.prompts import render_prompt


def test_contract_forbids_caret_powers_and_asks_for_pangkat_words():
    text = render_prompt("_visual_spec_contract", allowed=["note", "step_flow"], allow_answer=True)
    assert '"2 pangkat 3"' in text
    assert "2 x 2 x 2 = 8" in text
    assert "never use" in text and '"^"' in text

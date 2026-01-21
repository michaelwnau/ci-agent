import pytest

from ci_agent.call_builder import build_call


def test_defaults():
    prompt = build_call("CI_section", entity="TestCorp")
    assert "Format: markdown" in prompt
    assert "Length: standard" in prompt
    assert "Tone: analyst" in prompt
    assert "Assumptions allowed: yes" in prompt
    assert "CI_section(TestCorp)" in prompt


def test_custom_parameters():
    urls = ["http://example.com/1", "http://example.com/2"]
    prompt = build_call(
        "CI_section",
        entity="TestCorp",
        fmt="json",
        length_hint="long",
        tone="exec",
        assumptions_ok=False,
        urls=urls,
    )
    assert "Format: json" in prompt
    assert "Length: long" in prompt
    assert "Tone: exec" in prompt
    assert "Assumptions allowed: no" in prompt
    assert "URLs to research:" in prompt
    assert "- http://example.com/1" in prompt
    assert "- http://example.com/2" in prompt


def test_ci_section():
    prompt = build_call("CI_section", entity="MyCompany")
    assert "CI_section(MyCompany)" in prompt


def test_ci_summary():
    prompt = build_call("CI_summary", entity="MyCompany")
    assert "CI_summary(MyCompany)" in prompt


def test_ci_compare_one_entity():
    prompt = build_call("CI_compare", entities=["MyCompany"])
    assert "CI_compare(MyCompany, Market)" in prompt


def test_ci_compare_two_entities():
    prompt = build_call("CI_compare", entities=["CompanyA", "CompanyB"])
    assert "CI_compare(CompanyA, CompanyB)" in prompt


def test_ci_compare_no_entities_raises():
    with pytest.raises(ValueError, match="CI_compare requires at least 1 entity"):
        build_call("CI_compare")


def test_ci_landscape():
    prompt = build_call("CI_landscape", entities=["CompanyA", "CompanyB"])
    assert "CI_landscape(CompanyA, CompanyB)" in prompt


def test_ci_landscape_no_entities_raises():
    with pytest.raises(ValueError, match="CI_landscape requires at least 1 entity"):
        build_call("CI_landscape")


def test_ci_matrix():
    prompt = build_call("CI_matrix", entities=["CompanyA"], criteria=["Price", "Quality"])
    assert "CI_matrix(CompanyA, Price, Quality)" in prompt


def test_ci_matrix_missing_args_raises():
    with pytest.raises(ValueError, match="CI_matrix requires entities .* and criteria"):
        build_call("CI_matrix", entities=["CompanyA"])  # missing criteria

    with pytest.raises(ValueError, match="CI_matrix requires entities .* and criteria"):
        build_call("CI_matrix", criteria=["Price"])  # missing entities


def test_ci_signals():
    prompt = build_call("CI_signals", topic="AI Trends")
    assert "CI_signals(AI Trends)" in prompt


def test_ci_playbook():
    prompt = build_call("CI_playbook", entity="TargetCo")
    assert "CI_playbook(TargetCo)" in prompt


def test_ci_playbook_missing_entity():
    with pytest.raises(ValueError, match="CI_playbook requires an entity"):
        build_call("CI_playbook")


def test_ci_price_band():
    prompt = build_call("CI_price_band", entity="TargetCo")
    assert "CI_price_band(TargetCo)" in prompt


def test_ci_price_band_missing_entity():
    with pytest.raises(ValueError, match="CI_price_band requires an entity"):
        build_call("CI_price_band")


def test_ci_patent():
    prompt = build_call("CI_patent", entity="Apple")
    assert "CI_patent(Apple)" in prompt


def test_ci_patent_missing_entity():
    with pytest.raises(ValueError, match="CI_patent requires an entity"):
        build_call("CI_patent")


def test_unknown_command():
    with pytest.raises(ValueError, match="Unknown cmd: invalid_cmd"):
        build_call("invalid_cmd", entity="foo")


def test_ci_partner():
    prompt = build_call("CI_partner", entities=["CompanyA", "CompanyB"])
    assert "CI_partner(CompanyA, CompanyB)" in prompt


def test_ci_partner_missing_entities():
    with pytest.raises(ValueError, match="CI_partner requires exactly 2 entities"):
        build_call("CI_partner", entities=["CompanyA"])

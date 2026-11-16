"""Contrato do template de seções entre o prompt do draft e a auditoria.

O ``DEFAULT_TEMPLATE`` vive em ``rig.core.templates`` — a única fonte de verdade
(docs/03 §5). Estes testes garantem que o prompt do draft cite TODAS as seções
obrigatórias, na ordem exata, e que a checagem ``missing_sections`` aceite uma
minuta com as três seções e reprove uma com seção renomeada. Sem o teste de
contrato, a divergência prompt↔template (causa raiz do run ``BLOCKED`` de 185 s)
volta no próximo ajuste de prompt. Todo texto é sintético (ADR-009).
"""

from __future__ import annotations

from rig.audit import RuleCode, missing_sections
from rig.core.templates import DEFAULT_TEMPLATE
from rig.graph.nodes.draft import _build_draft_prompt


def _prompt() -> str:
    """Prompt do draft sem positioning, fontes nem revisão — só o contrato importa."""
    return _build_draft_prompt(None, [], "proposição de teste")


def test_draft_prompt_declares_all_template_sections() -> None:
    """O prompt cita, como cabeçalho, todos os títulos de ``DEFAULT_TEMPLATE``.

    Se um título for removido do prompt, a auditoria volta a exigir uma seção
    que o draft não é instruído a escrever — e este teste falha.
    """
    prompt = _prompt()
    for title in DEFAULT_TEMPLATE.sections:
        assert f"## {title}" in prompt, (
            f"prompt do draft não cita a seção obrigatória {title!r}; "
            "a auditoria exigiria essa seção e o run reprovaria em loop"
        )


def test_draft_prompt_declares_sections_in_template_order() -> None:
    """Os títulos aparecem em bloco, na ordem exata do template.

    Verifica a sequência contígua ``## Escopo\\n## Análise\\n## Recomendação`` —
    o que a seção "ESTRUTURA OBRIGATÓRIA" do prompt emite — em vez de apenas a
    presença isolada de cada título (o ``## Escopo`` também aparece no exemplo
    de formatação, o que mascararia uma remoção acidental do bloco obrigatório).
    """
    prompt = _prompt()
    block = "\n".join(f"## {title}" for title in DEFAULT_TEMPLATE.sections)
    assert block in prompt, (
        f"prompt não declara o bloco obrigatório de seções na ordem do template: {block!r}"
    )


def test_draft_prompt_instructs_recommendation_to_take_position() -> None:
    """A Recomendação precisa tomar posição, não só descrever (docs/03 §5)."""
    prompt = _prompt()
    assert "tomar posição" in prompt.lower()


def test_missing_sections_clean_draft_with_default_template_is_empty() -> None:
    """E2E: minuta com as três seções do template padrão → zero ``MISSING_SECTION``."""
    draft = (
        "## Escopo\n- A norma estabelece regras gerais [C1].\n"
        "## Análise\n- A medida impacta o setor [C1].\n"
        "## Recomendação\n- Acompanhar os prazos legais [C1].\n"
    )
    assert missing_sections(draft, DEFAULT_TEMPLATE) == []


def test_missing_sections_renamed_section_produces_finding() -> None:
    """E2E reverso: seção renomeada (Objeto no lugar de Escopo) → ``MISSING_SECTION``."""
    draft = (
        "## Objeto\n- A norma estabelece regras gerais [C1].\n"
        "## Análise\n- A medida impacta o setor [C1].\n"
        "## Recomendação\n- Acompanhar os prazos legais [C1].\n"
    )
    findings = missing_sections(draft, DEFAULT_TEMPLATE)
    assert [f.code for f in findings] == [RuleCode.MISSING_SECTION]
    assert findings[0].sentence == "Escopo"

"""Template de seções da minuta — a única fonte de verdade (docs/03 §5).

O template fixa as seções obrigatórias, em ordem, e é importado tanto pelo nó
que audita (``rig.graph.nodes.audit``) quanto pelo prompt do draft
(``rig.graph.nodes.draft``). A tupla de seções **não** pode ser duplicada em
outro arquivo: foi essa duplicação que fez o draft redigir uma estrutura e a
auditoria exigir outra — o run reprovava em loop sem nunca convergir
(docs/07, F3.8). O teste de contrato ``tests/unit/test_template_contract.py``
falha se o prompt deixar de citar qualquer um destes títulos.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SectionTemplate:
    """Lista das seções obrigatórias de um template, na ordem esperada."""

    sections: tuple[str, ...]


# Seções obrigatórias da minuta (docs/03 §5: estrutura por seção, não texto
# solto). O documento DEVE conter os três títulos, nesta ordem. A Recomendação
# precisa tomar posição — não é uma seção descritiva.
DEFAULT_TEMPLATE = SectionTemplate(sections=("Escopo", "Análise", "Recomendação"))


__all__ = ["DEFAULT_TEMPLATE", "SectionTemplate"]

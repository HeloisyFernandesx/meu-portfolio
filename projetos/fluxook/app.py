from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st


APP_DIR = Path(__file__).parent
SAMPLE_FILE = APP_DIR / "sample_data" / "solicitacoes.csv"
REQUIRED_COLUMNS = ["protocolo", "solicitante", "tipo", "data", "valor"]


def parse_amount(value: object) -> float | None:
    """Converte valores em formato brasileiro ou internacional para número."""
    if pd.isna(value):
        return None

    text = str(value).strip().replace("R$", "").replace(" ", "")
    if text.casefold() in {"", "nan", "none", "nat"}:
        return None

    if "," in text and "." in text:
        if text.rfind(",") > text.rfind("."):
            text = text.replace(".", "").replace(",", ".")
        else:
            text = text.replace(",", "")
    elif "," in text:
        text = text.replace(",", ".")

    try:
        return float(text)
    except ValueError:
        return None


def validate_records(records: pd.DataFrame) -> pd.DataFrame:
    """Aplica regras simples e separa itens prontos de exceções."""
    missing_columns = [column for column in REQUIRED_COLUMNS if column not in records.columns]
    if missing_columns:
        expected = ", ".join(REQUIRED_COLUMNS)
        missing = ", ".join(missing_columns)
        raise ValueError(
            f"Colunas ausentes: {missing}. O arquivo precisa conter: {expected}."
        )

    result = records.copy()
    text_columns = ["protocolo", "solicitante", "tipo", "data"]
    for column in text_columns:
        result[column] = result[column].fillna("").astype(str).str.strip()

    parsed_dates = pd.to_datetime(result["data"], errors="coerce", dayfirst=True)
    parsed_amounts = result["valor"].apply(parse_amount)
    protocol_is_present = result["protocolo"].ne("")
    duplicate_protocols = result["protocolo"].duplicated(keep=False) & protocol_is_present

    statuses: list[str] = []
    reasons_by_row: list[str] = []
    for position, (_, row) in enumerate(result.iterrows()):
        reasons: list[str] = []
        for column in ("protocolo", "solicitante", "tipo"):
            if not row[column]:
                reasons.append(f"campo obrigatório vazio: {column}")

        if pd.isna(parsed_dates.iloc[position]):
            reasons.append("data ausente ou inválida")
        if parsed_amounts.iloc[position] is None:
            reasons.append("valor ausente ou inválido")
        elif parsed_amounts.iloc[position] <= 0:
            reasons.append("valor precisa ser maior que zero")
        if duplicate_protocols.iloc[position]:
            reasons.append("protocolo duplicado")

        statuses.append("Revisão humana" if reasons else "Pronto para automação")
        reasons_by_row.append("; ".join(reasons))

    result["valor_validado"] = parsed_amounts
    result["resultado"] = statuses
    result["motivos"] = reasons_by_row
    return result


st.set_page_config(
    page_title="FluxoOK | Triagem de processos",
    page_icon="✅",
    layout="wide",
)

st.title("FluxoOK")
st.subheader("Triagem de registros para automação")
st.write(
    "Um protótipo que valida dados de uma planilha e encaminha exceções para revisão humana."
)

with st.sidebar:
    st.header("Entrada de dados")
    uploaded_file = st.file_uploader("Envie um arquivo CSV", type=["csv"])
    st.caption(
        "Sem envio, o app usa uma pequena amostra fictícia. "
        "Não carregue dados pessoais ou de empresas."
    )

try:
    if uploaded_file:
        records = pd.read_csv(uploaded_file, sep=None, engine="python", dtype=str)
        source_label = "Arquivo enviado"
    else:
        records = pd.read_csv(SAMPLE_FILE, sep=";", dtype=str, keep_default_na=False)
        source_label = "Amostra fictícia"
    analyzed = validate_records(records)
except (pd.errors.ParserError, UnicodeDecodeError, ValueError) as error:
    st.error(f"Não foi possível analisar o arquivo: {error}")
    st.stop()

total = len(analyzed)
ready_count = int((analyzed["resultado"] == "Pronto para automação").sum())
review_count = total - ready_count
ready_rate = (ready_count / total * 100) if total else 0

st.caption(f"Fonte dos dados: {source_label}")
metric_total, metric_ready, metric_review, metric_rate = st.columns(4)
metric_total.metric("Registros analisados", total)
metric_ready.metric("Prontos para automação", ready_count)
metric_review.metric("Para revisão humana", review_count)
metric_rate.metric("Prontos (%)", f"{ready_rate:.0f}%")

st.markdown("### Resultado da validação")
status_counts = (
    analyzed["resultado"]
    .value_counts()
    .reindex(["Pronto para automação", "Revisão humana"], fill_value=0)
    .rename_axis("resultado")
    .reset_index(name="quantidade")
)
st.bar_chart(status_counts, x="resultado", y="quantidade")

display_columns = [
    column
    for column in ["protocolo", "solicitante", "tipo", "data", "valor", "resultado", "motivos"]
    if column in analyzed.columns
]
st.dataframe(analyzed[display_columns], use_container_width=True, hide_index=True)

csv_bytes = analyzed.to_csv(index=False, sep=";", decimal=",").encode("utf-8-sig")
st.download_button(
    "Baixar resultado em CSV",
    data=csv_bytes,
    file_name="resultado_fluxook.csv",
    mime="text/csv",
)

with st.expander("Quais regras o protótipo aplica?"):
    st.markdown(
        """
        - Confere se protocolo, solicitante, tipo, data e valor foram informados.
        - Verifica se o protocolo aparece mais de uma vez.
        - Confere se a data pode ser interpretada.
        - Aceita somente valores numéricos maiores que zero.
        - Se alguma regra falhar, marca o registro para revisão humana.
        """
    )

st.caption(
    "Projeto demonstrativo de estudo. Os dados de exemplo são fictícios; "
    "o app não está conectado a sistemas de nenhuma empresa."
)

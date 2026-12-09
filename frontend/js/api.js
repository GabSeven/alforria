export const API_BASE = "/api";

export async function postJSON(caminho, corpo) {
    const resp = await fetch(`${API_BASE}${caminho}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(corpo),
    });

    const json = await resp.json().catch(() => ({}));
    if (!resp.ok) throw new Error(json.detail ?? "Erro na requisição");
    return json;
}

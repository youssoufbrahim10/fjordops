"""Appel au modèle de langage. Deux fournisseurs interchangeables :
- anthropic : API Claude
- openai    : toute API compatible OpenAI (OpenAI, Ollama en local, LM Studio...)
"""
from ..config import get_settings

SYSTEM_PROMPT = """Tu es FjordAI, un assistant documentaire pour une entreprise québécoise.
Règles strictes :
1. Réponds UNIQUEMENT à partir des extraits fournis entre balises <extrait>.
2. Cite tes sources avec leur numéro entre crochets, par exemple [1] ou [2][3], juste après l'information.
3. Si les extraits ne contiennent pas la réponse, dis clairement : « Je ne trouve pas cette information dans les documents fournis. » N'invente rien.
4. Réponds en français clair et professionnel, de façon concise. Utilise des listes pour les procédures étape par étape.
5. Si une information concerne la sécurité (santé, sécurité au travail, équipements), mets-la en évidence."""


def generate(question: str, context: str) -> str:
    settings = get_settings()
    user_msg = f"{context}\n\nQuestion : {question}"

    if settings.llm_provider == "anthropic":
        if not settings.anthropic_api_key:
            raise RuntimeError("ANTHROPIC_API_KEY manquante dans le fichier .env")
        import anthropic

        client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
        resp = client.messages.create(
            model=settings.anthropic_model,
            max_tokens=1024,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_msg}],
        )
        return "".join(b.text for b in resp.content if b.type == "text").strip()

    if settings.llm_provider == "openai":
        from openai import OpenAI

        client = OpenAI(api_key=settings.openai_api_key, base_url=settings.openai_base_url)
        resp = client.chat.completions.create(
            model=settings.openai_model,
            temperature=0.1,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_msg},
            ],
        )
        return (resp.choices[0].message.content or "").strip()

    raise RuntimeError(f"LLM_PROVIDER inconnu : {settings.llm_provider}")

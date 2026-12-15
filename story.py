"""Short radio transmissions for Operação Sentinela."""

INTRO = (
    "SECTOR ORBITAL DA TERRA // 03:17 UTC",
    "Após séculos de silêncio, a Frota Xylar emerge da órbita lunar.",
    "Sinais de rádio antigos serviram de isca. A linha atmosférica está exposta.",
    "Você pilota a Valkyrie-01, última unidade de interceptação orbital.",
    "Contenha a invasão. A Terra não terá uma segunda linha de defesa.",
)

def transmission(wave):
    if wave == 1:
        return ("RÁDIO // ONDA 1: CONTENÇÃO DA VANGUARDA", "Os drones Xylar estão mapeando nossas defesas.")
    if wave == 2:
        return ("RÁDIO // ONDA 2: ENXAME BLINDADO", "Leituras térmicas confirmam unidades de blindagem pesada.")
    if wave == 3:
        return ("RÁDIO // ONDA 3: NÚCLEO DE COMANDO", "O sinal vem da própria frota. Intercepte o núcleo.")
    return (f"RÁDIO // ONDA {wave}: ECO DO VAZIO", "A frota recua, mas um novo sinal surge além da Lua.")

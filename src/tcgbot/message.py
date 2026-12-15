import random

HOOKS = [
    "Achado insano no TCG! 🎯",
    "Preço que vale a pena conferir:",
    "Para quem é fã de card games, olha isso:",
    "Olha o que acabou de aparecer por aqui 👀",
    "Garimpei essa oferta agora pouco...",
    "Preço camarada para reforçar o deck!",
    "Quem coleciona sabe o valor disso:",
    "Essa tava escondida no marketplace!",
    "Achado de respeito para a coleção:",
    "Oportunidade boa para colecionador:",
    "Olha esse preço, vale muito a pena:",
    "Achei essa belezinha dando bobeira:",
    "Para fechar o deck com chave de ouro:",
    "Menor preço que achei por agora:",
    "Aquele achado que a gente gosta:",
    "Separei essa oferta que vale o clique:",
    "Olha o achado para os colecionadores de plantão:",
    "Preço bem interessante por aqui...",
    "Essa oferta merece entrar no radar:",
    "Achado imperdível para o seu deck:",
    "Fica de olho nesse preço aqui:",
    "Item raro pelo preço certo:",
    "Achei uma boa oportunidade no marketplace:",
    "Para quem estava procurando, achou:",
    "Olha que beleza de preço:",
    "Achado fresco no radar de ofertas:",
    "Olha esse achado para colecionador:",
    "Preço bacana aparecendo agora:",
    "Quem procura acha, olha isso:",
    "Item interessante para a coleção:",
    "Achei um preço bem convidativo:",
    "Olha que oferta bacana no ar:",
    "Garimpei isso aqui agorinha:",
    "Para quem curte colecionar, olha:",
    "Preço chamando atenção por aqui:",
    "Achado direto do marketplace:",
    "Olha o preço disso aqui, vale conferir:",
    "Oportunidade interessante para hoje:",
    "Achei um item que o pessoal pedia:",
    "Olha que achado legal para o hobby:",
    "Preço honesto por um item bacana:",
    "Para quem quer economizar no hobby:",
    "Olha o que pintou de novidade com desconto:",
    "Achado na faixa de preço ideal:",
    "Item legal aparecendo em promoção:",
    "Olha que dica de compra bacana:",
    "Garimpei um preço interessante:",
    "Para quem quer turbinar a coleção:",
    "Achado curioso no mundo TCG:",
    "Olha esse preço antes que acabe:",

]

CTAS = [
    "Dá uma olhada no link:",
    "Clica aqui para conferir:",
    "Corre lá para ver os detalhes:",
    "Garante o seu por aqui:",
    "Confere no link abaixo:",
    "Vê se ainda tem estoque:",
    "Aproveita enquanto está disponível:",
    "Dá uma conferida na página:",
    "Segue o link para garantir:",
    "Confere todos os detalhes aqui:",
    "Dá uma olhada no preço lá na loja:",
    "Clica para ver o produto:",
    "Garante antes que acabe:",
    "Confere o link da oferta:",
    "Vai lá dar uma olhada:",
    "Acesse por aqui para ver:",
    "Confere rapidinho no link:",
    "Olha os detalhes no link:",
    "Corre pra ver se vale a pena pra você:",
    "Confere o link oficial:",
    "Dá um pulo na página para conferir:",
    "Aproveita o link direto:",
    "Vê se curte essa opção:",
    "Clica e confere na Shopee:",
    "Garante a sua olhada no link:",

]


def _price_block(offer) -> str:
    if offer.discount_rate > 0:
        original = offer.price / (1 - offer.discount_rate / 100)
        return f"💵 R$ {{offer.price:.2f}} (de R$ {{original:.2f}}, -{{offer.discount_rate}}%)"
    return f"💵 R$ {{offer.price:.2f}}"


def _security_block(offer) -> str:
    parts = [f"⭐ {{offer.rating:.1f}}"]
    if offer.sales:
        parts.append(f"🛍️ {{offer.sales}} vendidos")
    if offer.is_official_or_preferred:
        parts.append("✅ Loja oficial/preferencial")
    return " | ".join(parts)


def build_message(offer) -> str:
    hook = random.choice(HOOKS)
    cta = random.choice(CTAS)
    lines = [
        hook,
        "",
        offer.title,
        _price_block(offer),
        _security_block(offer),
        "",
        cta,
        offer.offer_link or offer.product_link,
    ]
    message = "\n".join(lines)
    if len(message) > 1024:
        message = message[:1021] + "..."
    return message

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

# Telegram hard-caps captions at 1024 characters.
_CAPTION_LIMIT = 1024


def _price_block(offer) -> str:
    if offer.discount_rate > 0:
        rate = min(offer.discount_rate, 99)  # guarda contra divisão por zero
        original = offer.price / (1 - rate / 100)
        return f"💵 R$ {offer.price:.2f} (de R$ {original:.2f}, -{offer.discount_rate}%)"
    return f"💵 R$ {offer.price:.2f}"


def _security_block(offer) -> str:
    parts = [f"⭐ {offer.rating:.1f}"]
    if offer.sales:
        parts.append(f"🛍️ {offer.sales} vendidos")
    if offer.is_official_or_preferred:
        parts.append("✅ Loja oficial/preferencial")
    return " | ".join(parts)


def _body_blocks(offer) -> list[str]:
    """The variable-length middle of a message, most-important first."""
    blocks = [offer.title]
    for block in (_price_block(offer), _security_block(offer)):
        if block:
            blocks.append(block)
    return blocks


def build_message(offer) -> str:
    hook = random.choice(HOOKS)
    cta = random.choice(CTAS)
    link = offer.offer_link or offer.product_link

    # The link is the part users actually click — it must never be truncated.
    # Keep hook + CTA + full URL fixed; if the assembled message overflows the
    # Telegram 1024-char caption limit, drop trailing body blocks, then shrink
    # the title, so the clickable offer URL always survives intact.
    footer = f"\n\n{cta}\n{link}"
    capacity = _CAPTION_LIMIT - len(hook) - len(footer) - 2  # "-2" for the blank line

    body = "\n".join(_body_blocks(offer))
    blocks = _body_blocks(offer)

    if len(body) > capacity:
        # Drop trailing blocks until the title + first block fits.
        while len(blocks) > 1 and len("\n".join(blocks)) > capacity:
            blocks = blocks[:-1]
        if len("\n".join(blocks)) > capacity:
            # Still too big: shrink the title, keep the rest.
            blocks[0] = _shrink(blocks[0], capacity - sum(len(b) + 1 for b in blocks[1:]))
        body = "\n".join(blocks)

    return f"{hook}\n\n{body}{footer}"


def _shrink(text: str, capacity: int) -> str:
    """Shrink *text* to fit *capacity*, appending an ellipsis if cut."""
    if len(text) <= capacity:
        return text
    return text[: max(capacity - 3, 0)] + "..."

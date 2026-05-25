# =============================================================================
# email_generator.py — Singing Bowl Outreach CRM
# Smart template-based personalized email generator.
# No API key required — works 100% of the time.
# =============================================================================

import random

# =============================================================================
# NICHE DETECTION — figures out what kind of business the lead is
# =============================================================================

_NICHE_KEYWORDS = {
    "yoga":          ["yoga", "yogi", "asana", "vinyasa", "hatha", "pilates"],
    "meditation":    ["meditat", "mindful", "zen", "calm", "breathwork", "conscious"],
    "sound healing": ["sound", "vibrat", "healing", "therapy", "acoustic", "frequency"],
    "wellness":      ["wellness", "holistic", "natural", "health", "organic", "wellbeing"],
    "spa":           ["spa", "salon", "retreat", "resort", "relaxat", "massage"],
    "spiritual":     ["crystal", "chakra", "spiritual", "metaphysical", "reiki", "shaman"],
    "gift":          ["gift", "boutique", "store", "shop", "retail", "market"],
}


def detect_niche(company_name: str, website: str = "", platform: str = "") -> str:
    """
    Detects the business niche from available text.
    Returns one of: yoga | meditation | sound healing | wellness | spa | spiritual | gift
    """
    text = f"{company_name} {website} {platform}".lower()
    for niche, keywords in _NICHE_KEYWORDS.items():
        if any(kw in text for kw in keywords):
            return niche
    return "wellness"   # default


# =============================================================================
# PLATFORM CONTEXT — describes how we found them
# =============================================================================

_PLATFORM_CTX = {
    "Etsy":      "browsing handcrafted wellness products on Etsy",
    "Amazon":    "exploring wellness products on Amazon",
    "Instagram": "discovering wellness brands on Instagram",
    "Facebook":  "finding wellness communities on Facebook",
    "LinkedIn":  "connecting with wellness professionals on LinkedIn",
    "Shopify":   "exploring independent wellness stores",
    "Website":   "exploring your website online",
    "Other":     "researching wellness businesses in your space",
}


def _get_platform_ctx(platform: str) -> str:
    return _PLATFORM_CTX.get(platform, _PLATFORM_CTX["Other"])


# =============================================================================
# PERSONALISED HOOKS — unique opening hook per niche
# =============================================================================

_HOOKS = {
    "yoga": [
        "Your clients come to {c} for transformation — and sound is one of the most powerful ways to deepen that journey.",
        "Yoga studios that add sound elements report 35% higher class satisfaction scores. We'd love to help {c} experience that.",
        "The vibration of a singing bowl perfectly complements every yoga session — and {c}'s community would feel it immediately.",
    ],
    "meditation": [
        "Meditation spaces with Tibetan singing bowls consistently report deeper student experiences — and {c} sounds like the perfect home for them.",
        "Sound is the oldest meditation tool on earth. We'd love to share that ancient practice with {c}'s community.",
        "A single resonant strike of a Himalayan bowl can instantly deepen a meditation session — {c}'s students would love it.",
    ],
    "sound healing": [
        "As a sound healing practitioner, you already know the profound power of vibration. Our bowls are trusted by therapists in 30+ countries.",
        "{c}'s work in sound healing is exactly why we're reaching out — our Himalayan bowls are the finest available at wholesale.",
        "Your sound healing practice at {c} deserves instruments that match your skill — our bowls deliver precisely that depth of tone.",
    ],
    "wellness": [
        "The wellness industry is rapidly embracing sound therapy — and {c} is perfectly positioned to lead that shift.",
        "More wellness businesses are adding sound experiences every month. We'd love to help {c} stay ahead of that curve.",
        "Sound therapy is the fastest growing wellness modality of 2024 — and {c} can offer it to clients starting immediately.",
    ],
    "spa": [
        "The most memorable spa experiences engage all the senses. Our bowls add luxury sound that {c}'s guests will remember for years.",
        "High-end spas and retreats are adding sound journeys to their menus — our bowls make that effortless for {c}.",
        "A singing bowl sound bath is now a signature offering at the world's top wellness resorts. {c} can offer the same experience.",
    ],
    "spiritual": [
        "Our singing bowls are handcrafted by Himalayan artisans with generations of tradition — the authentic energy {c}'s community values.",
        "The spiritual community at {c} will resonate deeply with bowls that carry real Himalayan energy and craftsmanship.",
        "Authenticity matters in spiritual practice. Our bowls are sourced directly from Nepali artisans — no middlemen, no compromises.",
    ],
    "gift": [
        "Looking for products that practically sell themselves? Our singing bowls have a 4.8★ average and customers call them the perfect gift.",
        "{c}'s customers are already looking for meaningful, high-quality gifts — our singing bowls fill that gap perfectly.",
        "Singing bowls are one of the highest-margin gift items in the wellness space — and {c} is perfectly placed to sell them.",
    ],
}


def _get_hook(niche: str, company: str) -> str:
    templates = _HOOKS.get(niche, _HOOKS["wellness"])
    return random.choice(templates).replace("{c}", company)


# =============================================================================
# TONE CONFIG — controls header gradient and CTA button color
# =============================================================================

_TONE_COLORS = {
    "professional": {
        "header": "linear-gradient(135deg, #0ea5e9 0%, #06c9b0 50%, #3b82f6 100%)",
        "btn":    "linear-gradient(135deg, #06c9b0, #3b82f6)",
    },
    "warm": {
        "header": "linear-gradient(135deg, #06c9b0 0%, #10b981 50%, #0ea5e9 100%)",
        "btn":    "linear-gradient(135deg, #10b981, #06c9b0)",
    },
    "casual": {
        "header": "linear-gradient(135deg, #3b82f6 0%, #8b5cf6 50%, #06c9b0 100%)",
        "btn":    "linear-gradient(135deg, #8b5cf6, #3b82f6)",
    },
}


# =============================================================================
# PUBLIC — Main email generation function
# =============================================================================

def generate_email(
    company_name: str,
    niche:        str   = "",
    platform:     str   = "Other",
    website:      str   = "",
    tone:         str   = "professional",
    sender_name:  str   = "The Singing Bowl Co. Team",
) -> dict:
    """
    Generate a fully personalised outreach email.

    Parameters:
        company_name (str): Target company / buyer name
        niche        (str): Business niche — auto-detected if not given
        platform     (str): Platform where lead was found (Etsy, Amazon, etc.)
        website      (str): Company website URL (helps niche detection)
        tone         (str): Email tone — 'professional' | 'warm' | 'casual'
        sender_name  (str): From name shown in the email body

    Returns:
        {
            "subject":        str,
            "plain":          str,
            "html":           str,
            "niche_detected": str,
            "tone":           str,
        }
    """
    company_name = company_name.strip() or "Your Business"

    # Auto-detect niche if not provided
    if not niche:
        niche = detect_niche(company_name, website, platform)

    platform_ctx = _get_platform_ctx(platform)
    hook         = _get_hook(niche, company_name)

    # ── Subject lines ──────────────────────────────────────────────────────
    subjects = {
        "professional": f"Partnership Opportunity — Premium Singing Bowls for {company_name}",
        "warm":         f"A thought for {company_name} 🎵 — We think you'll love this",
        "casual":       f"Quick idea for {company_name} 🎶",
    }
    subject = subjects.get(tone, subjects["professional"])

    # ── Plain text body ────────────────────────────────────────────────────
    plain = (
        f"Dear {company_name} Team,\n\n"
        f"I came across your business while {platform_ctx}, and I'm genuinely impressed by what you're building.\n\n"
        f"{hook}\n\n"
        f"I'm reaching out from Singing Bowl Co. — a premium supplier of authentic, handcrafted Tibetan singing bowls "
        f"sourced directly from Nepal. We partner with {niche} businesses like yours to offer:\n\n"
        f"  ✅ Hand-hammered bowls in 7 sizes (perfect for retail & practice)\n"
        f"  ✅ Wholesale pricing with low minimum order quantities\n"
        f"  ✅ Custom branding & white-label packaging\n"
        f"  ✅ Ethically sourced directly from Himalayan artisans\n"
        f"  ✅ Dropshipping options — zero inventory risk for you\n\n"
        f"I'd love to send you a free sample kit so you can experience the quality firsthand — no strings attached.\n\n"
        f"Could we schedule a quick 15-minute call this week? I'd love to explore how we can work together.\n\n"
        f"Warm regards,\n"
        f"{sender_name}\n"
        f"Singing Bowl Co. — Partnership Team"
    )

    # ── HTML body ──────────────────────────────────────────────────────────
    html = _build_html(
        company_name=company_name,
        niche=niche,
        platform_ctx=platform_ctx,
        hook=hook,
        sender_name=sender_name,
        tone=tone,
    )

    return {
        "subject":        subject,
        "plain":          plain,
        "html":           html,
        "niche_detected": niche,
        "tone":           tone,
    }


# =============================================================================
# INTERNAL — HTML email builder
# =============================================================================

def _build_html(
    company_name: str,
    niche: str,
    platform_ctx: str,
    hook: str,
    sender_name: str,
    tone: str,
) -> str:
    """Builds a polished HTML email string."""
    c = _TONE_COLORS.get(tone, _TONE_COLORS["professional"])

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <style>
    body{{font-family:'Segoe UI',Arial,sans-serif;background:linear-gradient(145deg,#dbeafe,#d1fae5);margin:0;padding:20px;color:#0f172a}}
    .wrap{{max-width:600px;margin:0 auto;background:rgba(255,255,255,.92);border-radius:16px;overflow:hidden;box-shadow:0 8px 32px rgba(6,201,176,.15);border:1px solid rgba(255,255,255,.9)}}
    .hdr{{background:{c['header']};padding:32px 36px;text-align:center}}
    .hdr h1{{color:#fff;font-size:22px;margin:0 0 4px;font-weight:700}}
    .hdr p{{color:rgba(255,255,255,.85);font-size:12px;margin:0}}
    .body{{padding:32px 36px}}
    p{{font-size:14px;line-height:1.85;color:#334155;margin-bottom:14px}}
    .hook{{font-size:15px;color:#0f172a;border-left:3px solid #06c9b0;background:rgba(6,201,176,.05);border-radius:0 8px 8px 0;padding:12px 16px;margin:20px 0}}
    .feats{{background:linear-gradient(135deg,rgba(6,201,176,.07),rgba(59,130,246,.07));border:1px solid rgba(6,201,176,.18);border-radius:10px;padding:18px 22px;margin:20px 0}}
    .feats p{{margin:5px 0;color:#0f4c3a;font-size:13px}}
    .cta{{display:inline-block;background:{c['btn']};color:#fff;text-decoration:none;padding:13px 28px;border-radius:8px;font-weight:700;font-size:14px;margin:8px 0 20px;box-shadow:0 4px 14px rgba(6,201,176,.3)}}
    .ftr{{background:rgba(6,201,176,.05);border-top:1px solid rgba(6,201,176,.12);padding:20px 36px;text-align:center}}
    .ftr p{{font-size:11px;color:#64748b;margin:3px 0}}
  </style>
</head>
<body>
<div class="wrap">
  <div class="hdr">
    <h1>🎵 Singing Bowl Co.</h1>
    <p>Premium Handcrafted Himalayan Singing Bowls</p>
  </div>
  <div class="body">
    <p>Dear <strong>{company_name}</strong> Team,</p>
    <p>I came across your business while {platform_ctx}, and I'm genuinely impressed by what you're building.</p>
    <div class="hook">{hook}</div>
    <div class="feats">
      <p><strong>🎶 What we offer our {niche} partners:</strong></p>
      <p>✅ Hand-hammered bowls in 7 sizes — perfect for retail &amp; practice</p>
      <p>✅ Wholesale pricing with low minimum order quantities</p>
      <p>✅ Custom branding &amp; white-label packaging available</p>
      <p>✅ Ethically sourced directly from Himalayan artisans</p>
      <p>✅ Dropshipping options — zero inventory risk for you</p>
    </div>
    <p>I'd love to send you a <strong>free sample kit</strong> so you can experience the quality firsthand — no strings attached.</p>
    <p style="text-align:center">
      <a href="mailto:contact@singingbowlco.com" class="cta">💬 Schedule a 15-Min Call</a>
    </p>
    <p>Looking forward to exploring a partnership with {company_name}!</p>
    <p>Warm regards,<br><strong>{sender_name}</strong><br><em>Singing Bowl Co. — Partnership Team</em></p>
  </div>
  <div class="ftr">
    <p><strong>Singing Bowl Co.</strong> | Premium Himalayan Wellness Products</p>
    <p>Reply "unsubscribe" to opt out of future emails.</p>
  </div>
</div>
</body>
</html>"""
